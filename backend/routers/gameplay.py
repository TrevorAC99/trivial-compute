import random
from fastapi import APIRouter, HTTPException, Body
from ..dependencies.game import GameServiceType
from ..dependencies.player import PlayerServiceType
from ..dependencies.session import SessionServiceType
from ..utils.board import is_headquarters_square
from ..utils.movement import get_valid_destinations
from ..utils.websocket import manager
from ..utils.session import find_session_player
from ..models.player import PlayerResponse
from ..models.game import TurnResponse, RollResponse

router = APIRouter()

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

    - Validate player's turn
    - Award chip if correct
    - Check for victory condition
    - Advance turn if incorrect
    - Broadcast events to all clients
    """
    session = await session_service.get_session(str(game_id))
    if not session:
        raise HTTPException(404, detail="Session not found")

    # Validate it's the player's turn
    current_index = session.get("current_turn", 0)
    players = session.get("players", [])
    if not players or current_index >= len(players):
        raise HTTPException(400, detail="Invalid turn data")

    current_player = players[current_index]
    if current_player["id"] != player_id:
        raise HTTPException(403, detail="Not this player's turn")

    # Find player in session players list
    session_player = find_session_player(session, player_id)
    if not session_player:
        raise HTTPException(404, detail="Player not found in session")

    broadcast_data = {
        "event": "answer_result",
        "player_id": player_id,
        "category_id": category_id,
        "correct": correct,
        "earned_chip": False,
    }

    if correct:
        # Award chip if not already earned
        chips = session_player.setdefault("chips", [])
        if category_id not in chips:
            chips.append(category_id)
            broadcast_data["earned_chip"] = True

        # Check if player has all required chips
        required_chip_ids = session.get("category_ids", [])
        has_all_chips = sorted(chips) == sorted(required_chip_ids)

        if has_all_chips and is_headquarters_square((0, 0)):  # Adjust if you have player's position
            session["is_finished"] = True
            await session_service.update_session(str(game_id), session)
            await game_service.finish_game(game_id)

            broadcast_data["event"] = "victory"
            await manager.broadcast(str(game_id), broadcast_data)

            return TurnResponse(
                player=PlayerResponse(**current_player),
                turn_index=-1  # Game finished
            )

        # Correct answer but no victory yet
        await session_service.update_session(str(game_id), session)
        await manager.broadcast(str(game_id), broadcast_data)

        return TurnResponse(
            player=PlayerResponse(**current_player),
            turn_index=current_index,
        )

    else:
        # Incorrect answer: advance turn
        session["current_turn"] = (current_index + 1) % len(players)
        await session_service.update_session(str(game_id), session)
        await game_service.update_turn(game_id)

        next_player = players[session["current_turn"]]

        broadcast_data["event"] = "turn_advanced"
        broadcast_data["next_player_id"] = next_player["id"]

        await manager.broadcast(str(game_id), broadcast_data)

        return TurnResponse(
            player=PlayerResponse(**next_player),
            turn_index=session["current_turn"],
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

