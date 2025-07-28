# Trivial Compute API

Trivial Compute API is a robust backend application built with FastAPI to manage quiz and trivia content. It provides endpoints for creating, reading, updating, and deleting questions and categories, supporting rich media attachments and scalable asynchronous database operations.

## Features

- **FastAPI framework with asynchronous support:** Enables high-performance API responses with modern Python async capabilities.
- **PostgreSQL database integration via `asyncpg`:** Efficient async interaction with PostgreSQL for reliable and scalable data management.
- **Auto-generated Swagger and ReDoc API docs:** Automatically generated, interactive API documentation for easy testing and exploration.
- **Modular service-based architecture:** Organized codebase promoting maintainability and extensibility by separating concerns.
- **Environment-based configuration using `.env`:** Secure and flexible configuration management via environment variables.
- **Media support for questions (e.g., image, audio, video):** Allows enriching questions with multimedia content to enhance user engagement.

---

## Getting Started

### Prerequisites

Before you begin, ensure your development environment includes:

- **Python 3.10 or higher:** The project uses modern Python features requiring 3.10+.
- **pip:** Python’s package installer, for dependency management.
- **(Optional) Virtual environment tool like `venv` or `poetry`:** Recommended to isolate project dependencies and avoid conflicts.

### Set up virtual environment

It is best practice to create a virtual environment for the project dependencies. Run the following commands in your terminal:

```bash
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate
```

### Install dependencies

As a note, the requirements.txt file is inside the backend folder.
```bash
pip install -r requirements.txt
```

### Environment Configuration

This setup assumes that PostgreSQL is installed on your local machine if you intend to use a local database.

Create a .env file inside the /database folder with the following variables:

- **DATABASE_URL**=postgresql://user:password@host:port/database_name
- **FLYWAY_DATABASE_URL**=jdbc:postgresql://host:port/database?user=user&password=password&sslmode=require

Replace user, password, and database_name with your actual database credentials and name.

### Database Migrations

Use the provided Python script to run migrations that apply your schema to the database:

```
cd database
python3 run_migrations.py
```
This script executes raw SQL files from the tables/ folder.

To run migrations with Flyway and enable consistent tracking and versioning across environments:

```
cd database
run_migrations_with_flyway.py
```

Once Flyway setup is fixed, it will allow standardized migration tracking and versioning across environments.


### Running the Server

Start the FastAPI development server using:

Assuming your current directory is trivial-compute, you run:
uvicorn backend.main:app --reload

From outside

The server will be available at:

http://127.0.0.1:8000
API documentation:

Swagger UI: http://127.0.0.1:8000/docs
ReDoc: http://127.0.0.1:8000/redoc


## API Usage Examples

#### Create a Question

```
POST /questions/

{
  "category_id": 1,
  "question_text": "What is the capital of France?",
  "answer": "Paris",
  "type": "multiple_choice",
  "difficulty": "easy",
  "media_url": null
}
```

#### Get All Questions

```
GET /questions/
```

#### Get Questions by Category

```
GET /questions/category/1
```

#### Update a Question

```
PUT /questions/{question_id}

{
  "question_text": "Updated question",
  "answer": "Updated answer",
  "type": "free_response",
  "difficulty": "medium"
}
```

#### Delete a Question

```
DELETE /questions/{question_id}
```
