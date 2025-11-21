#!/usr/bin/env python3
"""
Quick test to see the exact API response format
"""

import base64
import json
import requests

# Convert image to base64
with open("4657f31405d0e402cdb2f182eeea04f9.jpg", 'rb') as f:
    base64_image = base64.b64encode(f.read()).decode('utf-8')

# API call
payload = {"image": base64_image}
response = requests.post(
    "https://l0i2widbj1.execute-api.us-east-1.amazonaws.com/prod/process-image",
    json=payload,
    headers={'Content-Type': 'application/json'}
)

print("STATUS CODE:", response.status_code)
print("RESPONSE:")
print(response.text)

