#!/usr/bin/env python3
"""
Test the deployed API endpoint with base64 encoded image
"""

import base64
import json
import requests

def test_api_endpoint():
    """Test the deployed API with base64 image"""
    
    # API endpoint
    API_ENDPOINT = "https://l0i2widbj1.execute-api.us-east-1.amazonaws.com/prod/process-image"
    
    print("Testing Deployed API Endpoint with Base64 Image")
    print("=" * 55)
    
    # Step 1: Convert image to base64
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
    
    # Step 2: Prepare API request
    print("\n2. Preparing API request...")
    payload = {
        "image": base64_image
    }
    
    headers = {
        'Content-Type': 'application/json'
    }
    
    print(f"   SUCCESS: Payload structure: {{'image': '[BASE64_DATA]'}}")
    print(f"   SUCCESS: Headers: {headers}")
    
    # Step 3: Send request to API
    print(f"\n3. Sending request to API endpoint...")
    print(f"   Endpoint: {API_ENDPOINT}")
    print(f"   Method: POST")
    
    try:
        response = requests.post(
            API_ENDPOINT,
            json=payload,
            headers=headers,
            timeout=60
        )
        
        print(f"   SUCCESS: Request sent successfully")
        print(f"   SUCCESS: Response Status Code: {response.status_code}")
        
        # Step 4: Process response
        print(f"\n4. Processing API response...")
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"   SUCCESS: Response received successfully")
            print(f"   SUCCESS: Response size: {len(json.dumps(result))} characters")
            
            if result.get('success'):
                data = result.get('data', {})
                print(f"\n5. Medical Report Analysis Results:")
                print("=" * 40)
                
                print(f"Patient Name: {data.get('name', 'N/A')}")
                print(f"Report Date: {data.get('date', 'N/A')}")
                print(f"Report Type: {data.get('name_of_imaging', 'N/A')}")
                
                # Check if it's a lab results report
                if 'Results' in data:
                    print(f"\nLab Results Summary:")
                    print("-" * 25)
                    print(f"Total Tests: {len(data['Results'])}")
                    
                    # Count normal vs abnormal
                    normal_count = 0
                    abnormal_count = 0
                    
                    print(f"\nDetailed Results:")
                    print("-" * 20)
                    
                    for test_name, test_data in data['Results'].items():
                        is_normal = test_data.get('isNormal', 'N/A')
                        value = test_data.get('value', 'N/A')
                        units = test_data.get('units', '')
                        ref_range = test_data.get('reference_range', 'N/A')
                        
                        status = "NORMAL" if is_normal == "True" else "ABNORMAL" if is_normal == "False" else "UNKNOWN"
                        
                        if is_normal == "True":
                            normal_count += 1
                        elif is_normal == "False":
                            abnormal_count += 1
                        
                        print(f"• {test_name}: {value} {units}")
                        print(f"  Reference: {ref_range}")
                        print(f"  Status: {status}")
                        print()
                    
                    print(f"Summary: {normal_count} Normal, {abnormal_count} Abnormal")
                
                # Check if it's an imaging report
                elif 'conclusion' in data:
                    print(f"\nConclusion:")
                    print("-" * 15)
                    print(data.get('conclusion', 'N/A'))
                
                # Show processing info
                if 'processing_info' in result:
                    proc_info = result['processing_info']
                    print(f"\nProcessing Information:")
                    print("-" * 25)
                    print(f"Model: {proc_info.get('model', 'N/A')}")
                    print(f"Timestamp: {proc_info.get('timestamp', 'N/A')}")
                
                print(f"\nSUCCESS: API test completed successfully!")
                
            else:
                print(f"   ERROR: API returned error: {result.get('error', 'Unknown error')}")
                if 'raw_output' in result:
                    print(f"   Raw output: {result.get('raw_output', '')[:200]}...")
                
        else:
            print(f"   ERROR: HTTP Error: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except requests.exceptions.Timeout:
        print(f"   ERROR: Request timed out after 60 seconds")
    except requests.exceptions.RequestException as e:
        print(f"   ERROR: Request failed: {str(e)}")
    except Exception as e:
        print(f"   ERROR: Unexpected error: {str(e)}")
    
    print(f"\n" + "=" * 55)
    print("API endpoint test completed!")

if __name__ == "__main__":
    test_api_endpoint()
