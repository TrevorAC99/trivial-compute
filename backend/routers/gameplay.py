"""
gameplay.py

FastAPI router module for processing player answers to questions during a game.

Handles validation, chip rewards, victory checks, turn advancement,
and real-time updates via WebSocket.

Endpoints:
- POST /answer : Process answer submission and update game state accordingly
"""

from fastapi import APIRouter, HTTPException, Depends
from database.services.board_service import determine_category
from ..models.answer import AnswerRequest
from ..dependencies.game import GameServiceType
from ..dependencies.player import PlayerServiceType
from ..dependencies.question import QuestionServiceType
from ..dependencies.session import SessionServiceType
from ..models.player import PlayerResponse
from ..models.game import TurnResponse
from ..utils.board import is_headquarters_square
from ..utils.websocket import manager
from ..utils.session import find_session_player

router = APIRouter()

@router.post("/answer")
async def answer_question(
    payload: AnswerRequest,
    game_service: GameServiceType,
    player_service: PlayerServiceType,
    question_service: QuestionServiceType,
    session_service: SessionServiceType,
) -> TurnResponse:
    """
    Process a player's answer to a question.

    Handles:
    - Turn validation
    - Chip awarding if on headquarters square
    - Victory condition checks
    - Advancing the turn on incorrect answers
    - Broadcasting game state updates
    """
    # Validate that the player answering is the current turn holder
    current = await player_service.get_current_player(payload.game_id)
    if current['id'] != payload.player_id:
        raise HTTPException(status_code=403, detail="Not your turn!")

    # Retrieve the question by ID
    question = await question_service.get_question_by_id(payload.question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    # Compare submitted vs actual answer (case-insensitive, trimmed)
    submitted = payload.submitted_answer.strip().lower()
    correct = question["answer"].strip().lower()
    is_correct = submitted == correct

    # Determine the category of the destination tile
    cat_at_dest = await determine_category(payload.destination)

    # Load session from Redis
    session = await session_service.get_session(str(payload.game_id))
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    session_players = session.get("players", [])
    session_player = find_session_player(session, payload.player_id)
    if not session_player:
        raise HTTPException(status_code=404, detail="Player not found in session")

    # Prepare common broadcast payload
    broadcast_data = {
        "event": "answer_result",
        "player_id": payload.player_id,
        "question_id": payload.question_id,
        "is_correct": is_correct,
        "category_id": cat_at_dest,
        "position": payload.destination,
    }

    if is_correct:
        # Award a chip if the player answered correctly on a matching HQ tile
        if is_headquarters_square(payload.destination) and cat_at_dest == question["category_id"]:
            if cat_at_dest not in session_player["chips"]:
                session_player["chips"].append(cat_at_dest)
                await player_service.award_chip(payload.player_id, cat_at_dest)
                broadcast_data["chip_awarded"] = True

        # Check for win condition (all required chips collected)
        required_chip_ids = session.get("category_ids", [])
        has_all_chips = sorted(session_player["chips"]) == sorted(required_chip_ids)

        if has_all_chips:
            session["is_finished"] = True
            await session_service.update_session(str(payload.game_id), session)
            await game_service.finish_game(payload.game_id)

            # Notify all players about the victory
            broadcast_data["event"] = "victory"
            await manager.broadcast(payload.game_id, broadcast_data)

            return TurnResponse(
                player=PlayerResponse(**current),
                turn_index=-1  # Special value indicating game ended
            )

        # Correct answer but no victory yet: update and continue
        await session_service.update_session(str(payload.game_id), session)
        await manager.broadcast(payload.game_id, broadcast_data)

        turn_index = await player_service.get_turn_index(payload.game_id)

        if not turn_index:
            raise HTTPException(status_code=404, detail="Turn Index not found")

        return TurnResponse(
            player=PlayerResponse(**current),
            turn_index=turn_index,
        )

    # Incorrect answer: advance the turn
    await game_service.update_turn(payload.game_id)
    session["current_turn"] += 1
    await session_service.update_session(str(payload.game_id), session)

    # Get new current player info
    players = await player_service.get_players_in_game(payload.game_id)
    game = await game_service.get_game(payload.game_id)
    current_index = game["current_turn"] % len(players)
    next_player = players[current_index]

    # Update broadcast for new turn
    broadcast_data["event"] = "turn_advanced"
    broadcast_data["next_player_id"] = next_player["id"]

    await manager.broadcast(payload.game_id, broadcast_data)

    return TurnResponse(
        player=PlayerResponse(**next_player),
        turn_index=current_index
    )
