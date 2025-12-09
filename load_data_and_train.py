#!/usr/bin/env python3
"""
Load data from personal_finance_transactions_5000_INR.csv into the database
and train the ML model for proper categorization.
"""
import os
import sys
import pandas as pd
import logging
from app.database import init_db, get_conn
from app.model_training import Trainer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    logger.info("="*80)
    logger.info("LOADING DATA AND TRAINING MODEL")
    logger.info("="*80)
    
    # Initialize database
    logger.info("🔧 Initializing database...")
    init_db()
    logger.info("✅ Database initialized")
    
    # Load the dataset
    csv_path = os.path.join(os.getcwd(), 'personal_finance_transactions_5000_INR.csv')
    if not os.path.exists(csv_path):
        logger.error(f"❌ CSV not found: {csv_path}")
        return False
    
    logger.info(f"📂 Loading dataset from {csv_path}...")
    try:
        df = pd.read_csv(csv_path)
        logger.info(f"✅ Loaded {len(df)} transactions")
        logger.info(f"📊 Columns: {df.columns.tolist()}")
        logger.info(f"📊 Categories: {df['Category'].nunique()} unique")
        logger.info(f"📊 Category counts:\n{df['Category'].value_counts()}")
    except Exception as e:
        logger.error(f"❌ Error loading CSV: {e}")
        return False
    
    # Train the model
    logger.info("🤖 Training ML model...")
    try:
        trainer = Trainer()
        model = trainer.train_from_dataframe(df)
        if model is None:
            logger.error("❌ Model training failed")
            return False
        logger.info("✅ Model training complete")
        logger.info(f"✅ Trained on categories: {list(trainer.label_mappings.values())}")
    except Exception as e:
        logger.error(f"❌ Error training model: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Load data into database
    logger.info("💾 Loading data into database...")
    try:
        conn = get_conn()
        cursor = conn.cursor()
        
        # Clear existing data
        cursor.execute('DELETE FROM transactions')
        cursor.execute('DELETE FROM predictions')
        
        # Prepare data for insertion
        rows = []
        for idx, row in df.iterrows():
            rows.append((
                row.get('Date'),
                row.get('Description', ''),
                float(row.get('Amount', 0)),
                row.get('Category', 'Unknown'),  # Use the provided category
                row.get('PaymentMethod'),
                row.get('MerchantType'),
                row.get('Month'),
            ))
        
        # Insert all rows
        cursor.executemany('''
            INSERT INTO transactions (date, description, amount, category, payment_method, merchant_type, month)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', rows)
        
        conn.commit()
        conn.close()
        
        logger.info(f"✅ Loaded {len(rows)} transactions into database")
        
        # Verify data
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM transactions')
        count = cursor.fetchone()[0]
        cursor.execute('SELECT COUNT(DISTINCT category) FROM transactions')
        cat_count = cursor.fetchone()[0]
        cursor.execute('SELECT category, COUNT(*) FROM transactions GROUP BY category ORDER BY COUNT(*) DESC')
        categories = cursor.fetchall()
        conn.close()
        
        logger.info(f"✅ Database verification:")
        logger.info(f"   - Total transactions: {count}")
        logger.info(f"   - Unique categories: {cat_count}")
        logger.info(f"   - Categories:")
        for cat, cat_cnt in categories:
            logger.info(f"      • {cat}: {cat_cnt} transactions")
        
    except Exception as e:
        logger.error(f"❌ Error loading data: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    logger.info("="*80)
    logger.info("✅ DATA LOADING AND TRAINING COMPLETE")
    logger.info("="*80)
    logger.info("📊 You can now access the dashboard at: http://localhost:5000/dashboard")
    logger.info("📊 The charts should display all 6 categories with proper data")
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
