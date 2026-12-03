# Individual symptom contribution analysis

Analysis date: December 3, 2026. Exploratory post-hoc analysis of the previously inspected mcPHASES cohort.

The full random forest uses previous-day pain severity and five symptoms. Each reduced model removes one symptom and is independently refit on the same 33 development participants. All are evaluated on the same nine test participants and 741 days. The saved full-model scores were independently checked against the prior holdout predictions. AP is average precision; positive differences mean the full model ranks higher-pain days better than the corresponding reduced model.

| Removed symptom | Reduced model AP | Full minus reduced AP | 95% participant bootstrap interval | Mean permutation AP decrease |
| --- | ---: | ---: | ---: | ---: |
| Headaches | 0.450 | +0.010 | [-0.037, +0.039] | +0.004 |
| Fatigue | 0.458 | +0.002 | [-0.014, +0.019] | +0.009 |
| Bloating | 0.467 | -0.007 | [-0.023, +0.018] | -0.007 |
| Indigestion | 0.456 | +0.004 | [-0.023, +0.014] | +0.013 |
| Sore Breasts | 0.438 | +0.022 | [-0.027, +0.066] | +0.051 |

The full model AP is 0.460. Paired percentile intervals use 5,000 participant-cluster draws of fixed test predictions, without refitting. Permutation importance averages 100 independent shuffles of the symptom and its missingness across test days in the already fitted full model. Its variability across shuffles is not a confidence interval. These methods answer different questions and do not isolate causal effects. Correlated predictors can substitute for one another, and shuffled days can create implausible combinations. All intervals include zero; none is adjusted for the five comparisons. With nine test participants and earlier inspection, these estimates are unstable, exploratory and not independent validation.

Reproduce with `.venv/bin/python -m scripts.individual_symptoms`. Aggregate values are saved in `reports/individual_symptom_results.json`; participant-level records remain in ignored run directories.
