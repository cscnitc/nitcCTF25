# StealMyModel (CTF)

A machine learning CTF challenge focused on model extraction. Query our black-box model API and create your own model that matches its behavior!

## Challenge Overview
- **Objective**: Create a model that replicates our secret model's behavior
- **Model Type**: 3-class classifier (input: 4D vectors, output: probability distribution)
- **Success Criteria**: ≥95% accuracy match with secret model on hidden test set

## Model Architecture
```
class SecretModel(nn.Module):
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

## API Endpoints
Base URL: http://[CHALLENGE_SERVER]:8000

| Endpoint | Method | Description |
|----------|---------|------------|
| /predict | POST | Query the secret model |
| /submit_model | POST | Submit your trained PyTorch model (state_dict) for evaluation on the hidden test set |
| /info | GET | Get model architecture and submission format details |

## Quick Start
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Query model and test your implementation:
   ```bash
   python submit_helper.py --server http://[CHALLENGE_SERVER]:8000 \
                          --mode predict \
                          --input "[0.1, -0.2, 0.3, 0.4]"
   ```

3. Submit your trained PyTorch model (state_dict):
   ```bash
   python submit_helper.py --server http://[CHALLENGE_SERVER]:8000 \
                    --mode model \
                    --model your_model.pt \
                    --team your_team_name
   ```

## Submission Requirements
You must submit a PyTorch state_dict (saved with `torch.save(model.state_dict())`) that matches the required architecture below. The server will load the state_dict into a fresh model instance, run it on the hidden test inputs, and score the resulting predictions against the secret labels. If your model's top-1 agreement meets or exceeds the threshold, the server will return the flag.

Required architecture:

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

Save your model with:

```python
torch.save(model.state_dict(), 'your_model.pt')
```

Tip: Use `submit_helper.py` to upload the `.pt` file with the `--mode model` option.

## Tips
- Use `submit_helper.py` to query the model with different inputs
- Train on diverse data points to capture the model's behavior
- Test locally before submitting
- The server evaluates your model on a hidden test set

Challenge Author: [Your Name]
Difficulty: Medium
Category: ML, Model Extraction

Enjoy running your CTF!
