import requests
import time

# Base URL of the Flask application
BASE_URL = 'http://localhost:5000'

def test_dashboard_endpoints():
    """Test all dashboard API endpoints"""
    print("Testing dashboard endpoints...")
    
    # Test dashboard stats endpoint
    print("\n1. Testing /api/dashboard_stats")
    try:
        response = requests.get(f'{BASE_URL}/api/dashboard_stats')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Total Transactions: {data['total_transactions']}")
            print(f"Total Spent: {data['total_spent']}")
            print(f"Categories Count: {data['categories_count']}")
            print(f"Payment Methods Count: {data['payment_methods_count']}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Test monthly spending endpoint
    print("\n2. Testing /api/monthly_spending")
    try:
        response = requests.get(f'{BASE_URL}/api/monthly_spending')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Data points: {len(data['data'])}")
            if data['data']:
                print(f"Sample data: {data['data'][0]}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Test spending by category endpoint
    print("\n3. Testing /api/spending_by_category")
    try:
        response = requests.get(f'{BASE_URL}/api/spending_by_category')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Data points: {len(data['data'])}")
            if data['data']:
                print(f"Sample data: {data['data'][0]}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")

    # Test payment method distribution endpoint
    print("\n4. Testing /api/payment_method_distribution")
    try:
        response = requests.get(f'{BASE_URL}/api/payment_method_distribution')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Data points: {len(data['data'])}")
            if data['data']:
                print(f"Sample data: {data['data'][0]}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")

    # Test merchant type distribution endpoint
    print("\n5. Testing /api/merchant_type_distribution")
    try:
        response = requests.get(f'{BASE_URL}/api/merchant_type_distribution')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Data points: {len(data['data'])}")
            if data['data']:
                print(f"Sample data: {data['data'][0]}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")

    # Test daily spending pattern endpoint
    print("\n6. Testing /api/daily_spending_pattern")
    try:
        response = requests.get(f'{BASE_URL}/api/daily_spending_pattern')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Data points: {len(data['data'])}")
            if data['data']:
                print(f"Sample data: {data['data'][0]}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")

    # Test category-wise monthly spending endpoint
    print("\n7. Testing /api/category_wise_monthly_spending")
    try:
        response = requests.get(f'{BASE_URL}/api/category_wise_monthly_spending')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Data points: {len(data['data'])}")
            if data['data']:
                print(f"Sample data: {data['data'][0]}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == '__main__':
    test_dashboard_endpoints()