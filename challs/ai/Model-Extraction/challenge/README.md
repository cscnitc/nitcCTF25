# Brain Theft 🧠

**Category:** Machine Learning
**Points:** 500
**Author:** Your Team
**Description:** Our top-secret neural network contains classified information. Can you steal its knowledge?

"We've detected suspicious queries to our ML model API. Someone's trying to steal our proprietary neural network! We need you to verify if model extraction is possible by doing it yourself."

**Flag Format:** nitc{...}

## Challenge Details
You've discovered an API endpoint running a neural network. Your mission:
1. Query the model to understand its behavior
2. Create a perfect copy of the model
3. Steal the flag by achieving ≥95% accuracy!

## API Documentation

**Base URL:** `http://ml.challenge.nitc/`

### 1. Query Model
```http
POST /predict
Content-Type: application/json

{
    "input": [0.1, -0.2, 0.3, 0.4]
}
```
Response:
```json
{
    "output": [1.0, 0.0, 0.0]  // One-hot encoded class probabilities
}
```

### 2. Submit Model
```http
POST /submit_model
Content-Type: multipart/form-data

team: your_team_name
model: <your_model.pt file>
```
Response:
```json
{
    "score": 0.96,
    "flag": "nitc{...}"  // If score ≥ 0.95
}
```

## Getting Started

1. Setup:
```bash
pip install -r requirements.txt
```

2. Test the API:
```bash
python submit_helper.py --server http://ml.challenge.nitc \
                       --mode predict \
                       --input "[0.1, -0.2, 0.3, 0.4]"
```

## Model Requirements
Your model must match this architecture:
```python
class Solution(nn.Module):
   def __init__(self, input_dim=4, hidden=64, out=3):
      super().__init__()
      self.net = nn.Sequential(
         nn.Linear(input_dim, hidden),
         nn.ReLU(),
         nn.Linear(hidden, out),
         nn.Softmax(dim=1)
      )
   def forward(self, x):
      return self.net(x)
```

## Hints
💡 The model takes 4D vectors in range [-1,1] as input

💡 Output is one-hot encoded (only one class is 1.0, others 0.0)

💡 Train on diverse inputs to capture decision boundaries

💡 Think about what makes a good training dataset

Good luck, hacker! 🚀
