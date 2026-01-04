# Amazon Bedrock Image Generation API

A simple Flask-based REST API for generating images using Amazon Bedrock's image generation models (Stability AI and Amazon Titan).

## Features

- 🎨 Generate images from text prompts
- 🔧 Support for multiple models (Stable Diffusion XL, Amazon Titan)
- ⚙️ Customizable parameters (size, steps, CFG scale, seed)
- 🔐 Flexible AWS credential management
- 💾 Optional image saving
- 🏥 Health check endpoint

## Prerequisites

1. **Python 3.8+**
2. **AWS Account** with Bedrock access enabled
3. **AWS Credentials** (one of the following):
   - AWS CLI configured (`aws configure`)
   - Environment variables (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`)
   - Pass credentials directly in API requests

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install flask boto3
```

### 2. Enable Bedrock Models

You need to enable the image generation models in your AWS account:

1. Go to AWS Console → Amazon Bedrock
2. Navigate to "Model access" in the left sidebar
3. Request access to:
   - Stability AI models (SDXL)
   - Amazon Titan Image Generator (optional)
4. Wait for approval (usually instant for most models)

### 3. Configure AWS Credentials

**Option A: AWS CLI (Recommended)**
```bash
aws configure
```

**Option B: Environment Variables**
```bash
export AWS_ACCESS_KEY_ID="your-access-key"
export AWS_SECRET_ACCESS_KEY="your-secret-key"
export AWS_DEFAULT_REGION="us-west-2"
```

**Option C: Pass in API requests** (see examples below)

## Usage

### Start the API Server

```bash
python bedrock_image_api.py
```

The API will run on `http://localhost:8001`

### API Endpoints

#### 1. Health Check
```bash
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Bedrock Image API"
}
```

#### 2. Generate Image
```bash
POST /generate-image
```

**Request Body:**
```json
{
  "prompt": "A beautiful sunset over mountains",
  "model": "amazon.titan-image-generator-v2:0",
  "width": 1024,
  "height": 1024,
  "cfg_scale": 7,
  "steps": 50,
  "seed": 12345,
  "save_file": false,
  "aws_access_key": "YOUR_KEY",
  "aws_secret_key": "YOUR_SECRET",
  "region": "us-west-2"
}
```

**Parameters:**
- `prompt` (required): Text description of the image
- `model` (optional): Model ID (default: `amazon.titan-image-generator-v2:0`)
- `width` (optional): Image width in pixels (default: 1024)
- `height` (optional): Image height in pixels (default: 1024)
- `cfg_scale` (optional): Guidance scale 1-35 (default: 7)
- `steps` (optional): Number of diffusion steps (default: 50)
- `seed` (optional): Random seed for reproducibility
- `save_file` (optional): Save image on server (default: false)
- `aws_access_key` (optional): AWS access key
- `aws_secret_key` (optional): AWS secret key
- `region` (optional): AWS region (default: us-west-2)

**Response:**
```json
{
  "success": true,
  "image_base64": "iVBORw0KGgoAAAANSUhEUg...",
  "filename": null,
  "model_used": "amazon.titan-image-generator-v2:0",
  "prompt": "A beautiful sunset over mountains"
}
```

#### 3. List Available Models
```bash
GET /models
```

**Response:**
```json
{
  "stability_models": [
    "amazon.titan-image-generator-v2:0",
    "stability.stable-diffusion-xl-v0"
  ],
  "amazon_models": [
    "amazon.titan-image-generator-v1",
    "amazon.titan-image-generator-v2:0"
  ]
}
```

### Using the Example Client

Run the provided example client:

```bash
python example_client.py
```

This will:
1. Check API health
2. List available models
3. Generate two example images with different settings

## Examples

### Using cURL

```bash
# Simple generation with default settings
curl -X POST http://localhost:8001/generate-image \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A serene mountain landscape at sunset"
  }'

# With custom settings
curl -X POST http://localhost:8001/generate-image \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A futuristic cityscape with flying cars",
    "model": "amazon.titan-image-generator-v2:0",
    "width": 1024,
    "height": 768,
    "cfg_scale": 8,
    "steps": 40,
    "seed": 42
  }'
```

### Using Python Requests

```python
import requests
import base64

response = requests.post(
    "http://localhost:8001/generate-image",
    json={
        "prompt": "A cute robot gardening in a futuristic greenhouse",
        "width": 1024,
        "height": 1024,
        "cfg_scale": 7,
        "steps": 50
    }
)

if response.status_code == 200:
    result = response.json()
    # Decode and save image
    image_data = base64.b64decode(result['image_base64'])
    with open('generated_image.png', 'wb') as f:
        f.write(image_data)
    print("Image saved!")
```

### Using JavaScript/Node.js

```javascript
const axios = require('axios');
const fs = require('fs');

async function generateImage() {
  try {
    const response = await axios.post('http://localhost:8001/generate-image', {
      prompt: 'A magical forest with glowing mushrooms',
      width: 1024,
      height: 1024,
      cfg_scale: 7,
      steps: 50
    });

    // Decode base64 and save
    const imageBuffer = Buffer.from(response.data.image_base64, 'base64');
    fs.writeFileSync('generated_image.png', imageBuffer);
    console.log('Image saved!');
  } catch (error) {
    console.error('Error:', error.response?.data || error.message);
  }
}

generateImage();
```

## Model Comparison

### Stability AI (Stable Diffusion XL)
- **Best for:** High-quality, artistic images
- **Resolution:** Up to 1024x1024
- **Speed:** ~10-30 seconds
- **Strengths:** Photorealistic results, detailed textures

### Amazon Titan Image Generator
- **Best for:** General-purpose images
- **Resolution:** Multiple sizes supported
- **Speed:** ~5-20 seconds
- **Strengths:** Fast generation, consistent quality

## Troubleshooting

### "Model not found" error
- Ensure you've enabled the model in AWS Bedrock console
- Check that you're using the correct model ID
- Verify your AWS region has the model available

### "Credentials error"
- Verify AWS credentials are configured correctly
- Check IAM permissions include `bedrock:InvokeModel`
- Ensure you're in a supported region (us-west-2, us-west-2, etc.)

### Slow generation times
- Image generation typically takes 10-60 seconds
- Reduce `steps` parameter for faster results
- Use smaller image dimensions
- Consider using Amazon Titan for faster generation

## Required AWS Permissions

Your AWS user/role needs these permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel"
      ],
      "Resource": [
        "arn:aws:bedrock:*::foundation-model/stability.*",
        "arn:aws:bedrock:*::foundation-model/amazon.titan-image-*"
      ]
    }
  ]
}
```

## Cost Considerations

Amazon Bedrock charges per image generated:
- Stability AI SDXL: ~$0.04 per image (1024x1024, 50 steps)
- Amazon Titan: ~$0.008-$0.01 per image

Check current pricing at: https://aws.amazon.com/bedrock/pricing/

## License

MIT License - feel free to modify and use as needed.

## Support

For issues with:
- **This API**: Check the logs when running the Flask server
- **AWS Bedrock**: See AWS Bedrock documentation
- **Model access**: Contact AWS Support
