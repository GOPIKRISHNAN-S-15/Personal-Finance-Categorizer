"""
Test script to verify the prediction functionality
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app.model_training import Trainer
from app.database import add_transaction, add_prediction, get_recent_predictions

def test_prediction():
    print("=" * 60)
    print("Testing Prediction Functionality")
    print("=" * 60)
    
    # Initialize trainer
    print("\n1. Initializing Trainer...")
    trainer = Trainer()
    
    # Ensure model is trained
    print("\n2. Loading/Training Model...")
    model = trainer.ensure_trained()
    if model:
        print("   ✓ Model loaded successfully!")
    else:
        print("   ✗ Failed to load model")
        return
    
    # Test predictions
    print("\n3. Testing Predictions...")
    test_data = [
        {'Description': 'Coffee at Starbucks', 'Amount': 5.50},
        {'Description': 'Monthly salary', 'Amount': 3000.00},
        {'Description': 'Walmart groceries', 'Amount': 85.30},
        {'Description': 'Apartment rent payment', 'Amount': 1200.00},
        {'Description': 'Uber to office', 'Amount': 15.00},
    ]
    
    for i, record in enumerate(test_data, 1):
        print(f"\n   Test {i}: {record['Description']} - ${record['Amount']}")
        
        # Make prediction
        results = trainer.predict_batch([record])
        
        if results and len(results) > 0:
            result = results[0]
            print(f"   → Category: {result['predicted_category']}")
            print(f"   → Confidence: {result['confidence']*100:.2f}%")
            
            # Save to database
            try:
                # Add transaction
                transaction_id = add_transaction(
                    description=record['Description'],
                    amount=record['Amount'],
                    category=result['predicted_category']
                )
                print(f"   → Saved transaction ID: {transaction_id}")
                
                # Add prediction
                prediction_id = add_prediction(
                    transaction_id=transaction_id,
                    predicted_label=result['predicted_category'],
                    probability=result['confidence'],
                    top_categories=result.get('top_categories', [])
                )
                print(f"   → Saved prediction ID: {prediction_id}")
                
            except Exception as e:
                print(f"   ✗ Database error: {str(e)}")
        else:
            print("   ✗ No prediction returned")
    
    # Display recent predictions from database
    print("\n4. Recent Predictions from Database:")
    print("-" * 60)
    recent = get_recent_predictions(5)
    if recent:
        for pred in recent:
            print(f"   • {pred['description'][:30]:30} | ${pred['amount']:8.2f} | {pred['predicted_label']:12} | {pred['probability']*100:5.1f}%")
    else:
        print("   No predictions found in database")
    
    print("\n" + "=" * 60)
    print("Test Complete!")
    print("=" * 60)

if __name__ == '__main__':
    test_prediction()
