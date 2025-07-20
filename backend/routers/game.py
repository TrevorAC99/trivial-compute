"""
game.py

FastAPI router module for managing game lifecycle and player movement.

Provides endpoints to:
- Create a new game
- Retrieve game details
- Advance or finish a game
- Move a player and get a question
- Check victory conditions
- Retrieve current player's turn

Utilizes Redis-backed session storage for real-time state and PostgreSQL as fallback.

Endpoints:
- POST /                       : Create a new game
- GET /{game_id}              : Get game by ID
- PUT /{game_id}/turn         : Advance to next turn
- PUT /{game_id}/finish       : Finish the game
- GET /{game_id}/check-win/{player_id} : Check if player has won
- POST /move                  : Move player, assign question, check victory
- GET /{game_id}/current-turn: Get player whose turn it is
"""

from fastapi import APIRouter, HTTPException, Depends, status
from typing import Tuple
from database.services.board_service import determine_category
from ..dependencies.game import GameServiceType
from ..dependencies.player import PlayerServiceType
from ..dependencies.session import SessionServiceType
from ..dependencies.question import QuestionServiceType
from ..models.game import MoveResponse, TurnResponse, GameResponse, GameUpdate, GameCreate
from ..models.player import PlayerResponse
from ..utils.board import is_headquarters_square
from ..utils.movement import get_valid_destinations
from ..utils.websocket import manager
from ..utils.session import update_session_player_position, has_all_required_chips

router = APIRouter()

@router.post("/")
async def create_game(
    payload: GameCreate,
    game_service: GameServiceType,
    session_service: SessionServiceType,
) -> GameResponse:
    """
    Create a new game with selected category IDs.
    Requires exactly 4 categories to be selected.
    """
    if len(payload.category_ids) != 4:
        raise HTTPException(status_code=400, detail="Exactly 4 categories required.")

    game_id = await game_service.create_game(payload.category_ids)
    game = await game_service.get_game_by_id(game_id)

    # Initialize Redis session for the game
    await session_service.create_session(str(game_id), {
        "current_turn": 0,
        "is_finished": False,
        "players": [],
        "category_ids": payload.category_ids,
    })

    return GameResponse(**game)


@router.get("/{game_id}")
async def get_game_by_id(
    game_id: int,
    game_service: GameServiceType
) -> GameResponse:
    """
    Retrieve a game by its ID.
    """
    game = await game_service.get_game_by_id(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return GameResponse(**game)


@router.put("/{game_id}/turn")
async def update_game_turn(
    game_id: int,
    game_service: GameServiceType,
    session_service: SessionServiceType
) -> dict:
    """
    Advance the game to the next player's turn.
    """
    await game_service.update_turn(game_id)

    session = await session_service.get_session(str(game_id))
    if session:
        session["current_turn"] += 1
        await session_service.update_session(str(game_id), {"current_turn": session["current_turn"]})

    return {"detail": "Turn updated"}


@router.put("/{game_id}/finish")
async def finish_game(
    game_id: int,
    game_service: GameServiceType,
    session_service: SessionServiceType
) -> dict:
    """
    Mark a game as finished.
    """
    await game_service.finish_game(game_id)
    await session_service.update_session(str(game_id), {"is_finished": True})
    return {"detail": "Game finished"}


@router.get("/{game_id}/check-win/{player_id}")
async def check_player_win(
    game_id: int,
    player_id: int,
    game_service: GameServiceType,
    player_service: PlayerServiceType
) -> dict:
    """
    Check if a player has met the victory condition.
    """
    won = await game_service.has_player_won(game_id, player_id, player_service)
    return {"player_id": player_id, "has_won": won}


@router.post("/move")
async def move_player(
    game_id: int,
    player_id: int,
    die_roll: int,
    destination: Tuple[int, int],
    player_service: PlayerServiceType,
    game_service: GameServiceType,
    question_service: QuestionServiceType,
    session_service: SessionServiceType
) -> MoveResponse:
    """
    Move a player to a new square, validate move,
    update positions, fetch a question, and check for victory.

    Also updates the session and broadcasts move to WebSocket clients.
    """
    # Validate it's the current player's turn
    current_player = await player_service.get_current_player(game_id)
    #print("Player's ID: " + str(current_player))
    if current_player['id'] != player_id:
      #pass
        raise HTTPException(status_code=403, detail="Not your turn!")

    # Validate move based on dice roll and board rules
    x, y = current_player['position_x'], current_player['position_y']
    valid_moves = get_valid_destinations(x, y, die_roll)
    print(valid_moves)
    if destination not in valid_moves:
        raise HTTPException(status_code=400, detail=f"Invalid move: {destination}")

    # Update player position in DB
    await player_service.update_position(player_id, *destination)

    # Load session and update Redis with new player position
    session = await session_service.get_session(str(game_id))
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session_players = session.get("players", [])
    session_player = next((p for p in session_players if p["id"] == player_id), None)
    if not session_player:
        raise HTTPException(status_code=404, detail="Player not found in session")

    session_player["position_x"], session_player["position_y"] = destination

    # Determine category and fetch a question
    category_id = await determine_category(destination)
    question = await question_service.get_random_question(category_id)

    # Check for victory if player is on headquarters
    if is_headquarters_square(destination):
        required_chip_ids = session.get("category_ids", [])
        player_chips = session_player.get("chips", [])
        has_all_chips = sorted(player_chips) == sorted(required_chip_ids)

        if has_all_chips:
            session["is_finished"] = True
            await session_service.update_session(str(game_id), session)
            await game_service.finish_game(game_id)

            # Notify all players via WebSocket
            await manager.broadcast(game_id, {
                "event": "victory",
                "player_id": player_id,
                "position": destination,
                "category_id": category_id,
                "question": question,
            })

            return MoveResponse(
                question=question,
                category_id=category_id,
                destination=destination,
                valid_moves=valid_moves,
                victory=True
            )

    # Save session updates and notify all players
    await session_service.update_session(str(game_id), session)

    await manager.broadcast(game_id, {
        "event": "player_moved",
        "player_id": player_id,
        "position": destination,
        "category_id": category_id,
        "question": question,
    })

    return MoveResponse(
        question=question,
        category_id=category_id,
        destination=destination,
        valid_moves=valid_moves,
        victory=False
    )


@router.get("/{game_id}/current-turn", response_model=TurnResponse)
async def get_current_player_turn(
    game_id: int,
    session_service: SessionServiceType,
    player_service: PlayerServiceType,
    game_service: GameServiceType
) -> TurnResponse:
    """
    Get the player whose turn it currently is.

    Checks Redis session first, then falls back to the database if unavailable.
    """
    session = await session_service.get_session(str(game_id))

    if session and session.get("players"):
        players = session["players"]
        current_index = session.get("current_turn", 0) % len(players)
        current_player = players[current_index]
        return TurnResponse(
            player=PlayerResponse(**current_player),
            turn_index=current_index
        )
    else:
        # Fallback to database for turn data
        game = await game_service.get_game_by_id(game_id)
        if not game:
            raise HTTPException(status_code=404, detail="Game not found")

        db_players = await player_service.get_players_in_game(game_id)
        if not db_players:
            raise HTTPException(status_code=404, detail="No players in game")

        current_index = game["current_turn"] % len(db_players)
        return TurnResponse(
            player=PlayerResponse(**db_players[current_index]),
            turn_index=current_index
        )
