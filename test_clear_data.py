import requests
import time

# Base URL of the Flask application
BASE_URL = 'http://localhost:5000'

def test_clear_data():
    """Test the clear data functionality"""
    print("Testing clear data functionality...")
    
    # First, check the current dashboard stats
    print("\n1. Checking current dashboard stats")
    try:
        response = requests.get(f'{BASE_URL}/api/dashboard_stats')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Total Transactions: {data['total_transactions']}")
            print(f"Total Spent: {data['total_spent']}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Clear all data
    print("\n2. Clearing all data")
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
    
    # Check dashboard stats after clearing
    print("\n3. Checking dashboard stats after clearing")
    try:
        response = requests.get(f'{BASE_URL}/api/dashboard_stats')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Total Transactions: {data['total_transactions']}")
            print(f"Total Spent: {data['total_spent']}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == '__main__':
    test_clear_data()