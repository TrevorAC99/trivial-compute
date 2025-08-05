"""
question.py

FastAPI router module for question-service-related endpoints.

Provides CRUD operations for questions, including creation, retrieval,
updating, and deletion of question-service entities with optional media attachments.

Endpoints:
- POST   /questions/           : Create a new question-service
- GET    /questions            : Retrieve all questions
- GET    /questions/{id}       : Retrieve a question-service by ID
- PUT    /questions/{id}       : Update a question-service by ID
- DELETE /questions/{id}       : Delete a question-service by ID
"""

from fastapi import APIRouter, HTTPException, status
from typing import List, Dict
from ..dependencies.question import QuestionServiceType
from ..models.question import QuestionCreate, QuestionResponse, QuestionUpdate

router = APIRouter()


@router.post("/")
async def create_question(
    payload: QuestionCreate,
    service: QuestionServiceType
) -> Dict[str, int]:
    """
    Create a new question with text, answer, category ID, and optional media.
    """
    question_id = await service.create_question(
        category_id=payload.category_id,
        question_text=payload.question_text,
        answer=payload.answer,
        type=payload.type,
        options=payload.options,
        difficulty=payload.difficulty,
        media_url=payload.media_url
    )
    return {"id": question_id}


@router.get("/")
async def get_all_questions(
    service: QuestionServiceType
) -> List[QuestionResponse]:
    """
    Retrieve all questions.
    """
    questions = await service.get_all_questions()
    return [QuestionResponse(**q) for q in questions]


@router.get("/{question_id}")
async def get_question_by_id(
    question_id: int,
    service: QuestionServiceType
) -> QuestionResponse:
    """
    Retrieve a question by its ID.
    """
    question = await service.get_question_by_id(question_id)
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    return QuestionResponse(**question)

@router.get("/random/{category_id}")
async def get_random_question_by_category_id(
    category_id: int,
    service: QuestionServiceType
) -> QuestionResponse:
    """
    Retrieve a random question by its category ID.
    """
    question = await service.get_random_question(category_id)
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )
    return question

@router.put("/{question_id}")
async def update_question(
    question_id: int,
    payload: QuestionUpdate,
    service: QuestionServiceType
) -> Dict[str, str]:
    """
    Update fields of an existing question.
    """
    existing = await service.get_question_by_id(question_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )

    # Merge existing and new values
    new_text = payload.question_text or existing["question_text"]
    new_answer = payload.answer or existing["answer"]
    new_type = payload.type or existing["type"]
    new_options = payload.options if payload.options is not None else existing.get("options")
    new_difficulty = payload.difficulty if payload.difficulty is not None else existing.get("difficulty")
    new_media_url = payload.media_url if payload.media_url is not None else existing.get("media_url")
    new_is_active = payload.is_active if payload.is_active is not None else existing.get("is_active")

    result = await service.update_question(
        question_id,
        new_text,
        new_answer,
        new_type,
        new_options,
        new_difficulty,
        new_media_url,
        new_is_active
    )
    return {"detail": result}


@router.delete("/{question_id}")
async def delete_question(
    question_id: int,
    service: QuestionServiceType
) -> Dict[str, str]:
    """
    Delete a question by its ID.
    """
    existing = await service.get_question_by_id(question_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Question not found"
        )

    result = await service.delete_question(question_id)
    return {"detail": result}
