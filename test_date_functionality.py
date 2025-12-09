import requests
import time

# Base URL of the Flask application
BASE_URL = 'http://localhost:5000'

def test_date_functionality():
    """Test that the dashboard uses dates from the dataset"""
    print("Testing date functionality...")
    
    # Check monthly spending data
    print("\n1. Checking monthly spending data")
    try:
        response = requests.get(f'{BASE_URL}/api/monthly_spending')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Data points: {len(data['data'])}")
            if data['data']:
                print("Monthly spending data:")
                for item in data['data'][:5]:  # Show first 5 items
                    print(f"  {item['month']}: {item['total_amount']}")
            else:
                print("No data found")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")
    
    # Check daily spending pattern
    print("\n2. Checking daily spending pattern")
    try:
        response = requests.get(f'{BASE_URL}/api/daily_spending_pattern')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Data points: {len(data['data'])}")
            if data['data']:
                print("Daily spending data (first 5 items):")
                for item in data['data'][:5]:  # Show first 5 items
                    print(f"  {item['date']}: {item['total_amount']}")
            else:
                print("No data found")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")

    # Check category-wise monthly spending
    print("\n3. Checking category-wise monthly spending")
    try:
        response = requests.get(f'{BASE_URL}/api/category_wise_monthly_spending')
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data['success']}")
            print(f"Data points: {len(data['data'])}")
            if data['data']:
                print("Category-wise monthly spending (first 5 items):")
                for item in data['data'][:5]:  # Show first 5 items
                    print(f"  {item['month']} - {item['category']}: {item['total_amount']}")
            else:
                print("No data found")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == '__main__':
    test_date_functionality()