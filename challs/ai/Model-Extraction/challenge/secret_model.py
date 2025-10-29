import argparse
import os
import numpy as np
import pandas as pd
import torch
import torch.nn as nn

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

def generate_dataset(n=5000, input_dim=4, seed=48):
    rng = np.random.RandomState(seed)
    X = rng.uniform(-1, 1, size=(n, input_dim)).astype(np.float32)
    return X

def create_secret(save_dir='secret_data', n_train=100, n_test=10):
    os.makedirs(save_dir, exist_ok=True)
    input_dim = 4
    # generate synthetic training dataset (not provided to players)
    X_train = generate_dataset(n=n_train, input_dim=input_dim, seed=1)
    model = SecretModel(input_dim=input_dim, hidden=64, out=3)

    # quick training with pseudo-labels
    import torch.optim as optim
    X = torch.tensor(X_train)
    def pseudo_label(x):
        s = np.sin(x[:, 0]*3.1) + np.cos(x[:,1]*2.2) + x[:,2]*x[:,3]
        bins = np.digitize(s, np.percentile(s, [33.33, 66.66]))
        return bins
    y_train = torch.tensor(pseudo_label(X_train), dtype=torch.long)

    criterion = nn.CrossEntropyLoss()
    opt = optim.Adam(model.parameters(), lr=1e-3)
    for epoch in range(200):
        opt.zero_grad()
        out = model(torch.tensor(X_train))
        loss = criterion(out, y_train)
        loss.backward()
        opt.step()

    # save model and generate test data
    torch.save(model.state_dict(), os.path.join(save_dir, 'secret_weights.pt'))

    X_test = generate_dataset(n=n_test, input_dim=input_dim, seed=1234)
    with torch.no_grad():
        preds = model(torch.tensor(X_test))
        probs = preds.numpy()

    # save test inputs and labels
    df_test = pd.DataFrame(X_test, columns=[f'feat{i}' for i in range(input_dim)])
    df_test.insert(0, 'id', np.arange(len(df_test)))
    df_test.to_csv(os.path.join(save_dir, 'test_inputs.csv'), index=False)

    df_labels = pd.DataFrame({
        'id': np.arange(len(df_test)),
        'prob0': probs[:,0],
        'prob1': probs[:,1],
        'prob2': probs[:,2]
    })
    df_labels.to_csv(os.path.join(save_dir, 'test_labels.csv'), index=False)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--save_dir', default='secret_data')
    parser.add_argument('--n_train', type=int, default=5000)
    parser.add_argument('--n_test', type=int, default=1000)
    args = parser.parse_args()
    create_secret(save_dir=args.save_dir, n_train=args.n_train, n_test=args.n_test)
