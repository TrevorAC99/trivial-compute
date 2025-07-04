"""
run_migrations_with_flyway.py

Utility script to run Flyway database migrations using subprocess.

- Loads environment variables (e.g., DATABASE_URL) via dotenv.
- Executes `flyway migrate` command using the subprocess module.
- Prints migration output and exits with error code if migrations fail.

Intended for use during development or deployment to ensure
the PostgreSQL schema is up to date.

Usage:
    python flyway_migrate.py
"""

import subprocess
import os
from dotenv import load_dotenv

# Load environment variables from .env (e.g., DATABASE_URL)
load_dotenv()

def run_flyway():
    """Run Flyway migrations and handle output."""
    print("Running Flyway migrations...")
    result = subprocess.run(["flyway", "migrate"], capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print(result.stderr)
        exit(1)

if __name__ == "__main__":
    run_flyway()
