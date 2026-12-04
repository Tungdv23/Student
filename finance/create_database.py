from contextlib import closing
from pathlib import Path
import sqlite3


DATABASE_DIR = Path(__file__).resolve().parent / "database"


def main():
    seed_sql = (DATABASE_DIR / "init.sql").read_text(encoding="utf-8")
    with closing(sqlite3.connect(DATABASE_DIR / "finance.db")) as connection:
        connection.executescript(seed_sql)
    print("Finance seed data is ready.")


if __name__ == "__main__":
    main()
