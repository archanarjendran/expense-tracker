# 💰 Personal Expense Tracker

A Streamlit app to track expenses, view a dashboard with charts, and manage a monthly budget (in ₹).

## Features
- Add, edit and delete expenses (with delete confirmation)
- Dashboard with KPIs, category breakdown, trends and recent transactions
- Monthly budget with a progress bar
- Filter by category, search by description, download as CSV

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data
Expenses are stored in `expenses.csv` and the monthly budget in `budget.json`.
The included `expenses.csv` contains sample data.

## Tech
Python, Streamlit, Pandas, Plotly
