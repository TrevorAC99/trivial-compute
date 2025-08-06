"""
FastAPI router module for managing game sessions and player moves using Redis for state storage.

Endpoints:
- POST /                       : Create a new game session
- GET /{game_id}               : Retrieve base game setup (category IDs, initial turn)
- POST /{game_id}/ws           : WebSocket endpoint for live updates
- POST /{game_id}/move         : Move a player, fetch question, and broadcast updates
- PUT  /{game_id}/finish       : Mark game as finished and broadcast victory
- GET  /{game_id}/current-turn : Retrieve current turn info from Redis
- POST  /{game_id}/answer      : Process the result of a player's orally given answer
- DELETE /{game_id}            : Delete a game session and its associated state
- DELETE /{game_id}/players    : Delete all players and their data (including chips) for the given game
- POST  /{game_id}/roll        : Roll a die for the current player and determine valid move destinations.
"""

import random
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, Body, Query
from typing import Tuple, Dict, Any
from database.services.board_service import determine_category
from database.services.game_service import GameNotFound
from ..dependencies.question import QuestionServiceType
from ..models.game import MoveResponse, GameCreate, GameResponse, TurnResponse, MoveRequest
from ..dependencies.game import GameServiceType
from ..dependencies.player import PlayerServiceType
from ..dependencies.session import SessionServiceType
from ..utils.board import is_headquarters_square, is_center_square
from ..utils.movement import get_valid_destinations
from ..utils.websocket import manager
from ..utils.session import find_session_player
from ..models.player import PlayerResponse
from ..models.game import TurnResponse, RollResponse

router = APIRouter()

@router.post("/")
async def create_game(
    payload: GameCreate,
    game_service: GameServiceType,
    session_service: SessionServiceType
)->GameResponse:
    """
    Create a new game session in Redis with the given category IDs.
    """
    if len(payload.category_ids) != 4:
        raise HTTPException(status_code=400, detail="Exactly 4 category IDs required")

    category_ids = payload.category_ids
    game_id = await game_service.create_game(category_ids)
    initial_state = {
        "current_turn": 0,
        "is_finished": False,
        "players": [],
        "category_ids": payload.category_ids,
    }
    await session_service.create_session(str(game_id), initial_state)
    return GameResponse(id=game_id, current_turn=0, is_finished=False, category_ids=payload.category_ids)


@router.post("/{game_id}/move")
async def move_player(
    game_id: int,
    player_id: int,
    body: MoveRequest,
    player_svc: PlayerServiceType,
    question_svc: QuestionServiceType,
    session_svc: SessionServiceType
) -> MoveResponse:
    """
    Move a player based on previously rolled die, fetch a question, handle victory checks,
    update session state in Redis, and broadcast via WebSocket.
    """
    session = await session_svc.get_session(str(game_id))
    if not session or session.get("is_finished"):
        raise HTTPException(status_code=400, detail="Game not active")

    # Ensure it's the player's turn
    players = session["players"]
    current_idx = session["current_turn"] % len(players)
    if players[current_idx]["id"] != player_id:
        raise HTTPException(status_code=403, detail="Not your turn")

    # Get player info
    session_player = next((p for p in players if p["id"] == player_id), None)
    if not session_player:
        raise HTTPException(status_code=404, detail="Player not in session")

    # Check die roll exists in session
    roll_info = session.get("last_roll")
    if not roll_info or roll_info["player_id"] != player_id:
      raise HTTPException(status_code=400, detail="Invalid or missing die roll")

    die_roll = roll_info["value"]

    if die_roll is None:
        raise HTTPException(status_code=400, detail="Die not rolled. Please roll before moving.")

    # Validate move
    x0, y0 = session_player["position_x"], session_player["position_y"]
    valid = get_valid_destinations(x0, y0, die_roll)
    destination = body.destination
    if destination not in valid:
        raise HTTPException(status_code=400, detail="Invalid move")

    # Perform move
    session_player["position_x"], session_player["position_y"] = destination
    category_code = await determine_category(destination)
    question = None
    if category_code is not None:
        question = await question_svc.get_random_question(category_code)

    # Log move
    session.setdefault("moves", []).append({
        "player_id": player_id,
        "start": (x0, y0),
        "end": destination,
        "roll": die_roll,
    })

    # Broadcast move + question
    await manager.broadcast(str(game_id), {
        "event": "player_moved",
        "player_id": player_id,
        "destination": destination,
        "category_id": category_code,
        "question": None if question is None else question.dict()
    })

    # Victory check
    victory = False
    # Only use submit_answer_result() to trigger victory. 
    # Otherwise, simply landing on the center square with all chips would win the game 
    # without requiring the player to answer the final question correctly.
    """
    if is_center_square(destination):
        player_chips = session_player.get("chips", [])
        if sorted(player_chips) == sorted(session.get("category_ids", [])):
            session["is_finished"] = True
            await session_svc.update_session(str(game_id), {"is_finished": True})
            await manager.broadcast(str(game_id), {
                "event": "victory",
                "player_id": player_id
            })
            victory = True
    """

    session.pop("last_roll", None)  # Prevent move reuse
    await session_svc.update_session(str(game_id), session)

    return MoveResponse(
        question=question,
        category_id=-1, # Dummy value for now
        destination=destination,
        valid_moves=valid,
        victory=victory
    )


