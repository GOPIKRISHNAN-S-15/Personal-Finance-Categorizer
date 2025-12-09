import sqlite3
import os

# Connect to the database
DB_PATH = os.path.join('data', 'app_data.db')
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Check the categorized data
cursor.execute('''
    SELECT date, description, amount, category, payment_method
    FROM transactions 
    ORDER BY date, amount DESC
    LIMIT 20
''')

print("Categorized transactions:")
print("-" * 80)
for row in cursor.fetchall():
    print(f"Date: {row['date']}, Description: {row['description']}, Amount: {row['amount']}, Category: {row['category']}, Payment: {row['payment_method']}")

conn.close()