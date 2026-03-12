import httpx
import json

url = 'http://127.0.0.1:8000/api/v1/auth/register'
payload = {
    "email": "testuser@example.com",
    "username": "testuser",
    "password": "TestPass123",
    "full_name": "Test User"
}
with httpx.Client() as client:
    r = client.post(url, json=payload)
    print('status', r.status_code)
    try:
        print(r.json())
    except Exception:
        print(r.text)
