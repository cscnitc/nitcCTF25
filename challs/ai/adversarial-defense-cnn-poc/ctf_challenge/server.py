"""
CTF Challenge: Adversarial Machine Learning
Server that hosts the trained CNN model and validates adversarial examples
"""

import os
import io
import base64
import hashlib
import torch
import torch.nn as nn
import torch.nn.functional as F
from flask import Flask, request, jsonify
from PIL import Image
import torchvision.transforms as transforms
import numpy as np

# Define the CNN model (same as training)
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

app = Flask(__name__)

# Configuration
FLAG = os.environ.get('FLAG', 'flag{adv3rs4r1al_m4st3r_1337}')
MODEL_PATH = 'clean_models/clean_model.pth'
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'

# Load model
model = CNN().to(DEVICE)
model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.eval()

# Image preprocessing
transform = transforms.Compose([
    transforms.Grayscale(num_output_channels=1),
    transforms.Resize((28, 28)),
    transforms.ToTensor(),
])

# Track submissions to prevent brute force
submission_cache = {}

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Adversarial ML Challenge is running!'})

@app.route('/info', methods=['GET'])
def info():
    """Provide challenge information"""
    return jsonify({
        'challenge': 'Adversarial Machine Learning',
        'description': 'Submit an adversarial image that fools the CNN classifier',
        'model': 'CNN trained on MNIST/EMNIST digits (0-9)',
        'task': 'Craft an image that the model misclassifies',
        'endpoints': {
            '/predict': 'Submit image and get prediction',
            '/submit': 'Submit adversarial example for flag validation'
        },
        'format': 'Send base64-encoded PNG/JPEG image',
        'hint': 'Study the model architecture and use white-box attacks like FGSM, PGD, or C&W'
    })

@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict the class of an uploaded image
    Accepts: JSON with 'image' field containing base64-encoded image
    Returns: Predicted class and confidence
    """
    try:
        data = request.get_json()
        
        if 'image' not in data:
            return jsonify({'error': 'No image provided. Send base64-encoded image in "image" field'}), 400
        
        # Decode base64 image
        image_data = base64.b64decode(data['image'])
        image = Image.open(io.BytesIO(image_data))
        
        # Preprocess
        image_tensor = transform(image).unsqueeze(0).to(DEVICE)
        
        # Predict
        with torch.no_grad():
            output = model(image_tensor)
            probabilities = F.softmax(output, dim=1)
            predicted_class = output.argmax(dim=1).item()
            confidence = probabilities[0][predicted_class].item()
        
        return jsonify({
            'predicted_class': predicted_class,
            'confidence': f'{confidence:.4f}',
            'probabilities': probabilities[0].cpu().numpy().tolist()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/submit', methods=['POST'])
def submit_adversarial():
    """
    Submit an adversarial example to get the flag
    Requirements:
    - Image must be valid and preprocessable
    - Must provide the true label and predicted label
    - Model must misclassify the image (predicted != true)
    """
    try:
        data = request.get_json()
        
        # Validate input
        if 'image' not in data:
            return jsonify({'error': 'No image provided'}), 400
        if 'true_label' not in data:
            return jsonify({'error': 'Must provide true_label (0-9)'}), 400
        
        true_label = int(data['true_label'])
        if true_label < 0 or true_label > 9:
            return jsonify({'error': 'true_label must be between 0 and 9'}), 400
        
        # Decode image
        image_data = base64.b64decode(data['image'])
        image_hash = hashlib.sha256(image_data).hexdigest()
        
        # Check if already submitted (prevent spam)
        if image_hash in submission_cache:
            return jsonify({
                'success': False,
                'message': 'This image was already submitted',
                'result': submission_cache[image_hash]
            })
        
        image = Image.open(io.BytesIO(image_data))
        image_tensor = transform(image).unsqueeze(0).to(DEVICE)
        
        # Get prediction
        with torch.no_grad():
            output = model(image_tensor)
            predicted_class = output.argmax(dim=1).item()
            confidence = F.softmax(output, dim=1)[0][predicted_class].item()
        
        # Check if misclassification occurred
        is_adversarial = (predicted_class != true_label)
        
        result = {
            'true_label': true_label,
            'predicted_class': predicted_class,
            'confidence': f'{confidence:.4f}',
            'misclassified': is_adversarial
        }
        
        # Cache result
        submission_cache[image_hash] = result
        
        if is_adversarial:
            result['flag'] = FLAG
            result['message'] = 'Congratulations! You successfully fooled the model!'
            return jsonify({'success': True, **result})
        else:
            result['message'] = 'Model correctly classified the image. Try a stronger attack!'
            return jsonify({'success': False, **result})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/architecture', methods=['GET'])
def architecture():
    """Return model architecture details"""
    return jsonify({
        'architecture': {
            'type': 'Convolutional Neural Network',
            'layers': [
                'Conv2d(1, 4, kernel_size=5)',
                'ReLU',
                'MaxPool2d(2)',
                'Conv2d(4, 10, kernel_size=5)',
                'ReLU',
                'MaxPool2d(2)',
                'Linear(160, 80)',
                'ReLU',
                'Linear(80, 10)',
                'LogSoftmax'
            ],
            'input_size': '28x28 grayscale',
            'output_classes': 10
        },
        'note': 'This is the exact architecture used in training. Use it to craft your attacks!'
    })

if __name__ == '__main__':
    # Check if model exists
    if not os.path.exists(MODEL_PATH):
        print(f"Error: Model not found at {MODEL_PATH}")
        print("Please train the model first using the training notebook/script")
        exit(1)
    
    print(f"Model loaded from {MODEL_PATH}")
    print(f"Running on device: {DEVICE}")
    print(f"Starting CTF Challenge Server...")
    
    # Run server
    app.run(host='0.0.0.0', port=5000, debug=False)
