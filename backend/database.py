from datetime import date as dt_date
from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "expenses.db"


class Database:
    def __init__(self, db_path: Path | str = DB_PATH):
        self.db_path = Path(db_path)
        self.init_db()

    def init_db(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transaction_type TEXT NOT NULL,
                    amount REAL NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT,
                    date TEXT NOT NULL
                )
            """)

    def add_transaction(
        self,
        transaction_type: str,
        amount: float,
        category: str = "Other",
        description: str = "",
        date: str | None = None,
    ) -> int:
        if not category.strip():
            category = "Other"

        if not date:
            date = dt_date.today().isoformat()

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO transactions (transaction_type, amount, category, description, date)
                VALUES (?, ?, ?, ?, ?)
                """,
                (transaction_type, amount, category, description, date),
            )
            return cursor.lastrowid

    def get_transactions(
        self,
        tx_id: int | None = None,
        transaction_type: str | None = None,
        category: str | None = None,
        date: str | None = None,
    ) -> list[tuple]:
        query = (
            "SELECT id, transaction_type, amount, category, description, date "
            "FROM transactions WHERE 1=1"
        )
        params = []

        if tx_id is not None:
            query += " AND id = ?"
            params.append(tx_id)

        if transaction_type:
            query += " AND transaction_type = ?"
            params.append(transaction_type)

        if category:
            query += " AND category = ?"
            params.append(category)

        if date:
            query += " AND date = ?"
            params.append(date)

        query += " ORDER BY date DESC, id DESC"

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(query, params)
            return cursor.fetchall()

    def delete_transaction(self, tx_id: int):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "DELETE FROM transactions WHERE id = ?",
                (tx_id,),
            )
