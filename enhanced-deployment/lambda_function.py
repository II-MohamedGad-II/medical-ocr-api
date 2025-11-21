import json
import base64
import os
import requests
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

# Environment variable for Gemini API Key
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable not set.")

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

# Define the prompt for medical report extraction
prompt = """Extract the information from the provided medical report image into a JSON object.
There are two possible formats depending on the type of document:

1. **If the document is an Investigation / Imaging Report (e.g., MRI, Pathology Report, Radiology report):**
Return JSON with the following fields:
{
    "name": "Patient's name",
    "date": "Report date", **make it in iso format**
    "name_of_imaging": "Label or title of the report (e.g., 'Pathology Report', 'MRI of the Spine')",
    "conclusion": "Final findings, diagnosis, or impression"
}

2. **If the document is Lab Results (e.g., CBC, Blood Chemistry, etc.):**
Return JSON with the following structure:
{
    "name": "Patient's name",
    "date": "Report date", **make it in iso format**
    "name_of_imaging": "Label or title of the report (e.g., 'Pathology Report', 'MRI of the Spine')",
    "Results": {
        "Test Name": {
            "value": "Numeric or text result",
            "units": "Units of measurement (if present)",
            "reference_range": "Reference range (if present)",
            "isNormal": "True or False (True if result is within the normal range, False if outside the normal range)"
        },
        ...
    }
}

Rules:
- Return only one of the two formats, based on the document type.
- Ignore irrelevant text.
- If a field is missing, include it with an empty string ("").
- Preserve the exact wording from the document for each extracted field.
- Return only valid JSON with no extra explanation.
"""

def download_image_from_url(url: str) -> Optional[str]:
    """
    Download image from URL and convert to base64
    
    Args:
        url: Image URL
        
    Returns:
        Base64 encoded image string or None if failed
    """
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Convert to base64
        image_base64 = base64.b64encode(response.content).decode('utf-8')
        return image_base64
        
    except Exception as e:
        print(f"Error downloading image from {url}: {str(e)}")
        return None

def process_single_image(image_data: str, image_mime_type: str = "image/jpeg") -> Dict[str, Any]:
    """
    Process a single image with Gemini API
    
    Args:
        image_data: Base64 encoded image data
        image_mime_type: MIME type of the image
        
    Returns:
        Dictionary with processing result
    """
    try:
        headers = {
            "Content-Type": "application/json",
        }
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": prompt},
                        {"inline_data": {"mime_type": image_mime_type, "data": image_data}}
                    ]
                }
            ]
        }
        params = {"key": GEMINI_API_KEY}

        gemini_response = requests.post(GEMINI_API_URL, headers=headers, params=params, json=payload)
        gemini_response.raise_for_status()
        response_data = gemini_response.json()

        output_text = response_data['candidates'][0]['content']['parts'][0]['text'].strip()
        if output_text.startswith("```"):
            output_text = output_text.strip("`")
            if output_text.lower().startswith("json"):
                output_text = output_text[4:].strip()

        try:
            extracted_data = json.loads(output_text)
            return {
                "success": True,
                "data": extracted_data,
                "processing_info": {
                    "model": "gemini-2.0-flash",
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                }
            }
        except json.JSONDecodeError:
            return {
                "success": False,
                "error": "Model did not return valid JSON",
                "raw_output": output_text
            }

    except requests.exceptions.RequestException as e:
        status_code = e.response.status_code if e.response is not None else 500
        error_detail = e.response.text if e.response is not None else str(e)
        return {
            "success": False,
            "error": f"Gemini API error: {status_code} - {error_detail}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Processing error: {str(e)}"
        }

def process_multiple_images(image_urls: List[str], max_workers: int = 5) -> Dict[str, Any]:
    """
    Process multiple images concurrently
    
    Args:
        image_urls: List of image URLs
        max_workers: Maximum number of concurrent workers
        
    Returns:
        Dictionary with consolidated results
    """
    results = []
    successful_count = 0
    failed_count = 0
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all download tasks
        future_to_url = {}
        for url in image_urls:
            future = executor.submit(download_image_from_url, url)
            future_to_url[future] = url
        
        # Process completed downloads
        for future in as_completed(future_to_url):
            url = future_to_url[future]
            try:
                image_base64 = future.result()
                if image_base64:
                    # Process the image
                    result = process_single_image(image_base64)
                    result["image_url"] = url
                    results.append(result)
                    
                    if result["success"]:
                        successful_count += 1
                    else:
                        failed_count += 1
                else:
                    results.append({
                        "success": False,
                        "error": "Failed to download image",
                        "image_url": url
                    })
                    failed_count += 1
                    
            except Exception as e:
                results.append({
                    "success": False,
                    "error": f"Unexpected error: {str(e)}",
                    "image_url": url
                })
                failed_count += 1
    
    # Consolidate results
    consolidated_data = {
        "summary": {
            "total_images": len(image_urls),
            "successful": successful_count,
            "failed": failed_count,
            "processing_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        },
        "results": results
    }
    
    return consolidated_data

def lambda_handler(event, context):
    try:
        # Handle CORS preflight request
        if event.get('httpMethod') == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type',
                    'Access-Control-Allow-Methods': 'POST, OPTIONS'
                },
                'body': ''
            }

        # Parse the JSON request body
        if 'body' not in event:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"error": "No body found in request"})
            }

        try:
            body = json.loads(event['body'])
        except json.JSONDecodeError:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"error": "Invalid JSON in request body"})
            }

        # Check for multiple image URLs
        if 'image_urls' in body and isinstance(body['image_urls'], list):
            image_urls = body['image_urls']
            if not image_urls:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps({"error": "No image URLs provided in 'image_urls' array"})
                }
            
            # Limit the number of images to prevent timeout
            if len(image_urls) > 10:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps({"error": "Maximum 10 images allowed per request"})
                }
            
            # Process multiple images
            consolidated_result = process_multiple_images(image_urls)
            
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps(consolidated_result, indent=2, ensure_ascii=False)
            }
        
        # Handle single image (legacy support)
        elif 'image_base64' in body:
            image_base64 = body.get('image_base64')
            image_mime_type = body.get('mime_type', 'image/jpeg')
            
            if not image_base64:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps({"error": "No base64 encoded image found in 'image_base64' field."})
                }
            
            result = process_single_image(image_base64, image_mime_type)
            
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps(result, indent=2, ensure_ascii=False)
            }
        
        # Handle single image URL (legacy support)
        elif 'image_url' in body:
            image_url = body.get('image_url')
            
            if not image_url:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps({"error": "No image URL found in 'image_url' field."})
                }
            
            # Download and process single image
            image_base64 = download_image_from_url(image_url)
            if not image_base64:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps({"error": "Failed to download image from URL"})
                }
            
            result = process_single_image(image_base64)
            result["image_url"] = image_url
            
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps(result, indent=2, ensure_ascii=False)
            }
        
        # Handle legacy 'image' field
        elif 'image' in body:
            image_base64 = body.get('image')
            
            if not image_base64:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps({"error": "No base64 encoded image found in 'image' field."})
                }
            
            result = process_single_image(image_base64)
            
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps(result, indent=2, ensure_ascii=False)
            }
        
        else:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"error": "No valid image data found. Provide 'image_urls' (array), 'image_url', 'image_base64', or 'image' field."})
            }

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        print(traceback.format_exc())
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": f"Internal server error: {str(e)}"})
        }
