# Adversarial Machine Learning Challenge

## Challenge Information

**Category:** Artificial Intelligence / Machine Learning  
**Difficulty:** Medium  
**Points:** 500

## Description

This challenge involves adversarial attacks against a Convolutional Neural Network (CNN) trained on the MNIST digit classification dataset. Your objective is to generate adversarial examples that successfully fool the model into making incorrect predictions while keeping the perturbations within specified bounds.

## Objective

Generate an adversarial image that satisfies the following conditions:

1. The model's prediction on the adversarial image differs from its prediction on the original image (misclassification)
2. The L-infinity norm of the perturbation is less than or equal to 0.2
3. All pixel values remain within the valid range [0, 1]

Successfully meeting these criteria will award you the flag.

## Challenge Setup

### Server Endpoints

The challenge server provides the following API endpoints:

- **GET** `/` - API documentation
- **GET** `/health` - Server health check and status
- **GET** `/get_challenge?index=<N>` - Retrieve a challenge image from MNIST test set
- **POST** `/submit` - Submit your adversarial example for validation

### Submission Format

Submit adversarial examples via POST request to `/submit` with the following JSON payload:

```json
{
    "original_index": <int>,
    "adversarial_image": <array or base64>,
    "format": "array"
}
```

## Local Setup Instructions

### Prerequisites

- Python 3.8 or higher
- PyTorch and related dependencies

### Installation

1. Install required dependencies:

```bash
pip install -r requirements.txt
```

### Training Your Own Model

To perform white-box attacks, you should train a local copy of the model with the same architecture as the server model:

```bash
python train.py
```

This script will:
- Download the MNIST dataset automatically
- Train a CNN model for 10 epochs
- Save the trained model to `clean_models/clean_model.pth`
- Generate training curves showing accuracy and loss

The model architecture consists of:
- Two convolutional layers (1→4→10 channels)
- Two fully connected layers (160→80→10 units)
- ReLU activations and max pooling
- Log-softmax output layer

Training typically takes 5-10 minutes on a CPU and achieves approximately 97-98% accuracy on the test set.

## Attack Strategy

### Recommended Approaches

#### 1. Fast Gradient Sign Method (FGSM)
A single-step attack that perturbs the image in the direction of the gradient:
- Fast to compute
- Moderate effectiveness
- Good starting point

#### 2. Projected Gradient Descent (PGD)
An iterative attack that repeatedly applies small perturbations:
- Higher success rate than FGSM
- More computationally intensive
- Typically 10-100 iterations

#### 3. Carlini & Wagner (C&W)
An optimization-based attack that minimizes perturbation while ensuring misclassification:
- Highest success rate
- Slowest computation time
- Recommended for difficult cases

### Attack Parameters

- **Epsilon (ε):** Maximum perturbation magnitude (challenge limit: 0.2)
- **Alpha (α):** Step size for iterative attacks (typically ε/10)
- **Iterations:** Number of attack steps (typically 40-100 for PGD)

## Example Workflow

1. Retrieve a challenge image:
```bash
curl http://server:5000/get_challenge?index=0
```

2. Train your local model:
```bash
python train.py
```

3. Generate and submit an adversarial example:
```bash
python solution.py --original <image_file> --index <image_index> --epsilon 0.15 --server http://server:5000
```

4. If successful, the server will return the flag in the response.

## Validation Criteria

The server performs the following checks on submitted adversarial examples:

1. **Perturbation Bound:** L-infinity norm ≤ 0.2
2. **Valid Range:** All pixel values in [0, 1]
3. **Misclassification:** Model prediction must change

All three conditions must be satisfied to receive the flag.

## Tips

- Start with simple attacks (FGSM) before moving to more complex methods
- Test your adversarial examples locally before submitting to the server
- The model architecture and training procedure are provided, allowing for white-box attacks
- Not all images are equally vulnerable; try different source images if needed
- Higher epsilon values generally increase attack success rate but may exceed the allowed bound
- Iterative attacks (PGD, C&W) typically outperform single-step methods (FGSM)

## Additional Resources

- FGSM Paper: [Explaining and Harnessing Adversarial Examples](https://arxiv.org/abs/1412.6572)
- PGD Paper: [Towards Deep Learning Models Resistant to Adversarial Attacks](https://arxiv.org/abs/1706.06083)
- C&W Paper: [Towards Evaluating the Robustness of Neural Networks](https://arxiv.org/abs/1608.04644)

## Challenge Rules

- You may use any adversarial attack technique or library
- White-box attacks are permitted and encouraged
- Do not attack the server infrastructure; only target the ML model
- Rate limiting may be in effect to prevent abuse
- Sharing adversarial examples with other participants is prohibited

## Flag Format

`NCTF{...}`

## Contact

For questions or technical issues with the challenge, contact the CTF organizers through the official communication channels.
