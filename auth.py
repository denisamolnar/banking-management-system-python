
import hashlib
import secrets
import hmac
import sqlite3
import re

from database import get_connection

HASH_ITERATIONS = 600_000


def hash_password(password):
    """Hash a password using PBKDF2 and a random salt."""

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        HASH_ITERATIONS
    )

    return (
        f"{HASH_ITERATIONS}$"
        f"{salt.hex()}$"
        f"{password_hash.hex()}"
    )


def verify_password(password, stored_password):
    """Verify a password against its stored hash."""

    try:
        iterations, salt, stored_hash = stored_password.split("$")

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            int(iterations)
        )

        return hmac.compare_digest(
            password_hash,
            bytes.fromhex(stored_hash)
        )

    except (ValueError, TypeError, OverflowError):
        return False


def generate_account_number():
    """Generate a simulated bank account number."""

    return "DEMO-" + secrets.token_hex(8).upper()


def register_user(full_name, username, password):
    """Register a user and create their first bank account."""

    full_name = full_name.strip()
    username = username.strip().lower()

    if not full_name or len(full_name) > 100:
        return False, "Invalid full name."

    if not re.fullmatch(r"[a-z0-9_]{3,30}", username):
        return False, "Username must contain 3-30 valid characters."

    if len(password) < 8 or len(password) > 128:
        return False, "Password must contain 8-128 characters."

    password_hash = hash_password(password)
    connection = get_connection()

    try:
        with connection:
            existing_user = connection.execute(
                "SELECT id FROM users WHERE username = ?",
                (username,)
            ).fetchone()

            if existing_user is not None:
                return False, "Username already exists."

            cursor = connection.execute("""
                INSERT INTO users (
                    full_name,
                    username,
                    password_hash
                )
                VALUES (?, ?, ?)
            """, (full_name, username, password_hash))

            user_id = cursor.lastrowid
            account_number = generate_account_number()

            connection.execute("""
                INSERT INTO accounts (
                    user_id,
                    account_number,
                    balance_cents
                )
                VALUES (?, ?, 0)
            """, (user_id, account_number))

        return True, "Account created successfully!"

    except sqlite3.IntegrityError:
        return False, "Unable to create the account."

    finally:
        connection.close()


def login_user(username, password):
    """Authenticate an existing user."""

    username = username.strip().lower()

    if len(password) > 128:
        return None

    connection = get_connection()

    try:
        user = connection.execute("""
            SELECT id, full_name, username, password_hash, role
            FROM users
            WHERE username = ?
        """, (username,)).fetchone()

        if user is None:
            return None

        if not verify_password(password, user["password_hash"]):
            return None

        return {
            "id": user["id"],
            "full_name": user["full_name"],
            "username": user["username"],
            "role": user["role"]
        }

    finally:
        connection.close()
