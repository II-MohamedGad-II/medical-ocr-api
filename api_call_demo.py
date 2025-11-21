#!/usr/bin/env python3
"""
Simple demonstration of the exact API call format
"""

import base64
import json
import requests

# Convert image to base64
with open("4657f31405d0e402cdb2f182eeea04f9.jpg", 'rb') as f:
    base64_image = base64.b64encode(f.read()).decode('utf-8')

# API endpoint
API_ENDPOINT = "https://l0i2widbj1.execute-api.us-east-1.amazonaws.com/prod/process-image"

# Exact API call format
payload = {"image": base64_image}

print("EXACT API CALL FORMAT:")
print("=" * 30)
print(f"URL: {API_ENDPOINT}")
print(f"Method: POST")
print(f"Headers: {{'Content-Type': 'application/json'}}")
print(f"Payload: {{'image': '[BASE64_DATA]'}}")
print(f"Base64 Length: {len(base64_image)} characters")

print(f"\nEXAMPLE CODE:")
print("-" * 15)
print("import requests")
print("import base64")
print()
print("# Convert your image to base64")
print("with open('your_image.jpg', 'rb') as f:")
print("    base64_image = base64.b64encode(f.read()).decode('utf-8')")
print()
print("# Send to API")
print("payload = {'image': base64_image}")
print("response = requests.post(")
print("    'https://l0i2widbj1.execute-api.us-east-1.amazonaws.com/prod/process-image',")
print("    json=payload,")
print("    headers={'Content-Type': 'application/json'}")
print(")")
print()
print("# Process response")
print("result = response.json()")
print("if result['success']:")
print("    data = result['data']")
print("    print(f'Patient: {data[\"name\"]}')")
print("    print(f'Report Type: {data[\"name_of_imaging\"]}')")

print(f"\nBASE64 PREVIEW (first 100 chars):")
print("-" * 35)
print(base64_image[:100] + "...")



