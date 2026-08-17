from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = "expense_tracker.db"


# -----------------------------
# Database Connection
# -----------------------------
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# -----------------------------
# Create Database Table
# -----------------------------
def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# -----------------------------
# Home Page
# -----------------------------
@app.route("/")
def home():
    return render_template("index.html")


# -----------------------------
# ADD TRANSACTION
# POST /add
# -----------------------------
@app.route("/add", methods=["POST"])
def add_transaction():

    data = request.get_json()

    date = data.get("date")
    amount = data.get("amount")
    category = data.get("category")

    if not date or not amount or not category:
        return jsonify({
            "error": "All fields are required"
        }), 400

    try:
        amount = float(amount)
    except ValueError:
        return jsonify({
            "error": "Amount must be a number"
        }), 400

    if amount <= 0:
        return jsonify({
            "error": "Amount must be greater than 0"
        }), 400

    conn = get_db()

    conn.execute(
        """
        INSERT INTO transactions (date, amount, category)
        VALUES (?, ?, ?)
        """,
        (date, amount, category)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Transaction added successfully"
    })


# -----------------------------
# GET TRANSACTIONS
# GET /transactions
# -----------------------------
@app.route("/transactions")
def get_transactions():

    conn = get_db()

    rows = conn.execute("""
        SELECT id, date, amount, category
        FROM transactions
        ORDER BY date DESC, id DESC
    """).fetchall()

    conn.close()

    transactions = []

    for row in rows:
        transactions.append({
            "id": row["id"],
            "date": row["date"],
            "amount": row["amount"],
            "category": row["category"]
        })

    return jsonify(transactions)


# -----------------------------
# SUMMARY
# GET /summary
# -----------------------------
@app.route("/summary")
def summary():

    conn = get_db()

    result = conn.execute("""
        SELECT
            COUNT(*) AS total_transactions,
            COALESCE(SUM(amount), 0) AS total_amount,
            COALESCE(AVG(amount), 0) AS average_expense,
            COALESCE(MAX(amount), 0) AS largest_expense
        FROM transactions
    """).fetchone()

    conn.close()

    return jsonify({
        "total_transactions": result["total_transactions"],
        "total_amount": result["total_amount"],
        "average_expense": result["average_expense"],
        "largest_expense": result["largest_expense"]
    })


# -----------------------------
# MONTHLY SUMMARY
# GET /monthly-summary
# -----------------------------
@app.route("/monthly-summary")
def monthly_summary():

    conn = get_db()

    rows = conn.execute("""
        SELECT
            substr(date, 1, 7) AS month,
            SUM(amount) AS total
        FROM transactions
        GROUP BY substr(date, 1, 7)
        ORDER BY month DESC
    """).fetchall()

    conn.close()

    result = []

    for row in rows:
        result.append({
            "month": row["month"],
            "total": row["total"]
        })

    return jsonify(result)


# -----------------------------
# DELETE TRANSACTION
# -----------------------------
@app.route("/delete/<int:transaction_id>", methods=["DELETE"])
def delete_transaction(transaction_id):

    conn = get_db()

    conn.execute(
        "DELETE FROM transactions WHERE id = ?",
        (transaction_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Transaction deleted"
    })


# -----------------------------
# RUN APPLICATION
# -----------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=8000)