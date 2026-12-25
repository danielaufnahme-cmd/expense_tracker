from datetime import date as dt_date
from pathlib import Path
import sqlite3
import sys

# Lets "python test/test_db.py" find the backend folder
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.database import Database


def test_add_transaction():
    test_db_path = Path("test/temp_expenses.db")

    # The * also matches SQLite's -wal and -shm helper files
    for file in test_db_path.parent.glob("temp_expenses.db*"):
        file.unlink()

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

        lunch, salary = rows
        tx_id_3 = db.add_transaction("expense", 3.00, "Food", "Coffee", "2026-12-18")
        coffee = (tx_id_3, "expense", 3.00, "Food", "Coffee", "2026-12-18")

        # Newest date first, then highest ID first
        assert db.get_transactions() == [coffee, lunch, salary]
        assert db.get_transactions(tx_id=tx_id_1) == [lunch]
        assert db.get_transactions(transaction_type="income") == [salary]
        assert db.get_transactions(category="Food") == [coffee, lunch]
        assert db.get_transactions(date="2026-12-15") == [salary]
        assert db.get_transactions(tx_id=tx_id_3, category="Food") == [coffee]
        assert db.get_transactions(transaction_type="income", category="Food") == []

        db.delete_transaction(tx_id_1)
        assert db.get_transactions() == [coffee, salary]

        print("All database tests passed.")

    finally:
        # Always clean up the temp files
        for file in test_db_path.parent.glob("temp_expenses.db*"):
            file.unlink()


def ask_type() -> str:
    while True:
        value = input("Type (expense/income): ").strip().lower()
        if value in ("expense", "income"):
            return value
        print("Required: type expense or income.")


def ask_amount() -> float:
    while True:
        try:
            amount = float(input("Amount: "))
            if 0 < amount < float("inf"):
                return amount
        except ValueError:
            pass
        print("Required: enter a number above 0, like 12.50.")


def ask_date() -> str:
    while True:
        value = input("Date YYYY-MM-DD (Enter = today): ").strip()
        if not value:
            return ""
        try:
            return dt_date.fromisoformat(value).isoformat()
        except ValueError:
            print("Use a real date like 2026-12-18.")


def add_from_input(db: Database) -> None:
    tx_id = db.add_transaction(
        ask_type(),
        ask_amount(),
        input("Category (Enter = Other): ").strip(),
        input("Description (Enter = empty): ").strip(),
        ask_date(),
    )
    print(f"Added transaction {tx_id}.")


def ask_id() -> int | None:
    while True:
        value = input("ID (Enter = any): ").strip()
        if not value:
            return None
        if value.isdecimal():
            return int(value)
        print("Use a whole number like 1.")


def get_from_input(db: Database) -> None:
    rows = db.get_transactions(
        ask_id(),
        input("Type expense/income (Enter = any): ").strip().lower(),
        input("Category (Enter = any): ").strip(),
        input("Date YYYY-MM-DD (Enter = any): ").strip(),
    )
    if not rows:
        print("No transactions found.")
    for row in rows:
        print(*row, sep=" | ")


def delete_from_input(db: Database) -> None:
    rows = db.get_transactions()
    if not rows:
        print("No transactions to delete.")
        return

    for row in rows:
        print(*row, sep=" | ")

    ids = [str(row[0]) for row in rows]
    while True:
        value = input("ID to delete (Enter = cancel): ").strip()
        if not value:
            print("Nothing deleted.")
            return
        if value in ids:
            db.delete_transaction(int(value))
            print(f"Deleted transaction {value}.")
            return
        print("No transaction with that ID.")


def main() -> None:
    db = Database()
    print("1 = Add transaction")
    print("2 = Delete transaction")
    print("3 = Get transactions")
    choice = input("Choose: ").strip()
    if choice == "1":
        add_from_input(db)
    elif choice == "2":
        delete_from_input(db)
    elif choice == "3":
        get_from_input(db)
    else:
        print("Please choose 1, 2 or 3.")


if __name__ == "__main__":
    main()
