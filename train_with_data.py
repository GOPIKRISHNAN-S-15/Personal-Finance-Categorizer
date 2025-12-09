"""
Script to train the finance categorization model with proper dataset
"""
import pandas as pd
from app.model_training import Trainer

def train_model_with_dataset():
    print("=" * 60)
    print("Training Finance Categorization Model")
    print("=" * 60)
    
    # Load the training data from database
    print("\n1. Loading training data from database...")
    import sqlite3
    conn = sqlite3.connect('data/app_data.db')
    df = pd.read_sql_query('SELECT description, amount, category FROM transactions', conn)
    conn.close()
    
    # Rename columns to match expected format
    df.columns = ['Description', 'Amount', 'Label']
    
    print(f"   Loaded {len(df)} training samples")
    print(f"   Categories: {sorted(df['Label'].unique().tolist())}")
    print(f"\n   Distribution:")
    for label, count in df['Label'].value_counts().items():
        print(f"   - {label}: {count} samples")
    
    # Initialize trainer
    print("\n2. Initializing trainer...")
    trainer = Trainer()
    
    # Train the model
    print("\n3. Training model...")
    model = trainer.train_from_dataframe(df)
    
    print("\n4. Testing predictions with real brand names...")
    test_cases = [
        # Transport brands
        {'Description': 'Ola', 'Amount': 150.0},
        {'Description': 'Uber', 'Amount': 200.0},
        {'Description': 'RedBus', 'Amount': 500.0},
        {'Description': 'Lyft', 'Amount': 180.0},
        {'Description': 'Metro', 'Amount': 50.0},
        # Food brands
        {'Description': 'KFC', 'Amount': 300.0},
        {'Description': 'McDonalds', 'Amount': 150.0},
        {'Description': 'Starbucks', 'Amount': 50.0},
        # Electronics
        {'Description': 'Apple', 'Amount': 3000.0},
        {'Description': 'Samsung', 'Amount': 1500.0},
        # Entertainment
        {'Description': 'Netflix', 'Amount': 15.99},
        {'Description': 'Spotify', 'Amount': 9.99},
        # Grocery
        {'Description': 'Walmart', 'Amount': 85.0},
        {'Description': 'Costco', 'Amount': 200.0},
        # Clothing
        {'Description': 'Nike', 'Amount': 120.0},
        {'Description': 'Adidas', 'Amount': 150.0},
    ]
    
    results = trainer.predict_batch(test_cases)
    
    print("\n   Test Results:")
    print("-" * 60)
    for i, result in enumerate(results, 1):
        print(f"   {i}. {result['description'][:35]:35} ${result['amount']:8.2f}")
        print(f"      → {result['predicted_category']:15} (Confidence: {result['confidence']*100:5.1f}%)")
        print()
    
    print("=" * 60)
    print("Training Complete! Model saved successfully.")
    print("=" * 60)

if __name__ == '__main__':
    train_model_with_dataset()
