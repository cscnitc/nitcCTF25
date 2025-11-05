"""
Train Clean CNN Model on MNIST Dataset
This script downloads MNIST if not present and trains a clean CNN model.
"""

import os
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
import matplotlib.pyplot as plt


# Define the CNN model (same architecture as in notebook)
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


def print_sample_images(images, labels, preds, n=3):
    """Print sample images with their labels and predictions"""
    fig = plt.figure(figsize=(6, 6))
    for i in range(min(n, len(images))):
        ax = fig.add_subplot(1, n, i+1)
        img = images[i].squeeze()
        ax.imshow(img, cmap='gray')
        pred = preds[i].argmax()
        ax.set_title(f"{labels[i].item()} -> {pred.item()}")
        ax.axis('off')
    plt.tight_layout()
    plt.savefig('training_samples.png')
    plt.close()
    print("Sample images saved to training_samples.png")


def plot_training_curves(train_accuracies, train_losses):
    """Plot training accuracy and loss curves"""
    epochs = range(1, len(train_accuracies) + 1)

    plt.figure(figsize=(12, 6))
    plt.subplot(1, 2, 1)
    plt.plot(epochs, train_accuracies, 'b', label='Training Accuracy')
    plt.title('Training Accuracy')
    plt.xlabel('Epochs')
    plt.ylabel('Accuracy')
    plt.legend()

    plt.subplot(1, 2, 2)
    plt.plot(epochs, train_losses, 'b', label='Training Loss')
    plt.title('Training Loss')
    plt.xlabel('Epochs')
    plt.ylabel('Loss')
    plt.legend()

    plt.tight_layout()
    plt.savefig('training_curves.png')
    plt.close()
    print("Training curves saved to training_curves.png")


def train_epoch(model, train_loader, loss_fn, optimizer, device, show_samples=False):
    """Train for one epoch"""
    model.train()
    train_loss = 0.0
    train_correct = 0
    train_total = 0

    for batch_idx, (imgs, labels) in enumerate(train_loader):
        imgs, labels = imgs.to(device), labels.to(device)

        preds = model(imgs)
        loss = loss_fn(preds, labels)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        train_loss += loss.item()
        _, predicted = torch.max(preds.data, 1)
        train_total += labels.size(0)
        train_correct += (predicted == labels).sum().item()

        # Print sample images from first batch
        if batch_idx == 0 and show_samples:
            print_sample_images(imgs.cpu(), labels.cpu(), preds.cpu(), n=3)

    train_loss /= len(train_loader)
    train_acc = train_correct / train_total

    return train_loss, train_acc


def evaluate_model(model, test_loader, loss_fn, device):
    """Evaluate the model on test set"""
    model.eval()
    test_loss = 0.0
    test_correct = 0
    test_total = 0

    with torch.no_grad():
        for imgs, labels in test_loader:
            imgs, labels = imgs.to(device), labels.to(device)
            preds = model(imgs)
            loss = loss_fn(preds, labels)

            test_loss += loss.item()
            _, predicted = torch.max(preds.data, 1)
            test_total += labels.size(0)
            test_correct += (predicted == labels).sum().item()

    test_loss /= len(test_loader)
    test_acc = test_correct / test_total

    return test_loss, test_acc


def main():
    # Configuration
    NUM_EPOCHS = 10
    BATCH_SIZE = 64
    LEARNING_RATE = 0.001
    DATA_DIR = './data'
    SAVE_DIR = './clean_models'

    print("=" * 60)
    print("CNN Training on MNIST Dataset")
    print("=" * 60)

    # Setup device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"\nUsing device: {device}")

    # Create directories
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(SAVE_DIR, exist_ok=True)

    # Load MNIST dataset (will download if not present)
    print(f"\nLoading MNIST dataset from {DATA_DIR}...")
    transform = transforms.Compose([transforms.ToTensor()])

    train_dataset = datasets.MNIST(
        DATA_DIR, 
        train=True, 
        download=True, 
        transform=transform
    )
    test_dataset = datasets.MNIST(
        DATA_DIR, 
        train=False, 
        download=True, 
        transform=transform
    )

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False)

    print(f"Training samples: {len(train_dataset)}")
    print(f"Test samples: {len(test_dataset)}")

    # Initialize model
    print("\nInitializing model...")
    model = CNN().to(device)
    print(model)

    optimizer = optim.Adam(model.parameters(), lr=LEARNING_RATE)
    loss_fn = nn.NLLLoss()

    # Training loop
    print(f"\n{'=' * 60}")
    print(f"Starting training for {NUM_EPOCHS} epochs...")
    print(f"{'=' * 60}\n")

    train_accuracies = []
    train_losses = []

    for epoch in range(NUM_EPOCHS):
        print(f"Epoch {epoch+1}/{NUM_EPOCHS}")
        print("-" * 60)

        # Train
        train_loss, train_acc = train_epoch(
            model, train_loader, loss_fn, optimizer, device, 
            show_samples=(epoch == 0)  # Show samples only in first epoch
        )

        # Evaluate on test set
        test_loss, test_acc = evaluate_model(model, test_loader, loss_fn, device)

        train_accuracies.append(train_acc)
        train_losses.append(train_loss)

        print(f"Train Loss: {train_loss:.4f}, Train Accuracy: {train_acc:.4f}")
        print(f"Test Loss: {test_loss:.4f}, Test Accuracy: {test_acc:.4f}\n")

    # Plot training curves
    print("Generating training curves...")
    plot_training_curves(train_accuracies, train_losses)

    # Save model
    model_path = os.path.join(SAVE_DIR, 'clean_model.pth')
    torch.save(model.state_dict(), model_path)
    print(f"\n{'=' * 60}")
    print(f"Training complete!")
    print(f"Model saved to: {model_path}")
    print(f"Final Test Accuracy: {test_acc:.4f}")
    print(f"{'=' * 60}")


if __name__ == '__main__':
    main()
