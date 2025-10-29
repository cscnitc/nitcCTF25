from io import BytesIO
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn
import os
import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from score import score_predictions
from dotenv import load_dotenv

app = FastAPI()

load_dotenv()

# configuration
SECRET_DIR = os.environ.get('SECRET_DIR', 'model')
THRESHOLD = float(os.environ.get('SCORE_THRESHOLD', '0.95'))
FLAG = os.environ.get('CTF_FLAG', 'nitc{extracted_the_brain}')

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

_model = SecretModel()
weights_path = os.path.join(SECRET_DIR, 'secret_weights.pt')
if os.path.exists(weights_path):
    _model.load_state_dict(torch.load(weights_path, map_location='cpu'))
_model.eval()

labels_path = os.path.join(SECRET_DIR, 'test_labels.csv')
_labels_df = pd.read_csv(labels_path) if os.path.exists(labels_path) else pd.DataFrame()

class PredictReq(BaseModel):
    input: list


@app.get('/info')
async def info():
    """Return model architecture and submission format info."""
    info = {
        'input_dim': 4,
        'hidden': 64,
        'out': 3,
        'n_classes': 3,
        'predict': {
            'method': 'POST',
            'path': '/predict',
            'body': {'input': '[float, float, float, float]'}
        },
        'submit_predictions': {
            'method': 'POST',
            'path': '/submit_preds',
            'form': ['team (str)', 'file (CSV with id and prob0..probN)']
        }
    }
    return JSONResponse(info)

@app.post('/predict')
async def predict(req: PredictReq):
    x = np.array(req.input, dtype=np.float32)
    if x.ndim != 1:
        raise HTTPException(status_code=400, detail='input must be a 1-D array')
    x_t = torch.tensor([x])
    with torch.no_grad():
        probs = _model(x_t).numpy().tolist()[0]
    # set highest probability to 1.0 and others to 0.0 (one-hot)
    max_idx = int(np.asarray(probs).argmax())
    one_hot = [1.0 if i == max_idx else 0.0 for i in range(len(probs))]
    return JSONResponse({'output': one_hot})

@app.post('/submit_model')
async def submit_model(team: str = Form(...), model: UploadFile = File(...)):
    """Accept an uploaded PyTorch model (state_dict) and evaluate it on the hidden test set.

    Expected: the uploaded file should be a PyTorch state_dict compatible with the model
    architecture defined by `SecretModel`. The server will load the state_dict into a fresh
    `SecretModel`, run predictions on the secret test inputs, compute the scoring metric, and
    return the score (and the flag if the threshold is met).
    """
    contents = await model.read()

    # load uploaded object
    try:
        loaded = torch.load(BytesIO(contents), map_location='cpu')
    except Exception as e:
        raise HTTPException(status_code=400, detail=f'could not load PyTorch file: {e}')

    # instantiate a fresh model matching the architecture
    try:
        submitted_model = SecretModel()
        if isinstance(loaded, dict):
            # assume state_dict
            submitted_model.load_state_dict(loaded)
        elif isinstance(loaded, nn.Module):
            # the uploader saved an entire module object (unlikely unless class name matches); use it
            submitted_model = loaded
        else:
            raise ValueError('uploaded object is not a state_dict or nn.Module')
    except Exception as e:
        raise HTTPException(status_code=400, detail=f'incompatible model file: {e}')

    submitted_model.eval()

    # load secret test inputs
    inputs_path = os.path.join(SECRET_DIR, 'test_inputs.csv')
    if not os.path.exists(inputs_path):
        raise HTTPException(status_code=500, detail='server missing test inputs')

    try:
        inputs_df = pd.read_csv(inputs_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f'could not read test inputs: {e}')

    if 'id' not in inputs_df.columns:
        raise HTTPException(status_code=500, detail='test inputs missing id column')

    feat_cols = [c for c in inputs_df.columns if c.startswith('feat')]
    if not feat_cols:
        raise HTTPException(status_code=500, detail='test inputs missing feature columns')

    X = torch.tensor(inputs_df[feat_cols].values.astype(np.float32))
    with torch.no_grad():
        try:
            preds = submitted_model(X)
            probs = preds.numpy()
        except Exception as e:
            raise HTTPException(status_code=400, detail=f'error running model on test inputs: {e}')

    # build predictions dataframe
    n_classes = probs.shape[1]
    pred_cols = [f'prob{i}' for i in range(n_classes)]
    preds_df = pd.DataFrame(probs, columns=pred_cols)
    preds_df.insert(0, 'id', inputs_df['id'].values)

    if _labels_df.empty:
        raise HTTPException(status_code=500, detail='server missing secret labels')

    labels_keep = _labels_df[['id'] + [c for c in _labels_df.columns if c.startswith('prob')]].copy()
    preds_keep = preds_df[['id'] + pred_cols].copy()

    result = score_predictions(preds_keep, labels_keep, method='top1')
    if 'error' in result:
        return JSONResponse(result)

    score = result.get('score')
    response = {'team': team, 'score': score}
    if score >= THRESHOLD:
        response['flag'] = FLAG
    return JSONResponse(response)

if __name__ == '__main__':
    uvicorn.run('server:app', host='0.0.0.0', port=8000, reload=False)
