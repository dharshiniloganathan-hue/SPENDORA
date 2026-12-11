from database.db import get_connection

# ---------------- SET BUDGET ----------------

def set_budget(user_id, category_id, month, budget_amount):
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO budgets (
                user_id,
                category_id,
                month,
                budget_amount
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, category_id, month)
            DO UPDATE SET budget_amount = excluded.budget_amount
            """,
            (user_id, category_id, month, budget_amount)
        )

        connection.commit()
        return True

    finally:
        connection.close()


# ---------------- GET BUDGETS ----------------

def get_budgets(user_id, month):
    connection = get_connection()

    try:
        budgets = connection.execute(
            """
            SELECT
                b.budget_id,
                b.user_id,
                b.category_id,
                b.month,
                b.budget_amount,
                c.category_name,
                COALESCE(
                    (
                        SELECT SUM(t.amount)
                        FROM transactions t
                        WHERE t.user_id = b.user_id
                          AND t.category_id = b.category_id
                          AND t.transaction_type = 'Expense'
                          AND substr(t.transaction_date, 1, 7) = b.month
                    ),
                    0
                ) AS spent
            FROM budgets b
            JOIN expense_categories c
                ON b.category_id = c.category_id
            WHERE b.user_id = ?
              AND b.month = ?
            ORDER BY c.category_name
            """,
            (user_id, month)
        ).fetchall()

        return [dict(row) for row in budgets]

    finally:
        connection.close()


# ---------------- DELETE BUDGET ----------------

def delete_budget(budget_id, user_id):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            DELETE FROM budgets
            WHERE budget_id = ?
              AND user_id = ?
            """,
            (budget_id, user_id)
        )

        connection.commit()
        return cursor.rowcount > 0

    finally:
        connection.close()


# ---------------- CALCULATE BUDGET STATUS ----------------

def calculate_budget_status(budget_amount, spent):
    budget_amount = float(budget_amount)
    spent = float(spent)

    remaining = budget_amount - spent

    if budget_amount <= 0:
        percentage = 0
    else:
        percentage = (spent / budget_amount) * 100

    if spent > budget_amount:
        status = "Exceeded"
    elif percentage >= 80:
        status = "Warning"
    else:
        status = "Within Limit"

    return {
        "remaining": remaining,
        "percentage": percentage,
        "status": status
    }
