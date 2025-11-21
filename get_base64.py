#!/usr/bin/env python3
"""
Simple script to convert image to base64 string for easy copying
"""

import base64

def convert_to_base64(image_path):
    """Convert image to base64 and return the string"""
    try:
        with open(image_path, 'rb') as image_file:
            image_data = image_file.read()
            base64_string = base64.b64encode(image_data).decode('utf-8')
            return base64_string
    except Exception as e:
        print(f"Error: {str(e)}")
        return None

# Convert the image
image_path = "4657f31405d0e402cdb2f182eeea04f9.jpg"
base64_image = convert_to_base64(image_path)

if base64_image:
    print("Base64 encoded image:")
    print("=" * 50)
    print(base64_image)
    print("=" * 50)
    print(f"Length: {len(base64_image)} characters")
else:
    print("Failed to convert image")



