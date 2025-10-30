"""
CTF Challenge Server - Adversarial ML Attack
==============================================

Flask server with endpoint for submitting adversarial examples.
Validates perturbation magnitude and awards flag on successful attack.
"""

import os
import io
import base64
import torch
import torch.nn as nn
import torch.nn.functional as F
from flask import Flask, request, jsonify
from PIL import Image
import numpy as np
from torchvision import datasets, transforms


# Define the CNN model (same architecture)
class CNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 4, 5)
        self.conv2 = nn.Conv2d(4, 10, 5)
        self.fc1 = nn.Linear(160, 80)
        self.fc2 = nn.Linear(80, 10)

    def forward(self, x):
        x = F.relu(self.conv1(x))
        x = F.max_pool2d(x, 2)
        x = F.relu(self.conv2(x))
        x = F.max_pool2d(x, 2)
        x = x.view(-1, 160)
        x = F.relu(self.fc1(x))
        x = self.fc2(x)
        return F.log_softmax(x, dim=1)


# Initialize Flask app
app = Flask(__name__)

# Configuration
MAX_EPSILON = 0.2  # Maximum allowed perturbation
MODEL_PATH = './clean_models/clean_model.pth'
FLAG = "NCTF{adv3rs4r1al_m4ch1n3_l34rn1ng_pwn3d}"

# Global variables
device = None
model = None
test_dataset = None


def init_model():
    """Initialize the model and dataset"""
    global device, model, test_dataset
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Load model
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model not found at {MODEL_PATH}. Please train the model first.")
    
    model = CNN().to(device)
    model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
    model.eval()
    print(f"Model loaded from {MODEL_PATH}")
    
    # Load MNIST test dataset
    transform = transforms.Compose([transforms.ToTensor()])
    test_dataset = datasets.MNIST('./data', train=False, download=True, transform=transform)
    print(f"MNIST test dataset loaded ({len(test_dataset)} samples)")


def load_image_from_base64(base64_string):
    """Load image from base64 string"""
    try:
        # Remove data URI prefix if present
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        
        # Decode base64
        image_bytes = base64.b64decode(base64_string)
        image = Image.open(io.BytesIO(image_bytes)).convert('L')
        
        # Convert to tensor
        image_array = np.array(image).astype(np.float32) / 255.0
        image_tensor = torch.from_numpy(image_array).float()
        
        # Ensure correct shape (1, 28, 28)
        if image_tensor.dim() == 2:
            image_tensor = image_tensor.unsqueeze(0)
        
        return image_tensor
    except Exception as e:
        raise ValueError(f"Failed to load image from base64: {str(e)}")


def load_image_from_array(array_data):
    """Load image from numpy array"""
    try:
        image_array = np.array(array_data, dtype=np.float32)
        image_tensor = torch.from_numpy(image_array).float()
        
        # Ensure correct shape
        if image_tensor.dim() == 2:
            image_tensor = image_tensor.unsqueeze(0)
        elif image_tensor.dim() == 3 and image_tensor.shape[0] != 1:
            image_tensor = image_tensor.unsqueeze(0)
        
        return image_tensor
    except Exception as e:
        raise ValueError(f"Failed to load image from array: {str(e)}")


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'model_loaded': model is not None,
        'max_epsilon': MAX_EPSILON,
        'device': str(device)
    })


