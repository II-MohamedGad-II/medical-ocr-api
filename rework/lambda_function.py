import json
import base64
import os
import requests
from typing import Dict, Any, Optional
import boto3
import re
from datetime import datetime
import binascii

def download_image_from_url(url: str) -> Optional[bytes]:
    """
    Download image from URL and return raw bytes
    
    Args:
        url: Image URL
        
    Returns:
        Raw image bytes or None if failed
    """
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        return response.content
        
    except Exception as e:
        print(f"Error downloading image from {url}: {str(e)}")
        return None

def process_single_image_with_textract(image_base64: str) -> Dict[str, Any]:
    """
    Process a single image with Amazon Textract (DetectDocumentText)
    
    Args:
        image_base64: Base64 encoded image data
    
    Returns:
        Dictionary with OCR result: lines and full text
    """
    try:
        # Decode base64 to bytes
        try:
            # Support possible data URL prefix
            if image_base64.startswith("data:"):
                image_base64 = image_base64.split(",", 1)[1]
            image_bytes = base64.b64decode(image_base64)
        except (binascii.Error, ValueError):
            return {"success": False, "error": "Invalid base64 image data"}

        textract = boto3.client("textract", region_name=os.environ.get("AWS_REGION", "us-east-1"))
        response = textract.detect_document_text(Document={"Bytes": image_bytes})

        lines = []
        for block in response.get("Blocks", []):
            if block.get("BlockType") == "LINE" and "Text" in block:
                t = block["Text"].strip()
                if t:
                    lines.append(t)

        full_text = "\n".join(lines)

        def extract_date(text: str, lines_list) -> str:
            # Prefer dates that appear near a label like Date/Report Date
            date_label_re = re.compile(r"\b(date|report\s*date|study\s*date)\b\s*[:\-]?\s*(.+)", re.IGNORECASE)
            for ln in lines_list[:20]:
                m = date_label_re.search(ln)
                if m:
                    candidate = m.group(2)
                    d = extract_date_from_fragment(candidate)
                    if d:
                        return d
            # Fallback: scan full text
            return extract_date_from_fragment(text)

        def extract_date_from_fragment(fragment: str) -> str:
            patterns = [
                r"\b(20\d{2})[-/.](0?[1-9]|1[0-2])[-/.](0?[1-9]|[12]\d|3[01])\b",  # YYYY-MM-DD
                r"\b(0?[1-9]|1[0-2])[-/.](0?[1-9]|[12]\d|3[01])[-/.](20\d{2})\b",   # MM-DD-YYYY
                r"\b(0?[1-9]|[12]\d|3[01])[-/.](0?[1-9]|1[0-2])[-/.](20\d{2})\b",   # DD-MM-YYYY
            ]
            for pat in patterns:
                m = re.search(pat, fragment)
                if m:
                    a,b,c = m.groups()
                    try:
                        if len(a) == 4:
                            y,mn,dy = int(a), int(b), int(c)
                        elif len(c) == 4 and len(a) <= 2 and len(b) <= 2:
                            # Disambiguate by swapping if exceeding calendar limits
                            mn,dy = int(a), int(b)
                            if mn > 12 and dy <= 12:
                                mn,dy = dy,mn
                            y = int(c)
                        else:
                            dy,mn,y = int(a), int(b), int(c)
                        return datetime(y, mn, dy).date().isoformat()
                    except Exception:
                        continue
            return ""

        def is_title(line: str) -> bool:
            # Prefer short, all-caps headers containing modality keywords or ending with ':'
            keywords = ["CT", "C.T", "MRI", "ULTRASOUND", "X RAY", "X-RAY", "XRAY", "RADIOLOGY", "PATHOLOGY", "SCAN"]
            u = line.strip().upper()
            if len(u) <= 60 and (u.endswith(":") or u == u):
                if any(k in u for k in keywords):
                    # Avoid narrative sentences (contain verbs like WERE/TAKEN/WITH/HIGH)
                    if not re.search(r"\b(WERE|TAKEN|WITH|WITHOUT|INJECTION|CUTS|AXIAL|CONTRAST|HIGH\s+RESOLUTION)\b", u):
                        return True
            return False

        def extract_name(lines_list):
            for ln in lines_list:
                m = re.search(r"\b(?:Patient|Name)\s*[:\-]\s*(.+)$", ln, re.IGNORECASE)
                if m:
                    return m.group(1).strip()
            for ln in lines_list[:5]:
                if re.match(r"^[A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){1,3}$", ln.strip()):
                    return ln.strip()
            return ""

        def extract_conclusion(lines_list):
            STOP_MARKERS = [
                r"\bMUCH\s+OBLIGED\b",
                r"\b(PROF\.|DR\.|CONSULTANT|TECHNICIAN)\b",
                r"\bT\.A\.\b",
            ]
            start_idx = None
            for i, ln in enumerate(lines_list):
                if re.search(r"\b(Conclusion|Impression|Summary)\b\s*[:\-]?", ln, re.IGNORECASE):
                    start_idx = i + 1
                    break
            if start_idx is None:
                # fallback: last 12 lines
                segment = lines_list[-12:]
            else:
                segment = lines_list[start_idx:]
            out = []
            for l in segment:
                if any(re.search(p, l.upper()) for p in STOP_MARKERS):
                    break
                out.append(l)
            return "\n".join(out).strip()

        name = extract_name(lines)
        date_iso = extract_date(full_text, lines)
        titles = [ln for ln in lines[:30] if is_title(ln)]
        name_of_imaging = max(titles, key=len).strip() if titles else ""
        # Ensure colon at end if it's a header line
        if name_of_imaging and not name_of_imaging.endswith(":"):
            name_of_imaging = name_of_imaging + ":"
        conclusion = extract_conclusion(lines)

        return {
            "success": True,
            "data": {
                "name": name,
                "date": date_iso,
                "name_of_imaging": name_of_imaging,
                "conclusion": conclusion
            }
        }
    except Exception as e:
        return {"success": False, "error": f"Textract error: {str(e)}"}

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

        # Handle base64 image input (primary method)
        if 'image' in body:
            image_base64 = body.get('image')
            
            if not image_base64:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps({"error": "No base64 encoded image found in 'image' field."})
                }
            
            result = process_single_image_with_textract(image_base64)
            
            if result["success"]:
                return {
                    "statusCode": 200,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps(result["data"], indent=2, ensure_ascii=False)
                }
            else:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps({"error": result["error"]})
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
            image_bytes = download_image_from_url(image_url)
            if not image_bytes:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps({"error": "Failed to download image from URL"})
                }
            
            image_base64 = base64.b64encode(image_bytes).decode('utf-8')
            result = process_single_image_with_textract(image_base64)
            
            if result["success"]:
                return {
                    "statusCode": 200,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps(result["data"], indent=2, ensure_ascii=False)
                }
            else:
                return {
                    "statusCode": 400,
                    "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                    "body": json.dumps({"error": result["error"]})
                }
        
        else:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"error": "No valid image data found. Provide 'image' (base64) or 'image_url' field."})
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
