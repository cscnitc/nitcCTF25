import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from submit_helper import query_predict, submit_model
from tqdm import tqdm
import json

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

def collect_data(server_url, n_samples=50):
    # Generate random inputs
    X = np.random.uniform(-1, 1, size=(n_samples, 4)).astype(np.float32)
    y = []
    
    # Query the model API for each input with progress bar
    for x in tqdm(X, desc="Collecting data", unit="samples"):
        pred = query_predict(server_url, x.tolist())
        y.append(pred)
    
    return torch.tensor(X), torch.tensor(y)

def train_model(server_url="http://localhost:8000"):
    # Collect training data
    print("Collecting training data...")
    X, y = collect_data(server_url)
    
    # Create and train model
    print("Training model...")
    model = Solution()
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters())
    
    n_epochs = 2
    batch_size = 32
    
    progress_bar = tqdm(range(n_epochs), desc="Training")
    for epoch in progress_bar:
        epoch_loss = 0
        for i in range(0, len(X), batch_size):
            batch_X = X[i:i+batch_size]
            batch_y = y[i:i+batch_size]
            
            optimizer.zero_grad()
            outputs = model(batch_X)
            loss = criterion(outputs, batch_y)
            loss.backward()
            optimizer.step()
            
            epoch_loss += loss.item()
        
        avg_loss = epoch_loss / (len(X) // batch_size)
        progress_bar.set_postfix({'loss': f'{avg_loss:.4f}'})
    
    # Save the model
    torch.save(model.state_dict(), "solution_model.pt")
    print("Model saved as solution_model.pt")
    
    # Submit the model
    result = submit_model(server_url, "solution_model.pt")
    print("Submission result:", result)

if __name__ == "__main__":
    train_model()

