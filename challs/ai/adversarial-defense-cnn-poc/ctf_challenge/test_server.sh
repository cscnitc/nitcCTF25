#!/bin/bash

# Quick test script for the CTF challenge
# Tests all endpoints to ensure everything works

SERVER_URL="${1:-http://localhost:5000}"

echo "=========================================="
echo "Testing Adversarial ML CTF Challenge"
echo "Server: $SERVER_URL"
echo "=========================================="

echo -e "\n[1] Testing /health endpoint..."
curl -s "$SERVER_URL/health" | python3 -m json.tool

echo -e "\n[2] Testing /info endpoint..."
curl -s "$SERVER_URL/info" | python3 -m json.tool

echo -e "\n[3] Testing /architecture endpoint..."
curl -s "$SERVER_URL/architecture" | python3 -m json.tool

echo -e "\n[4] Testing /predict endpoint with sample image..."
# Create a simple test image (black 28x28)
python3 << 'EOF'
import base64
import io
import json
import requests
from PIL import Image
import numpy as np

# Create a simple test image
img = Image.new('L', (28, 28), color=128)
buffer = io.BytesIO()
img.save(buffer, format='PNG')
img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

# Test predict endpoint
response = requests.post('http://localhost:5000/predict', json={'image': img_base64})
print(json.dumps(response.json(), indent=2))
EOF

echo -e "\n=========================================="
echo "Tests completed!"
echo "If all endpoints responded, the server is working correctly."
echo "=========================================="
