"""
question-service.py

Pydantic models defining the request and response schemas
for question-service-related operations in the API.

Includes:
- QuestionCreate: Schema for creating new questions.
- QuestionResponse: Schema for returning question-service data.
- QuestionUpdate: Schema for updating existing questions with optional fields.

These models help with validation, serialization, and documentation
in FastAPI endpoints related to questions.
"""

from typing import Optional, Literal
from pydantic import BaseModel, field_validator


# Enum-like values allowed for question-service type
QuestionType = Literal['multiple_choice', 'free_response']
DifficultyLevel = Literal['easy', 'hard', 'medium']


class QuestionCreate(BaseModel):
    """
    Request schema for creating a new question-service.
    """
    category_id: int
    question_text: str
    answer: str
    type: QuestionType
    difficulty: DifficultyLevel
    media_url: Optional[str] = None
    is_active: Optional[bool] = True


class QuestionResponse(BaseModel):
    """
    Response schema for returning question-service data.
    """
    id: int
    category_id: int
    question_text: str
    answer: str
    type: QuestionType
    difficulty: DifficultyLevel
    media_url: Optional[str] = None
    is_active: bool

    @field_validator('difficulty', mode='before')
    @classmethod
    def normalize_difficulty(cls, v: str) -> str:
      if isinstance(v, str):
        return v.lower()
      return v

    @field_validator('type', mode='before')
    @classmethod
    def normalize_type(cls, v: str) -> str:
      if isinstance(v, str):
        return v.lower()
      return v


class QuestionUpdate(BaseModel):
    """
    Request schema for updating a question-service.
    All fields are optional for partial updates.
    """
    question_text: Optional[str] = None
    answer: Optional[str] = None
    type: Optional[QuestionType] = None
    difficulty: Optional[DifficultyLevel] = None
    category_id: Optional[int] = None
    media_url: Optional[str] = None
    is_active: Optional[bool] = None

    @field_validator('difficulty', mode='before')
    @classmethod
    def normalize_difficulty(cls, v: str) -> str:
      if isinstance(v, str):
        return v.lower()
      return v

    @field_validator('type', mode='before')
    @classmethod
    def normalize_type(cls, v: str) -> str:
      if isinstance(v, str):
        return v.lower()
      return v