@router.post("/{game_id}/roll")
async def roll_dice(
    game_id: int,
    player_id: int,
    session_service: SessionServiceType
) -> RollResponse:
    """
    Roll a die for the current player and determine valid move destinations.
    This endpoint:
    - Simulates a die roll (1–6) at the start of a player's turn.
    - Stores the roll result in the session.
    - Calculates valid moves from the player's current position.
    - Broadcasts the result via WebSocket.
    """
    session = await session_service.get_session(str(game_id))
    if not session or session.get("is_finished"):
        raise HTTPException(404, detail="Session not found or game is finished")

    players = session.get("players", [])
    if not players:
        raise HTTPException(400, detail="No players in game")

    current_index = session.get("current_turn", 0) % len(players)
    current_player = players[current_index]

    if current_player["id"] != player_id:
        raise HTTPException(403, detail="Not your turn")

    # Roll the die
    roll_value = random.randint(1, 6)

    # Compute valid moves
    x, y = current_player["position_x"], current_player["position_y"]
    valid_moves = get_valid_destinations(x, y, roll_value)

    # Store roll in session
    session["last_roll"] = {
        "player_id": player_id,
        "value": roll_value
    }
    await session_service.update_session(str(game_id), session)

    # Notify all players
    await manager.broadcast(str(game_id), {
        "event": "dice_rolled",
        "player_id": player_id,
        "value": roll_value,
        "valid_moves": valid_moves,
    })

    return RollResponse(value=roll_value, valid_moves=valid_moves)


@router.put("/{game_id}/finish")
async def finish_game(game_id: int, session_svc: SessionServiceType)->Dict[str, Any]:
    """
    Manually mark a game session as finished and broadcast victory.
    """
    session = await session_svc.get_session(str(game_id))
    if not session:
        raise HTTPException(404, detail="Game not found")
    session["is_finished"] = True
    await session_svc.update_session(str(game_id), {"is_finished": True})
    await manager.broadcast(str(game_id), {"event": "game_finished"})
    return {"detail": "Game finished"}

@router.get("/{game_id}/current-turn")
async def current_turn(game_id: int, session_svc: SessionServiceType)->Dict[str, Any]:
    """
    Return info on the current turn holder from Redis session state.
    """
    session = await session_svc.get_session(str(game_id))
    if not session:
        raise HTTPException(404, detail="Game session not found")

    players = session["players"]
    idx = session["current_turn"] % len(players)
    return {"player": players[idx], "turn_index": idx}


