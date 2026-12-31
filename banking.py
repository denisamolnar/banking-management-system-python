
import re

from decimal import Decimal
from database import get_connection


MAX_BALANCE_CENTS = 1_000_000_000_000


class BankingError(Exception):
    """Exception raised for invalid banking operations."""
    pass


def to_cents(amount):
    """Convert a monetary amount to integer cents."""

    text = str(amount).strip()

    if len(text) > 20 or not re.fullmatch(
        r"[0-9]+(?:\.[0-9]{1,2})?", text
    ):
        raise BankingError("Invalid amount.")

    cents = int(Decimal(text) * 100)

    if cents <= 0 or cents > MAX_BALANCE_CENTS:
        raise BankingError("Amount is outside the allowed range.")

    return cents


def format_amount(cents):
    """Format cents as a monetary amount."""

    return f"{cents // 100}.{cents % 100:02d} CHF"


def get_user_account(connection, user_id):
    """Find the account belonging to the authenticated user."""

    account = connection.execute("""
        SELECT id, user_id, account_number, balance_cents
        FROM accounts
        WHERE user_id = ?
        ORDER BY id
        LIMIT 1
    """, (user_id,)).fetchone()

    if account is None:
        raise BankingError("Bank account not found.")

    return account


def get_account(user_id):
    """Return bank account details."""

    connection = get_connection()

    try:
        account = get_user_account(connection, user_id)
        return dict(account)

    finally:
        connection.close()


def deposit(user_id, amount):
    """Deposit simulated funds into a bank account."""

    amount_cents = to_cents(amount)
    connection = get_connection()

    try:
        with connection:
            connection.execute("BEGIN IMMEDIATE")

            account = get_user_account(connection, user_id)

            if account["balance_cents"] + amount_cents > MAX_BALANCE_CENTS:
                raise BankingError("Maximum balance exceeded.")

            connection.execute("""
                UPDATE accounts
                SET balance_cents = balance_cents + ?
                WHERE id = ?
            """, (amount_cents, account["id"]))

            connection.execute("""
                INSERT INTO transactions (
                    receiver_account,
                    type,
                    amount_cents
                )
                VALUES (?, 'deposit', ?)
            """, (account["id"], amount_cents))

        return "Deposit completed successfully."

    finally:
        connection.close()


def withdraw(user_id, amount):
    """Withdraw simulated funds from a bank account."""

    amount_cents = to_cents(amount)
    connection = get_connection()

    try:
        with connection:
            connection.execute("BEGIN IMMEDIATE")

            account = get_user_account(connection, user_id)

            if account["balance_cents"] < amount_cents:
                raise BankingError("Insufficient funds.")

            connection.execute("""
                UPDATE accounts
                SET balance_cents = balance_cents - ?
                WHERE id = ?
            """, (amount_cents, account["id"]))

            connection.execute("""
                INSERT INTO transactions (
                    sender_account,
                    type,
                    amount_cents
                )
                VALUES (?, 'withdrawal', ?)
            """, (account["id"], amount_cents))

        return "Withdrawal completed successfully."

    finally:
        connection.close()


def transfer(user_id, receiver_number, amount):
    """Transfer simulated funds between two bank accounts."""

    amount_cents = to_cents(amount)
    receiver_number = receiver_number.strip().upper()

    connection = get_connection()

    try:
        with connection:
            connection.execute("BEGIN IMMEDIATE")

            sender = get_user_account(connection, user_id)

            receiver = connection.execute("""
                SELECT id, balance_cents
                FROM accounts
                WHERE account_number = ?
            """, (receiver_number,)).fetchone()

            if receiver is None:
                raise BankingError("Receiver account not found.")

            if sender["id"] == receiver["id"]:
                raise BankingError(
                    "Cannot transfer to the same account."
                )

            if sender["balance_cents"] < amount_cents:
                raise BankingError("Insufficient funds.")

            if receiver["balance_cents"] + amount_cents > MAX_BALANCE_CENTS:
                raise BankingError("Receiver balance limit exceeded.")

            # Deduct funds from the sender
            connection.execute("""
                UPDATE accounts
                SET balance_cents = balance_cents - ?
                WHERE id = ?
            """, (amount_cents, sender["id"]))

            # Add funds to the receiver
            connection.execute("""
                UPDATE accounts
                SET balance_cents = balance_cents + ?
                WHERE id = ?
            """, (amount_cents, receiver["id"]))

            # Record the transaction
            connection.execute("""
                INSERT INTO transactions (
                    sender_account,
                    receiver_account,
                    type,
                    amount_cents
                )
                VALUES (?, ?, 'transfer', ?)
            """, (
                sender["id"],
                receiver["id"],
                amount_cents
            ))

        return "Transfer completed successfully."

    finally:
        connection.close()


def get_transaction_history(user_id):
    """Retrieve the authenticated user's transaction history."""

    connection = get_connection()

    try:
        account = get_user_account(connection, user_id)

        transactions = connection.execute("""
            SELECT
                t.id,
                t.type,
                t.amount_cents,
                t.created_at,
                sender.account_number AS sender_number,
                receiver.account_number AS receiver_number,

                CASE
                    WHEN t.receiver_account = ?
                    THEN 'Incoming'
                    ELSE 'Outgoing'
                END AS direction

            FROM transactions t

            LEFT JOIN accounts sender
                ON t.sender_account = sender.id

            LEFT JOIN accounts receiver
                ON t.receiver_account = receiver.id

            WHERE t.sender_account = ?
                OR t.receiver_account = ?

            ORDER BY t.created_at DESC, t.id DESC

        """, (
            account["id"],
            account["id"],
            account["id"]
        )).fetchall()

        return [dict(transaction) for transaction in transactions]

    finally:
        connection.close()
