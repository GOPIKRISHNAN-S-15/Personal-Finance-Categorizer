import requests
import time

# Base URL of the Flask application
BASE_URL = 'http://localhost:5000'

def test_mixed_categorization():
    """Test automatic categorization with mixed pre-categorized and uncategorized data"""
    print("Testing mixed categorization...")
    
    # First, clear all existing data
    print("\n1. Clearing existing data")
    try:
        response = requests.post(f'{BASE_URL}/api/clear_data')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Message: {data['message']}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Upload CSV file with mixed categories
    print("\n2. Uploading CSV file with mixed categories")
    try:
        with open('test_mixed_categories.csv', 'rb') as f:
            files = {'file': f}
            response = requests.post(f'{BASE_URL}/api/upload_csv', files=files)
            print(f"Status Code: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Success: {data['success']}")
                print(f"Message: {data['message']}")
                print(f"Processed Count: {data['processed_count']}")
            else:
                print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Check spending by category
    print("\n3. Checking spending by category")
    try:
        response = requests.get(f'{BASE_URL}/api/spending_by_category')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print("Categories and spending amounts:")
                for item in data['data']:
                    print(f"  {item['category']}: {item['total_amount']}")
            else:
                print(f"Error: {data}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == '__main__':
    test_mixed_categorization()