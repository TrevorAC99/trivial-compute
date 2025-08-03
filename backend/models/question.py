"""
question.py

Pydantic models defining the request and response schemas
for question-service-related operations in the API.

Includes:
- QuestionCreate: Schema for creating new questions.
- QuestionResponse: Schema for returning question data.
- QuestionUpdate: Schema for updating existing questions with optional fields.

These models help with validation, serialization, and documentation
in FastAPI endpoints related to questions.
"""

from typing import Optional, Literal, List
from pydantic import BaseModel, field_validator


# Enum-like values allowed for question type
QuestionType = Literal['multiple_choice', 'free_response']
DifficultyLevel = Literal['easy', 'hard', 'medium']


class QuestionCreate(BaseModel):
    """
    Request schema for creating a new question.

    Attributes:
        category_id (int): ID of the category this question belongs to.
        question_text (str): The text of the question.
        answer (str): The correct answer text.
        type (QuestionType): Type of question (multiple_choice or free_response).
        options (Optional[List[str]]): List of string options for questions of type `multiple_choice`
        difficulty (DifficultyLevel): Difficulty level of the question.
        media_url (Optional[str]): Optional URL to related media.
        is_active (Optional[bool]): Whether the question is active (default True).
    """
    category_id: int
    question_text: str
    answer: str
    type: QuestionType
    options: Optional[List[str]] = None
    difficulty: DifficultyLevel
    media_url: Optional[str] = None
    is_active: Optional[bool] = True


class QuestionResponse(BaseModel):
    """
    Response schema for returning question data.

    Attributes:
        id (int): Unique identifier of the question.
        category_id (int): Category ID of the question.
        category_name (Optional[str]): Name assigned to the Category ID of the question (this is an attribute of the response added soley for play-screen.ts convenience).
        question_text (str): Text content of the question.
        answer (str): Correct answer.
        type (QuestionType): Type of question.
        options (Optional[List[str]]): List of string options for questions of type `multiple_choice`
        difficulty (DifficultyLevel): Difficulty level.
        media_url (Optional[str]): Optional media URL.
        is_active (bool): Whether the question is active.
    """
    id: int
    category_id: int
    category_name: Optional[str] = None
    question_text: str
    answer: str
    type: QuestionType
    options: Optional[List[str]] = None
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
    Request schema for updating a question.
    All fields are optional to allow partial updates.

    Attributes:
        question_text (Optional[str]): Updated question text.
        answer (Optional[str]): Updated answer.
        type (Optional[QuestionType]): Updated question type.
        options (Optional[List[str]]): List of string options for questions of type `multiple_choice`
        difficulty (Optional[DifficultyLevel]): Updated difficulty.
        category_id (Optional[int]): Updated category ID.
        media_url (Optional[str]): Updated media URL.
        is_active (Optional[bool]): Updated active status.
    """
    question_text: Optional[str] = None
    answer: Optional[str] = None
    type: Optional[QuestionType] = None
    options: Optional[List[str]] = None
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
