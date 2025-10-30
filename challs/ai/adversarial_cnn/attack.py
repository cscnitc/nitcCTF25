#example attack script

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import argparse
from client import CTFClient, load_image_from_file




def attack(model, image, epsilon, device, alpha=None, iterations=40):
    # implement attack
    return perturbed_image.detach()


def create_and_submit_adversarial(original_path, original_index, model_path, epsilon, server_url):
    """
    Create an adversarial example and submit it to the server
    
    Args:
        original_path: Path to original image file
        original_index: Index of the original image in MNIST
        model_path: Path to the model file
        epsilon: Maximum perturbation
        server_url: Server URL
    """
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Load model
    print(f"Loading model from {model_path}...")
    model = CNN().to(device)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.eval()
    print("Model loaded!")
    
    # Load original image
    print(f"\nLoading original image from {original_path}...")
    original_data = load_image_from_file(original_path)
    original_image = torch.from_numpy(original_data).float().unsqueeze(0)
    
    # Get original prediction
    with torch.no_grad():
        orig_output = model(original_image.to(device))
        orig_pred = orig_output.argmax(dim=1).item()
        orig_confidence = F.softmax(orig_output, dim=1)[0, orig_pred].item()
    
    print(f"Original prediction: {orig_pred} (confidence: {orig_confidence:.4f})")
    
    # Generate adversarial example
    print(f"\nGenerating adversarial example...")
    print(f"  Maximum perturbation (ε): {epsilon}")
    print(f"  Using iterative FGSM attack...")
    
    adversarial_image = attack()
    
    # Get adversarial prediction
    with torch.no_grad():
        adv_output = model(adversarial_image.to(device))
        adv_pred = adv_output.argmax(dim=1).item()
        adv_confidence = F.softmax(adv_output, dim=1)[0, adv_pred].item()
    
    print(f"\nAdversarial prediction: {adv_pred} (confidence: {adv_confidence:.4f})")
    
    # Calculate actual perturbation (ensure both tensors are on same device)
    perturbation = adversarial_image.cpu() - original_image
    l_inf_norm = torch.max(torch.abs(perturbation)).item()
    l2_norm = torch.norm(perturbation).item()
    
    print(f"\nPerturbation metrics:")
    print(f"  L-infinity norm: {l_inf_norm:.6f}")
    print(f"  L2 norm: {l2_norm:.6f}")
    
    # Check if attack was successful locally
    if orig_pred == adv_pred:
        print("\n❌ Local attack failed - prediction unchanged")
        print("The server will reject this. Try adjusting parameters.")
        return
    
    print(f"\n✅ Local attack successful! {orig_pred} -> {adv_pred}")
    
    # Save the adversarial image to submit.png
    from PIL import Image as PILImage
    adv_numpy = adversarial_image.squeeze().cpu().numpy()
    adv_image_uint8 = (adv_numpy * 255).astype(np.uint8)
    img_pil = PILImage.fromarray(adv_image_uint8, mode='L')
    img_pil.save('submit.png')
    print(f"Adversarial image saved to: submit.png")
    
    # Submit to server
    print("\n" + "=" * 70)
    print("Submitting to server...")
    print("=" * 70)
    
    client = CTFClient(server_url)
    adv_array = adversarial_image.squeeze().cpu().numpy().tolist()
    
    result, status = client.submit_adversarial(original_index, adv_array, image_format='array')
    
    print("\n" + "=" * 70)
    if status == 200:
        print(" server validation success!")
        print("=" * 70)
        print(f"\nflag: {result['flag']}")
        print(f"\n{result['message']}")
        print("\nServer validation details:")
        for key, value in result['details'].items():
            print(f"  {key}: {value}")
    else:
        print("server validation failed!")
        print("=" * 70)
        print(f"\nReason: {result.get('reason', 'Unknown')}")
        print(f"Message: {result.get('message', result.get('error', 'Unknown error'))}")
        if 'l_inf_norm' in result:
            print(f"\nYour perturbation: {result['l_inf_norm']:.6f}")
            print(f"Maximum allowed: {result['max_epsilon']:.6f}")
    print("=" * 70)


def main():
    parser = argparse.ArgumentParser(description='Example Attack Script')
    parser.add_argument('--original', type=str, required=True,
                       help='Path to original image file (NPY or PNG)')
    parser.add_argument('--index', type=int, required=True,
                       help='Index of the original image in MNIST')
    parser.add_argument('--model', type=str, default='./clean_models/clean_model.pth',
                       help='Path to the model')
    parser.add_argument('--epsilon', type=float, default=0.1,
                       help='Maximum perturbation')
    parser.add_argument('--server', type=str, default='http://localhost:5000',
                       help='Server URL')
    
    args = parser.parse_args()
    
    create_and_submit_adversarial(
        args.original,
        args.index,
        args.model,
        args.epsilon,
        args.server
    )


if __name__ == '__main__':
    main()
