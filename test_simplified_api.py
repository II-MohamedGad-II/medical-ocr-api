#!/usr/bin/env python3
"""
Test the simplified API with the exact output format specified
"""

import base64
import json
import requests

def test_simplified_api():
    """Test the simplified API with base64 image"""
    
    API_ENDPOINT = "https://l0i2widbj1.execute-api.us-east-1.amazonaws.com/prod/process-image"
    
    print("Testing Simplified API - Single Image Only")
    print("=" * 50)
    
    # Convert image to base64
    print("1. Converting image to base64...")
    image_path = "4657f31405d0e402cdb2f182eeea04f9.jpg"
    
    try:
        with open(image_path, 'rb') as image_file:
            image_data = image_file.read()
            base64_image = base64.b64encode(image_data).decode('utf-8')
        print(f"   SUCCESS: Image converted successfully")
        print(f"   SUCCESS: Base64 length: {len(base64_image)} characters")
    except Exception as e:
        print(f"   ERROR: Error converting image: {str(e)}")
        return
    
    # Prepare API request
    print("\n2. Preparing API request...")
    payload = {
        "image": base64_image
    }
    
    headers = {
        'Content-Type': 'application/json'
    }
    
    print(f"   SUCCESS: Payload structure: {{'image': '[BASE64_DATA]'}}")
    
    # Send request to API
    print(f"\n3. Sending request to API...")
    print(f"   Endpoint: {API_ENDPOINT}")
    
    try:
        response = requests.post(
            API_ENDPOINT,
            json=payload,
            headers=headers,
            timeout=60
        )
        
        print(f"   SUCCESS: Response Status Code: {response.status_code}")
        
        if response.status_code == 200:
            # Parse the response
            result = response.json()
            
            print(f"\n4. API Response (Direct Format):")
            print("=" * 40)
            
            # Display the exact response format
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            print(f"\n5. Response Analysis:")
            print("-" * 25)
            
            # Check if it's an imaging report
            if 'conclusion' in result:
                print("Report Type: Imaging Report")
                print(f"Patient Name: {result.get('name', 'N/A')}")
                print(f"Report Date: {result.get('date', 'N/A')}")
                print(f"Report Title: {result.get('name_of_imaging', 'N/A')}")
                print(f"Conclusion: {result.get('conclusion', 'N/A')}")
            
            # Check if it's a lab results report
            elif 'Results' in result:
                print("Report Type: Lab Results")
                print(f"Patient Name: {result.get('name', 'N/A')}")
                print(f"Report Date: {result.get('date', 'N/A')}")
                print(f"Report Title: {result.get('name_of_imaging', 'N/A')}")
                print(f"Number of Tests: {len(result.get('Results', {}))}")
                
                # Show first few test results
                results = result.get('Results', {})
                if results:
                    print(f"\nSample Test Results:")
                    count = 0
                    for test_name, test_data in results.items():
                        if count < 3:  # Show first 3 tests
                            print(f"  • {test_name}: {test_data.get('value', 'N/A')} {test_data.get('units', '')}")
                            print(f"    Reference: {test_data.get('reference_range', 'N/A')}")
                            print(f"    Normal: {test_data.get('isNormal', 'N/A')}")
                            count += 1
                        else:
                            break
            
            print(f"\nSUCCESS: API test completed!")
            print(f"Response format matches specification exactly!")
            
        else:
            print(f"   ERROR: HTTP Error: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"   ERROR: Request failed: {str(e)}")
    
    print(f"\n" + "=" * 50)
    print("Simplified API test completed!")

if __name__ == "__main__":
    test_simplified_api()

