import requests
import argparse
import json

def query_predict(server_url, input_vector):
    """Query the secret model with a single input vector."""
    r = requests.post(f'{server_url}/predict', 
                     json={'input': input_vector})
    r.raise_for_status()
    return r.json()['output']

def submit_model(server_url, model_path, team='team1'):
    """Submit a trained PyTorch model (state_dict) to the server."""
    with open(model_path, 'rb') as f:
        files = {'model': f}
        data = {'team': team}
        r = requests.post(f'{server_url}/submit_model', 
                         files=files, 
                         data=data)
    r.raise_for_status()
    return r.json()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--server', default='http://localhost:8000')
    parser.add_argument('--mode', choices=['predict', 'model'], required=True,
                       help='predict: query model, model: submit trained model file')
    parser.add_argument('--input', type=str,
                       help='For predict: JSON array of 4 floats. For model: path to .pt file')
    parser.add_argument('--model', help='Path to trained model .pt file')
    parser.add_argument('--team', default='team1')
    args = parser.parse_args()

    if args.mode == 'predict':
        if not args.input:
            raise SystemExit('--input required for predict mode')
        input_vector = json.loads(args.input)
        result = query_predict(args.server, input_vector)
        print(f"Model output: {result}")
    else:
        # model submission mode
        if not args.model:
            raise SystemExit('--model required for model submission')
        result = submit_model(args.server, args.model, team=args.team)
        print(f"Submission result: {result}")


