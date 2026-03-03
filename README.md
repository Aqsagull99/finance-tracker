## Personal Finance Tracker CLI

Track expenses, income, budgets, and insights from a friendly terminal interface, with an optional Streamlit dashboard.

## Features
- Add and list transactions (expenses/income)
- Category-based budgets with alerts
- Monthly analytics and health scoring
- Export data (CSV/JSON)
- Streamlit dashboard

## Tech Stack
- Python 3.12+
- Questionary (CLI prompts)
- Rich (tables/panels)
- Streamlit + Pandas (dashboard)
- File-based storage in `database/`

## Quick Start
Install dependencies (uv recommended):
```bash
uv sync
```

Run the CLI:
```bash
uv run python main.py
```

Run the dashboard:
```bash
uv run streamlit run dashboard.py
```

## Data Storage
All data is stored locally:
- `database/transactions.txt`
- `database/budgets.txt`

## Money Handling Rule
Always store money as integers (paisa/cents) to avoid floating-point errors.
