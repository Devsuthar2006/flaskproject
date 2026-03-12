from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
# A simple secret key for session/flash messages
app.config['SECRET_KEY'] = 'simple_secret_key'

import os

# Create an absolute path to the database file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'expenses.db')

# Helper function to get a database connection
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    # This allows us to access columns by name like a dictionary
    conn.row_factory = sqlite3.Row 
    return conn

# Create the table if it doesn't exist yet
def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS expense (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Initialize the database when the program starts
init_db()

@app.route('/')
def index():
    conn = get_db_connection()
    # Fetch all expenses ordered by date (newest first)
    expenses = conn.execute('SELECT * FROM expense ORDER BY date DESC').fetchall()
    
    # Calculate the total amount spent
    total = sum(expense['amount'] for expense in expenses)
    conn.close()
    
    return render_template('index.html', expenses=expenses, total=total)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        # Get data from the form
        title = request.form['title']
        amount = request.form['amount']
        category = request.form['category']
        date = request.form['date']
        
        # Save to database
        conn = get_db_connection()
        conn.execute('INSERT INTO expense (title, amount, category, date) VALUES (?, ?, ?, ?)',
                     (title, float(amount), category, date))
        conn.commit()
        conn.close()
        
        flash('Expense added successfully!', 'success')
        return redirect(url_for('index'))
            
    return render_template('add.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = get_db_connection()
    expense = conn.execute('SELECT * FROM expense WHERE id = ?', (id,)).fetchone()
    
    if request.method == 'POST':
        # Get updated data from the form
        title = request.form['title']
        amount = request.form['amount']
        category = request.form['category']
        date = request.form['date']
        
        # Update the database
        conn.execute('''
            UPDATE expense 
            SET title = ?, amount = ?, category = ?, date = ?
            WHERE id = ?
        ''', (title, float(amount), category, date, id))
        conn.commit()
        conn.close()
        
        flash('Expense updated successfully!', 'success')
        return redirect(url_for('index'))
            
    conn.close()
    return render_template('edit.html', expense=expense)

@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    # Delete the record from the database
    conn = get_db_connection()
    conn.execute('DELETE FROM expense WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    
    flash('Expense deleted successfully!', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
