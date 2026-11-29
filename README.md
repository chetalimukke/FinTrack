# FinTrack

A lightweight personal finance tracking web application built with **Python (Flask)**, **SQLite**, and **Chart.js**.

## Features

- **Financial Summary:** View total income, total expenses, and current net balance on the dashboard.
- **Transaction Management:** Add income or expense entries with title, amount, type, category, date, and optional notes, or delete existing transactions.
- **Dynamic Category Filtering:** Pre-seeded income and expense categories are filtered automatically in the form based on the selected transaction type.
- **Interactive Charts:** Visualizes expenses by category and monthly income vs. expense trends via `/api/chart-data` and Chart.js.
- **Zero-Config Local Database:** Automatically initializes the SQLite database (`database/fintrack.db`) and default categories on startup.

## Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite (`sqlite3`)
- **Frontend:** Jinja2 templates, HTML/CSS, Vanilla JavaScript, Chart.js

## Project Structure

```text
FinTrack/
├── app.py                  # Flask routes, form validation, and JSON chart API
├── requirements.txt        # Python dependencies
├── database/
│   ├── db.py               # SQLite connection and initialization helpers
│   └── schema.sql          # Table definitions and default category seeds
├── static/
│   ├── css/style.css       # Application styles
│   └── js/main.js          # Category filtering, delete confirmation, Chart.js setup
└── templates/
    ├── base.html           # Shared base layout
    └── index.html          # Main dashboard page
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/chetalimukke/FinTrack.git
cd FinTrack
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

> **Note:** `app.py` reads an optional `FLASK_SECRET_KEY` environment variable for session/flash message signing and falls back to a development key if unset.
