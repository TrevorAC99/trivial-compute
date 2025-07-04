"""
question.py

Pydantic models defining the request and response schemas
for question-related operations in the API.

Includes:
- QuestionCreate: Schema for creating new questions.
- QuestionResponse: Schema for returning question data.
- QuestionUpdate: Schema for updating existing questions with optional fields.

These models help with validation, serialization, and documentation
in FastAPI endpoints related to questions.
"""

from typing import Optional, Literal
from pydantic import BaseModel


# Enum-like values allowed for question type
QuestionType = Literal['multiple_choice', 'free_response']


class QuestionCreate(BaseModel):
    """
    Request schema for creating a new question.
    """
    category_id: int
    question_text: str
    answer: str
    type: QuestionType
    difficulty: Optional[str] = None
    media_url: Optional[str] = None
    is_active: Optional[bool] = True


class QuestionResponse(BaseModel):
    """
    Response schema for returning question data.
    """
    id: int
    category_id: int
    question_text: str
    answer: str
    type: QuestionType
    difficulty: Optional[str] = None
    media_url: Optional[str] = None
    is_active: bool


class QuestionUpdate(BaseModel):
    """
    Request schema for updating a question.
    All fields are optional for partial updates.
    """
    question_text: Optional[str] = None
    answer: Optional[str] = None
    type: Optional[QuestionType] = None
    difficulty: Optional[str] = None
    category_id: Optional[int] = None
    media_url: Optional[str] = None
    is_active: Optional[bool] = None
