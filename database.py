
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent / "banking.db"


def get_connection():
    """Create a connection to the SQLite database."""

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """Create all required database tables."""

    connection = get_connection()

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'customer'
                    CHECK (role IN ('customer', 'admin')),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                account_number TEXT NOT NULL UNIQUE,
                balance_cents INTEGER NOT NULL DEFAULT 0
                    CHECK (balance_cents >= 0),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id)
                    REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_account INTEGER,
                receiver_account INTEGER,
                type TEXT NOT NULL
                    CHECK (type IN (
                        'deposit',
                        'withdrawal',
                        'transfer'
                    )),
                amount_cents INTEGER NOT NULL
                    CHECK (amount_cents > 0),
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (sender_account)
                    REFERENCES accounts(id),

                FOREIGN KEY (receiver_account)
                    REFERENCES accounts(id),

                CHECK (
                    (type = 'deposit'
                        AND sender_account IS NULL
                        AND receiver_account IS NOT NULL)
                    OR
                    (type = 'withdrawal'
                        AND sender_account IS NOT NULL
                        AND receiver_account IS NULL)
                    OR
                    (type = 'transfer'
                        AND sender_account IS NOT NULL
                        AND receiver_account IS NOT NULL
                        AND sender_account != receiver_account)
                )
            );

            CREATE INDEX IF NOT EXISTS idx_accounts_user
                ON accounts(user_id);

            CREATE INDEX IF NOT EXISTS idx_transactions_sender
                ON transactions(sender_account);

            CREATE INDEX IF NOT EXISTS idx_transactions_receiver
                ON transactions(receiver_account);
        """)

        connection.commit()

    finally:
        connection.close()
