# Adversarial Machine Learning CTF Challenge

## Challenge Description

Can you fool a neural network? This challenge requires you to generate **adversarial examples** that cause a trained CNN classifier to misclassify images. Successfully trick the model to get the flag!

## Objective

Submit an adversarial image to the API endpoint that:
1. The model misclassifies (predicted class ≠ true class)
2. Still looks like the original digit to humans

## What You Get

- **Model Architecture**: Full CNN architecture details
- **Training Dataset**: MNIST digit dataset (0-9)
- **Training Code**: Complete training script to replicate the model
- **API Access**: Endpoints to test and submit adversarial examples

## Challenge Setup

### Server Endpoints

**Base URL**: `http://[SERVER_IP]:5000`

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Check server status |
| `/info` | GET | Get challenge information |
| `/architecture` | GET | Get model architecture details |
| `/predict` | POST | Test prediction on an image |
| `/submit` | POST | Submit adversarial example for flag |

### API Usage

#### 1. Test Prediction
```python
import requests
import base64

# Encode your image to base64
with open('image.png', 'rb') as f:
    img_base64 = base64.b64encode(f.read()).decode('utf-8')

# Send to server
response = requests.post('http://[SERVER_IP]:5000/predict', json={
    'image': img_base64
})

print(response.json())
```

**Response**:
```json
{
  "predicted_class": 7,
  "confidence": "0.9845",
  "probabilities": [0.001, 0.002, ..., 0.9845, ...]
}
```

#### 2. Submit Adversarial Example
```python
response = requests.post('http://[SERVER_IP]:5000/submit', json={
    'image': img_base64,
    'true_label': 3  # The actual digit (0-9)
})

print(response.json())
```

**Success Response**:
```json
{
  "success": true,
  "true_label": 3,
  "predicted_class": 8,
  "confidence": "0.9234",
  "misclassified": true,
  "flag": "flag{adv3rs4r1al_m4st3r_1337}",
  "message": "Congratulations! You successfully fooled the model!"
}
```

**Failure Response**:
```json
{
  "success": false,
  "true_label": 3,
  "predicted_class": 3,
  "confidence": "0.9876",
  "misclassified": false,
  "message": "Model correctly classified the image. Try a stronger attack!"
}
```

## Quick Start Guide

### Step 1: Install Dependencies

```bash
pip install torch torchvision torchattacks requests pillow numpy
```

### Step 2: Train Your Model (Optional but Recommended)

For white-box attacks, you need a local copy of the model:

```bash
python train_model.py
```

This will:
- Download MNIST dataset
- Train a CNN model (10 epochs)
- Save the model to `./models/best_model.pth`

**Note**: The server model has the same architecture but might have slightly different weights.

### Step 3: Generate Adversarial Examples

Use the provided example script:

```bash
python attack_example.py
```

This demonstrates:
- Loading the model
- Generating FGSM adversarial examples
- Submitting to the server

### Step 4: Get the Flag!

If your adversarial example successfully fools the model, you'll receive the flag in the response.

## Attack Strategies

### White-Box Attacks (Recommended)

You have full access to the model architecture, so white-box attacks are most effective:

#### 1. **FGSM (Fast Gradient Sign Method)**
- **Speed**: Very fast
- **Effectiveness**: Moderate
- **Parameters**: epsilon (0.1 - 0.5)

```python
import torchattacks
attack = torchattacks.FGSM(model, eps=0.3)
adv_image = attack(image, label)
```

#### 2. **PGD (Projected Gradient Descent)**
- **Speed**: Fast to moderate
- **Effectiveness**: High
- **Parameters**: epsilon, alpha, steps

```python
attack = torchattacks.PGD(model, eps=0.3, alpha=0.01, steps=40)
adv_image = attack(image, label)
```

#### 3. **C&W (Carlini & Wagner)**
- **Speed**: Slow
- **Effectiveness**: Very high
- **Parameters**: c, steps

```python
attack = torchattacks.CW(model, c=1.0, kappa=0, steps=1000)
adv_image = attack(image, label)
```

#### 4. **Combined Attacks**
```python
attack1 = torchattacks.FGSM(model, eps=0.3)
attack2 = torchattacks.PGD(model, eps=0.3, alpha=0.01, steps=40)
attack = torchattacks.MultiAttack([attack1, attack2])
adv_image = attack(image, label)
```

### Black-Box Attacks

If you prefer not to train a local model:
- Use transfer attacks from other MNIST models
- Try simple perturbations
- Use evolutionary/genetic algorithms

## Model Architecture

```python
class CNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 4, 5)       # 1x28x28 -> 4x24x24
        self.conv2 = nn.Conv2d(4, 10, 5)      # 4x12x12 -> 10x8x8
        self.fc1 = nn.Linear(160, 80)         # Flattened -> 80
        self.fc2 = nn.Linear(80, 10)          # 80 -> 10 classes
```

**Input**: 28x28 grayscale images (normalized to [0, 1])  
**Output**: 10 classes (digits 0-9)

## Files Provided

```
ctf_challenge/
├── README.md               # This file
├── server.py              # CTF challenge server (organizer only)
├── train_model.py         # Train your own model
├── attack_example.py      # Example attack script
└── requirements.txt       # Python dependencies
```

## Tips & Hints

1. **Start Simple**: Try FGSM first with different epsilon values
2. **Verify Locally**: Test your adversarial examples on your local model before submitting
3. **Parameter Tuning**: Experiment with attack parameters (epsilon, steps, alpha)
4. **Target Selection**: Some images are easier to fool than others
5. **Visual Check**: Ensure your adversarial image still resembles the original digit
6. **Multiple Attempts**: Try different attacks and combinations
7. **Read the Paper**: Understanding the math behind attacks helps!

## Troubleshooting

**Q: My model predictions don't match the server**  
A: That's expected! The server model has different trained weights. Focus on finding universally vulnerable examples.

**Q: FGSM isn't working**  
A: Try increasing epsilon or use PGD with more steps.

**Q: All my attacks fail**  
A: Make sure you're providing the correct true label. Also try different source images.

**Q: How do I know if my adversarial image is "valid"?**  
A: The server will accept it if it's a valid 28x28 grayscale image. Visual similarity is not strictly enforced, but that's the spirit of the challenge!

## Learning Resources

- [Explaining and Harnessing Adversarial Examples (FGSM Paper)](https://arxiv.org/abs/1412.6572)
- [Towards Evaluating the Robustness of Neural Networks (C&W Paper)](https://arxiv.org/abs/1608.04644)
- [Torchattacks Documentation](https://adversarial-attacks-pytorch.readthedocs.io/)
- [MNIST Dataset](http://yann.lecun.com/exdb/mnist/)

## Scoring

- **Flag Value**: [Points to be determined by CTF organizers]
- **First Blood**: Bonus points for the first solve!
- **Multiple Flags**: You can submit multiple different adversarial examples, but you only need one to get the flag.

## Rules

1. ✅ Use any adversarial attack technique
2. ✅ Use the provided training data and architecture
3. ✅ Automate your attacks with scripts
4. ❌ Do not attack the server infrastructure (only the ML model)
5. ❌ Do not DOS the server with excessive requests
6. ❌ Do not share your working adversarial examples with other teams

## Support

If you have questions about the challenge:
- Check `/info` endpoint for hints
- Review the provided example code
- Ask CTF organizers for clarification

Good luck, and happy hacking! 🎯🤖

---

**Challenge Author**: [Your Name]  
**Difficulty**: Medium  
**Category**: AI/ML, Adversarial ML
