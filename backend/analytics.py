import streamlit as st
import pandas as pd
import plotly.express as px

from backend.transactions import get_transactions


# ==========================================================
# ANALYTICS PAGE
# ==========================================================

def analytics_page(user_id):

    st.title("📈 Spendora Analytics")
    st.write("Understand your income and spending patterns.")

    # ------------------------------------------------------
    # FETCH TRANSACTIONS
    # ------------------------------------------------------

    transactions = get_transactions(user_id)

    if not transactions:
        st.info("No transactions available. Add transactions to view analytics.")
        return

    df = pd.DataFrame(transactions)

    required_columns = ["amount", "transaction_type", "transaction_date"]

    for column in required_columns:
        if column not in df.columns:
            st.error(f"Missing required transaction column: {column}")
            return

    # ------------------------------------------------------
    # PREPARE DATA
    # ------------------------------------------------------

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    ).fillna(0)

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    df = df.dropna(subset=["transaction_date"])

    if df.empty:
        st.warning("Transaction dates are not available for analytics.")
        return

    df["transaction_type"] = df["transaction_type"].astype(str)

    income_df = df[df["transaction_type"] == "Income"].copy()
    expense_df = df[df["transaction_type"] == "Expense"].copy()

    total_income = income_df["amount"].sum()
    total_expenses = expense_df["amount"].sum()
    balance = total_income - total_expenses

    # ------------------------------------------------------
    # SUMMARY METRICS
    # ------------------------------------------------------

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "💰 Total Income",
        f"₹{total_income:,.2f}"
    )

    col2.metric(
        "💸 Total Expenses",
        f"₹{total_expenses:,.2f}"
    )

    col3.metric(
        "🏦 Balance",
        f"₹{balance:,.2f}"
    )

    st.divider()

    # ------------------------------------------------------
    # MONTHLY EXPENSE CHART
    # ------------------------------------------------------

    st.subheader("📅 Monthly Expenses")

    if not expense_df.empty:

        expense_df["Month"] = (
            expense_df["transaction_date"]
            .dt.to_period("M")
            .astype(str)
        )

        monthly_expenses = (
            expense_df.groupby("Month", as_index=False)["amount"]
            .sum()
            .sort_values("Month")
        )

        monthly_chart = px.bar(
            monthly_expenses,
            x="Month",
            y="amount",
            title="Expenses by Month",
            labels={
                "Month": "Month",
                "amount": "Expenses (₹)"
            },
            text_auto=".2f"
        )

        st.plotly_chart(
            monthly_chart,
            use_container_width=True
        )

    else:
        st.info("No expense transactions found.")

    st.divider()

    # ------------------------------------------------------
    # CATEGORY-WISE EXPENSE CHART
    # ------------------------------------------------------

    st.subheader("🛍️ Category-wise Spending")

    if not expense_df.empty:

        if "category_name" in expense_df.columns:

            expense_df["category_name"] = (
                expense_df["category_name"]
                .fillna("Other")
                .replace("", "Other")
            )

            category_expenses = (
                expense_df.groupby(
                    "category_name",
                    as_index=False
                )["amount"].sum()
            )

            category_chart = px.pie(
                category_expenses,
                names="category_name",
                values="amount",
                title="Expense Distribution",
                hole=0.35
            )

            st.plotly_chart(
                category_chart,
                use_container_width=True
            )

        else:
            st.info("Category information is not available.")

    else:
        st.info("No expenses available for category analysis.")

    st.divider()

    # ------------------------------------------------------
    # INCOME VS EXPENSE CHART
    # ------------------------------------------------------

    st.subheader("⚖️ Income vs Expenses")

    df["Month"] = (
        df["transaction_date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_comparison = (
        df[df["transaction_type"].isin(["Income", "Expense"])]
        .groupby(["Month", "transaction_type"], as_index=False)["amount"]
        .sum()
    )

    if not monthly_comparison.empty:

        comparison_chart = px.bar(
            monthly_comparison,
            x="Month",
            y="amount",
            color="transaction_type",
            barmode="group",
            title="Monthly Income and Expenses",
            labels={
                "Month": "Month",
                "amount": "Amount (₹)",
                "transaction_type": "Type"
            },
            text_auto=".2f"
        )

        st.plotly_chart(
            comparison_chart,
            use_container_width=True
        )

    else:
        st.info("No income or expense data available.")

    st.divider()

    # ------------------------------------------------------
    # MONTHLY SUMMARY TABLE
    # ------------------------------------------------------

    st.subheader("📋 Monthly Summary")

    monthly_summary = (
        df[df["transaction_type"].isin(["Income", "Expense"])]
        .groupby(["Month", "transaction_type"])["amount"]
        .sum()
        .unstack(fill_value=0)
        .reset_index()
    )

    if "Income" not in monthly_summary.columns:
        monthly_summary["Income"] = 0

    if "Expense" not in monthly_summary.columns:
        monthly_summary["Expense"] = 0

    monthly_summary["Savings"] = (
        monthly_summary["Income"] - monthly_summary["Expense"]
    )

    monthly_summary = monthly_summary.rename(
        columns={
            "Month": "Month",
            "Income": "Income (₹)",
            "Expense": "Expenses (₹)",
            "Savings": "Balance (₹)"
        }
    )

    st.dataframe(
        monthly_summary,
        use_container_width=True,
        hide_index=True
    )
