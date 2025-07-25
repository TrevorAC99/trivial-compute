"""
answer.py

Pydantic model defining the request schema for submitting
the result of a player's oral answer as judged by opponents.

Includes:
- AnswerResultRequest: Schema for sending the correctness result of a player's answer
  along with the relevant category ID.

This model supports validation and serialization for FastAPI
endpoints handling answer result submissions where correctness
is determined externally (e.g., by opponents).
"""

from pydantic import BaseModel

class AnswerResultRequest(BaseModel):
    """
    Request schema for submitting the result of a player's oral answer,
    as judged by opponents.

    Attributes:
        player_id (int): ID of the player who gave the answer.
        correct (bool): Whether the opponents judged the answer as correct.
        category_id (int): Category ID associated with the question/answer.
    """
    player_id: int
    correct: bool
    category_id: int
