import sqlite3
import os

DB_DIR = os.path.join(os.getcwd(), 'data')
DB_PATH = os.path.join(DB_DIR, 'app_data.db')

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Check transactions table structure
print("=== TRANSACTIONS TABLE STRUCTURE ===")
cursor.execute("PRAGMA table_info(transactions)")
for row in cursor.fetchall():
    print(f"  {row['name']}: {row['type']}")

# Check sample data
print("\n=== SAMPLE TRANSACTIONS (first 5) ===")
cursor.execute("SELECT * FROM transactions LIMIT 5")
for row in cursor.fetchall():
    print(dict(row))

# Check if month column has data
print("\n=== MONTH COLUMN DATA ===")
cursor.execute("SELECT COUNT(*) as total, COUNT(month) as with_month FROM transactions")
result = cursor.fetchone()
print(f"Total rows: {result['total']}, Rows with month: {result['with_month']}")

# Check if category column has data
print("\n=== CATEGORY COLUMN DATA ===")
cursor.execute("SELECT COUNT(*) as total, COUNT(category) as with_category FROM transactions")
result = cursor.fetchone()
print(f"Total rows: {result['total']}, Rows with category: {result['with_category']}")

# Check if date column has data
print("\n=== DATE COLUMN DATA ===")
cursor.execute("SELECT COUNT(*) as total, COUNT(date) as with_date FROM transactions")
result = cursor.fetchone()
print(f"Total rows: {result['total']}, Rows with date: {result['with_date']}")

# Check monthly spending
print("\n=== MONTHLY SPENDING DATA ===")
cursor.execute("""
    SELECT month, SUM(amount) as total_amount
    FROM transactions
    WHERE month IS NOT NULL
    GROUP BY month
    ORDER BY month
    LIMIT 5
""")
for row in cursor.fetchall():
    print(dict(row))

# Check spending by category
print("\n=== SPENDING BY CATEGORY DATA ===")
cursor.execute("""
    SELECT category, SUM(amount) as total_amount
    FROM transactions
    WHERE category IS NOT NULL
    GROUP BY category
    ORDER BY total_amount DESC
    LIMIT 5
""")
for row in cursor.fetchall():
    print(dict(row))

conn.close()
