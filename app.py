import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date

from database.db import get_connection

from backend.auth import register_user, login_user

from backend.transactions import (
    add_transaction,
    get_transactions,
    delete_transaction
)

from backend.categorizer import predict_category

from backend.budgets import (
    set_budget,
    get_budgets,
    delete_budget,
    calculate_budget_status
)

from backend.savings import (
    create_savings_goal,
    get_savings_goals,
    update_savings,
    delete_savings_goal
)


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="SPENDORA - Smart Expense Tracker",
    page_icon="💜",
    layout="wide"
)


# ==========================================================
# LOAD CSS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent
CSS_PATH = BASE_DIR / "assets" / "style.css"

if CSS_PATH.exists():
    with open(CSS_PATH, "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )


# ==========================================================
# SESSION STATE
# ==========================================================

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "user" not in st.session_state:
    st.session_state.user = None


# ==========================================================
# CATEGORY FUNCTION
# ==========================================================

def get_categories():

    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT category_id, category_name
            FROM expense_categories
            ORDER BY category_name
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


# ==========================================================
# AUTHENTICATION PAGE
# ==========================================================

def auth_page():

    st.title("💰 SPENDORA")
    st.subheader("Smart Expense Tracker")

    st.write(
        "Manage your expenses, budgets, and savings in one place."
    )

    login_tab, register_tab = st.tabs(
        ["Login", "Create Account"]
    )

    # ---------------- LOGIN ----------------

    with login_tab:

        st.subheader("Welcome Back")

        email = st.text_input(
            "Email",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login", use_container_width=True):

            if not email.strip() or not password:
                st.warning("Please enter your email and password.")

            else:

                user = login_user(
                    email.strip(),
                    password
                )

                if user:

                    st.session_state.authenticated = True
                    st.session_state.user = dict(user)

                    st.success("Login successful!")

                    st.rerun()

                else:
                    st.error("Invalid email or password.")

    # ---------------- REGISTER ----------------

    with register_tab:

        st.subheader("Create Your Account")

        full_name = st.text_input(
            "Full Name",
            key="register_full_name"
        )

        username = st.text_input(
            "Username",
            key="register_username"
        )

        register_email = st.text_input(
            "Email",
            key="register_email"
        )

        register_password = st.text_input(
            "Password",
            type="password",
            key="register_password"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="confirm_password"
        )

        if st.button("Register", use_container_width=True):

            if not all([
                full_name.strip(),
                username.strip(),
                register_email.strip(),
                register_password,
                confirm_password
            ]):

                st.warning("Please fill in all fields.")

            elif register_password != confirm_password:

                st.error("Passwords do not match.")

            else:

                result = register_user(
                    full_name.strip(),
                    username.strip(),
                    register_email.strip(),
                    register_password
                )

                if result:

                    st.success(
                        "Account created successfully! Please login."
                    )

                else:

                    st.error(
                        "Registration failed. Email or username may already exist."
                    )


# ==========================================================
# DASHBOARD PAGE
# ==========================================================

def dashboard_page():

    user_id = st.session_state.user["user_id"]

    st.title("📊 Dashboard")

    st.write(
        f"Welcome, {st.session_state.user.get('full_name', 'User')}!"
    )

    transactions = get_transactions(user_id)

    df = pd.DataFrame(transactions)

    total_income = 0
    total_expenses = 0
    balance = 0

    if not df.empty:

        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        ).fillna(0)

        total_income = df.loc[
            df["transaction_type"] == "Income",
            "amount"
        ].sum()

        total_expenses = df.loc[
            df["transaction_type"] == "Expense",
            "amount"
        ].sum()

        balance = total_income - total_expenses

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Income",
        f"₹{total_income:,.2f}"
    )

    col2.metric(
        "Total Expenses",
        f"₹{total_expenses:,.2f}"
    )

    col3.metric(
        "Balance",
        f"₹{balance:,.2f}"
    )

    st.divider()

    st.subheader("🧾 Recent Transactions")

    if not df.empty:

        if "transaction_date" in df.columns:

            df = df.sort_values(
                "transaction_date",
                ascending=False
            )

        st.dataframe(
            df.head(5),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No transactions available yet.")


# ==========================================================
# TRANSACTIONS PAGE
# ==========================================================

def transactions_page():

    user_id = st.session_state.user["user_id"]

    st.title("💳 Transactions")

    st.subheader("Add New Transaction")

    categories = get_categories()

    if not categories:

        st.error("No categories found in the database.")
        return

    category_names = [
        category["category_name"]
        for category in categories
    ]

    category_mapping = {
        category["category_name"]: category["category_id"]
        for category in categories
    }

    transaction_type = st.selectbox(
        "Transaction Type",
        ["Expense", "Income"]
    )

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.01,
        step=100.0
    )

    description = st.text_input(
        "Description",
        placeholder="Example: Bought groceries"
    )

    payment_method = st.selectbox(
        "Payment Method",
        [
            "Cash",
            "UPI",
            "Debit Card",
            "Credit Card",
            "Bank Transfer"
        ]
    )

    transaction_date = st.date_input(
        "Transaction Date",
        value=date.today()
    )

    selected_category = st.selectbox(
        "Category",
        category_names
    )

    # AI CATEGORY PREDICTION

    if transaction_type == "Expense" and description.strip():

        try:

            predicted_category = predict_category(description)

            st.info(
                f"🤖 AI Predicted Category: **{predicted_category}**"
            )

            if predicted_category in category_mapping:

                selected_category = st.selectbox(
                    "Use AI Predicted Category?",
                    category_names,
                    index=category_names.index(predicted_category),
                    key="ai_category_choice"
                )

        except Exception as error:

            st.warning(f"Category prediction unavailable: {error}")

    # SAVE TRANSACTION

    if st.button("Add Transaction", use_container_width=True):

        if not description.strip():

            st.warning("Please enter a transaction description.")

        else:

            category_id = category_mapping[selected_category]

            try:

                result = add_transaction(
                  user_id=user_id,
                  transaction_type=transaction_type,
                  amount=amount,
                  description=description,
                  payment_method=payment_method,
                  transaction_date=transaction_date.strftime("%Y-%m-%d"),
                  category_name=selected_category
                )
                
                if result:

                    st.success("Transaction added successfully!")
                    st.rerun()

                else:

                    st.error("Failed to add transaction.")

            except Exception as error:

                st.error(f"Transaction error: {error}")

    st.divider()

    # TRANSACTION HISTORY

    st.subheader("📜 Transaction History")

    transactions = get_transactions(user_id)

    if transactions:

        for transaction in transactions:

            col1, col2, col3 = st.columns([4, 2, 1])

            with col1:

                st.write(
                    f"**{transaction.get('description', 'Transaction')}**"
                )

                st.caption(
                    f"{transaction.get('category_name', 'Other')} | "
                    f"{transaction.get('transaction_date', '')}"
                )

            with col2:

                st.write(
                    f"₹{float(transaction.get('amount', 0)):,.2f}"
                )

                st.caption(
                    transaction.get("transaction_type", "")
                )

            with col3:

                if st.button(
                    "🗑️",
                    key=f"delete_transaction_{transaction['transaction_id']}"
                ):

                    try:

                        result = delete_transaction(
                            transaction["transaction_id"],
                            user_id
                        )

                        if result:

                            st.success("Transaction deleted.")
                            st.rerun()

                        else:

                            st.error("Unable to delete transaction.")

                    except Exception as error:

                        st.error(f"Delete error: {error}")

    else:

        st.info("No transactions found.")


