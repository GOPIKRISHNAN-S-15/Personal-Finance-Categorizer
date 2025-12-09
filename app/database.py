import sqlite3
import os
import logging

logger = logging.getLogger(__name__)

DB_DIR = os.path.join(os.getcwd(), 'data')
DB_PATH = os.path.join(DB_DIR, 'app_data.db')

def get_conn():
    """Get database connection."""
    os.makedirs(DB_DIR, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    """Initialize the database with required tables."""
    conn = get_conn()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create transactions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT,
            payment_method TEXT,
            merchant_type TEXT,
            month TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create predictions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id INTEGER,
            predicted_label TEXT NOT NULL,
            probability REAL,
            top_categories TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (transaction_id) REFERENCES transactions (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")

def validate_user(username, password):
    """Validate user credentials."""
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password))
    user = cursor.fetchone()
    conn.close()
    return user is not None

def add_user(username, password):
    """Add a new user."""
    try:
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def add_transaction(description, amount):
    """Add a transaction."""
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO transactions (description, amount) VALUES (?, ?)', (description, amount))
    transaction_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return transaction_id

def add_prediction(transaction_id, predicted_label, probability, top_categories):
    """Add a prediction."""
    import json
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO predictions (transaction_id, predicted_label, probability, top_categories)
        VALUES (?, ?, ?, ?)
    ''', (transaction_id, predicted_label, probability, json.dumps(top_categories)))
    conn.commit()
    conn.close()

def get_top_predictions(limit=10):
    """Get top predictions."""
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.*, t.description, t.amount
        FROM predictions p
        JOIN transactions t ON p.transaction_id = t.id
        ORDER BY p.created_at DESC
        LIMIT ?
    ''', (limit,))
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

def save_prediction(transaction_id, predicted_label, probability, top_categories):
    """Save prediction (alias for add_prediction)."""
    return add_prediction(transaction_id, predicted_label, probability, top_categories)

def save_transaction(description, amount):
    """Save transaction (alias for add_transaction)."""
    return add_transaction(description, amount)

def get_recent_predictions(limit=10):
    """Get recent predictions."""
    return get_top_predictions(limit)

def get_recent_transactions(limit=10):
    """Get recent transactions."""
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM transactions ORDER BY created_at DESC LIMIT ?', (limit,))
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

def get_monthly_spending():
    """Get monthly spending data."""
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT month, SUM(amount) as total_amount
        FROM transactions
        WHERE month IS NOT NULL
        GROUP BY month
        ORDER BY month
    ''')
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

def get_spending_by_category():
    """Get spending by category."""
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT category, SUM(amount) as total_amount
        FROM transactions
        WHERE category IS NOT NULL
        GROUP BY category
        ORDER BY total_amount DESC
    ''')
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

def get_payment_method_distribution():
    """Get payment method distribution."""
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT payment_method, COUNT(*) as count
        FROM transactions
        WHERE payment_method IS NOT NULL
        GROUP BY payment_method
    ''')
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

def get_merchant_type_distribution():
    """Get merchant type distribution."""
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT merchant_type, COUNT(*) as count
        FROM transactions
        WHERE merchant_type IS NOT NULL
        GROUP BY merchant_type
    ''')
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

def get_daily_spending_pattern():
    """Get daily spending pattern."""
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT date, SUM(amount) as total_amount
        FROM transactions
        WHERE date IS NOT NULL
        GROUP BY date
        ORDER BY date
    ''')
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results

def get_category_wise_monthly_spending():
    """Get category-wise monthly spending."""
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('''
        SELECT category, month, SUM(amount) as total_amount
        FROM transactions
        WHERE category IS NOT NULL AND month IS NOT NULL
        GROUP BY category, month
        ORDER BY month, category
    ''')
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return results
