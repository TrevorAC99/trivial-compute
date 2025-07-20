"""
answer.py

Pydantic model defining the request schema for submitting an
answer in the game API.

Includes:
- AnswerRequest: Schema for sending a player's answer, indicating
  correctness and optional movement destination.

This model ensures input validation, serialization, and clear
documentation for FastAPI endpoints handling answer submissions.
"""

from pydantic import BaseModel
from typing import Tuple

class AnswerRequest(BaseModel):
    """
    Request schema for submitting an answer in a game.

    Attributes:
        game_id (int): ID of the game where the answer is submitted.
        player_id (int): ID of the player submitting the answer.
        question_id (int): ID of the question being answered.
        submitted_answer (str): Answer for the question being answered.
        destination (Tuple[int, int]): Board coordinates (x, y) for the player’s movement after answering.
    """
    game_id: int
    player_id: int
    question_id: int
    submitted_answer: str
    destination: Tuple[int, int]