# ==========================================================
# BUDGET MANAGEMENT PAGE
# ==========================================================

def budgets_page():

    user_id = st.session_state.user["user_id"]

    st.title("🎯 Monthly Budget Management")

    st.write(
        "Set monthly spending limits for different expense categories."
    )

    categories = get_categories()

    expense_categories = [
        category
        for category in categories
        if category["category_name"].lower() != "income"
    ]

    if not expense_categories:

        st.warning("Please add expense categories to the database.")
        return

    category_names = [
        category["category_name"]
        for category in expense_categories
    ]

    category_mapping = {
        category["category_name"]: category["category_id"]
        for category in expense_categories
    }

    # SET BUDGET

    st.subheader("➕ Set Monthly Budget")

    selected_month = st.date_input(
        "Select Month",
        value=date.today().replace(day=1),
        key="budget_month"
    )

    month_string = selected_month.strftime("%Y-%m")

    selected_category = st.selectbox(
        "Expense Category",
        category_names,
        key="budget_category"
    )

    budget_amount = st.number_input(
        "Budget Amount (₹)",
        min_value=1.0,
        step=500.0,
        key="budget_amount"
    )

    if st.button("Save Budget", use_container_width=True):

        category_id = category_mapping[selected_category]

        try:

            set_budget(
                user_id,
                category_id,
                month_string,
                budget_amount
            )

            st.success("Monthly budget saved successfully!")
            st.rerun()

        except Exception as error:

            st.error(f"Error saving budget: {error}")

    st.divider()

    # DISPLAY BUDGETS

    st.subheader("📋 Your Monthly Budgets")

    try:

        budgets = get_budgets(
            user_id,
            month_string
        )

    except Exception as error:

        st.error(f"Unable to load budgets: {error}")
        return

    if budgets:

        for budget in budgets:

            budget_amount = float(budget["budget_amount"])
            spent = float(budget["spent"])

            status = calculate_budget_status(
                budget_amount,
                spent
            )

            remaining = status["remaining"]
            percentage = status["percentage"]

            category_name = budget["category_name"]

            st.markdown(f"### {category_name}")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Budget",
                f"₹{budget_amount:,.2f}"
            )

            col2.metric(
                "Spent",
                f"₹{spent:,.2f}"
            )

            col3.metric(
                "Remaining",
                f"₹{remaining:,.2f}"
            )

            progress = min(
                max(percentage / 100, 0.0),
                1.0
            )

            st.progress(progress)

            if status["status"] == "Exceeded":

                st.error(
                    f"🚨 Budget Exceeded! "
                    f"You have spent {percentage:.1f}% of your budget."
                )

            elif status["status"] == "Warning":

                st.warning(
                    f"⚠️ Budget Warning! "
                    f"You have spent {percentage:.1f}% of your budget."
                )

            else:

                st.success(
                    f"✅ Within Limit - "
                    f"{percentage:.1f}% of your budget used."
                )

            if st.button(
                "Delete Budget",
                key=f"delete_budget_{budget['budget_id']}"
            ):

                try:

                    result = delete_budget(
                        budget["budget_id"],
                        user_id
                    )

                    if result:

                        st.success("Budget deleted successfully.")
                        st.rerun()

                    else:

                        st.error("Unable to delete budget.")

                except Exception as error:

                    st.error(f"Delete error: {error}")

            st.divider()

    else:

        st.info(
            "No budgets created for this month. "
            "Create your first budget above."
        )


