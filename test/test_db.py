from pathlib import Path
import sqlite3
from src.database import Database


def test_add_transaction():
    test_db_path = Path("test/temp_expenses.db")

    if test_db_path.exists():
        test_db_path.unlink()

    try:
        db = Database(test_db_path)
        assert test_db_path.exists(), "Database file was not created"

        tx_id_1 = db.add_transaction("expense", 12.50, "Food", "Lunch", "2026-12-18")
        assert isinstance(tx_id_1, int) and tx_id_1 == 1

        tx_id_2 = db.add_transaction("income", 2500.00, "Salary", "", "2026-12-15")
        assert tx_id_2 == 2

        with sqlite3.connect(test_db_path) as conn:
            rows = conn.execute("SELECT * FROM transactions ORDER BY id ASC").fetchall()

        assert len(rows) == 2
        assert rows[0] == (1, "expense", 12.50, "Food", "Lunch", "2026-12-18")
        assert rows[1] == (2, "income", 2500.00, "Salary", "", "2026-12-15")

        print("All database tests passed.")

    finally:
        # Always clean up the temp file
        if test_db_path.exists():
            test_db_path.unlink()


if __name__ == "__main__":
    test_add_transaction()
