from database.db import get_connection


# ==================================================
# CREATE SAVINGS GOAL
# ==================================================

def create_savings_goal(
    user_id,
    goal_name,
    target_amount,
    saved_amount,
    target_date
):

    if target_amount <= 0:
        raise ValueError("Target amount must be greater than zero.")

    if saved_amount < 0:
        raise ValueError("Saved amount cannot be negative.")

    if saved_amount > target_amount:
        raise ValueError("Saved amount cannot exceed target amount.")

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            INSERT INTO savings_goals
            (
                user_id,
                goal_name,
                target_amount,
                saved_amount,
                target_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                goal_name,
                target_amount,
                saved_amount,
                target_date
            )
        )

        connection.commit()

        return cursor.lastrowid

    finally:
        connection.close()


# ==================================================
# GET SAVINGS GOALS
# ==================================================

def get_savings_goals(user_id):

    connection = get_connection()

    try:

        rows = connection.execute(
            """
            SELECT *
            FROM savings_goals
            WHERE user_id = ?
            ORDER BY target_date ASC
            """,
            (user_id,)
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


# ==================================================
# UPDATE SAVINGS
# ==================================================

def update_savings(
    goal_id,
    user_id,
    saved_amount
):

    connection = get_connection()

    try:

        goal = connection.execute(
            """
            SELECT target_amount
            FROM savings_goals
            WHERE goal_id = ?
            AND user_id = ?
            """,
            (goal_id, user_id)
        ).fetchone()

        if goal is None:
            return False

        if saved_amount < 0 or saved_amount > goal["target_amount"]:
            return False

        cursor = connection.execute(
            """
            UPDATE savings_goals
            SET saved_amount = ?
            WHERE goal_id = ?
            AND user_id = ?
            """,
            (
                saved_amount,
                goal_id,
                user_id
            )
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()


# ==================================================
# DELETE SAVINGS GOAL
# ==================================================

def delete_savings_goal(
    goal_id,
    user_id
):

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            DELETE FROM savings_goals
            WHERE goal_id = ?
            AND user_id = ?
            """,
            (
                goal_id,
                user_id
            )
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:
        connection.close()
