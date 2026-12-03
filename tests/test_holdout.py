import json

import numpy as np
import pandas as pd
import pytest
from sklearn.tree import DecisionTreeClassifier

from src.holdout import (FEATURES, bootstrap_test, choose_threshold, fit_development,
                         freeze_protocol, participant_split)


def test_split_is_participant_disjoint_reproducible_and_order_independent():
    ids = [f'p{i:02d}' for i in range(42)]
    development, test = participant_split(ids)
    assert len(development) == 33 and len(test) == 9
    assert not development & test
    assert development | test == set(ids)
    assert participant_split(list(reversed(ids))*3) == (development, test)
    # No outcome argument exists: changing labels cannot affect assignment.


def test_threshold_uses_best_development_balance_and_deterministic_ties():
    assert choose_threshold([0, 0, 1, 1], [.1, .3, .4, .6], grid=[.2, .35, .5]) == .35
    assert choose_threshold([0, 1], [.1, .9], grid=[.4, .6]) == .4
    assert choose_threshold([0, 1], [.1, .9], grid=[.4, .5, .6]) == .5
    with pytest.raises(ValueError):
        choose_threshold([0, 0], [.1, .9])


def test_development_fit_uses_grouped_oof_and_training_only_missingness():
    data = pd.DataFrame({'id': np.repeat(list('abcdef'), 4),
        'day': list(range(4))*6, 'pain': [0, 1, 0, 1]*6,
        'signal': [.1, .9, .2, .8]*6, 'unobserved': np.nan})
    fitted, threshold, scores, folds, audit = fit_development(data,
        ['signal', 'unobserved'], DecisionTreeClassifier(max_depth=2, random_state=42), folds=3)
    assert np.isfinite(scores).all()
    assert data.assign(fold=folds).groupby('id').fold.nunique().eq(1).all()
    assert all(row['participant_overlap'] == 0 for row in audit)
    assert fitted['missingness'].keep_.tolist() == [True, False]
    assert threshold == .5
    # Test-time availability must not restore a feature excluded during fitting.
    altered = data[['signal', 'unobserved']].copy()
    altered['unobserved'] = 1e9
    np.testing.assert_array_equal(fitted.predict_proba(altered)[:, 1], scores)
    with pytest.raises(ValueError, match='Identifiers and outcomes'):
        fit_development(data, ['signal', 'pain'], DecisionTreeClassifier(), folds=3)


def test_protocol_rejects_silent_replacement_of_seed_or_features(tmp_path):
    path = tmp_path/'protocol.json'
    protocol = {'seed': 42, 'features': FEATURES}
    digest = freeze_protocol(path, protocol)
    assert freeze_protocol(path, protocol) == digest
    with pytest.raises(ValueError, match='Protocol differs'):
        freeze_protocol(path, dict(protocol, seed=7))
    assert json.loads(path.read_text()) == protocol


def test_bootstrap_is_paired_by_person_and_adjusted_intervals_are_wider():
    base = pd.DataFrame({'id': np.repeat(list('abcd'), 4),
        'day': list(range(4))*4, 'target': [0, 1, 0, 1]*4,
        'score': [.1, .8, .7, .4, .2, .7, .4, .6, .6, .7, .1, .9, .3, .9, .2, .4]})
    outputs = []
    for model in FEATURES:
        for rule in ['fixed_0.5', 'development_selected']:
            outputs.append(base.assign(model=model, rule=rule, predicted=(base.score >= .5).astype(int)))
    # Models have identical per-person predictions; a correctly paired comparison
    # must be exactly zero even when participants have different error patterns.
    predictions = pd.concat(outputs, ignore_index=True).sample(frac=1, random_state=8)
    _, paired = bootstrap_test(predictions, reps=100)
    for row in paired:
        assert abs(row['delta']) < 1e-12
        assert abs(row['ci_low']) < 1e-12 and abs(row['ci_high']) < 1e-12
        if row['metric'] == 'average_precision':
            assert row['family_size'] == 4
            assert row['bonferroni_ci_low'] <= row['ci_low'] + 1e-12
            assert row['bonferroni_ci_high'] >= row['ci_high'] - 1e-12
