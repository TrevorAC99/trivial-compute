import asyncio
from database.connection.db import Database

async def run_migration_from_file(path: str):
    db = Database()
    await db.connect()

    try:
        with open(path, "r") as file:
            sql = file.read()
        await db.execute(sql)
        print(f" Migration applied: {path}")
    except Exception as e:
        print(f" Migration failed: {e}")
    finally:
        await db.disconnect()

if __name__ == "__main__":
    asyncio.run(run_migration_from_file("migrations/001_create_question_editor.sql"))
