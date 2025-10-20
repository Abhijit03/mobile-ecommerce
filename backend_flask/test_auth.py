import requests
import json

BASE_URL = "http://localhost:5000/api/auth"

def test_connection():
    """Test if the auth endpoint is accessible"""
    try:
        response = requests.get(f"{BASE_URL}/test")
        print(f"Connection test: {response.status_code} - {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Connection failed: {e}")
        return False

def test_register():
    """Test user registration"""
    test_user = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "password123"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/register",
            json=test_user,
            headers={'Content-Type': 'application/json'}
        )
        print(f"Register test: {response.status_code}")
        print(f"Response: {response.text}")
        return response.status_code == 201
    except Exception as e:
        print(f"Register test failed: {e}")
        return False

def test_login():
    """Test user login"""
    credentials = {
        "email": "test@example.com",
        "password": "password123"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/login",
            json=credentials,
            headers={'Content-Type': 'application/json'}
        )
        print(f"Login test: {response.status_code}")
        print(f"Response: {response.text}")
        return response.status_code == 200
    except Exception as e:
        print(f"Login test failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing Auth Endpoints...")
    print("=" * 50)
    
    # Test connection
    if test_connection():
        print("✓ Connection test passed")
    else:
        print("✗ Connection test failed")
    
    print("\n" + "=" * 50)
    
    # Test registration
    if test_register():
        print("✓ Register test passed")
    else:
        print("✗ Register test failed")
    
    print("\n" + "=" * 50)
    
    # Test login
    if test_login():
        print("✓ Login test passed")
    else:
        print("✗ Login test failed")