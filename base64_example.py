#!/usr/bin/env python3
"""
Example demonstrating how to use the Medical OCR API with base64 image input.

This example shows how to:
1. Convert an image file to base64
2. Send the base64 image to the API
3. Handle the response

API Endpoint: https://l0i2widbj1.execute-api.us-east-1.amazonaws.com/prod/process-image
Input Format: {"image": "base64_encoded_image_string"}
"""

import json
import base64
import requests
import os
from pathlib import Path

def encode_image_to_base64(image_path):
    """
    Convert an image file to base64 string.
    
    Args:
        image_path (str): Path to the image file
        
    Returns:
        str: Base64 encoded image string
    """
    try:
        with open(image_path, 'rb') as image_file:
            image_data = image_file.read()
            base64_string = base64.b64encode(image_data).decode('utf-8')
            return base64_string
    except Exception as e:
        print(f"Error encoding image: {str(e)}")
        return None

def process_image_with_base64(image_path, api_endpoint):
    """
    Process an image using the Medical OCR API with base64 input.
    
    Args:
        image_path (str): Path to the image file
        api_endpoint (str): API endpoint URL
        
    Returns:
        dict: API response data
    """
    print(f"Processing image: {image_path}")
    
    # Step 1: Convert image to base64
    print("Converting image to base64...")
    base64_image = encode_image_to_base64(image_path)
    
    if not base64_image:
        return {"error": "Failed to encode image to base64"}
    
    print(f"Image encoded successfully. Base64 length: {len(base64_image)} characters")
    
    # Step 2: Prepare the API request
    payload = {
        "image": base64_image
    }
    
    headers = {
        'Content-Type': 'application/json'
    }
    
    # Step 3: Send request to API
    print("Sending request to API...")
    try:
        response = requests.post(
            api_endpoint,
            json=payload,
            headers=headers,
            timeout=60
        )
        
        print(f"Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get('success'):
                data = result.get('data', {})
                print("✅ SUCCESS!")
                print(f"Patient Name: {data.get('name', 'N/A')}")
                print(f"Report Date: {data.get('date', 'N/A')}")
                print(f"Report Type: {data.get('name_of_imaging', 'N/A')}")
                
                # Check if it's a lab results report
                if 'Results' in data:
                    print(f"Lab Results: {len(data['Results'])} tests found")
                    for test_name, test_data in data['Results'].items():
                        print(f"  - {test_name}: {test_data.get('value', 'N/A')} {test_data.get('units', '')}")
                        print(f"    Reference Range: {test_data.get('reference_range', 'N/A')}")
                        print(f"    Normal: {test_data.get('isNormal', 'N/A')}")
                
                # Check if it's an imaging report
                elif 'conclusion' in data:
                    print(f"Conclusion: {data.get('conclusion', 'N/A')}")
                
                return result
            else:
                print(f"❌ FAILED: {result.get('error', 'Unknown error')}")
                return result
        else:
            print(f"❌ ERROR: {response.text}")
            return {"error": f"HTTP {response.status_code}: {response.text}"}
            
    except requests.exceptions.Timeout:
        print("❌ ERROR: Request timed out")
        return {"error": "Request timed out"}
    except requests.exceptions.RequestException as e:
        print(f"❌ ERROR: Request failed: {str(e)}")
        return {"error": f"Request failed: {str(e)}"}
    except Exception as e:
        print(f"❌ ERROR: Unexpected error: {str(e)}")
        return {"error": f"Unexpected error: {str(e)}"}

def main():
    """Main function to demonstrate base64 image processing."""
    
    # API endpoint
    API_ENDPOINT = "https://l0i2widbj1.execute-api.us-east-1.amazonaws.com/prod/process-image"
    
    print("Medical OCR API - Base64 Image Input Example")
    print("=" * 50)
    
    # Example 1: Process a local image file
    print("\n1. Processing Local Image File")
    print("-" * 30)
    
    # You can replace this with your actual image path
    image_path = "sample_medical_report.jpg"  # Replace with your image file
    
    if os.path.exists(image_path):
        result = process_image_with_base64(image_path, API_ENDPOINT)
        print(f"\nResult: {json.dumps(result, indent=2)}")
    else:
        print(f"Image file '{image_path}' not found.")
        print("Please place a medical report image in the current directory and update the 'image_path' variable.")
    
    # Example 2: Show how to create base64 from any image
    print("\n2. Base64 Encoding Example")
    print("-" * 30)
    
    # This shows how you would encode any image file
    example_code = '''
# To encode any image file to base64:
import base64

def encode_image(image_path):
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')

# Usage:
base64_image = encode_image('your_image.jpg')

# Send to API:
payload = {"image": base64_image}
response = requests.post(API_ENDPOINT, json=payload)
'''
    
    print("Example code for encoding images:")
    print(example_code)
    
    # Example 3: API Request Format
    print("\n3. API Request Format")
    print("-" * 30)
    
    request_format = {
        "image": "base64_encoded_image_string_here"
    }
    
    print("Expected request format:")
    print(json.dumps(request_format, indent=2))
    
    print("\n" + "=" * 50)
    print("Example completed!")

if __name__ == "__main__":
    main()



