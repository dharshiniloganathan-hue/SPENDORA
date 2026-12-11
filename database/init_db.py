from database.db import get_connection

def initialize_database():

    connection = get_connection()

    connection.executescript("""

    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT
    );

    CREATE TABLE IF NOT EXISTS expense_categories (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_name TEXT UNIQUE NOT NULL
    );

    CREATE TABLE IF NOT EXISTS transactions (
        transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        transaction_type TEXT NOT NULL,
        amount REAL NOT NULL,
        category_id INTEGER,
        description TEXT,
        payment_method TEXT,
        transaction_date TEXT,

        FOREIGN KEY (user_id)
        REFERENCES users(user_id),

        FOREIGN KEY (category_id)
        REFERENCES expense_categories(category_id)
    );

    CREATE TABLE IF NOT EXISTS budgets (
        budget_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        category_id INTEGER NOT NULL,
        budget_amount REAL NOT NULL,
        month TEXT NOT NULL,

        FOREIGN KEY (user_id)
        REFERENCES users(user_id),

        FOREIGN KEY (category_id)
        REFERENCES expense_categories(category_id),

        UNIQUE(user_id, category_id, month)
    );

    """)

    categories = [
        "Groceries",
        "Food",
        "Education",
        "Entertainment",
        "Transportation",
        "Healthcare",
        "Shopping",
        "Bills",
        "Housing",
        "Other"
    ]

    for category in categories:

        connection.execute(
            """
            INSERT OR IGNORE INTO expense_categories
            (category_name)
            VALUES (?)
            """,
            (category,)
        )

    connection.commit()
    connection.close()

    print("Spendora database tables created successfully!")


if __name__ == "__main__":
    initialize_database()
