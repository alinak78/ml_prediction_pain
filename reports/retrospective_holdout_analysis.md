# Retrospective participant holdout analysis

Analysis date: November 5, 2026.

**Finding:** Symptoms improve the random forest’s test-set average precision numerically, but its uncertainty interval includes zero. Bleeding history has the highest test AP among the prespecified forests. Added feature groups do not improve balanced accuracy over pain severity at the fixed threshold. These are exploratory internal results.

## What the test set means

All 42 participants were used in earlier inspected analyses. We now exclude nine complete participants from model fitting, preprocessing and threshold selection in a new fixed run. This is a **retrospective internal holdout**, not an untouched final test set, independent cohort or external clinical validation. The earlier participant-held-out cross-validation results remain separately reported; the new values do not replace them.

Development: **33 participants, 2,579 days, 437 positives (16.9%)**. Test: **9 participants, 741 days, 80 positives (10.8%)**. Participant overlap: **0**.

## Fixed protocol and leakage controls

Participant IDs were sorted, shuffled once with NumPy default_rng(42), and the first ceil(20%) assigned to test. No outcome stratification, split search or retries were used. The protocol, source hashes and split were saved before fitting. This protocol was written after prior cohort inspection and is not a preregistration.

Six model specifications were fixed: random forests using pain severity alone, plus the symptom block, plus bleeding history, or plus physiology; and logistic regression using pain severity alone or plus symptoms. Each added block is compared separately with pain severity. Existing feature definitions and model hyperparameters were retained. The binary pain rule and majority baseline are also reported.

Development-only five-fold participant GroupKFold generates out-of-fold scores. Missingness filtering, imputation and scaling are fit inside each training fold. Thresholds maximize development OOF balanced accuracy on a fixed 0.05–0.95 grid, with ties closest to 0.5, then lower. Each baseline receives the same selection procedure. The final estimators are refit on all 33 development participants; all thresholds and serialized estimators are saved before test scoring. No model is selected using test results.

## Test results at the fixed 0.5 threshold

| Model | AP | Balanced accuracy | Macro F1 | True positives | False positives | Missed positives |
| --- | --- | --- | --- | --- | --- | --- |
| RF: pain severity | 0.377 | 0.752 | 0.724 | 47 | 55 | 33 |
| RF: pain + symptoms | 0.460 | 0.736 | 0.729 | 43 | 43 | 37 |
| RF: pain + bleeding | 0.494 | 0.736 | 0.698 | 46 | 68 | 34 |
| RF: pain + physiology | 0.420 | 0.735 | 0.725 | 43 | 45 | 37 |
| LR: pain severity | 0.385 | 0.752 | 0.724 | 47 | 55 | 33 |
| LR: pain + symptoms | 0.438 | 0.742 | 0.700 | 47 | 69 | 33 |
| Previous-day binary pain rule | 0.292 | 0.704 | 0.712 | 37 | 36 | 43 |
| Majority class | 0.108 | 0.500 | 0.471 | 0 | 0 | 80 |



The test-set random-ranking AP reference is **0.108**, rather than 0.156 from the full original cohort. AP summarizes ranking across thresholds and is not percentage accuracy or evidence of probability calibration.

Adding symptoms changes AP from 0.377 to 0.460 (+0.083). At 0.5, symptoms produce 12 fewer false alarms but miss 4 additional higher-pain days. Balanced accuracy changes from 0.752 to 0.736. Bleeding history has the highest AP in this prespecified forest comparison, so the earlier statement that symptoms always perform best does not generalize to this split.

## Participant uncertainty and multiple comparisons

We use 10,000 paired participant-cluster bootstrap resamples of fixed test predictions. The declared family contains four AP contrasts. Bonferroni adjustment uses a 98.75% percentile interval for each contrast, targeting nominal 95% family coverage. With only nine test participants, these are approximate exploratory intervals. The adjustment does not cover earlier feature searches, historical comparisons, or descriptive classification metrics, and cannot make this a confirmatory study.

| AP comparison | Change | Marginal 95% interval | Bonferroni-adjusted interval |
| --- | --- | --- | --- |
| RF: pain + symptoms versus RF: pain severity | +0.083 | [-0.000, +0.135] | [-0.027, +0.140] |
| RF: pain + bleeding versus RF: pain severity | +0.116 | [+0.046, +0.168] | [+0.024, +0.177] |
| RF: pain + physiology versus RF: pain severity | +0.043 | [-0.042, +0.118] | [-0.060, +0.131] |
| LR: pain + symptoms versus LR: pain severity | +0.053 | [+0.026, +0.088] | [+0.019, +0.094] |



The symptom-forest and physiology-forest intervals include zero after adjustment. The bleeding-forest and symptom-logistic intervals remain positive under this conditional bootstrap calculation. The logistic comparison here adds only symptoms; it differs from the earlier all-features logistic comparison. We do not interpret these as confirmed effects in a new population.

## Development-only threshold evaluation

| Model | Development-selected threshold | Test BA at 0.5 | Test BA at selected threshold | Test TP | Test FP |
| --- | --- | --- | --- | --- | --- |
| RF: pain severity | 0.46 | 0.752 | 0.752 | 47 | 55 |
| RF: pain + symptoms | 0.46 | 0.736 | 0.743 | 45 | 51 |
| RF: pain + bleeding | 0.48 | 0.736 | 0.739 | 47 | 72 |
| RF: pain + physiology | 0.48 | 0.735 | 0.733 | 43 | 47 |
| LR: pain severity | 0.47 | 0.752 | 0.752 | 47 | 55 |
| LR: pain + symptoms | 0.48 | 0.742 | 0.744 | 48 | 74 |



The symptom-forest threshold is 0.46, chosen without test records. It raises test sensitivity slightly but increases false alarms; balanced accuracy remains below the matched pain-severity forest. Threshold changes cannot alter AP because scores and their ordering are unchanged. No threshold was retuned after viewing test outcomes.

## Sensitivity and interpretation

Giving each test participant equal total weight preserves the ordering of feature sets: RF pain-severity AP 0.365, symptoms 0.447, bleeding 0.479 and physiology 0.407. This reduces the influence of participants with more diary days; it does not establish external validity. Development and test pain prevalence differ, and raw AP is not directly comparable between this test set and the earlier full-cohort evaluation.

Our conclusion is that symptoms and bleeding history can add ranking information, while the relative strength and uncertainty depend on participants and model choice. The added features do not establish better fixed-threshold classification. An untouched independent cohort and prospective availability checks are still needed before any clinical validation claim. Neither a holdout nor multiplicity adjustment establishes causality.

## Suggested presentation wording

“We added a participant-separated test evaluation: 33 people for development and nine for testing, with thresholds chosen using development data only. On 741 test days, symptoms raised random-forest average precision from 0.377 to 0.460, but the adjusted interval includes zero. Bleeding history reached 0.494. Classification gains remained mixed. Because this cohort informed earlier analyses, this remains a retrospective internal test rather than independent validation.”

## Reproduce and protect participant records

Run `.venv/bin/python -m src.holdout` and `.venv/bin/python -m scripts.report_holdout`. The run rejects a silently changed protocol. Public aggregate results: `reports/holdout_results.json`. The split, per-day predictions, development fold audit and fitted estimators remain under ignored `reports/runs/retrospective_holdout/`. No participant identifiers are included in the public results or figure.
