import requests

url = 'http://localhost:5000/api/upload_csv'
files = {'file': open('dummy_data.csv', 'rb')}

try:
    response = requests.post(url, files=files)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
