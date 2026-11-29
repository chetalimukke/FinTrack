# Main Flask application entry point for FinTrack
from contextlib import closing
from datetime import date
import os

from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

from database.db import get_db_connection, init_db

app = Flask(__name__)
# Needed by Flask to sign session cookies used for flash messages
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-fintrack-secret-key")

# Ensure SQLite database and tables exist when the app loads
init_db()


def _parse_transaction_form(form):
    """Validate and normalize transaction form input, returning (data, error)."""
    title = form.get("title", "").strip()
    tx_type = form.get("type", "").strip().lower()
    category = form.get("category", "").strip()
    tx_date = form.get("transaction_date", "").strip()
    notes = form.get("notes", "").strip()
    amount_raw = form.get("amount", "").strip()

    if not title:
        return None, "Please enter a transaction title."
    if tx_type not in ("income", "expense"):
        return None, "Transaction type must be income or expense."
    if not category:
        return None, "Please select a category."

    try:
        amount = round(float(amount_raw), 2)
    except ValueError:
        return None, "Please enter a valid numeric amount."
    if amount <= 0:
        return None, "Amount must be greater than zero."

    try:
        date.fromisoformat(tx_date)
    except ValueError:
        return None, "Please enter a valid date (YYYY-MM-DD)."

    return {
        "title": title,
        "amount": amount,
        "type": tx_type,
        "category": category,
        "transaction_date": tx_date,
        "notes": notes,
    }, None


@app.route("/")
def index():
    """Render the FinTrack dashboard with summary totals, form, and transactions."""
    with closing(get_db_connection()) as conn:
        categories = conn.execute(
            "SELECT id, name, type FROM categories ORDER BY type, name"
        ).fetchall()
        transactions = conn.execute(
            """
            SELECT id, title, amount, type, category, transaction_date, notes
            FROM transactions
            ORDER BY transaction_date DESC, id DESC
            """
        ).fetchall()
        totals_row = conn.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) AS total_income,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS total_expense
            FROM transactions
            """
        ).fetchone()

    total_income = totals_row["total_income"]
    total_expense = totals_row["total_expense"]
    balance = total_income - total_expense

    return render_template(
        "index.html",
        categories=categories,
        transactions=transactions,
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        today=date.today().isoformat(),
    )


@app.route("/add", methods=["POST"])
def add_transaction():
    """Validate and save a new income or expense transaction."""
    data, error = _parse_transaction_form(request.form)
    if error:
        flash(error, "error")
        return redirect(url_for("index"))

    with closing(get_db_connection()) as conn:
        conn.execute(
            """
            INSERT INTO transactions (title, amount, type, category, transaction_date, notes)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                data["title"],
                data["amount"],
                data["type"],
                data["category"],
                data["transaction_date"],
                data["notes"],
            ),
        )
        conn.commit()

    flash("Transaction added successfully.", "success")
    return redirect(url_for("index"))


@app.route("/delete/<int:tx_id>", methods=["POST"])
def delete_transaction(tx_id):
    """Delete a transaction by its ID."""
    with closing(get_db_connection()) as conn:
        cursor = conn.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
        conn.commit()

    if cursor.rowcount == 0:
        flash("Transaction not found.", "error")
    else:
        flash("Transaction deleted.", "success")
    return redirect(url_for("index"))


@app.route("/api/chart-data")
def chart_data():
    """Return aggregated expense-by-category and monthly income/expense data as JSON."""
    with closing(get_db_connection()) as conn:
        category_rows = conn.execute(
            """
            SELECT category, COALESCE(SUM(amount), 0) AS total
            FROM transactions
            WHERE type = 'expense'
            GROUP BY category
            ORDER BY total DESC
            """
        ).fetchall()
        monthly_rows = conn.execute(
            """
            SELECT
                substr(transaction_date, 1, 7) AS month,
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) AS income_total,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS expense_total
            FROM transactions
            GROUP BY month
            ORDER BY month ASC
            """
        ).fetchall()

    return jsonify(
        {
            "expense_by_category": {
                "labels": [row["category"] for row in category_rows],
                "values": [round(row["total"], 2) for row in category_rows],
            },
            "monthly_summary": {
                "labels": [row["month"] for row in monthly_rows],
                "income": [round(row["income_total"], 2) for row in monthly_rows],
                "expense": [round(row["expense_total"], 2) for row in monthly_rows],
            },
        }
    )


if __name__ == "__main__":
    app.run(debug=True)

