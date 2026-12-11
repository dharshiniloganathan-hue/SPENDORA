import sqlite3
from pathlib import Path

# Database file location
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "spendora.db"


# Connect to database
def get_connection():

    # Ensure database folder exists
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    # Enable foreign key support
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# Initialize database tables
def initialize_database():

    connection = get_connection()

    try:

        # Create savings goals table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS savings_goals (
                goal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                goal_name TEXT NOT NULL,
                target_amount REAL NOT NULL,
                saved_amount REAL DEFAULT 0,
                target_date TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)

        connection.commit()

    finally:
        connection.close()


# Execute INSERT, UPDATE, DELETE queries
def execute_query(query, parameters=()):

    connection = get_connection()

    try:
        cursor = connection.execute(query, parameters)

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# Fetch one record
def fetch_one(query, parameters=()):

    connection = get_connection()

    try:
        cursor = connection.execute(query, parameters)

        result = cursor.fetchone()

        return result

    finally:
        connection.close()


# Fetch multiple records
def fetch_all(query, parameters=()):

    connection = get_connection()

    try:
        cursor = connection.execute(query, parameters)

        result = cursor.fetchall()

        return result

    finally:
        connection.close()


# Initialize tables when this file is imported
initialize_database()