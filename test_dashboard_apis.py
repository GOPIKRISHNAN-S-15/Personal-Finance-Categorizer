#!/usr/bin/env python3
"""Test script to login and verify dashboard data"""
import requests
import json

BASE_URL = "http://localhost:5000"

# Create a session to maintain cookies
session = requests.Session()

print("=" * 80)
print("DASHBOARD VERIFICATION TEST")
print("=" * 80)

# Try to login with the first user
login_data = {
    'username': 'gopi15062006@gmail.com',
    'password': 'gsgsd'
}

print("\n1️⃣ Testing login...")
try:
    response = session.post(f"{BASE_URL}/login", data=login_data)
    if response.status_code == 200 or 'dashboard' in response.text.lower():
        print("✅ Login successful (redirected)")
    else:
        print(f"⚠️  Login response: {response.status_code}")
except Exception as e:
    print(f"❌ Login failed: {e}")

# Test API endpoints
endpoints = [
    '/api/dashboard_stats',
    '/api/monthly_spending',
    '/api/spending_by_category',
    '/api/category_wise_monthly_spending'
]

print("\n2️⃣ Testing dashboard API endpoints...")
for endpoint in endpoints:
    try:
        response = session.get(f"{BASE_URL}{endpoint}")
        data = response.json()
        
        if isinstance(data, list):
            print(f"\n✅ {endpoint}:")
            if endpoint == '/api/spending_by_category':
                print(f"   Found {len(data)} categories:")
                for item in data:
                    print(f"   - {item.get('category')}: {item.get('total_amount', 'N/A')}")
            elif endpoint == '/api/monthly_spending':
                print(f"   Found {len(data)} months")
                for item in data[:3]:
                    print(f"   - {item.get('month')}: {item.get('total_amount')}")
            elif endpoint == '/api/category_wise_monthly_spending':
                # Count unique combinations
                categories = set()
                for item in data:
                    categories.add(item.get('category'))
                print(f"   Found {len(data)} entries across {len(categories)} categories")
                for item in data[:3]:
                    print(f"   - {item.get('category')} ({item.get('month')}): {item.get('total_amount')}")
            else:
                print(f"   Response: {json.dumps(data, indent=2)[:200]}")
        else:
            print(f"\n✅ {endpoint}:")
            print(f"   Response: {json.dumps(data, indent=2)[:300]}")
    except Exception as e:
        print(f"\n❌ {endpoint}: {e}")

print("\n" + "=" * 80)
print("✅ DASHBOARD VERIFICATION COMPLETE")
print("=" * 80)
