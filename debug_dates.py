import sqlite3
import os

# Connect to the database
DB_PATH = os.path.join('data', 'app_data.db')
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Check some sample data
cursor.execute('''
    SELECT date, month 
    FROM transactions 
    LIMIT 10
''')

print("Sample data from database:")
for row in cursor.fetchall():
    print(f"Date: {row['date']}, Month: {row['month']}")

conn.close()