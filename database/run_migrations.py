"""
run_migrations.py

Script to apply SQL migrations for initializing or updating the database schema.

Reads all `.sql` files from the `database/tables/` directory and applies them
in sorted order. Each file should contain valid SQL commands such as `CREATE TABLE`.

This script is intended to be run manually or as part of a CI/CD pipeline to
prepare the database structure before the application starts.
"""

import os
import asyncio
from typing import List
from connection.db import Database

MIGRATIONS_DIR: str = "tables"


async def apply_migrations() -> None:
    """
    Connects to the database, reads all .sql files from the tables/ directory,
    and executes them in sorted order.
    """
    db: Database = Database()
    await db.connect()

    try:
        files: List[str] = sorted(
            f for f in os.listdir(MIGRATIONS_DIR) if f.endswith(".sql")
        )

        if not files:
            print("No SQL files found in 'tables/'")
            return

        for file in files:
            path: str = os.path.join(MIGRATIONS_DIR, file)
            print(f"Applying migration: {file} ...")

            with open(path, "r", encoding="utf-8") as f:
                sql: str = f.read()

            await db.execute(sql)
            print(f"Done: {file}\n")

    except Exception as e:
        print(f"Migration error: {e}")
    finally:
        await db.disconnect()


if __name__ == "__main__":
    asyncio.run(apply_migrations())
