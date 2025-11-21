import google.generativeai as genai
from PIL import Image
import json
import requests
from io import BytesIO

def download_image(url):
    """Download image from URL and return PIL Image object"""
    try:
        print(f"Sending GET request to URL: {url}")  # Debug log
        response = requests.get(url, timeout=10)  # Add timeout
        print(f"Response status code: {response.status_code}")  # Debug log
        response.raise_for_status()  # Raise an exception for bad status codes
        
        print("Opening image from response content...")  # Debug log
        return Image.open(BytesIO(response.content))
    except requests.exceptions.RequestException as e:
        print(f"Request error: {str(e)}")  # Debug log
        raise Exception(f"Failed to download image - network error: {str(e)}")
    except Exception as e:
        print(f"Error processing image: {str(e)}")  # Debug log
        raise Exception(f"Failed to process image data: {str(e)}")

def process_image(api_key, image_url):
    """Process image from URL using Gemini AI"""
    print(f"Starting process_image with URL: {image_url}")  # Debug log
    
    # Define the prompt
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
            }
        }
    }
    
    Rules:
    - Return only one of the two formats, based on the document type.  
    - Ignore irrelevant text.  
    - If a field is missing, include it with an empty string ("").  
    - Preserve the exact wording from the document for each extracted field.  
    - Return only valid JSON with no extra explanation.  
    """
    
    try:
        # Configure Gemini
        print("Configuring Gemini API...")  # Debug log
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.0-flash")
        
        # Download and process image
        print("Downloading image...")  # Debug log
        img = download_image(image_url)
        
        # Call the model with image
        print("Calling Gemini model...")  # Debug log
        response = model.generate_content([prompt, img])
        print("Got response from model")  # Debug log
        
        # Clean response
        output_text = response.text.strip()
        if output_text.startswith("```"):
            output_text = output_text.strip("`")
            if output_text.lower().startswith("json"):
                output_text = output_text[4:].strip()
        
        # Parse JSON response
        print("Parsing response...")  # Debug log
        try:
            extracted_data = json.loads(output_text)
            extracted_data["image_url"] = image_url
            print("Successfully parsed response")  # Debug log
            return extracted_data
        except json.JSONDecodeError:
            print(f"Failed to parse model output as JSON: {output_text}")  # Debug log
            return {
                "error": "Model did not return valid JSON",
                "raw_output": response.text,
                "image_url": image_url
            }
            
    except Exception as e:
        print(f"Error in process_image: {str(e)}")  # Debug log
        import traceback
        print("Full traceback:")
        print(traceback.format_exc())
        raise Exception(f"Failed to process image: {str(e)}")

    # Define the prompt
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

    try:
        # Call the model
        response = model.generate_content([prompt, img])

        # Clean response
        output_text = response.text.strip()
        if output_text.startswith("```"):
            output_text = output_text.strip("`")
            if output_text.lower().startswith("json"):
                output_text = output_text[4:].strip()

        # Parse JSON response
        extracted_data = json.loads(output_text)
        
        # Add image URL to the response
        extracted_data["image_url"] = image_url
        return extracted_data
    except json.JSONDecodeError:
        return {
            "error": "Model did not return valid JSON",
            "raw_output": response.text,
            "image_url": image_url
        }
    except Exception as e:
        return {
            "error": f"Error processing image: {str(e)}",
            "raw_output": "",
            "image_url": image_url
        }