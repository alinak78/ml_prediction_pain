"""Retrospective participant holdout with development-only threshold selection.

This cohort was inspected before this protocol was written. The test participants
are excluded from fitting in this run, but are NOT an untouched validation cohort.
All participant records and serialized estimators stay in ignored reports/runs/.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from sklearn.model_selection import GroupKFold

from src.evaluation import metrics_from_counts
from src.followup import operational_metrics, weighted_average_precision
from src.literature_analysis import MC_BLOCKS, add_mc_features
from src.pipeline import KEY, model_pipeline, write_json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/runs/retrospective_holdout'
SEED = 42
REPS = 10000
THRESHOLDS = np.round(np.arange(.05, .951, .01), 2)
FEATURES = {
    'rf_history': ['previous_cramp_severity'],
    'rf_symptoms': ['previous_cramp_severity'] + MC_BLOCKS['somatic'],
    'rf_bleeding': ['previous_cramp_severity'] + MC_BLOCKS['bleeding'],
    'rf_physiology': ['previous_cramp_severity'] + MC_BLOCKS['physiology'],
    'lr_history': ['previous_cramp_severity'],
    'lr_symptoms': ['previous_cramp_severity'] + MC_BLOCKS['somatic'],
}
COMPARISONS = [('rf_symptoms', 'rf_history'), ('rf_bleeding', 'rf_history'),
               ('rf_physiology', 'rf_history'), ('lr_symptoms', 'lr_history')]


def participant_split(ids, test_fraction=.2, seed=SEED):
    """IDs only: never select or retry a split based on outcomes or performance."""
    people = np.array(sorted(set(ids)))
    n_test = math.ceil(test_fraction * len(people))
    if not 0 < test_fraction < 1 or not 1 <= n_test < len(people):
        raise ValueError('Need nonempty development and test participant groups')
    shuffled = np.random.default_rng(seed).permutation(people)
    return set(shuffled[n_test:]), set(shuffled[:n_test])


def choose_threshold(target, probability, grid=THRESHOLDS):
    """Maximize development OOF balanced accuracy; ties closest to .5, then lower."""
    y, probability = np.asarray(target), np.asarray(probability)
    if set(np.unique(y)) != {0, 1} or not np.isfinite(probability).all():
        raise ValueError('Threshold selection needs two classes and finite scores')
    scores = np.array([balanced_accuracy_score(y, probability >= t) for t in grid])
    tied = np.asarray(grid)[np.isclose(scores, scores.max(), rtol=0, atol=1e-12)]
    return float(min(tied, key=lambda t: (round(abs(t-.5), 10), t)))


def template(name):
    if name.startswith('rf_'):
        return RandomForestClassifier(n_estimators=200, max_depth=6,
            min_samples_leaf=5, class_weight='balanced_subsample',
            random_state=SEED, n_jobs=-1)
    return LogisticRegression(class_weight='balanced', max_iter=2000, random_state=SEED)


def fit_development(development, columns, estimator, folds=5):
    """Only development records are accepted; test data cannot enter CV or fitting."""
    if set(columns) & set(KEY + ['pain']):
        raise ValueError('Identifiers and outcomes cannot be predictors')
    y = development.pain.to_numpy(int)
    X = development[columns].replace([np.inf, -np.inf], np.nan)
    oof = np.full(len(y), np.nan)
    assignments = np.full(len(y), -1, dtype=int)
    audits = []
    for fold, (train, validation) in enumerate(GroupKFold(folds).split(X, y, development.id)):
        if set(development.id.iloc[train]) & set(development.id.iloc[validation]):
            raise ValueError('Participant overlap inside development CV')
        if len(np.unique(y[train])) != 2:
            raise ValueError('Development fold lacks a target class; do not retry the split')
        fitted = model_pipeline(clone(estimator)).fit(X.iloc[train], y[train])
        oof[validation] = fitted.predict_proba(X.iloc[validation])[:, 1]
        assignments[validation] = fold
        audits.append({'fold': fold, 'training_people': int(development.id.iloc[train].nunique()),
                       'validation_people': int(development.id.iloc[validation].nunique()),
                       'participant_overlap': 0,
                       'retained_features': np.asarray(columns)[fitted['missingness'].keep_].tolist()})
    if np.isnan(oof).any() or (assignments < 0).any():
        raise ValueError('Incomplete development predictions')
    threshold = choose_threshold(y, oof)
    fitted = model_pipeline(clone(estimator)).fit(X, y)
    return fitted, threshold, oof, assignments, audits


def freeze_protocol(path, protocol):
    """An existing run cannot silently change seed, models, input data or analyses."""
    text = json.dumps(protocol, sort_keys=True, indent=2, allow_nan=False) + '\n'
    path = Path(path)
    if path.exists() and path.read_text() != text:
        raise ValueError('Protocol differs from the saved run; preserve the original run')
    path.write_text(text)
    return hashlib.sha256(text.encode()).hexdigest()


def bootstrap_test(predictions, reps=REPS):
    """Paired participant bootstrap conditional on fitted models and predictions.

    Four AP comparisons are the declared family. Bonferroni percentile intervals
    use alpha / 4; they do not undo earlier feature selection on this cohort.
    """
    people = sorted(predictions.id.unique())
    lookup = {person: i for i, person in enumerate(people)}
    weights = np.random.default_rng(SEED).multinomial(len(people),
        np.ones(len(people))/len(people), size=reps)
    draws, point, intervals = {}, {}, []
    for (name, rule), group in predictions.groupby(['model', 'rule'], sort=False):
        codes = group.id.map(lookup).to_numpy()
        counts = np.zeros((len(people), 4))
        np.add.at(counts, (codes, 2*group.target.to_numpy(int)+group.predicted.to_numpy(int)), 1)
        f1, ba = metrics_from_counts(weights @ counts)
        ap = weighted_average_precision(group.target.to_numpy(), group.score.to_numpy(), weights[:, codes])
        draws[name, rule] = {'average_precision': ap, 'balanced_accuracy': ba, 'macro_f1': f1}
        point[name, rule] = operational_metrics(group.target, group.predicted, group.score)
        for metric, values in draws[name, rule].items():
            low, high = np.nanpercentile(values, [2.5, 97.5])
            intervals.append({'model': name, 'rule': rule, 'metric': metric,
                'ci_low': float(low), 'ci_high': float(high),
                'valid_bootstrap_replicates': int(np.isfinite(values).sum())})
    paired = []
    for name, reference in COMPARISONS:
        for rule in ['fixed_0.5', 'development_selected']:
            for metric in ['average_precision', 'balanced_accuracy', 'macro_f1']:
                delta = draws[name, rule][metric] - draws[reference, rule][metric]
                low, high = np.nanpercentile(delta, [2.5, 97.5])
                row = {'model': name, 'reference': reference, 'rule': rule, 'metric': metric,
                    'delta': point[name, rule][metric] - point[reference, rule][metric],
                    'ci_low': float(low), 'ci_high': float(high),
                    'valid_bootstrap_replicates': int(np.isfinite(delta).sum())}
                if metric == 'average_precision':
                    tail = 100 * .05 / (2 * len(COMPARISONS))
                    lower, upper = np.nanpercentile(delta, [tail, 100-tail])
                    row.update(bonferroni_ci_low=float(lower), bonferroni_ci_high=float(upper),
                               family_size=len(COMPARISONS), marginal_confidence_level=.9875)
                paired.append(row)
    return intervals, paired


def run(output=OUT, reps=REPS):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    frame, _, _, _, audit = add_mc_features()
    frame = frame.sort_values(KEY).reset_index(drop=True)
    if frame.duplicated(KEY).any() or frame.pain.isna().any():
        raise ValueError('Forecast keys and observed targets must be unique and complete')
    development_ids, test_ids = participant_split(frame.id)
    if development_ids & test_ids:
        raise ValueError('Development/test participant overlap')
    development = frame.loc[frame.id.isin(development_ids)].reset_index(drop=True)
    test = frame.loc[frame.id.isin(test_ids)].reset_index(drop=True)
    protocol = {'client_date': '2026-11-05', 'status': 'RETROSPECTIVE_HOLDOUT_PREVIOUSLY_INSPECTED_COHORT',
        'code_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'seed': SEED, 'test_fraction': .2, 'split': 'Sorted participant IDs, default_rng(42) permutation, first ceil(20%) test; no retries or outcome balancing',
        'input_sha256': hashlib.sha256(frame.to_csv(index=False).encode()).hexdigest(),
        'source_sha256': audit['source_sha256'], 'features': FEATURES,
        'parameters': {name: template(name).get_params() for name in FEATURES},
        'development_cv': 'Five-fold participant GroupKFold; fit all preprocessing within each training fold',
        'threshold_selection': 'Development OOF balanced accuracy; grid .05 to .95 by .01; ties closest to .5 then lower',
        'primary_metric': 'Average precision; primary comparison RF symptoms versus RF ordinal pain severity',
        'ap_comparison_family': COMPARISONS, 'bootstrap_replicates': reps,
        'multiplicity': 'Bonferroni percentile intervals at 98.75% for each of four AP contrasts; classification metrics descriptive',
        'interpretation': 'Protocol fixed before fitting this run, but after prior full-cohort analysis; not preregistered, untouched, external or confirmatory'}
    protocol_hash = freeze_protocol(output/'protocol.json', protocol)
    frame[KEY].assign(split=np.where(frame.id.isin(test_ids), 'test', 'development')).to_csv(
        output/'split_private.csv', index=False)
    fitted_models, thresholds, dev_predictions, fit_audits = {}, {}, [], {}
    for name, columns in FEATURES.items():
        fitted, threshold, oof, folds, fold_audit = fit_development(development, columns, template(name))
        fitted_models[name] = fitted
        thresholds[name] = threshold
        fit_audits[name] = fold_audit
        joblib.dump(fitted, output/(name+'_model_private.joblib'))
        dev_predictions.append(development[KEY].assign(model=name, target=development.pain,
            score=oof, fold=folds, selected_threshold=threshold))
        print('Development fitted', name, 'threshold', threshold, flush=True)
    # Save all decisions BEFORE applying any model to test records or scoring them.
    write_json(output/'frozen_decisions.json', {'protocol_sha256': protocol_hash,
        'thresholds': thresholds, 'feature_sets': FEATURES, 'development_fold_audits': fit_audits,
        'test_used_for_training_preprocessing_threshold_or_model_selection': False})
    pd.concat(dev_predictions, ignore_index=True).to_csv(output/'development_predictions_private.csv', index=False)
    outputs = []
    for name, fitted in fitted_models.items():
        scores = fitted.predict_proba(test[FEATURES[name]])[:, 1]
        for rule, threshold in [('fixed_0.5', .5), ('development_selected', thresholds[name])]:
            outputs.append(test[KEY].assign(model=name, rule=rule, target=test.pain,
                score=scores, predicted=(scores >= threshold).astype(int), threshold=threshold))
    fallback = int(development.pain.mean() > .5)
    previous = test.previous_pain.fillna(fallback).to_numpy(int)
    for name, predicted in [('previous_pain_rule', previous), ('majority', np.full(len(test), fallback))]:
        outputs.append(test[KEY].assign(model=name, rule='fixed', target=test.pain,
            score=predicted.astype(float), predicted=predicted, threshold=.5))
    predictions = pd.concat(outputs, ignore_index=True)
    predictions.to_csv(output/'test_predictions_private.csv', index=False)
    if test.pain.nunique() != 2:
        raise ValueError('Fixed test split lacks a class; report failure, do not resample')
    metrics = []
    for (name, rule), group in predictions.groupby(['model', 'rule'], sort=False):
        metrics.append({'model': name, 'rule': rule, 'threshold': float(group.threshold.iloc[0]),
            'participants': int(group.id.nunique()), **operational_metrics(group.target, group.predicted, group.score)})
    intervals, paired = bootstrap_test(predictions, reps)
    coverage = []
    for name, columns in FEATURES.items():
        for scope, data in [('development', development), ('test', test)]:
            coverage.append({'model': name, 'split': scope,
                'mean_observed_feature_fraction': float(data[columns].notna().to_numpy().mean()),
                'complete_feature_days': int(data[columns].notna().all(axis=1).sum())})
    # Equal weight for each participant is a sensitivity analysis, not a new fit.
    from sklearn.metrics import average_precision_score
    equal_person = []
    for name, group in predictions.loc[predictions.rule.eq('fixed_0.5')].groupby('model', sort=False):
        weights = 1/group.groupby('id').id.transform('size').to_numpy()
        equal_person.append({'model': name,
            'average_precision': float(average_precision_score(group.target, group.score, sample_weight=weights)),
            'positive_prevalence': float(np.average(group.target, weights=weights))})
    summary = {'status': protocol['status'], 'client_date': protocol['client_date'],
        'protocol_sha256': protocol_hash, 'code_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'sklearn_version': sklearn.__version__, 'source': 'mcPHASES 2022, existing exact-prior-day features and observed outcomes',
        'development': {'participants': len(development_ids), 'days': len(development),
            'positive_days': int(development.pain.sum()), 'positive_prevalence': float(development.pain.mean())},
        'test': {'participants': len(test_ids), 'days': len(test),
            'positive_days': int(test.pain.sum()), 'positive_prevalence': float(test.pain.mean())},
        'participant_overlap': 0, 'bootstrap_replicates': reps,
        'feature_sets': FEATURES, 'metrics': metrics, 'confidence_intervals': intervals,
        'paired_differences': paired, 'coverage': coverage, 'equal_participant_sensitivity': equal_person,
        'limitations': [
            'All participants were already used in inspected earlier analyses; this is a retrospective internal holdout, not an untouched final test set.',
            'The split and six model specifications were fixed once; no search, split retry or test-driven threshold tuning.',
            'Threshold selection uses development-only participant CV; its OOF performance is a selection criterion, not an unbiased final estimate.',
            '10,000 paired participant-cluster bootstrap draws condition on these fixed predictions; no model refitting or development-sample uncertainty.',
            'Only nine test participants; bootstrap intervals and nominal multiplicity adjustment are approximate and unstable.',
            'Bonferroni adjustment covers four AP contrasts in this run, not historical comparisons, feature selection or descriptive classification metrics.',
            'No independent cohort, prospective availability verification, causal inference, diagnosis or clinical validation.']}
    for filename, rows in [('metrics', metrics), ('confidence_intervals', intervals),
                           ('paired_differences', paired), ('coverage', coverage)]:
        pd.DataFrame(rows).to_csv(output/(filename+'.csv'), index=False)
    write_json(output/'summary.json', summary)
    write_json(ROOT/'reports/holdout_results.json', summary)
    print('Saved retrospective test results; development/test participant overlap = 0', flush=True)
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=OUT)
    parser.add_argument('--bootstrap-replicates', type=int, default=REPS)
    args = parser.parse_args()
    run(args.output, args.bootstrap_replicates)
