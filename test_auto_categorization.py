import requests
import time

# Base URL of the Flask application
BASE_URL = 'http://localhost:5000'

def test_auto_categorization():
    """Test automatic categorization of data without categories"""
    print("Testing automatic categorization...")
    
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
    
    # Check initial dashboard stats
    print("\n2. Checking initial dashboard stats")
    try:
        response = requests.get(f'{BASE_URL}/api/dashboard_stats')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Total Transactions: {data['total_transactions']}")
            print(f"Total Spent: {data['total_spent']}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Upload CSV file without categories
    print("\n3. Uploading CSV file without categories")
    try:
        with open('test_no_categories.csv', 'rb') as f:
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
    
    # Check dashboard stats after upload
    print("\n4. Checking dashboard stats after upload")
    try:
        response = requests.get(f'{BASE_URL}/api/dashboard_stats')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Total Transactions: {data['total_transactions']}")
            print(f"Total Spent: {data['total_spent']}")
            print(f"Categories Count: {data['categories_count']}")
            print(f"Payment Methods Count: {data['payment_methods_count']}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Check spending by category
    print("\n5. Checking spending by category")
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
    test_auto_categorization()