# ==========================================================
# ANALYTICS PAGE
# ==========================================================

def analytics_page():

    user_id = st.session_state.user["user_id"]

    st.title("📈 Expense Analytics")

    transactions = get_transactions(user_id)

    df = pd.DataFrame(transactions)

    if df.empty:

        st.info("Add transactions to view analytics.")
        return

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    ).fillna(0)

    expense_df = df[
        df["transaction_type"] == "Expense"
    ]

    income_df = df[
        df["transaction_type"] == "Income"
    ]

    if not expense_df.empty:

        st.subheader("Expenses by Category")

        category_summary = expense_df.groupby(
            "category_name"
        )["amount"].sum()

        st.bar_chart(category_summary)

        st.subheader("Expense Distribution")

        st.dataframe(
            category_summary.reset_index(),
            use_container_width=True,
            hide_index=True
        )

    if not income_df.empty:

        st.subheader("Income Overview")

        income_summary = income_df.groupby(
            "category_name"
        )["amount"].sum()

        st.bar_chart(income_summary)


# ==========================================================
# SAVINGS GOALS PAGE
# ==========================================================

def savings_goals_page():

    user_id = st.session_state.user["user_id"]

    st.title("🏦 Savings Goals")

    st.write(
        "Create savings goals and track your progress."
    )

    # CREATE GOAL

    st.subheader("➕ Create New Savings Goal")

    goal_name = st.text_input(
        "Goal Name",
        key="goal_name"
    )

    target_amount = st.number_input(
        "Target Amount (₹)",
        min_value=1.0,
        step=500.0,
        key="target_amount"
    )

    target_date = st.date_input(
        "Target Date",
        value=date.today(),
        key="target_date"
    )

    if st.button("Create Savings Goal", use_container_width=True):

        if not goal_name.strip():

            st.warning("Please enter a goal name.")

        else:

            try:

                result = create_savings_goal(
                    user_id,
                    goal_name.strip(),
                    target_amount,
                    target_date.strftime("%Y-%m-%d")
                )

                if result:

                    st.success("Savings goal created successfully!")
                    st.rerun()

                else:

                    st.error("Unable to create savings goal.")

            except Exception as error:

                st.error(f"Error creating goal: {error}")

    st.divider()

    # DISPLAY GOALS

    st.subheader("📋 Your Savings Goals")

    try:

        goals = get_savings_goals(user_id)

    except Exception as error:

        st.error(f"Unable to load savings goals: {error}")
        return

    if goals:

        for goal in goals:

            goal_id = goal["goal_id"]

            goal_name = goal["goal_name"]

            target_amount = float(
                goal["target_amount"]
            )

            saved_amount = float(
                goal["saved_amount"]
            )

            remaining = target_amount - saved_amount

            percentage = (
                saved_amount / target_amount * 100
                if target_amount > 0
                else 0
            )

            st.markdown(f"### 🎯 {goal_name}")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Target Amount",
                f"₹{target_amount:,.2f}"
            )

            col2.metric(
                "Saved Amount",
                f"₹{saved_amount:,.2f}"
            )

            col3.metric(
                "Remaining",
                f"₹{remaining:,.2f}"
            )

            progress = min(
                max(saved_amount / target_amount, 0.0),
                1.0
            ) if target_amount > 0 else 0

            st.progress(progress)

            st.caption(
                f"{percentage:.1f}% completed | "
                f"Target Date: {goal['target_date']}"
            )

            # ADD SAVINGS

            st.write("Update Savings")

            additional_amount = st.number_input(
                "Amount to Add (₹)",
                min_value=0.0,
                step=100.0,
                key=f"add_savings_{goal_id}"
            )

            if st.button(
                "Add Savings",
                key=f"update_savings_{goal_id}"
            ):

                if additional_amount <= 0:

                    st.warning("Enter an amount greater than zero.")

                else:

                    try:

                        result = update_savings(
                            goal_id,
                            user_id,
                            additional_amount
                        )

                        if result:

                            st.success("Savings updated successfully!")
                            st.rerun()

                        else:

                            st.error("Unable to update savings.")

                    except Exception as error:

                        st.error(f"Update error: {error}")

            # DELETE GOAL

            if st.button(
                "🗑️ Delete Goal",
                key=f"delete_goal_{goal_id}"
            ):

                try:

                    result = delete_savings_goal(
                        goal_id,
                        user_id
                    )

                    if result:

                        st.success("Savings goal deleted.")
                        st.rerun()

                    else:

                        st.error("Unable to delete savings goal.")

                except Exception as error:

                    st.error(f"Delete error: {error}")

            st.divider()

    else:

        st.info(
            "No savings goals found. Create your first goal above."
        )


