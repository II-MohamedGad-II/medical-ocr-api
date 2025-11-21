#!/usr/bin/env python3
"""
Convert the medical image to base64 and test with the deployed API
"""

import base64
import json
import requests

def convert_image_to_base64(image_path):
    """Convert image file to base64 string"""
    try:
        with open(image_path, 'rb') as image_file:
            image_data = image_file.read()
            base64_string = base64.b64encode(image_data).decode('utf-8')
            return base64_string
    except Exception as e:
        print(f"Error converting image: {str(e)}")
        return None

def test_api_with_image(base64_image, api_endpoint):
    """Test the API with the base64 image"""
    
    payload = {
        "image": base64_image
    }
    
    headers = {
        'Content-Type': 'application/json'
    }
    
    print("Sending base64 image to API...")
    print(f"Base64 length: {len(base64_image)} characters")
    
    try:
        response = requests.post(
            api_endpoint,
            json=payload,
            headers=headers,
            timeout=60
        )
        
        print(f"Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get('success'):
                data = result.get('data', {})
                print("\nSUCCESS! Medical Report Extracted:")
                print("=" * 40)
                print(f"Patient Name: {data.get('name', 'N/A')}")
                print(f"Report Date: {data.get('date', 'N/A')}")
                print(f"Report Type: {data.get('name_of_imaging', 'N/A')}")
                
                # Check if it's a lab results report
                if 'Results' in data:
                    print(f"\nLab Results ({len(data['Results'])} tests):")
                    print("-" * 30)
                    for test_name, test_data in data['Results'].items():
                        print(f"• {test_name}: {test_data.get('value', 'N/A')} {test_data.get('units', '')}")
                        print(f"  Reference Range: {test_data.get('reference_range', 'N/A')}")
                        print(f"  Normal: {test_data.get('isNormal', 'N/A')}")
                        print()
                
                # Check if it's an imaging report
                elif 'conclusion' in data:
                    print(f"\nConclusion:")
                    print("-" * 15)
                    print(data.get('conclusion', 'N/A'))
                
                return result
            else:
                print(f"FAILED: {result.get('error', 'Unknown error')}")
                return result
        else:
            print(f"ERROR: {response.text}")
            return {"error": f"HTTP {response.status_code}: {response.text}"}
            
    except Exception as e:
        print(f"EXCEPTION: {str(e)}")
        return {"error": str(e)}

def main():
    """Main function to convert image and test API"""
    
    # Image path
    image_path = "4657f31405d0e402cdb2f182eeea04f9.jpg"
    API_ENDPOINT = "https://l0i2widbj1.execute-api.us-east-1.amazonaws.com/prod/process-image"
    
    print("Medical Image to Base64 Converter & API Tester")
    print("=" * 50)
    
    # Step 1: Convert image to base64
    print(f"Converting image: {image_path}")
    base64_image = convert_image_to_base64(image_path)
    
    if not base64_image:
        print("Failed to convert image to base64")
        return
    
    print(f"SUCCESS! Image converted successfully!")
    print(f"Base64 string length: {len(base64_image)} characters")
    
    # Step 2: Test with API
    print(f"\nTesting with deployed API...")
    result = test_api_with_image(base64_image, API_ENDPOINT)
    
    # Step 3: Show the base64 string (first 100 chars)
    print(f"\nBase64 Preview (first 100 characters):")
    print("-" * 40)
    print(base64_image[:100] + "...")
    
    # Step 4: Show how to use it
    print(f"\nHow to use this base64 image:")
    print("-" * 30)
    print("payload = {")
    print('    "image": "' + base64_image[:50] + '..."')
    print("}")
    print("response = requests.post(API_ENDPOINT, json=payload)")
    
    print(f"\n" + "=" * 50)
    print("Conversion and testing completed!")

if __name__ == "__main__":
    main()
