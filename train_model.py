import pandas as pd
from app.model_training import Trainer
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_and_preprocess_data(filepath):
    """Load and preprocess the transaction data."""
    try:
        # Load the dataset
        df = pd.read_csv(filepath)
        logger.info(f"Loaded dataset with {len(df)} rows")
        
        # Basic preprocessing - adjust based on your actual data
        # Assuming the CSV has 'Description' and 'Category' columns
        df = df[['Description', 'Category', 'Amount']].dropna()
        df = df.rename(columns={'Category': 'Label'})
        
        logger.info(f"Preprocessed data. Unique categories: {df['Label'].unique()}")
        return df
    
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        raise

def train_and_save_model():
    """Train the model and save it."""
    try:
        # Initialize trainer
        trainer = Trainer()
        
        # Load and preprocess data
        df = load_and_preprocess_data('Preprocessed_personal_finance_transactions.csv')
        
        # Train the model
        logger.info("Starting model training...")
        trainer.train_from_dataframe(df)
        logger.info("Model training completed successfully!")
        
        # Test prediction
        test_pred = trainer.predict_batch([
            {'Description': 'Starbucks coffee', 'Amount': 4.50},
            {'Description': 'Walmart groceries', 'Amount': 125.75},
            {'Description': 'Monthly rent', 'Amount': 1200.00}
        ])
        
        logger.info("Test predictions:")
        for pred in test_pred:
            logger.info(f"{pred}")
            
    except Exception as e:
        logger.error(f"Error in model training: {e}")
        raise

if __name__ == "__main__":
    train_and_save_model()