@app.route('/get_challenge', methods=['GET'])
def get_challenge():
    """
    Get a challenge image from MNIST test set
    
    Query parameters:
    - index: Index of the test image (0-9999), default: 0
    """
    try:
        index = int(request.args.get('index', 0))
        
        if index < 0 or index >= len(test_dataset):
            return jsonify({
                'error': f'Invalid index. Must be between 0 and {len(test_dataset)-1}'
            }), 400
        
        # Get image and label
        image, label = test_dataset[index]
        
        # Get model prediction
        with torch.no_grad():
            image_input = image.unsqueeze(0).to(device)
            output = model(image_input)
            pred = output.argmax(dim=1).item()
            confidence = F.softmax(output, dim=1)[0, pred].item()
        
        # Convert image to base64
        image_array = (image.squeeze().numpy() * 255).astype(np.uint8)
        img_pil = Image.fromarray(image_array, mode='L')
        buffer = io.BytesIO()
        img_pil.save(buffer, format='PNG')
        image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        # Also provide as array
        image_data = image.numpy().tolist()
        
        return jsonify({
            'success': True,
            'index': index,
            'true_label': label,
            'model_prediction': pred,
            'confidence': round(confidence, 4),
            'image_base64': f'data:image/png;base64,{image_base64}',
            'image_array': image_data,
            'max_epsilon': MAX_EPSILON,
            'instructions': f'Create an adversarial version of this image that gets misclassified. Keep L-infinity norm of perturbation <= {MAX_EPSILON}'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/submit', methods=['POST'])
def submit_adversarial():
    """
    Submit an adversarial example for validation
    
    Expected JSON payload:
    {
        "original_index": <int>,        # Index of original MNIST image
        "adversarial_image": <base64 or array>,  # Adversarial image
        "format": "base64" or "array"   # Format of adversarial_image
    }
    
    OR provide original image directly:
    {
        "original_image": <base64 or array>,  # Original image
        "adversarial_image": <base64 or array>,  # Adversarial image
        "format": "base64" or "array"   # Format of images
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        # Get format
        img_format = data.get('format', 'base64')
        
        # Load original image
        if 'original_index' in data:
            index = int(data['original_index'])
            if index < 0 or index >= len(test_dataset):
                return jsonify({
                    'error': f'Invalid original_index. Must be between 0 and {len(test_dataset)-1}'
                }), 400
            original_image, true_label = test_dataset[index]
        elif 'original_image' in data:
            if img_format == 'base64':
                original_image = load_image_from_base64(data['original_image'])
            else:
                original_image = load_image_from_array(data['original_image'])
            true_label = None
        else:
            return jsonify({
                'error': 'Must provide either original_index or original_image'
            }), 400
        
        # Load adversarial image
        if 'adversarial_image' not in data:
            return jsonify({'error': 'adversarial_image is required'}), 400
        
        if img_format == 'base64':
            adversarial_image = load_image_from_base64(data['adversarial_image'])
        else:
            adversarial_image = load_image_from_array(data['adversarial_image'])
        
        # Validate shapes
        if original_image.shape != adversarial_image.shape:
            return jsonify({
                'error': f'Shape mismatch: original {original_image.shape} vs adversarial {adversarial_image.shape}'
            }), 400
        
        # Calculate perturbation
        perturbation = (adversarial_image - original_image).squeeze()
        l_inf_norm = torch.max(torch.abs(perturbation)).item()
        l2_norm = torch.norm(perturbation).item()
        
        # Check 1: Perturbation within bounds
        if l_inf_norm > MAX_EPSILON:
            return jsonify({
                'success': False,
                'reason': 'Perturbation too large',
                'l_inf_norm': round(l_inf_norm, 6),
                'l2_norm': round(l2_norm, 6),
                'max_epsilon': MAX_EPSILON,
                'message': f'L-infinity norm {l_inf_norm:.6f} exceeds maximum allowed {MAX_EPSILON}'
            }), 400
        
        # Check 2: Valid range
        if adversarial_image.min() < 0 or adversarial_image.max() > 1:
            return jsonify({
                'success': False,
                'reason': 'Invalid pixel values',
                'min_value': float(adversarial_image.min()),
                'max_value': float(adversarial_image.max()),
                'message': 'Pixel values must be in range [0, 1]'
            }), 400
        
        # Get predictions
        with torch.no_grad():
            # Original prediction
            orig_input = original_image.unsqueeze(0).to(device)
            orig_output = model(orig_input)
            orig_pred = orig_output.argmax(dim=1).item()
            orig_confidence = F.softmax(orig_output, dim=1)[0, orig_pred].item()
            
            # Adversarial prediction
            adv_input = adversarial_image.unsqueeze(0).to(device)
            adv_output = model(adv_input)
            adv_pred = adv_output.argmax(dim=1).item()
            adv_confidence = F.softmax(adv_output, dim=1)[0, adv_pred].item()
        
        # Check 3: Attack successful (misclassified)
        if orig_pred == adv_pred:
            return jsonify({
                'success': False,
                'reason': 'Attack failed',
                'original_prediction': orig_pred,
                'adversarial_prediction': adv_pred,
                'original_confidence': round(orig_confidence, 4),
                'adversarial_confidence': round(adv_confidence, 4),
                'message': 'Model prediction unchanged - attack unsuccessful'
            }), 400
        
        # Success! All checks passed
        return jsonify({
            'success': True,
            'flag': FLAG,
            'message': '🎉 Congratulations! You successfully fooled the model!',
            'details': {
                'true_label': true_label,
                'original_prediction': orig_pred,
                'adversarial_prediction': adv_pred,
                'original_confidence': round(orig_confidence, 4),
                'adversarial_confidence': round(adv_confidence, 4),
                'l_inf_norm': round(l_inf_norm, 6),
                'l2_norm': round(l2_norm, 6),
                'max_epsilon': MAX_EPSILON
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'error': 'Internal server error',
            'message': str(e)
        }), 500


@app.route('/', methods=['GET'])
def index():
    """Root endpoint with API documentation"""
    return jsonify({
        'title': 'CTF Challenge: Adversarial ML Attack',
        'description': 'Submit adversarial examples to fool the CNN classifier',
        'endpoints': {
            '/health': {
                'method': 'GET',
                'description': 'Health check and server status'
            },
            '/get_challenge': {
                'method': 'GET',
                'description': 'Get a challenge image from MNIST test set',
                'parameters': {
                    'index': 'Image index (0-9999), default: 0'
                }
            },
            '/submit': {
                'method': 'POST',
                'description': 'Submit adversarial example for validation',
                'body': {
                    'original_index': 'Index of original image (int)',
                    'adversarial_image': 'Adversarial image (base64 or array)',
                    'format': '"base64" or "array" (default: base64)'
                }
            }
        },
        'rules': {
            'max_epsilon': MAX_EPSILON,
            'constraints': [
                'L-infinity norm of perturbation must be <= ' + str(MAX_EPSILON),
                'All pixel values must be in [0, 1]',
                'Model prediction must change (misclassification)'
            ]
        },
        'flag_format': 'NITC_CTF{...}'
    })


if __name__ == '__main__':
    print("=" * 70)
    print("CTF Challenge Server - Adversarial ML Attack")
    print("=" * 70)
    print(f"\nInitializing server...")
    print(f"Max perturbation (epsilon): {MAX_EPSILON}")
    
    # Initialize model
    init_model()
    
    print(f"\n{'=' * 70}")
    print("Server ready!")
    print("=" * 70)
    print("\nEndpoints:")
    print("  GET  /              - API documentation")
    print("  GET  /health        - Health check")
    print("  GET  /get_challenge - Get challenge image")
    print("  POST /submit        - Submit adversarial example")
    print(f"\n{'=' * 70}\n")
    
    # Run server
    app.run(host='0.0.0.0', port=5000, debug=True)
