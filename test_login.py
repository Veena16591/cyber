#!/usr/bin/env python
from app import app, hash_password

# Test the login endpoint
test_client = app.test_client()

# Test 1: Admin Login with correct credentials
print("Testing admin login with admin@cybercrime.gov / Admin@123...")
response = test_client.post('/admin/login', data={
    'email': 'admin@cybercrime.gov',
    'password': 'Admin@123'
}, follow_redirects=False)

print(f"Status code: {response.status_code}")
if response.status_code == 302:  # Redirect to dashboard
    print("✓ Login successful! Redirected to:", response.location)
else:
    print("✗ Login failed. Response status:", response.status_code)

# Check session
with app.test_client() as client:
    response = client.post('/admin/login', data={
        'email': 'admin@cybercrime.gov',
        'password': 'Admin@123'
    })
    print(f"\nLogin response cookies: {response.cookies}")
