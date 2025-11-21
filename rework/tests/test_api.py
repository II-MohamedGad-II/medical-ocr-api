import json
import requests

def test_api():
    """Simple test for the Medical OCR API"""
    
    API_ENDPOINT = "https://l0i2widbj1.execute-api.us-east-1.amazonaws.com/prod/process-image"
    
    print("Medical OCR API Test")
    print("=" * 30)
    
    # Test single image URL
    print("\n1. Testing Single Image URL")
    print("-" * 25)
    
    payload = {
        "image_url": "https://dime-stage-emr.s3.eu-west-3.amazonaws.com/uploads/b26f41c1-300f-4501-a30f-b0d802603d94?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Content-Sha256=UNSIGNED-PAYLOAD&X-Amz-Credential=AKIAZKZ6RK6TEKAMSD4Z%2F20251017%2Feu-west-3%2Fs3%2Faws4_request&X-Amz-Date=20251017T060641Z&X-Amz-Expires=518400&X-Amz-Signature=eece057b60c4a97171ed23f981204f4016595b865ad122595abcf1a0383e36ab&X-Amz-SignedHeaders=host&x-amz-checksum-mode=ENABLED&x-id=GetObject"
    }
    
    try:
        response = requests.post(
            API_ENDPOINT,
            json=payload,
            headers={'Content-Type': 'application/json'},
            timeout=60
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                data = result.get('data', {})
                print("SUCCESS!")
                print(f"Patient: {data.get('name', 'N/A')}")
                print(f"Date: {data.get('date', 'N/A')}")
                print(f"Report Type: {data.get('name_of_imaging', 'N/A')}")
                if 'Results' in data:
                    print(f"Lab Results: {len(data['Results'])} tests found")
            else:
                print(f"FAILED: {result.get('error', 'Unknown error')}")
        else:
            print(f"ERROR: {response.text}")
            
    except Exception as e:
        print(f"Error: {str(e)}")
    
    # Test multiple images
    print("\n2. Testing Multiple Images")
    print("-" * 25)
    
    payload = {
        "image_urls": [
            "https://dime-stage-emr.s3.eu-west-3.amazonaws.com/uploads/b26f41c1-300f-4501-a30f-b0d802603d94?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Content-Sha256=UNSIGNED-PAYLOAD&X-Amz-Credential=AKIAZKZ6RK6TEKAMSD4Z%2F20251017%2Feu-west-3%2Fs3%2Faws4_request&X-Amz-Date=20251017T060641Z&X-Amz-Expires=518400&X-Amz-Signature=eece057b60c4a97171ed23f981204f4016595b865ad122595abcf1a0383e36ab&X-Amz-SignedHeaders=host&x-amz-checksum-mode=ENABLED&x-id=GetObject"
        ]
    }
    
    try:
        response = requests.post(
            API_ENDPOINT,
            json=payload,
            headers={'Content-Type': 'application/json'},
            timeout=60
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if 'summary' in result:
                summary = result['summary']
                print("SUCCESS!")
                print(f"Total Images: {summary.get('total_images', 0)}")
                print(f"Successful: {summary.get('successful', 0)}")
                print(f"Failed: {summary.get('failed', 0)}")
            else:
                print("Unexpected response format")
        else:
            print(f"ERROR: {response.text}")
            
    except Exception as e:
        print(f"Error: {str(e)}")
    
    # Test base64 image input
    print("\n3. Testing Base64 Image Input")
    print("-" * 30)
    
    # For demonstration, we'll use a sample base64 encoded image
    # In practice, you would encode your actual image file to base64
    sample_base64_image = "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBQYFBAYGBQYHBwYIChAKCgkJChQODwwQFxQYGBcUFhYaHSUfGhsjHBYWICwgIyYnKSopGR8tMC0oMCUoKSj/2wBDAQcHBwoIChMKChMoGhYaKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCgoKCj/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAv/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEBAQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwCdABmX/9k="
    
    payload = {
        "image": sample_base64_image
    }
    
    try:
        response = requests.post(
            API_ENDPOINT,
            json=payload,
            headers={'Content-Type': 'application/json'},
            timeout=60
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                data = result.get('data', {})
                print("SUCCESS!")
                print(f"Patient: {data.get('name', 'N/A')}")
                print(f"Date: {data.get('date', 'N/A')}")
                print(f"Report Type: {data.get('name_of_imaging', 'N/A')}")
                if 'Results' in data:
                    print(f"Lab Results: {len(data['Results'])} tests found")
            else:
                print(f"FAILED: {result.get('error', 'Unknown error')}")
        else:
            print(f"ERROR: {response.text}")
            
    except Exception as e:
        print(f"Error: {str(e)}")
    
    print("\nTest completed!")

if __name__ == "__main__":
    test_api()

