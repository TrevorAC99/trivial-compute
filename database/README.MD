## Trivial Compute – Database Setup (PostgreSQL)

This directory handles the database setup for the Trivial Compute API, a modular and scalable backend built with FastAPI. The API supports operations for managing quiz and trivia data, including categories, questions, and optional media attachments.

The database layer is designed with clean separation using a modular structure and supports SQL migrations via Flyway.

## Features

- **Modular PostgreSQL database connection using asyncpg**
- **Environment-based configuration with .env
Schema definition via raw SQL**
- **Flyway integration for database versioning and migrations**


## Getting Started

### Prerequisites

This setup assumes that PostgreSQL is installed on your local machine if you intend to use a local database.

### Environment Configuration

Create a .env file inside the /database folder with the following variables:

- **DATABASE_URL**=postgresql://user:password@localhost:5432/database_name
- **FLYWAY_DATABASE_URL**=jdbc:postgresql://localhost:5432/database_name

Replace user, password, and database_name with your actual database credentials and name.

### Database Migrations

Use the provided Python script to run migrations that apply your schema to the database:

```
cd database
python3 run_migrations.py
```
This script executes raw SQL files from the tables/ folder.
**Flyway Note:**
We are in the process of finalizing Flyway support. For now, the following is not yet functional due to configuration issues:
```
run_migrations_with_flyway.py
```

Once Flyway setup is fixed, it will allow standardized migration tracking and versioning across environments.



