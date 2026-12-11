from database.db import get_connection
from pathlib import Path
from functools import lru_cache
import joblib


# ---------------- MODEL CONFIGURATION ----------------

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "expense_category_model.joblib"


@lru_cache(maxsize=1)
def load_model():
    """
    Load the trained ML model only once.
    """

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Expense categorization model not found."
        )

    return joblib.load(MODEL_PATH)


def predict_category(description):
    """
    Predict expense category using ML.
    """

    if not description or not description.strip():
        return "Other"

    model = load_model()

    prediction = model.predict([description.strip()])

    return str(prediction[0])


# ---------------- ADD TRANSACTION ----------------

def add_transaction(
    user_id,
    transaction_type,
    amount,
    description,
    payment_method,
    transaction_date,
    category_name
):
    user_id = int(user_id)
    amount = float(amount)

    description = str(description).strip()
    payment_method = str(payment_method).strip()
    category_name = str(category_name).strip()
    transaction_type = str(transaction_type).strip()


    """
    Add an income or expense transaction.
    """

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if transaction_type not in ["Income", "Expense"]:
        raise ValueError("Invalid transaction type.")

    if not description or not description.strip():
        raise ValueError("Description is required.")

    connection = get_connection()

    try:

        category_id = None

        # AI CATEGORY PREDICTION
        if transaction_type == "Expense":

            if not category_name:
                category_name = predict_category(description)

            category = connection.execute(
                """
                SELECT category_id
                FROM expense_categories
                WHERE category_name = ?
                """,
                (category_name,)
            ).fetchone()

            if category is None:
                raise ValueError(
                    f"Category '{category_name}' does not exist in database."
                )

            category_id = category["category_id"]

        # SAVE TRANSACTION
        cursor = connection.execute(
            """
            INSERT INTO transactions
            (
                user_id,
                transaction_type,
                amount,
                category_id,
                description,
                payment_method,
                transaction_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                transaction_type,
                amount,
                category_id,
                description.strip(),
                payment_method,
                str(transaction_date)
            )
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# ---------------- GET TRANSACTIONS ----------------

def get_transactions(user_id):
    """
    Get transactions belonging only to the given user.
    """

    connection = get_connection()

    try:

        rows = connection.execute(
            """
            SELECT
                t.transaction_id,
                t.user_id,
                t.transaction_type,
                t.amount,
                t.description,
                t.payment_method,
                t.transaction_date,
                c.category_name

            FROM transactions t

            LEFT JOIN expense_categories c
            ON t.category_id = c.category_id

            WHERE t.user_id = ?

            ORDER BY t.transaction_date DESC,
                     t.transaction_id DESC
            """,
            (user_id,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


# ---------------- DELETE TRANSACTION ----------------

def delete_transaction(transaction_id, user_id):
    """
    Delete only transactions owned by the user.
    """

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            DELETE FROM transactions
            WHERE transaction_id = ?
            AND user_id = ?
            """,
            (transaction_id, user_id)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# ---------------- UPDATE TRANSACTION ----------------

def update_transaction(
    transaction_id,
    user_id,
    amount,
    description,
    payment_method,
    transaction_date
):
    """
    Update a transaction owned by the user.
    """

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if not description or not description.strip():
        raise ValueError("Description is required.")

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            UPDATE transactions

            SET amount = ?,
                description = ?,
                payment_method = ?,
                transaction_date = ?

            WHERE transaction_id = ?
            AND user_id = ?
            """,
            (
                amount,
                description.strip(),
                payment_method,
                str(transaction_date),
                transaction_id,
                user_id
            )
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
