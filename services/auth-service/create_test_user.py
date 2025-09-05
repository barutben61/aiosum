import requests
import json

# Register user
register_data = {
    "username": "demo",
    "email": "demo@eyayos.com", 
    "password": "demo123",
    "full_name": "Demo User"
}

try:
    # Register
    response = requests.post("http://localhost:8000/api/v1/auth/register", json=register_data)
    print(f"Register response: {response.status_code}")
    print(f"Register data: {response.text}")
    
    # Login test
    login_data = {
        "username": "demo",
        "password": "demo123"
    }
    
    response = requests.post("http://localhost:8000/api/v1/auth/login", 
                           data=login_data,
                           headers={"Content-Type": "application/x-www-form-urlencoded"})
    print(f"Login response: {response.status_code}")
    print(f"Login data: {response.text}")
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"✅ Login successful! Token: {token[:50]}...")
    else:
        print("❌ Login failed!")
        
except Exception as e:
    print(f"Error: {e}")
