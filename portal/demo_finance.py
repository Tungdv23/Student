"""Run the Finance API with a temporary database for the Portal demo."""

from contextlib import closing
from pathlib import Path
import sqlite3
import sys
from tempfile import NamedTemporaryFile


def main():
    portal_dir = Path(__file__).resolve().parent
    finance_dir = portal_dir.parent / "finance"
    # Finance uses an "app" namespace that would otherwise resolve to Portal's app.py.
    sys.path[:] = [str(finance_dir), *(entry for entry in sys.path if Path(entry).resolve() != portal_dir)]
    from finance_sever import app
    from app import database

    seed_sql = (finance_dir / "database" / "init.sql").read_text(encoding="utf-8")
    with NamedTemporaryFile(dir=portal_dir, suffix=".demo.sqlite3", delete=False) as file:
        demo_db = Path(file.name)

    try:
        with closing(sqlite3.connect(demo_db)) as connection:
            connection.executescript(seed_sql)
        database.DB_PATH = demo_db
        app.run(host="127.0.0.1", port=5003)
    finally:
        demo_db.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
