import requests
import time

# Wait a moment for the server to fully start
time.sleep(2)

# Create a session to maintain cookies
session = requests.Session()

# First, let's login to get a session
login_url = 'http://localhost:5000/login'
login_data = {
    'username': 'testuser',
    'password': 'testpass'
}

try:
    # Login (this will create the user if it doesn't exist)
    login_response = session.post(login_url, data=login_data)
    print(f"Login Status Code: {login_response.status_code}")
    
    # Now test the CSV upload functionality
    upload_url = 'http://localhost:5000/api/upload_csv'
    
    # Try to upload the CSV file
    with open('Preprocessed_personal_finance_transactions.csv', 'rb') as f:
        files = {'file': f}
        response = session.post(upload_url, files=files)
        
    print(f"Upload Status Code: {response.status_code}")
    try:
        print(f"Response: {response.json()}")
    except:
        print(f"Response text: {response.text}")
        
except Exception as e:
    print(f"Error during test: {e}")