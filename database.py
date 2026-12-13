
# Project: SecureChat - Secure Messaging Application
# Course: CPAN-226 Network Programming
# Group Members:
# Inderjeet Singh Gharu
# Abhinaas Singh
# Module: SQLite Database
# Assigned to: Abhinaas Singh

import sqlite3
from pathlib import Path
from datetime import datetime
from contextlib import closing

DB_PATH = Path(__file__).resolve().parent / "securechat.db"


def initialize_database():

    with closing(sqlite3.connect(DB_PATH)) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
        """)

        connection.commit()

    print("[DATABASE] SQLite database initialized.")


def save_message(username, message):

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with closing(sqlite3.connect(DB_PATH, timeout=10)) as connection:

        connection.execute("""
            INSERT INTO messages (username, message, timestamp)
            VALUES (?, ?, ?)
        """, (username, message, timestamp))

        connection.commit()

    print(f"[DATABASE] Message saved from {username}")

    return timestamp


def get_messages():

    with closing(sqlite3.connect(DB_PATH)) as connection:

        messages = connection.execute("""
            SELECT id, username, message, timestamp
            FROM messages
            ORDER BY id ASC
        """).fetchall()

    return messages


def display_history():

    initialize_database()

    messages = get_messages()

    print("=" * 60)
    print("          SECURECHAT - CONVERSATION HISTORY")
    print("=" * 60)

    if not messages:
        print("No messages stored yet.")

    for message_id, username, message, timestamp in messages:

        print(f"ID: {message_id}")
        print(f"Sender: {username}")
        print(f"Message: {message}")
        print(f"Date and Time: {timestamp}")
        print("-" * 60)

    print(f"Total saved messages: {len(messages)}")


if __name__ == "__main__":
    display_history()