@router.post("/{game_id}/answer")
async def submit_answer_result(
  game_id: int,
  player_id: int,
  correct: bool,
  category_id: int,
  game_service: GameServiceType,
  session_service: SessionServiceType,
) -> TurnResponse:
  """
  Process the result of a player's orally given answer,
  as decided by opponents (correct or incorrect).

  - Award chip if correct and at HQ (if not already earned)
  - Check for victory
  - Require leaving HQ or center after incorrect
  - Advance turn if incorrect
  - Sync session and broadcast events
  """
  session = await session_service.get_session(str(game_id))
  if not session:
    raise HTTPException(404, detail="Session not found")

  players = session.get("players", [])
  if not players:
    raise HTTPException(400, detail="No players in game")

  current_index = session.get("current_turn", 0) % len(players)
  session["current_turn"] = current_index

  current_player = players[current_index]
  if current_player["id"] != player_id:
    raise HTTPException(403, detail="Not this player's turn")

  session_player = find_session_player(session, player_id)
  if not session_player:
    raise HTTPException(404, detail="Player not found in session")

  position = (session_player["position_x"], session_player["position_y"])
  at_headquarters = is_headquarters_square(position)
  at_center = is_center_square(position)

  broadcast_data = {
    "event": "answer_result",
    "player_id": player_id,
    "category_id": category_id,
    "correct": correct,
    "earned_chip": False,
  }

  chips = session_player.setdefault("chips", [])
  required_chip_ids = session.get("category_ids", [])

  if correct:
    # Block if player hasn't left HQ/center after incorrect
    if at_headquarters and session_player.get("must_leave_headquarters"):
      raise HTTPException(400, detail="Must leave HQ before attempting again")
    if at_center and session_player.get("must_leave_center"):
      raise HTTPException(400, detail="Must leave center before attempting again")

    # Award chip if on HQ and not already owned
    if at_headquarters and category_id not in chips:
      chips.append(category_id)
      broadcast_data["earned_chip"] = True

    # Clear must-leave flags
    session_player["must_leave_headquarters"] = False
    session_player["must_leave_center"] = False

    # Check victory condition
    has_all_chips = sorted(chips) == sorted(required_chip_ids)
    if has_all_chips and at_center:
      session["is_finished"] = True
      await session_service.update_session(str(game_id), session)
      await game_service.finish_game(game_id)

      broadcast_data["event"] = "victory"
      await manager.broadcast(str(game_id), broadcast_data)

      return TurnResponse(
        player=PlayerResponse(**current_player),
        turn_index=-1  # Game finished
      )

    await session_service.update_session(str(game_id), session)
    await manager.broadcast(str(game_id), broadcast_data)

    return TurnResponse(
      player=PlayerResponse(**current_player),
      turn_index=current_index
    )

  else:
    # Incorrect: force player to move off HQ or center
    if at_headquarters:
      session_player["must_leave_headquarters"] = True
    # If a player moves off a headquarters square and then answers the next question incorrectly,
    # they should be allowed to retry the headquarters square on their following turn.
    elif not at_headquarters and session_player.get("must_leave_headquarters"):
      session_player["must_leave_headquarters"] = False
    
    if at_center:
      session_player["must_leave_center"] = True
    # If a player moves off a center square and then answers the next question incorrectly,
    # they should be allowed to retry the center square on their following turn.
    elif not at_center and session_player.get("must_leave_center"):
      session_player["must_leave_center"] = False

    next_index = (current_index + 1) % len(players)
    session["current_turn"] = next_index
    await session_service.update_session(str(game_id), session)

    next_player = players[next_index]
    broadcast_data["event"] = "turn_advanced"
    broadcast_data["next_player_id"] = next_player["id"]
    await manager.broadcast(str(game_id), broadcast_data)

    return TurnResponse(
      player=PlayerResponse(**next_player),
      turn_index=next_index
    )



@router.delete("/{game_id}")
async def delete_game(
    game_id: int,
    game_service: GameServiceType
)->None:
    """
    Delete a game session and its associated state from Redis.
    """
    try:
        await game_service.delete_game(game_id)
    except GameNotFound:
        raise HTTPException(status_code=404, detail="Game not found")


@router.delete("/{game_id}/players")
async def delete_players_in_game(
    game_id: int,
    player_service: PlayerServiceType
)-> None:
    """
    Delete all players and their data (including chips) for the given game.
    """
    await player_service.delete_players_in_game(game_id)
