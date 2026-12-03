# Final presentation speaker notes

Target: approximately six minutes, based on the midpoint timing. The final course rubric and submission method were not present in the project files.

## Slide 1: Predicting menstrual pain

15 seconds. We studied whether prior-day health information can help predict higher menstrual cramp severity on the following day.

## Slide 2: Research question

40 seconds. Menstrual pain can interfere with daily life. Our goal is to compare added information with a strong previous-day pain baseline. This outcome threshold is a project definition, not a clinical cutoff. Background: Armour et al., 2019, doi:10.1089/jwh.2018.7615.

## Slide 3: Data and predictors

45 seconds. We used the mcPHASES dataset, 2022 diary records with observed outcomes. The five additional symptoms are headache, fatigue, bloating, indigestion and sore breasts. Predictors come from the exact preceding calendar day, and missing outcomes are not imputed. Source: Lin et al., mcPHASES, doi:10.13026/zx6a-2c81.

## Slide 4: Evaluation design

45 seconds. The original work used five participant-grouped folds. We later performed a retrospective participant split. All preprocessing and threshold selection for that run used development participants. The entire cohort had already been inspected, so this is an internal retrospective holdout, not an untouched independent test.

## Slide 5: Holdout ranking performance

55 seconds. Average precision describes how well scores rank positive days across thresholds, rather than percentage accuracy. The symptom model exceeded pain severity by 0.083, but the adjusted interval from minus 0.027 to plus 0.140 includes zero. Bleeding history had the highest AP among these prespecified forests. Source: reports/retrospective_holdout_analysis.md.

## Slide 6: Classification tradeoffs

45 seconds. At threshold 0.5, the pain-only model had better balanced accuracy. Adding symptoms reduced false alarms from 55 to 43 but increased missed positive days from 33 to 37. The development-selected threshold slightly improved symptom balanced accuracy to 0.743, still below pain severity at 0.752.

## Slide 7: Individual symptom contributions

50 seconds. We refit the model five times, each time removing one symptom. All five paired participant-bootstrap intervals for full minus reduced AP include zero. The chart shows a different analysis: mean drop in AP after shuffling each symptom in the already fitted test model. Sore breasts had the largest observed decrease, but correlated symptoms, implausible shuffled combinations, and nine test participants make rankings uncertain. Source: reports/individual_symptom_analysis.md.

## Slide 8: Conclusions and limitations

45 seconds. Wearables improved ranking in an earlier matched comparison but did not improve macro F1. Our data are small and retrospective, with missing labels and uncertain real-time availability. We cannot infer causality or clinical readiness. A frozen model needs evaluation in an independent cohort.

## Slide 9: Questions

20 seconds. We welcome questions. Key sources: mcPHASES doi:10.13026/zx6a-2c81; Armour et al. doi:10.1089/jwh.2018.7615. Project analyses: reports/final_project_report.md and reports/individual_symptom_analysis.md.

## Questions to prepare for

- Why use a participant holdout? It prevents the same person appearing in training and test in this run; earlier cohort inspection still limits independence.
- What is average precision? A summary of precision and recall over score thresholds, sensitive to positive prevalence.
- Do symptoms cause pain? No causal conclusion follows from these predictive comparisons.
- Is the model ready for clinical use? No. Independent prospective evaluation, calibration, and operational threshold assessment remain necessary.
