# 💜SPENDORA – Smart Expense Tracker

## Project Overview

SPENDORA - Smart Expense Tracker developed using Python, Streamlit and SQLite. It uses machine learning algorithms for automatic expense categorization, budget management, financial analytics, savings goal tracking and AI-powered spending insights to help users manage their finances efficiently.


## Features

- User Registration and Login
- Secure Password Hashing
- Interactive Dashboard
- Income and Expense Management
- AI-Based Expense Categorization
- Monthly Budget Management
- Expense Analytics and Visualization
- Savings Goals Management
- AI Spending Insights
- User Settings and Profile Information
- SQLite Database Integration

## Technologies Used


 Python - Backend Programming 
 Streamlit - Web Application UI 
 SQLite - Database Management 
 Pandas - Data Processing 
 Scikit-learn - Machine Learning 
 Joblib - ML Model Loading 
 Matplotlib - Data Visualization 

## Project Structure
 
```text
Spendora/
│
├── app.py
├── db.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── database/
│   └── spendora.db
├── backend/
├── models/
├── assets/
└── .venv/
```

## Installation and Setup

### Step 1: Clone or Download the Project

Download the Spendora project and open it in Visual Studio Code (VS Code).

### Step 2: Create Virtual Environment

```bash
python -m venv .venv
```

### Step 3: Activate Virtual Environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the Application

```bash
python -m streamlit run app.py
```

The application will open in your browser at:

http://localhost:8511

## Database

Spendora uses SQLite for storing:

- User details
- Transactions
- Expense categories
- Monthly budgets
- Savings goals

The database file is located in the `database` folder.

## Machine Learning

Spendora uses a trained Machine Learning model to predict expense categories based on transaction descriptions.

The trained model is stored in:

`models/expense_category_model.joblib`

## Future Enhancements

- Profile Editing
- Email Notifications
- Advanced Financial Reports
- Monthly Expense Prediction
- Cloud Database Integration
- Mobile-Friendly UI
- Export Transactions to Excel and PDF

## Project Details

**Project Name:** SPENDORA

**Project Type:** Smart Expense Tracker

**Frontend:** Streamlit

**Backend:** Python

**Database:** SQLite

**Domain:** Personal Finance Management

## Conclusion

SPENDORA provides a simple and effective way to manage personal finances. It helps users track expenses, control budgets, monitor savings and gain insights into their spending habits through an interactive dashboard and Machine Learning-based categorization.
