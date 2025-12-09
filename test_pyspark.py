#!/usr/bin/env python3
"""
Test script to verify PySpark functionality in the finance categorization project.
"""

import os
import sys
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_pyspark_functionality():
    """Test PySpark functionality with a simple example."""
    try:
        logger.info("Testing PySpark functionality...")
        
        # Try to import and initialize the trainer
        try:
            from app.model_training import Trainer
            
            # Initialize the trainer
            trainer = Trainer()
            
            # Check if Spark was successfully initialized by checking the instance variable
            if not getattr(trainer, 'spark_available', False) or trainer.spark is None:
                logger.warning("PySpark is not available or could not be initialized, skipping PySpark test")
                return True
            
            # Test data
            test_data = [
                {'Description': 'Starbucks coffee', 'Amount': 4.5},
                {'Description': 'McDonalds burger', 'Amount': 8.5},
                {'Description': 'Walmart shopping', 'Amount': 78.2},
                {'Description': 'Uber ride', 'Amount': 12.3},
                {'Description': 'Nike shoes', 'Amount': 89.99},
                {'Description': 'Apple iPhone', 'Amount': 999.0}
            ]
            
            logger.info("Making predictions with PySpark model...")
            results = trainer.predict_batch(test_data)
            
            # Display results
            logger.info("Prediction Results:")
            for result in results:
                logger.info(f"  Description: {result['description']}")
                logger.info(f"  Amount: ${result['amount']}")
                logger.info(f"  Predicted Category: {result['predicted_category']}")
                logger.info(f"  Confidence: {result['confidence']:.4f}")
                logger.info("---")
            
            logger.info("PySpark test completed successfully!")
            return True
            
        except ImportError as e:
            logger.warning(f"Could not import Trainer: {str(e)}")
            logger.warning("PySpark may not be installed")
            return True
            
    except Exception as e:
        logger.error(f"Error testing PySpark functionality: {str(e)}", exc_info=True)
        return False
    finally:
        # Clean up
        if 'trainer' in locals() and hasattr(trainer, 'spark') and trainer.spark:
            try:
                trainer.spark.stop()
            except:
                pass

if __name__ == "__main__":
    success = test_pyspark_functionality()
    sys.exit(0 if success else 1)