# ==========================================================
# AI INSIGHTS PAGE
# ==========================================================

def ai_insights_page():

    user_id = st.session_state.user["user_id"]

    st.title("🤖 AI Insights")

    transactions = get_transactions(user_id)

    df = pd.DataFrame(transactions)

    if df.empty:

        st.info("Add transactions to receive AI insights.")
        return

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    ).fillna(0)

    expenses = df[
        df["transaction_type"] == "Expense"
    ]

    if expenses.empty:

        st.info("No expense transactions found.")
        return

    total_expenses = expenses["amount"].sum()

    st.metric(
        "Total Expenses",
        f"₹{total_expenses:,.2f}"
    )

    category_summary = expenses.groupby(
        "category_name"
    )["amount"].sum()

    highest_category = category_summary.idxmax()

    highest_amount = category_summary.max()

    st.warning(
        f"Your highest spending category is **{highest_category}** "
        f"with ₹{highest_amount:,.2f} spent."
    )

    st.subheader("Spending by Category")

    st.bar_chart(category_summary)

    st.subheader("AI Suggestions")

    st.write(
        "💡 Review your highest spending category regularly."
    )

    st.write(
        "💡 Set monthly budgets to control your expenses."
    )

    st.write(
        "💡 Track your expenses consistently to improve your financial habits."
    )

    st.write(
        "💡 Consider setting a savings goal for your future needs."
    )


# ==========================================================
# SETTINGS PAGE
# ==========================================================

def settings_page():

    st.title("⚙️ Settings")

    st.subheader("User Profile")

    user = st.session_state.user

    st.text_input(
        "Full Name",
        value=user.get("full_name", ""),
        disabled=True
    )

    st.text_input(
        "User ID",
        value=str(user.get("user_id", "")),
        disabled=True
    )


# ==========================================================
# MAIN APPLICATION
# ==========================================================

def main():

    if not st.session_state.authenticated:

        auth_page()

        return

    st.sidebar.title("💜 SPENDORA")

    st.sidebar.write(
        f"Logged in as: "
        f"{st.session_state.user.get('full_name', 'User')}"
    )

    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Transactions",
            "Budgets",
            "Analytics",
            "Savings Goals",
            "AI Insights",
            "Settings"
        ]
    )

    st.sidebar.divider()

    if st.sidebar.button(
        "🚪 Logout",
        use_container_width=True
    ):

        st.session_state.authenticated = False

        st.session_state.user = None

        st.rerun()

    # PAGE ROUTING

    if page == "Dashboard":

        dashboard_page()

    elif page == "Transactions":

        transactions_page()

    elif page == "Budgets":

        budgets_page()

    elif page == "Analytics":

        analytics_page()

    elif page == "Savings Goals":

        savings_goals_page()

    elif page == "AI Insights":

        ai_insights_page()

    elif page == "Settings":

        settings_page()


# ==========================================================
# RUN APPLICATION
# ==========================================================

if __name__ == "__main__":

    main()