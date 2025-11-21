# Medical OCR API - Multi-Image Support

A production-ready AWS Lambda API that processes multiple medical report images using Google Gemini AI, with support for both single and batch image processing.

## 🚀 Features

- **Multi-Image Processing**: Process up to 10 images in a single request
- **Concurrent Downloads**: Parallel image processing for better performance
- **Robust Error Handling**: Partial success support with detailed error reporting
- **Backward Compatibility**: Supports all legacy single-image formats
- **Production Ready**: Comprehensive error handling and monitoring

## 📋 API Endpoints

### **POST** `/process-image`

Process medical report images and extract structured data.

#### **Request Formats**

**Multiple Images (Primary)**
```json
{
    "image_urls": [
        "https://example.com/image1.jpg",
        "https://example.com/image2.jpg"
    ]
}
```

**Single Image URL (Legacy)**
```json
{
    "image_url": "https://example.com/image.jpg"
}
```

**Base64 Image (Legacy)**
```json
{
    "image_base64": "base64_encoded_image_data"
}
```

#### **Response Format**

**Multi-Image Response**
```json
{
  "summary": {
    "total_images": 2,
    "successful": 2,
    "failed": 0,
    "processing_time": "2025-10-18T02:29:22Z"
  },
  "results": [
    {
      "success": true,
      "data": {
        "name": "Patient Name",
        "date": "2024-01-15T10:30:00Z",
        "name_of_imaging": "Lab Results",
        "Results": {
          "Hemoglobin": {
            "value": "14.2",
            "units": "g/dL",
            "reference_range": "12-16",
            "isNormal": "True"
          }
        }
      },
      "image_url": "https://...",
      "processing_info": {
        "model": "gemini-2.0-flash",
        "timestamp": "2025-10-18T02:29:22Z"
      }
    }
  ]
}
```

## 🛠️ Deployment

### **Prerequisites**
- AWS CLI configured
- Node.js and npm installed
- Serverless Framework installed

### **Environment Setup**
```bash
# Install Serverless Framework
npm install -g serverless

# Install Python dependencies
pip install -r requirements.txt

# Set environment variable
export GEMINI_API_KEY="your_gemini_api_key"
```

### **Deploy to AWS**
```bash
# Deploy to production
serverless deploy --stage prod

# Deploy to development
serverless deploy --stage dev
```

### **Manual Deployment**
```bash
# Create deployment package
cd enhanced-deployment
zip -r ../medical-ocr-api-multi-image.zip .

# Update Lambda function
aws lambda update-function-code \
  --function-name medical-ocr-api \
  --zip-file fileb://medical-ocr-api-multi-image.zip
```

## 🧪 Testing

### **Postman Collection**
Import `postman_collection_multi_image.json` for comprehensive API testing.

### **Test Scripts**
```bash
# Test multi-image functionality
python test_multi_simple.py
```

### **cURL Examples**

**Multiple Images**
```bash
curl -X POST https://your-api-gateway-url/prod/process-image \
  -H "Content-Type: application/json" \
  -d '{
    "image_urls": [
      "https://example.com/image1.jpg",
      "https://example.com/image2.jpg"
    ]
  }'
```

**Single Image**
```bash
curl -X POST https://your-api-gateway-url/prod/process-image \
  -H "Content-Type: application/json" \
  -d '{
    "image_url": "https://example.com/image.jpg"
  }'
```

## 📊 Performance

| Metric | Single Image | Multi-Image (5 images) |
|--------|-------------|------------------------|
| **Processing Time** | ~3-5 seconds | ~8-12 seconds |
| **API Calls** | 5 requests | 1 request |
| **Efficiency** | Sequential | Concurrent |
| **Cost** | Higher | Lower |

## 🔧 Configuration

### **Environment Variables**
- `GEMINI_API_KEY`: Google Gemini API key (required)

### **Lambda Settings**
- **Runtime**: Python 3.11
- **Memory**: 1024 MB
- **Timeout**: 300 seconds
- **Max Images**: 10 per request

### **API Gateway**
- **Content Handling**: CONVERT_TO_TEXT
- **CORS**: Enabled
- **Timeout**: 30 seconds

## 📁 Project Structure

```
medical-ocr-api/
├── lambda_function.py          # Main Lambda handler
├── requirements.txt            # Python dependencies
├── serverless.yml             # Serverless configuration
├── enhanced-deployment/        # Clean deployment package
├── postman_collection_multi_image.json  # API testing
├── README_MULTI_IMAGE.md      # Detailed documentation
└── 4657f31405d0e402cdb2f182eeea04f9.jpg  # Test image
```

## 🚨 Error Handling

### **Common Errors**
- **400 Bad Request**: Invalid request format or missing image data
- **500 Internal Server Error**: Gemini API errors or processing failures
- **Timeout**: Images taking too long to download or process

### **Partial Success**
The API supports partial success - some images can succeed while others fail. Check the `summary` section for overall status and individual `results` for specific image outcomes.

## 🔒 Security

- **API Key**: Store Gemini API key in AWS Lambda environment variables
- **CORS**: Configured for cross-origin requests
- **Input Validation**: Comprehensive request validation
- **Error Sanitization**: Sensitive information not exposed in errors

## 📈 Monitoring

### **CloudWatch Logs**
- Function execution logs
- Error tracking and debugging
- Performance metrics

### **Response Tracking**
- Processing time per image
- Success/failure rates
- Model usage information

## 🎯 Best Practices

1. **Batch Similar Images**: Process related medical reports together
2. **Monitor Results**: Check `summary.failed` count and retry failed images
3. **Optimize URLs**: Use direct image URLs for faster processing
4. **Handle Errors**: Implement proper error handling for partial failures

## 📞 Support

For issues or questions:
1. Check CloudWatch logs for detailed error information
2. Review the Postman collection for request examples
3. Test with single images first before batch processing

---

**Production Ready**: This API is optimized for production use with comprehensive error handling, monitoring, and performance optimization.

