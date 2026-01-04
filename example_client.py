import requests
import json
import base64
from datetime import datetime

# API endpoint
API_URL = "http://localhost:8001"

def generate_image(prompt, save_locally=True, **kwargs):
    """
    Generate an image using the Bedrock API
    
    Args:
        prompt: Text description of the image to generate
        save_locally: Whether to save the image locally
        **kwargs: Additional parameters (model, width, height, cfg_scale, steps, seed, aws credentials)
    """
    payload = {
        "prompt": prompt,
        "save_file": False,  # Server-side save
        **kwargs
    }
    
    try:
        response = requests.post(
            f"{API_URL}/generate-image",
            json=payload,
            timeout=120  # Image generation can take time
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Image generated successfully!")
            print(f"  Model: {result['model_used']}")
            print(f"  Prompt: {result['prompt']}")
            
            if save_locally:
                # Decode and save the image locally
                image_data = base64.b64decode(result['image_base64'])
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"generated_{timestamp}.png"
                
                with open(filename, 'wb') as f:
                    f.write(image_data)
                print(f"  Saved to: {filename}")
                
            return result
        else:
            error = response.json()
            print(f"✗ Error: {error.get('error', 'Unknown error')}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
        return None

def check_health():
    """Check if the API is running"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✓ API is healthy and running")
            return True
        return False
    except:
        print("✗ API is not responding. Make sure it's running.")
        return False

def list_models():
    """List available models"""
    try:
        response = requests.get(f"{API_URL}/models", timeout=5)
        if response.status_code == 200:
            models = response.json()
            print("\n📋 Available Models:")
            print("\nStability AI Models:")
            for model in models['stability_models']:
                print(f"  - {model}")
            print("\nAmazon Titan Models:")
            for model in models['amazon_models']:
                print(f"  - {model}")
            return models
    except Exception as e:
        print(f"✗ Error listing models: {e}")
        return None

if __name__ == "__main__":
    print("=== Bedrock Image API Client ===\n")
    
    # Check health
    if not check_health():
        print("\nPlease start the API server first:")
        print("  python bedrock_image_api.py")
        exit(1)
    
    # List available models
    list_models()
    
    print("\n" + "="*40)
    print("Example 1: Generate with default settings")
    print("="*40)
    
    # Example 1: Simple generation with defaults
    result = generate_image(
        prompt="A serene mountain landscape at sunset with a calm lake reflection",
        # Uncomment and add your AWS credentials if not using default AWS CLI credentials:
        # aws_access_key="YOUR_ACCESS_KEY",
        # aws_secret_key="YOUR_SECRET_KEY",
        # region="us-west-2"
    )
    
    print("\n" + "="*40)
    print("Example 2: Generate with custom settings")
    print("="*40)
    
    # Example 2: Custom settings
    result = generate_image(
        prompt="A futuristic cityscape with flying cars and neon lights",
        model="amazon.titan-image-generator-v2:0",
        width=1024,
        height=768,
        cfg_scale=8,
        steps=40,
        seed=42,
        # aws_access_key="YOUR_ACCESS_KEY",
        # aws_secret_key="YOUR_SECRET_KEY"
    )
    
    print("\n✓ Done! Check your current directory for generated images.")
