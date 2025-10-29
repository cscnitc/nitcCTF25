import pandas as pd
import numpy as np

def score_predictions(preds_df, labels_df, method='top1'):
    """Score predictions against true labels."""
    merged = labels_df.merge(preds_df, on='id', suffixes=('_true','_pred'))
    if merged.empty:
        return {'error': 'no matching ids'}

    if method == 'top1':
        true_probs = merged[[c for c in merged.columns if c.endswith('_true')]]
        pred_probs = merged[[c for c in merged.columns if c.endswith('_pred')]]
        true_top = np.array(true_probs.values).argmax(axis=1)
        pred_top = np.array(pred_probs.values).argmax(axis=1)
        acc = (true_top == pred_top).mean()
        return {'metric': 'top1_acc', 'score': float(acc)}
    elif method == 'mse':
        true_probs = merged[[c for c in merged.columns if c.endswith('_true')]]
        pred_probs = merged[[c for c in merged.columns if c.endswith('_pred')]]
        mse = ((true_probs.values - pred_probs.values) ** 2).mean()
        return {'metric': 'mse', 'score': float(mse)}
    else:
        return {'error': 'unknown method'}
