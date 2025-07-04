"""
question_service.py

Contains the QuestionService class responsible for handling
all database operations related to questions.

Supports creating, reading, updating, and deleting questions,
including operations filtered by category, using async PostgreSQL
queries through the provided Database connection.
"""

from typing import List, Optional, Dict, Any
from database.connection.db import Database


class QuestionService:
    """
    Service class for managing question-related database operations.

    Provides methods to:
    - create a question
    - retrieve questions by category
    - get question by ID
    - update a question
    - delete a question

    All methods are asynchronous and interact with the database
    via the injected Database instance.
    """

    def __init__(self, db: Database):
        """
        Initialize the QuestionService with a Database instance.
        """
        self.db = db

    async def create_question(
        self,
        category_id: int,
        question_text: str,
        answer: str,
        type: str,
        difficulty: Optional[str] = None,
        media_url: Optional[str] = None,
        is_active: bool = True
    ) -> int:
        """
        Insert a new question linked to a category.

        :param category_id: Foreign key linking the question to a category.
        :param question_text: The actual question text.
        :param answer: The answer to the question.
        :param type: Question type, e.g., 'multiple_choice', 'free_response'.
        :param difficulty: Optional difficulty level.
        :param media_url: Optional media file URL (image, audio, video).
        :param is_active: Whether the question is active.
        :return: The ID of the newly inserted question.
        """
        query = """
            INSERT INTO questions (
                category_id, question_text, answer, type, difficulty, media_url, is_active
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            RETURNING id;
        """
        return await self.db.insert_and_return_id(
            query,
            category_id,
            question_text,
            answer,
            type,
            difficulty,
            media_url,
            is_active
        )

    async def get_all_questions(self) -> List[Dict[str, Any]]:
      """
      Retrieve all questions from the database.

      :return: A list of dictionaries representing each question.
      """
      query = "SELECT * FROM questions ORDER BY id;"
      rows = await self.db.fetch_all(query)
      return [dict(row) for row in rows]


    async def get_questions_by_category(self, category_id: int) -> List[Dict[str, Any]]:
        """
        Retrieve all questions associated with a given category.

        :param category_id: The ID of the category to filter questions by.
        :return: A list of question dictionaries.
        """
        query = """
            SELECT * FROM questions
            WHERE category_id = $1
            ORDER BY id;
        """
        rows = await self.db.fetch_all(query, category_id)
        return [dict(row) for row in rows]

    async def get_question_by_id(self, question_id: int) -> Optional[Dict[str, Any]]:
        """
        Fetch a single question using its unique ID.

        :param question_id: The ID of the question to fetch.
        :return: A dictionary of the question data, or None if not found.
        """
        query = "SELECT * FROM questions WHERE id = $1;"
        row = await self.db.fetch_one(query, question_id)
        return dict(row) if row else None

    async def update_question(
        self,
        question_id: int,
        question_text: str,
        answer: str,
        type: str,
        difficulty: Optional[str] = None,
        media_url: Optional[str] = None,
        is_active: bool = True
    ) -> str:
        """
        Update a question's details.

        :param question_id: ID of the question to be updated.
        :param question_text: New question text.
        :param answer: New answer.
        :param type: New question type.
        :param difficulty: New difficulty.
        :param media_url: New media file URL.
        :param is_active: Whether the question is active.
        :return: A string indicating the result (e.g., "UPDATE 1").
        """
        query = """
            UPDATE questions
            SET question_text = $1,
                answer        = $2,
                type          = $3,
                difficulty    = $4,
                media_url     = $5,
                is_active     = $6
            WHERE id = $7;
        """
        return await self.db.execute(
            query,
            question_text,
            answer,
            type,
            difficulty,
            media_url,
            is_active,
            question_id
        )

    async def delete_question(self, question_id: int) -> str:
        """
        Delete a question from the database by its ID.

        :param question_id: The ID of the question to be deleted.
        :return: A string indicating the result (e.g., "DELETE 1").
        """
        query = "DELETE FROM questions WHERE id = $1;"
        return await self.db.execute(query, question_id)
