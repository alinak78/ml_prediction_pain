"""Write a public aggregate report and figure from the retrospective holdout."""
import json
from pathlib import Path

from src.pipeline import plt

ROOT = Path(__file__).resolve().parents[1]
SAVED = ROOT/'reports/holdout_results.json'
NAMES = {'rf_history': 'RF: pain severity', 'rf_symptoms': 'RF: pain + symptoms',
         'rf_bleeding': 'RF: pain + bleeding', 'rf_physiology': 'RF: pain + physiology',
         'lr_history': 'LR: pain severity', 'lr_symptoms': 'LR: pain + symptoms'}


def build():
    saved = json.loads(SAVED.read_text())
    fixed = {r['model']: r for r in saved['metrics'] if r['rule'] == 'fixed_0.5'}
    selected = {r['model']: r for r in saved['metrics'] if r['rule'] == 'development_selected'}
    ap = [r for r in saved['paired_differences']
          if r['rule'] == 'fixed_0.5' and r['metric'] == 'average_precision']
    dev, test = saved['development'], saved['test']
    rows = [
        '# Retrospective participant holdout analysis',
        'Analysis date: November 5, 2026.',
        '**Finding:** Symptoms improve the random forest’s test-set average precision numerically, '
        'but its uncertainty interval includes zero. Bleeding history has the highest test AP among '
        'the prespecified forests. Added feature groups do not improve balanced accuracy over pain '
        'severity at the fixed threshold. These are exploratory internal results.',
        '## What the test set means',
        'All 42 participants were used in earlier inspected analyses. We now exclude nine complete '
        'participants from model fitting, preprocessing and threshold selection in a new fixed run. '
        'This is a **retrospective internal holdout**, not an untouched final test set, independent '
        'cohort or external clinical validation. The earlier participant-held-out cross-validation '
        'results remain separately reported; the new values do not replace them.',
        f'Development: **{dev["participants"]} participants, {dev["days"]:,} days, '
        f'{dev["positive_days"]} positives ({dev["positive_prevalence"]:.1%})**. '
        f'Test: **{test["participants"]} participants, {test["days"]:,} days, '
        f'{test["positive_days"]} positives ({test["positive_prevalence"]:.1%})**. Participant overlap: **0**.',
        '## Fixed protocol and leakage controls',
        'Participant IDs were sorted, shuffled once with NumPy default_rng(42), and the first '
        'ceil(20%) assigned to test. No outcome stratification, split search or retries were used. '
        'The protocol, source hashes and split were saved before fitting. This protocol was written '
        'after prior cohort inspection and is not a preregistration.',
        'Six model specifications were fixed: random forests using pain severity alone, plus the '
        'symptom block, plus bleeding history, or plus physiology; and logistic regression using pain '
        'severity alone or plus symptoms. Each added block is compared separately with pain severity. '
        'Existing feature definitions and model hyperparameters were retained. The binary pain rule '
        'and majority baseline are also reported.',
        'Development-only five-fold participant GroupKFold generates out-of-fold scores. '
        'Missingness filtering, imputation and scaling are fit inside each training fold. '
        'Thresholds maximize development OOF balanced accuracy on a fixed 0.05–0.95 grid, '
        'with ties closest to 0.5, then lower. Each baseline receives the same selection procedure. '
        'The final estimators are refit on all 33 development participants; all thresholds and '
        'serialized estimators are saved before test scoring. No model is selected using test results.',
        '## Test results at the fixed 0.5 threshold',
        '| Model | AP | Balanced accuracy | Macro F1 | True positives | False positives | Missed positives |',
        '| --- | --- | --- | --- | --- | --- | --- |',
    ]
    for name, metric in fixed.items():
        rows.append(f'| {NAMES[name]} | {metric["average_precision"]:.3f} | '
            f'{metric["balanced_accuracy"]:.3f} | {metric["macro_f1"]:.3f} | '
            f'{metric["tp"]} | {metric["fp"]} | {metric["fn"]} |')
    baselines = {r['model']: r for r in saved['metrics'] if r['rule'] == 'fixed'}
    for name, label in [('previous_pain_rule', 'Previous-day binary pain rule'), ('majority', 'Majority class')]:
        metric = baselines[name]
        rows.append(f'| {label} | {metric["average_precision"]:.3f} | '
            f'{metric["balanced_accuracy"]:.3f} | {metric["macro_f1"]:.3f} | '
            f'{metric["tp"]} | {metric["fp"]} | {metric["fn"]} |')
    history, symptoms = fixed['rf_history'], fixed['rf_symptoms']
    rows += [
        '',
        f'The test-set random-ranking AP reference is **{test["positive_prevalence"]:.3f}**, '
        'rather than 0.156 from the full original cohort. AP summarizes ranking across thresholds '
        'and is not percentage accuracy or evidence of probability calibration.',
        f'Adding symptoms changes AP from {history["average_precision"]:.3f} to '
        f'{symptoms["average_precision"]:.3f} (+{symptoms["average_precision"]-history["average_precision"]:.3f}). '
        f'At 0.5, symptoms produce {history["fp"]-symptoms["fp"]} fewer false alarms but '
        f'miss {symptoms["fn"]-history["fn"]} additional higher-pain days. '
        f'Balanced accuracy changes from {history["balanced_accuracy"]:.3f} to '
        f'{symptoms["balanced_accuracy"]:.3f}. Bleeding history has the highest AP in this '
        'prespecified forest comparison, so the earlier statement that symptoms always perform '
        'best does not generalize to this split.',
        '## Participant uncertainty and multiple comparisons',
        'We use 10,000 paired participant-cluster bootstrap resamples of fixed test predictions. '
        'The declared family contains four AP contrasts. Bonferroni adjustment uses a 98.75% '
        'percentile interval for each contrast, targeting nominal 95% family coverage. '
        'With only nine test participants, these are approximate exploratory intervals. '
        'The adjustment does not cover earlier feature searches, historical comparisons, or '
        'descriptive classification metrics, and cannot make this a confirmatory study.',
        '| AP comparison | Change | Marginal 95% interval | Bonferroni-adjusted interval |',
        '| --- | --- | --- | --- |',
    ]
    for result in ap:
        rows.append(f'| {NAMES[result["model"]]} versus {NAMES[result["reference"]]} | '
            f'{result["delta"]:+.3f} | [{result["ci_low"]:+.3f}, {result["ci_high"]:+.3f}] | '
            f'[{result["bonferroni_ci_low"]:+.3f}, {result["bonferroni_ci_high"]:+.3f}] |')
    rows += [
        '',
        'The symptom-forest and physiology-forest intervals include zero after adjustment. '
        'The bleeding-forest and symptom-logistic intervals remain positive under this '
        'conditional bootstrap calculation. The logistic comparison here adds only symptoms; '
        'it differs from the earlier all-features logistic comparison. We do not interpret these '
        'as confirmed effects in a new population.',
        '## Development-only threshold evaluation',
        '| Model | Development-selected threshold | Test BA at 0.5 | Test BA at selected threshold | Test TP | Test FP |',
        '| --- | --- | --- | --- | --- | --- |',
    ]
    for name, metric in selected.items():
        rows.append(f'| {NAMES[name]} | {metric["threshold"]:.2f} | '
            f'{fixed[name]["balanced_accuracy"]:.3f} | {metric["balanced_accuracy"]:.3f} | '
            f'{metric["tp"]} | {metric["fp"]} |')
    rows += [
        '',
        'The symptom-forest threshold is 0.46, chosen without test records. It raises test '
        'sensitivity slightly but increases false alarms; balanced accuracy remains below '
        'the matched pain-severity forest. Threshold changes cannot alter AP because scores '
        'and their ordering are unchanged. No threshold was retuned after viewing test outcomes.',
        '## Sensitivity and interpretation',
        'Giving each test participant equal total weight preserves the ordering of feature sets: '
        'RF pain-severity AP 0.365, symptoms 0.447, bleeding 0.479 and physiology 0.407. '
        'This reduces the influence of participants with more diary days; it does not establish '
        'external validity. Development and test pain prevalence differ, and raw AP is not directly '
        'comparable between this test set and the earlier full-cohort evaluation.',
        'Our conclusion is that symptoms and bleeding history can add ranking information, '
        'while the relative strength and uncertainty depend on participants and model choice. '
        'The added features do not establish better fixed-threshold classification. '
        'An untouched independent cohort and prospective availability checks are still needed '
        'before any clinical validation claim. Neither a holdout nor multiplicity adjustment '
        'establishes causality.',
        '## Suggested presentation wording',
        '“We added a participant-separated test evaluation: 33 people for development and nine '
        'for testing, with thresholds chosen using development data only. On 741 test days, '
        'symptoms raised random-forest average precision from 0.377 to 0.460, but the adjusted '
        'interval includes zero. Bleeding history reached 0.494. Classification gains remained '
        'mixed. Because this cohort informed earlier analyses, this remains a retrospective '
        'internal test rather than independent validation.”',
        '## Reproduce and protect participant records',
        'Run `.venv/bin/python -m src.holdout` and '
        '`.venv/bin/python -m scripts.report_holdout`. The run rejects a silently changed protocol. '
        'Public aggregate results: `reports/holdout_results.json`. The split, per-day predictions, '
        'development fold audit and fitted estimators remain under ignored '
        '`reports/runs/retrospective_holdout/`. No participant identifiers are included in the '
        'public results or figure.',
    ]
    (ROOT/'reports/retrospective_holdout_analysis.md').write_text(
        '\n\n'.join(rows).replace('|\n\n|', '|\n|')+'\n')
    # Two panels keep ranking and fixed-threshold classification distinct.
    order = list(NAMES)
    colors = ['#444444', '#a11abe', '#637b87', '#9a9a9a', '#444444', '#a11abe']
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.8), sharey=True)
    for ax, metric, label in [(axes[0], 'average_precision', 'Average precision (higher is better)'),
                              (axes[1], 'balanced_accuracy', 'Balanced accuracy at threshold 0.5')]:
        values = [fixed[name][metric] for name in order]
        ax.barh(range(len(order)), values, color=colors, height=.62)
        ax.set_yticks(range(len(order)), [NAMES[name] for name in order])
        ax.set_xlim(0, .9)
        ax.set_xlabel(label)
        for position, value in enumerate(values):
            ax.text(value+.012, position, f'{value:.3f}', va='center', fontsize=10)
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='x', alpha=.15)
        ax.set_axisbelow(True)
    axes[0].invert_yaxis()
    axes[0].axvline(test['positive_prevalence'], linestyle='--', color='#a52929', alpha=.7)
    axes[1].axvline(.5, linestyle='--', color='#a52929', alpha=.7)
    fig.suptitle('Retrospective participant holdout: ranking gains, mixed classification', fontsize=15, y=.97)
    fig.text(.5, .89, f'{test["participants"]} test participants | {test["days"]} days | '
        f'{test["positive_days"]} higher-pain days | test AP reference {test["positive_prevalence"]:.3f}',
        ha='center', fontsize=10)
    fig.text(.5, .035, 'Previously inspected cohort; not independent validation. '
        'RF symptom AP change +0.083; adjusted interval [-0.027, +0.140].',
        ha='center', fontsize=10)
    fig.tight_layout(rect=(0, .09, 1, .85))
    directory = ROOT/'reports/figures'
    directory.mkdir(exist_ok=True)
    for extension in ['png', 'svg']:
        fig.savefig(directory/f'retrospective_holdout.{extension}', dpi=180)
    plt.close(fig)
    print('Saved aggregate holdout report and figures')


if __name__ == '__main__':
    build()
