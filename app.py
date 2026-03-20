from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# DB init
def init_db():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT,
            amount REAL,
            category TEXT,
            date TEXT,
            note TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# HOME
@app.route('/')
def index():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("SELECT * FROM transactions ORDER BY date DESC")
    data = cur.fetchall()

    cur.execute("SELECT SUM(amount) FROM transactions WHERE type='income'")
    income = cur.fetchone()[0] or 0

    cur.execute("SELECT SUM(amount) FROM transactions WHERE type='expense'")
    expense = cur.fetchone()[0] or 0

    balance = income - expense

    # Chart Data
    cur.execute("SELECT type, SUM(amount) FROM transactions GROUP BY type")
    summary = cur.fetchall()

    income_total = 0
    expense_total = 0

    for row in summary:
        if row[0] == 'income':
            income_total = row[1]
        else:
            expense_total = row[1]

    conn.close()

    return render_template(
        'index.html',
        data=data,
        income=income,
        expense=expense,
        balance=balance,
        income_total=income_total,
        expense_total=expense_total
    )

# ADD
@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        type_ = request.form['type']
        amount = float(request.form['amount'])
        category = request.form['category']
        date = request.form['date']
        note = request.form['note']

        conn = sqlite3.connect('database.db')
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO transactions (type, amount, category, date, note) VALUES (?, ?, ?, ?, ?)",
            (type_, amount, category, date, note)
        )

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add.html')

# DELETE
@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    cur.execute("DELETE FROM transactions WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)