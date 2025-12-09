"""
Script to retrain the model using the preprocessed CSV data.
This will create a new model trained on the actual transaction data.
"""
import logging
import pandas as pd
from app.model_training import Trainer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Load the preprocessed data and train the model."""
    try:
        # Load the preprocessed CSV
        csv_path = 'Preprocessed_personal_finance_transactions.csv'
        logger.info(f'Loading data from {csv_path}...')
        
        df = pd.read_csv(csv_path)
        logger.info(f'Loaded {len(df)} transactions')
        logger.info(f'Columns: {list(df.columns)}')
        
        # Display data info
        logger.info(f'\nCategories found: {sorted(df["Category"].unique())}')
        logger.info(f'\nCategory distribution:\n{df["Category"].value_counts()}')
        
        # Prepare data for training
        # Rename Category to Label for consistency
        df['Label'] = df['Category']
        
        # Create trainer and train
        trainer = Trainer()
        logger.info('\nStarting model training...')
        
        model = trainer.train_from_dataframe(df)
        
        logger.info('\n✓ Model training completed successfully!')
        logger.info('The model is now trained on the real preprocessed data.')
        logger.info('You can now make predictions using this model.')
        
        # Test a few predictions
        logger.info('\n--- Testing Predictions ---')
        test_cases = [
            {'Description': 'Netflix subscription', 'Amount': 1500},
            {'Description': 'Apple iPhone purchase', 'Amount': 3000},
            {'Description': 'Walmart groceries shopping', 'Amount': 2000},
            {'Description': 'Uber ride downtown', 'Amount': 1800},
            {'Description': 'Nike running shoes', 'Amount': 2500},
            {'Description': 'KFC chicken meal', 'Amount': 500}
        ]
        
        results = trainer.predict_batch(test_cases)
        
        for result in results:
            logger.info(f"\nInput: {result['description']} (${result['amount']})")
            logger.info(f"Predicted: {result['predicted_category']} (confidence: {result['confidence']:.2%})")
            top_3_str = ', '.join([f"{c['category']}({c['probability']:.2%})" for c in result['top_categories']])
            logger.info(f"Top 3: {top_3_str}")
        
    except Exception as e:
        logger.error(f'Error during training: {str(e)}', exc_info=True)
        raise

if __name__ == '__main__':
    main()
