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
from backend.models.question import QuestionResponse
import random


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

        Args:
            db (Database): Database connection instance.
        """
        self.db = db

    async def create_question(
        self,
        category_id: int,
        question_text: str,
        answer: str,
        type: str,
        difficulty: str,
        options: Optional[List[str]] = None,
        media_url: Optional[str] = None,
        is_active: bool = True
    ) -> int:
        """
        Insert a new question linked to a category.

        Args:
            category_id (int): Foreign key linking the question to a category.
            question_text (str): The actual question text.
            answer (str): The answer to the question.
            type (str): Question type, e.g., 'multiple_choice', 'free_response'.
            options (Optional[List[str]]): List of string options for questions of type `multiple_choice`
            difficulty (str): Difficulty level, e.g., 'easy', 'hard', 'medium'.
            media_url (Optional[str]): Optional media file URL (image, audio, video).
            is_active (bool): Whether the question is active.

        Returns:
            int: The ID of the newly inserted question.
        """
        query = """
            INSERT INTO questions (
                category_id, question_text, answer, type, difficulty, options, media_url, is_active
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            RETURNING id;
        """
        return await self.db.insert_and_return_id(
            query,
            category_id,
            question_text,
            answer,
            type,
            difficulty,
            options,
            media_url,
            is_active
        )

    async def get_all_questions(self) -> List[Dict[str, Any]]:
        """
        Retrieve all questions from the database.

        Returns:
            List[Dict[str, Any]]: A list of dictionaries representing each question.
        """
        query = "SELECT * FROM questions ORDER BY id;"
        rows = await self.db.fetch_all(query)
        return [dict(row) for row in rows]

    async def get_questions_by_category(self, category_id: int) -> List[Dict[str, Any]]:
        """
        Retrieve all questions associated with a given category.

        Args:
            category_id (int): The ID of the category to filter questions by.

        Returns:
            List[Dict[str, Any]]: A list of question dictionaries.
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

        Args:
            question_id (int): The ID of the question to fetch.

        Returns:
            Optional[Dict[str, Any]]: A dictionary of the question data, or None if not found.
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
        options: Optional[List[str]] = None,
        difficulty: Optional[str] = None,
        media_url: Optional[str] = None,
        is_active: bool = True
    ) -> str:
        """
        Update a question's details.

        Args:
            question_id (int): ID of the question to be updated.
            question_text (str): New question text.
            answer (str): New answer.
            type (str): New question type.
            options (Optional[List[str]]): List of string options for questions of type `multiple_choice`
            difficulty (Optional[str]): New difficulty level.
            media_url (Optional[str]): New media file URL.
            is_active (bool): Whether the question is active.

        Returns:
            str: A string indicating the result (e.g., "UPDATE 1").
        """
        query = """
            UPDATE questions
            SET question_text = $1,
                answer        = $2,
                type          = $3,
                options       = $4,
                difficulty    = $5,
                media_url     = $6,
                is_active     = $7
            WHERE id = $8;
        """
        return await self.db.execute(
            query,
            question_text,
            answer,
            type,
            options,
            difficulty,
            media_url,
            is_active,
            question_id
        )

    async def delete_question(self, question_id: int) -> str:
        """
        Delete a question from the database by its ID.

        Args:
            question_id (int): The ID of the question to be deleted.

        Returns:
            str: A string indicating the result (e.g., "DELETE 1").
        """
        query = "DELETE FROM questions WHERE id = $1;"
        return await self.db.execute(query, question_id)

    async def get_random_question(self, category_code: int) -> QuestionResponse:
        """
        Fetch a random question from a category.

        Args:
            category_id (int): Code of the question category.

        Returns:
            QuestionResponse: The randomly selected question.
        """
        CATEGORY_CODES_TO_COLORS = {
            0: '#ff0000',  # Red
            1: '#00bfff',  # Blue
            2: '#03f200',  # Green
            3: '#fff600',  # Yellow
        }
        CATEGORY_COLORS_TO_CODES = {
            '#ff0000': 0,  # Red
            '#00bfff': 1,  # Blue
            '#03f200': 2,  # Green
            '#fff600': 3,  # Yellow
        }
        # Map from code (1-4) to hex color
        category_color = CATEGORY_CODES_TO_COLORS[category_code]
        questions = await self.db.fetch_all(
            """ select
                    questions.*, color, name
                from questions
                    inner join categories on questions.category_id = categories.id
                where categories.color = $1""", category_color
        )

        if not questions:
            raise ValueError(f"No questions found for category_code {category_code}")

        selected = random.choice(questions)
        # Map from hex color back to code (1-4)
        tmp = {**selected}
        tmp['category_id'] = CATEGORY_COLORS_TO_CODES[tmp['color']]
        tmp['category_name'] = tmp['name']

        return QuestionResponse(**tmp)
