import json
import base64
import boto3
from flask import Flask, request, jsonify
from datetime import datetime
import os

app = Flask(__name__)

# Initialize Bedrock client
def get_bedrock_client(aws_access_key=None, aws_secret_key=None, region='us-west-2'):
    """Initialize AWS Bedrock Runtime client with provided credentials"""
    if aws_access_key and aws_secret_key:
        return boto3.client(
            service_name='bedrock-runtime',
            region_name=region,
            aws_access_key_id=aws_access_key,
            aws_secret_access_key=aws_secret_key
        )
    else:
        # Use default credentials from AWS CLI or environment
        return boto3.client(
            service_name='bedrock-runtime',
            region_name=region
        )

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'Bedrock Image API'}), 200

@app.route('/generate-image', methods=['POST'])
def generate_image():
    """
    Generate an image using Amazon Bedrock
    
    Expected JSON payload:
    {
        "prompt": "A beautiful sunset over mountains",
        "model": "amazon.titan-image-generator-v2:0",  // optional, defaults to Titan 2.0
        "width": 1024,  // optional, defaults to 1024
        "height": 1024,  // optional, defaults to 1024
        "cfg_scale": 7,  // optional, defaults to 7
        "steps": 50,  // optional, defaults to 50
        "seed": 12345,  // optional, random if not provided
        "aws_access_key": "YOUR_KEY",  // optional if using default credentials
        "aws_secret_key": "YOUR_SECRET",  // optional if using default credentials
        "region": "us-east-1"  // optional, defaults to us-east-1
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'prompt' not in data:
            return jsonify({'error': 'Prompt is required'}), 400
        
        prompt = data['prompt']
        model_id = data.get('model', 'amazon.titan-image-generator-v2:0')
        width = data.get('width', 1024)
        height = data.get('height', 1024)
        cfg_scale = data.get('cfg_scale', 7)
        steps = data.get('steps', 50)
        seed = data.get('seed', None)
        region = data.get('region', 'us-west-2')
        
        # Get credentials from request or use defaults
        aws_access_key = data.get('aws_access_key')
        aws_secret_key = data.get('aws_secret_key')
        
        # Initialize Bedrock client
        bedrock = get_bedrock_client(aws_access_key, aws_secret_key, region)
        
        # Prepare request body based on model
        if 'stability' in model_id.lower():
            request_body = {
                "text_prompts": [{"text": prompt}],
                "cfg_scale": cfg_scale,
                "steps": steps,
                "width": width,
                "height": height
            }
            if seed is not None:
                request_body["seed"] = seed
        elif 'titan' in model_id.lower():
            request_body = {
                "textToImageParams": {
                    "text": prompt
                },
                "taskType": "TEXT_IMAGE",
                "imageGenerationConfig": {
                    "cfgScale": cfg_scale,
                    "width": width,
                    "height": height,
                    "numberOfImages": 1
                }
            }
            if seed is not None:
                request_body["imageGenerationConfig"]["seed"] = seed
        else:
            return jsonify({'error': f'Unsupported model: {model_id}'}), 400
        
        # Call Bedrock
        response = bedrock.invoke_model(
            modelId=model_id,
            body=json.dumps(request_body)
        )
        
        # Parse response
        response_body = json.loads(response['body'].read())
        
        # Extract base64 image based on model
        if 'stability' in model_id.lower():
            base64_image = response_body['artifacts'][0]['base64']
        elif 'titan' in model_id.lower():
            base64_image = response_body['images'][0]
        else:
            return jsonify({'error': 'Unable to parse response'}), 500
        
        # Optionally save image to file
        save_file = data.get('save_file', False)
        filename = None
        if save_file:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"generated_image_{timestamp}.png"
            filepath = os.path.join('/home/claude', filename)
            
            with open(filepath, 'wb') as f:
                f.write(base64.b64decode(base64_image))
        
        return jsonify({
            'success': True,
            'image_base64': base64_image,
            'filename': filename,
            'model_used': model_id,
            'prompt': prompt
        }), 200
        
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        
        # Provide helpful messages for common errors
        if error_code == 'AccessDeniedException':
            return jsonify({
                'error': 'Access Denied',
                'message': 'This is likely the first time invoking this model. AWS will auto-enable it now.',
                'action': 'Try the request again in a few seconds. The model should be enabled automatically.',
                'model': model_id,
                'aws_error': error_message
            }), 403
        elif error_code == 'ResourceNotFoundException':
            return jsonify({
                'error': 'Model Not Found',
                'message': f'Model {model_id} not found in region {region}',
                'action': 'Check the model ID and region. Try us-east-1 or us-west-2.',
                'aws_error': error_message
            }), 404
        elif error_code == 'ValidationException':
            return jsonify({
                'error': 'Validation Error',
                'message': 'Invalid parameters for this model',
                'aws_error': error_message
            }), 400
        else:
            return jsonify({
                'error': error_code,
                'message': error_message,
                'type': 'ClientError'
            }), 500
            
    except Exception as e:
        return jsonify({
            'error': str(e),
            'type': type(e).__name__
        }), 500

@app.route('/models', methods=['GET'])
def list_models():
    """List available image generation models"""
    models = {
        'stability_models': [
        ],
        'amazon_models': [
            'amazon.titan-image-generator-v2:0'
        ]
    }
    return jsonify(models), 200

if __name__ == '__main__':
    print("Starting Bedrock Image Generation API...")
    print("Available endpoints:")
    print("  - GET  /health - Health check")
    print("  - POST /generate-image - Generate an image")
    print("  - GET  /models - List available models")
    print("\nAPI running on http://localhost:8001")
    app.run(host='0.0.0.0', port=8001, debug=True)
