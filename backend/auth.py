import bcrypt
import re

from database.db import execute_query, fetch_one


# --------------------------------------------------
# VALIDATE REGISTRATION
# --------------------------------------------------

def validate_registration(username, email, password, full_name):

    if not username or not full_name:
        return False, "Username and full name are required."

    if len(username) < 3:
        return False, "Username must contain at least 3 characters."

    if not re.match(r"^[A-Za-z0-9_]+$", username):
        return False, "Username can contain letters, numbers, and underscores."

    if not re.match(r"^[\w.-]+@[\w.-]+\.[A-Za-z]{2,}$", email):
        return False, "Please enter a valid email address."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    return True, "Valid registration details."


# --------------------------------------------------
# HASH PASSWORD
# --------------------------------------------------

def hash_password(password):

    password_bytes = password.encode("utf-8")

    hashed = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    )

    return hashed.decode("utf-8")


# --------------------------------------------------
# VERIFY PASSWORD
# --------------------------------------------------

def verify_password(password, password_hash):

    return bcrypt.checkpw(
        password.encode("utf-8"),
        password_hash.encode("utf-8")
    )


# --------------------------------------------------
# REGISTER USER
# --------------------------------------------------

def register_user(username, email, password, full_name):

    valid, message = validate_registration(
        username,
        email,
        password,
        full_name
    )

    if not valid:
        return False, message

    existing_user = fetch_one(
        """
        SELECT user_id
        FROM users
        WHERE username = ? OR email = ?
        """,
        (username, email)
    )

    if existing_user:
        return False, "Username or email already exists."

    password_hash = hash_password(password)

    try:

        execute_query(
            """
            INSERT INTO users
            (
                username,
                email,
                password_hash,
                full_name
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                username,
                email,
                password_hash,
                full_name
            )
        )

        return True, "Registration successful! Please login."

    except Exception as error:

        return False, f"Registration failed: {error}"


# --------------------------------------------------
# LOGIN USER
# --------------------------------------------------

def login_user(username, password):

    user = fetch_one(
        """
        SELECT *
        FROM users
        WHERE username = ? OR email = ?
        """,
        (username.strip(), username.strip())
    )

    if user is None:
        return None

    try:
        password_valid = verify_password(
            password,
            user["password_hash"]
        )

        if password_valid:
            return {
                "user_id": user["user_id"],
                "username": user["username"],
                "email": user["email"],
                "full_name": user["full_name"]
            }

        return None

    except Exception as error:
        print("Login error:", error)
        return None

# --------------------------------------------------
# CHANGE PASSWORD
# --------------------------------------------------

def change_password(
    user_id,
    current_password,
    new_password
):

    user = fetch_one(
        """
        SELECT password_hash
        FROM users
        WHERE user_id = ?
        """,
        (user_id,)
    )

    if user is None:
        return False, "User not found."

    if not verify_password(
        current_password,
        user["password_hash"]
    ):
        return False, "Current password is incorrect."

    if len(new_password) < 8:
        return False, "New password must contain at least 8 characters."

    new_hash = hash_password(new_password)

    execute_query(
        """
        UPDATE users
        SET password_hash = ?
        WHERE user_id = ?
        """,
        (new_hash, user_id)
    )

    return True, "Password changed successfully."
