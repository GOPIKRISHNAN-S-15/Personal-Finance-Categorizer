import sqlite3
import os

DB_DIR = os.path.join(os.getcwd(), 'data')
DB_PATH = os.path.join(DB_DIR, 'app_data.db')

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=== CATEGORY ANALYSIS ===\n")

# Check unique categories in database
print("1. Unique categories in transactions table:")
cursor.execute("SELECT DISTINCT category FROM transactions WHERE category IS NOT NULL ORDER BY category")
categories = cursor.fetchall()
print(f"   Total unique categories: {len(categories)}")
for cat in categories:
    print(f"   - {cat['category']}")

# Count transactions per category
print("\n2. Transaction count per category:")
cursor.execute("""
    SELECT category, COUNT(*) as count, SUM(amount) as total_amount
    FROM transactions
    WHERE category IS NOT NULL
    GROUP BY category
    ORDER BY count DESC
""")
for row in cursor.fetchall():
    print(f"   {row['category']}: {row['count']} transactions, ₹{row['total_amount']:,.2f}")

# Check if there's a trained model
print("\n3. Checking for trained model...")
model_path = os.path.join(os.getcwd(), 'models', 'category_model.pkl')
if os.path.exists(model_path):
    print(f"   ✓ Model exists at: {model_path}")
    
    # Load model and check categories
    import pickle
    with open(model_path, 'rb') as f:
        model_data = pickle.load(f)
    
    if 'label_encoder' in model_data:
        le = model_data['label_encoder']
        print(f"   Model knows {len(le.classes_)} categories:")
        for cat in le.classes_:
            print(f"   - {cat}")
else:
    print(f"   ✗ No model found at: {model_path}")

# Check CSV data if available
print("\n4. Checking CSV dataset...")
csv_path = os.path.join(os.getcwd(), 'Preprocessed_personal_finance_transactions.csv')
if os.path.exists(csv_path):
    import pandas as pd
    df = pd.read_csv(csv_path)
    if 'Category' in df.columns:
        unique_cats = df['Category'].unique()
        print(f"   CSV has {len(unique_cats)} unique categories:")
        for cat in sorted(unique_cats):
            print(f"   - {cat}")
        print(f"\n   Category distribution in CSV:")
        print(df['Category'].value_counts())
else:
    print(f"   ✗ CSV not found at: {csv_path}")

conn.close()
