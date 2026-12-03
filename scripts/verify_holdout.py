"""Check saved test predictions, thresholds, leakage controls and public metrics."""
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (average_precision_score, balanced_accuracy_score,
                             confusion_matrix, f1_score)

from src.holdout import FEATURES, ROOT, THRESHOLDS, participant_split
from src.literature_analysis import add_mc_features
from src.pipeline import KEY, write_json


def verify():
    directory = ROOT/'reports/runs/retrospective_holdout'
    protocol_path = directory/'protocol.json'
    protocol = json.loads(protocol_path.read_text())
    summary = json.loads((ROOT/'reports/holdout_results.json').read_text())
    decisions = json.loads((directory/'frozen_decisions.json').read_text())
    assert hashlib.sha256(protocol_path.read_bytes()).hexdigest() == summary['protocol_sha256'] == decisions['protocol_sha256']
    assert hashlib.sha256((ROOT/'src/holdout.py').read_bytes()).hexdigest() == protocol['code_sha256'] == summary['code_sha256']
    frame, _, _, _, audit = add_mc_features()
    frame = frame.sort_values(KEY).reset_index(drop=True)
    assert hashlib.sha256(frame.to_csv(index=False).encode()).hexdigest() == protocol['input_sha256']
    assert audit['source_sha256'] == protocol['source_sha256']
    development_ids, test_ids = participant_split(frame.id)
    assert len(development_ids) == 33 and len(test_ids) == 9 and not development_ids & test_ids
    split = pd.read_csv(directory/'split_private.csv', dtype={'id': str})
    assert len(split) == len(frame) and not split.duplicated(KEY).any()
    assert set(split.loc[split.split.eq('test'), 'id']) == test_ids
    assert set(split.loc[split.split.eq('development'), 'id']) == development_ids
    development = frame.loc[frame.id.isin(development_ids)].reset_index(drop=True)
    test = frame.loc[frame.id.isin(test_ids)].reset_index(drop=True)
    predictions = pd.read_csv(directory/'test_predictions_private.csv', dtype={'id': str})
    oof = pd.read_csv(directory/'development_predictions_private.csv', dtype={'id': str})
    assert set(predictions.id) == test_ids and set(oof.id) == development_ids
    metrics = {(row['model'], row['rule']): row for row in summary['metrics']}
    for (name, rule), group in predictions.groupby(['model', 'rule']):
        assert len(group) == len(test) and not group.duplicated(KEY).any()
        matched = test[KEY+['pain']].merge(group, on=KEY, validate='one_to_one')
        np.testing.assert_array_equal(matched.pain, matched.target)
        expected = metrics[name, rule]
        for metric, value in [
            ('average_precision', average_precision_score(matched.target, matched.score)),
            ('balanced_accuracy', balanced_accuracy_score(matched.target, matched.predicted)),
            ('macro_f1', f1_score(matched.target, matched.predicted, average='macro')),
        ]:
            np.testing.assert_allclose(value, expected[metric], rtol=0, atol=1e-12)
        tn, fp, fn, tp = confusion_matrix(matched.target, matched.predicted, labels=[0, 1]).ravel()
        assert [tn, fp, fn, tp] == [expected[k] for k in ['tn', 'fp', 'fn', 'tp']]
    for name, columns in FEATURES.items():
        model = joblib.load(directory/(name+'_model_private.joblib'))
        assert model['scale'].n_samples_seen_ == len(development)
        expected_keep = development[columns].isna().mean().to_numpy() <= .6
        np.testing.assert_array_equal(model['missingness'].keep_, expected_keep)
        expected_medians = np.nanmedian(development[columns].to_numpy()[:, expected_keep], axis=0)
        np.testing.assert_allclose(model['impute'].statistics_, expected_medians, rtol=0, atol=1e-12)
        group = predictions.loc[predictions.model.eq(name) & predictions.rule.eq('fixed_0.5')]
        np.testing.assert_allclose(model.predict_proba(test[columns])[:, 1], group.score, rtol=0, atol=1e-12)
        inner = oof.loc[oof.model.eq(name)]
        assert len(inner) == len(development) and not inner.duplicated(KEY).any()
        assert inner.groupby('id').fold.nunique().eq(1).all() and inner.fold.nunique() == 5
        scores = np.array([balanced_accuracy_score(inner.target, inner.score >= threshold) for threshold in THRESHOLDS])
        selected = decisions['thresholds'][name]
        assert selected in THRESHOLDS
        assert abs(balanced_accuracy_score(inner.target, inner.score >= selected)-scores.max()) < 1e-12
        assert all(row['participant_overlap'] == 0 for row in decisions['development_fold_audits'][name])
        assert all(set(row['retained_features']) <= set(columns) for row in decisions['development_fold_audits'][name])
    contrasts = [r for r in summary['paired_differences'] if r['metric'] == 'average_precision' and r['rule'] == 'fixed_0.5']
    assert len(contrasts) == 4
    for row in contrasts:
        assert row['family_size'] == 4 and row['marginal_confidence_level'] == .9875
        assert row['bonferroni_ci_low'] <= row['ci_low'] <= row['ci_high'] <= row['bonferroni_ci_high']
    assert summary['participant_overlap'] == 0
    assert decisions['test_used_for_training_preprocessing_threshold_or_model_selection'] is False
    for key in ['metrics', 'confidence_intervals', 'paired_differences', 'coverage']:
        assert all('id' not in row and 'day' not in row for row in summary[key])
    result = {'status': 'PASS', 'client_date': '2026-11-05',
        'verified': ['protocol and code hashes', 'source hashes', 'participant separation',
            'complete unique prediction coverage', 'original target agreement', 'independent metric recalculation',
            'saved model prediction replay', 'development-only missingness and imputation statistics',
            'development-only threshold optimum', 'participant-grouped validation folds',
            'four-comparison interval adjustment', 'aggregate-only public result rows'],
        'test_participants': len(test_ids), 'test_days': len(test),
        'independent_validation': False}
    write_json(directory/'verification.json', result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    verify()
