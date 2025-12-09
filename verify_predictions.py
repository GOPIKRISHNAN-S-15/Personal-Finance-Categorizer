from app.model_training import Trainer
import pandas as pd

# Load model
t = Trainer()
t.load_model()

print("="*70)
print("VERIFYING PREDICTIONS AGAINST ACTUAL DATASET")
print("="*70)

# Load actual dataset to verify
df = pd.read_csv('Preprocessed_personal_finance_transactions.csv')

# Test with actual examples from the dataset
test_cases = [
    # From dataset - Transport
    {'Description': 'Ola', 'Amount': 4040.88, 'Expected': 'Transport'},
    {'Description': 'Uber', 'Amount': 1439.76, 'Expected': 'Transport'},
    {'Description': 'RedBus', 'Amount': 1840.78, 'Expected': 'Transport'},
    {'Description': 'Lyft', 'Amount': 549.56, 'Expected': 'Transport'},
    {'Description': 'Metro', 'Amount': 4517.86, 'Expected': 'Transport'},
    
    # From dataset - Food
    {'Description': 'KFC', 'Amount': 4625.6, 'Expected': 'Food'},
    {'Description': 'McDonalds', 'Amount': 245.72, 'Expected': 'Food'},
    {'Description': 'Starbucks', 'Amount': 687.04, 'Expected': 'Food'},
    {'Description': 'Dominos', 'Amount': 4724.66, 'Expected': 'Food'},
    {'Description': 'Subway', 'Amount': 4554.3, 'Expected': 'Food'},
    
    # From dataset - Entertainment
    {'Description': 'Netflix', 'Amount': 1595.55, 'Expected': 'Entertainment'},
    {'Description': 'Spotify', 'Amount': 641.39, 'Expected': 'Entertainment'},
    {'Description': 'Amazon Prime', 'Amount': 3327.96, 'Expected': 'Entertainment'},
    {'Description': 'Disney+', 'Amount': 3265.27, 'Expected': 'Entertainment'},
    {'Description': 'YouTube Premium', 'Amount': 3553.59, 'Expected': 'Entertainment'},
    
    # From dataset - Electronics
    {'Description': 'Apple', 'Amount': 3023.68, 'Expected': 'Electronics'},
    {'Description': 'Samsung', 'Amount': 1759.81, 'Expected': 'Electronics'},
    {'Description': 'HP', 'Amount': 2219.4, 'Expected': 'Electronics'},
    {'Description': 'Dell', 'Amount': 3267.14, 'Expected': 'Electronics'},
    {'Description': 'Sony', 'Amount': 3425.18, 'Expected': 'Electronics'},
    
    # From dataset - Grocery
    {'Description': 'Walmart', 'Amount': 1600.39, 'Expected': 'Grocery'},
    {'Description': 'Costco', 'Amount': 1430.5, 'Expected': 'Grocery'},
    {'Description': 'Tesco', 'Amount': 1412.25, 'Expected': 'Grocery'},
    {'Description': 'BigBazaar', 'Amount': 1887.92, 'Expected': 'Grocery'},
    {'Description': 'Target', 'Amount': 1694.57, 'Expected': 'Grocery'},
    
    # From dataset - Clothing
    {'Description': 'Nike', 'Amount': 4195.01, 'Expected': 'Clothing'},
    {'Description': 'Adidas', 'Amount': 3244.15, 'Expected': 'Clothing'},
    {'Description': 'Levis', 'Amount': 2086.4, 'Expected': 'Clothing'},
    {'Description': 'Zara', 'Amount': 2758.86, 'Expected': 'Clothing'},
    {'Description': 'H&M', 'Amount': 3965.6, 'Expected': 'Clothing'},
]

# Predict
results = t.predict_batch(test_cases)

# Verify
correct = 0
total = len(results)

print(f"\n{'Description':<20} {'Amount':>10} {'Expected':<15} {'Predicted':<15} {'Confidence':>10} {'Status'}")
print("-"*90)

for i, r in enumerate(results):
    expected = test_cases[i]['Expected']
    predicted = r['predicted_category']
    status = '✓' if expected == predicted else '✗ WRONG'
    
    if expected == predicted:
        correct += 1
    
    print(f"{r['description']:<20} ${r['amount']:>9.2f} {expected:<15} {predicted:<15} {r['confidence']*100:>9.1f}% {status}")

print("-"*90)
print(f"\nAccuracy: {correct}/{total} = {(correct/total)*100:.1f}%")
print("="*70)
