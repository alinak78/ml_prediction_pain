"""Exploratory symptom ablations on the existing retrospective participant split."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.metrics import average_precision_score
from src.holdout import template
from src.pipeline import model_pipeline
from src.literature_analysis import MC_BLOCKS

ROOT = Path(__file__).resolve().parents[1]
def main():
    run = ROOT/'reports/runs/retrospective_holdout'
    data = pd.read_csv(ROOT/'reports/runs/literature_factors/mcphases_features_private.csv')
    split = pd.read_csv(run/'split_private.csv')
    data = data.merge(split, on=['id','day'], validate='one_to_one')
    train = data[data.split == 'development'].reset_index(drop=True)
    test = data[data.split == 'test'].reset_index(drop=True)
    cols = ['previous_cramp_severity'] + MC_BLOCKS['somatic']
    full = joblib.load(run/'rf_symptoms_model_private.joblib')
    y = test.pain.to_numpy(int)
    base = full.predict_proba(test[cols])[:,1]
    recorded = pd.read_csv(run/'test_predictions_private.csv')
    recorded = recorded[(recorded.model == 'rf_symptoms') & (recorded.rule == 'fixed_0.5')]
    check = test[['id','day']].merge(recorded[['id','day','score']], on=['id','day'], validate='one_to_one')
    assert np.allclose(base, check.score)
    people = test.id.unique(); rng = np.random.default_rng(42)
    draws = [rng.choice(people, len(people), replace=True) for _ in range(5000)]
    groups = {p: np.flatnonzero(test.id.to_numpy()==p) for p in people}
    rows = []
    for col in MC_BLOCKS['somatic']:
        reduced = [c for c in cols if c != col]
        fit = model_pipeline(template('rf_symptoms')).fit(train[reduced], train.pain.astype(int))
        pred = fit.predict_proba(test[reduced])[:,1]
        full_ap = average_precision_score(y,base); reduced_ap = average_precision_score(y,pred)
        deltas = []
        for sample in draws:
            idx = np.concatenate([groups[p] for p in sample])
            if len(np.unique(y[idx])) == 2:
                deltas.append(average_precision_score(y[idx],base[idx])-average_precision_score(y[idx],pred[idx]))
        # Shuffle values and missingness together across test rows; fixed fitted model.
        drops = []
        for _ in range(100):
            shuffled = test[cols].copy()
            shuffled[col] = rng.permutation(shuffled[col].to_numpy())
            drops.append(full_ap-average_precision_score(y,full.predict_proba(shuffled)[:,1]))
        lo, hi = np.percentile(deltas,[2.5,97.5])
        rows.append(dict(symptom=col.removesuffix('_lag1'), full_ap=full_ap, reduced_ap=reduced_ap, delta=full_ap-reduced_ap, ci_low=lo, ci_high=hi, permutation_mean=float(np.mean(drops)), permutation_sd=float(np.std(drops))))
    out = {'status':'exploratory post-hoc analysis on previously inspected cohort', 'development_participants':int(train.id.nunique()), 'test_participants':int(test.id.nunique()), 'test_days':len(test), 'bootstrap_draws':5000, 'permutation_repeats':100, 'results':rows}
    (ROOT/'reports/individual_symptom_results.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__ == '__main__': main()
