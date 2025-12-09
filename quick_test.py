from app.model_training import Trainer

t = Trainer()
t.load_model()

print("Model Categories:", list(t.label_decoder.values()))
print("\n" + "="*60)
print("Testing Predictions:")
print("="*60)

test_cases = [
    {'Description': 'Ola', 'Amount': 150},
    {'Description': 'Netflix', 'Amount': 16},
    {'Description': 'Nike', 'Amount': 120},
    {'Description': 'Starbucks', 'Amount': 50},
    {'Description': 'Samsung', 'Amount': 1500}
]

results = t.predict_batch(test_cases)

for r in results:
    print(f"{r['description']:20} → {r['predicted_category']:15} ({r['confidence']*100:5.1f}%)")
