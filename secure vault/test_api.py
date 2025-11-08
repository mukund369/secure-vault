import requests
import json
import sys

SERVER_URL = "http://127.0.0.1:5000"

def test_login(username="admin", password="password"):
    print("Testing login API...")
    response = requests.post(
        f"{SERVER_URL}/api/login",
        json={"username": username, "password": password}
    )
    print(f"Status code: {response.status_code}")
    print(f"Response: {response.text}")
    
    try:
        data = response.json()
        print(f"JSON data: {json.dumps(data, indent=2)}")
        return data
    except json.JSONDecodeError:
        print("Response is not valid JSON")
        return None

def test_verify_otp(username, otp_code):
    print(f"Testing verify OTP API with code: {otp_code}...")
    response = requests.post(
        f"{SERVER_URL}/api/verify-otp",
        json={"username": username, "otp_code": otp_code}
    )
    print(f"Status code: {response.status_code}")
    print(f"Response: {response.text}")
    
    try:
        data = response.json()
        print(f"JSON data: {json.dumps(data, indent=2)}")
        return data
    except json.JSONDecodeError:
        print("Response is not valid JSON")
        return None

def test_get_files(token):
    print("Testing get files API...")
    response = requests.get(
        f"{SERVER_URL}/api/files",
        headers={"Authorization": f"Bearer {token}"}
    )
    print(f"Status code: {response.status_code}")
    print(f"Response: {response.text}")
    
    try:
        data = response.json()
        print(f"JSON data: {json.dumps(data, indent=2)}")
        return data
    except json.JSONDecodeError:
        print("Response is not valid JSON")
        return None

def main():
    if len(sys.argv) > 2:
        username = sys.argv[1]
        password = sys.argv[2]
    else:
        username = input("Enter username: ")
        password = input("Enter password: ")
    
    login_result = test_login(username, password)
    
    if login_result and login_result.get("requires_otp"):
        otp_code = input("Enter OTP code: ")
        verify_result = test_verify_otp(username, otp_code)
        
        if verify_result and verify_result.get("status") == "success":
            token = verify_result.get("token")
            test_get_files(token)
    elif login_result and login_result.get("requires_setup_otp"):
        print("OTP setup required. Please set up OTP using the QR code or secret key.")
        print(f"OTP Secret: {login_result.get('otp_secret')}")
        otp_code = input("Enter OTP code after setup: ")
        verify_result = test_verify_otp(username, otp_code)
        
        if verify_result and verify_result.get("status") == "success":
            token = verify_result.get("token")
            test_get_files(token)

if __name__ == "__main__":
    main() 