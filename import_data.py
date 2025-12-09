import csv
import sqlite3
from datetime import datetime
import os

# Ensure the directory exists
os.makedirs('data', exist_ok=True)
DB_PATH = os.path.join('data', 'app_data.db')

def get_conn():
    """Create a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

def import_csv_to_db():
    """Import data from CSV to database."""
    conn = get_conn()
    cursor = conn.cursor()
    
    # Clear existing data
    print("Clearing existing transactions...")
    cursor.execute('DELETE FROM transactions')
    cursor.execute('DELETE FROM predictions')
    
    # Read CSV and insert data
    csv_file = 'personal_finance_transactions_5000_INR.csv'
    print(f"Loading data from {csv_file}...")
    
    with open(csv_file, 'r', encoding='utf-8') as file:
        reader = csv.reader(file)
        header = next(reader)  # Skip header row
        print(f"CSV columns: {header}")
        
        count = 0
        for row in reader:
            if len(row) >= 7:  # Ensure row has enough columns
                date, description, amount, category, payment_method, merchant_type, month = row[:7]
                try:
                    amount = float(amount)
                    cursor.execute('''
                        INSERT INTO transactions (date, description, amount, category, payment_method, merchant_type, month)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (date, description, amount, category, payment_method, merchant_type, month))
                    count += 1
                    if count % 1000 == 0:
                        print(f"Imported {count} transactions...")
                except ValueError:
                    print(f"Skipping row with invalid amount: {row}")
    
    conn.commit()
    conn.close()
    print(f"Data import complete! Imported {count} transactions.")
    
    # Show category distribution
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT category, COUNT(*) as count FROM transactions GROUP BY category ORDER BY count DESC")
    print("\nCategory distribution:")
    for row in cursor.fetchall():
        print(f"  {row['category']}: {row['count']}")
    conn.close()

if __name__ == '__main__':
    import_csv_to_db()