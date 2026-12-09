
from pathlib import Path
import sqlite3


ENGLISH_DIR = Path(__file__).resolve().parents[2]
DATABASE_PATH = ENGLISH_DIR / "database" / "procurement.db"
SQL_FILE = ENGLISH_DIR / "sql" / "analysis_queries.sql"


def split_sql_statements(sql_text):
    """Split SQL into complete statements without splitting inside strings."""
    statements = []
    current = ""

    for line in sql_text.splitlines():
        current += line + "\n"

        if sqlite3.complete_statement(current):
            statement = current.strip()

            if statement:
                statements.append(statement)

            current = ""

    if current.strip():
        raise ValueError("SQL file contains an incomplete SQL statement.")

    return statements


def main():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DATABASE_PATH}. "
            "Build the database first."
        )

    if not SQL_FILE.exists():
        raise FileNotFoundError(
            f"SQL file not found: {SQL_FILE}"
        )

    sql_text = SQL_FILE.read_text(encoding="utf-8")
    statements = split_sql_statements(sql_text)

    with sqlite3.connect(DATABASE_PATH) as connection:
        for number, statement in enumerate(statements, start=1):
            cursor = connection.execute(statement)

            print("\n" + "=" * 70)
            print(f"QUERY {number}")
            print("=" * 70)

            if cursor.description is None:
                print("Statement executed.")
                continue

            columns = [
                description[0]
                for description in cursor.description
            ]

            rows = cursor.fetchall()

            print(" | ".join(columns))
            print("-" * 70)

            for row in rows[:30]:
                print(" | ".join(str(value) for value in row))

            print(f"\nRows returned: {len(rows)}")

            if len(rows) > 30:
                print("Showing first 30 rows only.")


if __name__ == "__main__":
    main()