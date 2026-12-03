# Predicting menstrual pain using health and lifestyle factors

Final project report • Alina Kapanova, Fiona Wang and Vicky Wang • December 3, 2026

## Summary

We investigated whether prior-day symptoms, wearable measurements and bleeding history add information to previous-day pain when predicting higher cramp severity. In a retrospective participant holdout, pain severity alone achieved average precision (AP) 0.377. Adding five bodily symptoms increased AP to 0.460, though the adjusted interval for the difference included zero. Bleeding history reached AP 0.494. At the fixed decision threshold, the pain-only forest had higher balanced accuracy than either added-feature forest. The cohort had already been inspected in earlier analyses, and only nine participants were held out in this run. These results are exploratory and cannot establish clinical usefulness.

## Background and question

Menstrual pain can affect daily activities. A systematic review estimated a high prevalence among the young women included in its studies [1]. We asked whether data available on the preceding day can help rank next-day moderate-or-higher cramp days beyond prior pain. Prior research motivated the symptom and physiological feature groups, but does not establish that these features will improve this model [3–10].

## Data and outcome

The primary dataset is mcPHASES version 1.0.0 [2]. We used 3,320 observed 2022 diary days from 42 participants, including 517 higher-pain days. The project-defined binary outcome groups moderate, high and very high cramps as positive. It is not a clinical cutoff. Missing outcome labels were excluded. The five diary symptoms are headache, fatigue, bloating, indigestion and sore breasts. The wider feature set includes bleeding history, sleep, activity, stress, mood and physiology. Features use exact calendar day t−1; gaps are not bridged. Actual availability of all records at prediction time remains unverified.

## Methods

We compared logistic regression and random forests with previous-pain and majority baselines. Original comparisons used five participant-grouped folds, with preprocessing fit inside each training fold. A later fixed retrospective split assigned 33 participants to development and nine to test, without overlap. Six model specifications were fixed before scoring and thresholds were selected using development data before this run scored test participants. The full cohort had already informed prior analyses, so the test group is not an untouched external cohort. AP describes ranking across thresholds, not accuracy or calibration. Balanced accuracy averages sensitivity and specificity at a stated threshold.

## Results

In the original participant-held-out analysis, the previous-day pain rule achieved macro F1 0.781 versus 0.770 for the full forest. A matched comparison found AP 0.460 with previous pain alone and 0.512 after adding wearable features, while macro F1 declined from 0.781 to 0.760. These are exploratory cross-validation results.

In the retrospective holdout, 741 test days included 80 positive days. At threshold 0.5, the random forest using pain severity had AP 0.377 and balanced accuracy 0.752. Adding bodily symptoms gave AP 0.460 and balanced accuracy 0.736. The symptom model generated 12 fewer false positives but missed four more positive days. Its AP difference was +0.083 with a Bonferroni-adjusted interval of [−0.027, +0.140]. Adding bleeding history produced AP 0.494 and balanced accuracy 0.736. These values belong to this holdout and should not be directly compared with AP from the original full-cohort folds because prevalence differs.

Thresholds chosen using development-only participant-grouped validation did not reverse the symptom forest’s balanced-accuracy shortfall on the test set: its balanced accuracy was 0.743 at the selected threshold 0.46 versus 0.752 for pain severity. Threshold selection did not use test outcomes.

## Individual symptom contributions

The full random forest uses previous-day pain severity and five symptoms. Each reduced model removes one symptom and is independently refit on the same 33 development participants. All are evaluated on the same nine test participants and 741 days. The saved full-model scores were independently checked against the prior holdout predictions. AP is average precision; positive differences mean the full model ranks higher-pain days better than the corresponding reduced model.

| Removed symptom | Reduced model AP | Full minus reduced AP | 95% participant bootstrap interval | Mean permutation AP decrease |
| --- | ---: | ---: | ---: | ---: |
| Headaches | 0.450 | +0.010 | [-0.037, +0.039] | +0.004 |
| Fatigue | 0.458 | +0.002 | [-0.014, +0.019] | +0.009 |
| Bloating | 0.467 | -0.007 | [-0.023, +0.018] | -0.007 |
| Indigestion | 0.456 | +0.004 | [-0.023, +0.014] | +0.013 |
| Sore Breasts | 0.438 | +0.022 | [-0.027, +0.066] | +0.051 |

All five paired intervals include zero. The largest mean permutation decrease was for sore breasts, but correlated symptoms, a small test group, repeated post-hoc analyses and shuffling across days limit interpretation. Bootstrap intervals condition on fixed predictions and omit model refitting. Permutation scores describe model reliance under this shuffle procedure, not causal or independent contributions.

## Supplementary analyses and limitations

A separate MPIS observed-only forecasting analysis found that previous-day pain was a strong baseline. A small PhysioPain current-pain experiment did not assess next-day forecasting. Neither is an external evaluation of the frozen mcPHASES model [11,12]. The main dataset is small, outcome labels are missing on some days, subgroup support is limited and performance depends on the selected cohort and threshold. Sensor processing and prospective data availability require further investigation. The retrospective holdout and bootstrap cannot undo earlier cohort inspection or establish causality.

A future study should evaluate a frozen model in an independent cohort, verify information availability in real time and assess calibration and clinically meaningful operating thresholds. Until then, the findings describe exploratory ranking performance rather than clinical readiness.

## References

Bracketed numbers identify supporting literature or data sources. Our own model scores are calculated from saved participant-held-out predictions. Published findings motivate candidate features; they do not establish effects for each individual diary item.

[1] Armour M, Parry K, Manohar N, et al. The Prevalence and Academic Impact of Dysmenorrhea in 21,573 Young Women: A Systematic Review and Meta-Analysis. Journal of Women's Health. 2019;28(8):1161-1171. https://doi.org/10.1089/jwh.2018.7615

[2] Lin B, Li JY, Kalani K, Truong K, Mariakakis A. mcPHASES: A Dataset of Physiological, Hormonal, and Self-reported Events and Symptoms for Menstrual Health Tracking with Wearables. Version 1.0.0. PhysioNet; 2025. https://doi.org/10.13026/zx6a-2c81

[3] Goodale BM, Shilaih M, Falco L, Dammeier F, Hamvas G, Leeners B. Wearable Sensors Reveal Menses-Driven Changes in Physiology and Enable Prediction of the Fertile Window: Observational Study. Journal of Medical Internet Research. 2019;21(4):e13404. https://doi.org/10.2196/13404

[4] Slater H, Paananen M, Smith AJ, et al. Heightened cold pain and pressure pain sensitivity in young female adults with moderate-to-severe menstrual pain. Pain. 2015;156(12):2468-2478. https://doi.org/10.1097/j.pain.0000000000000317

[5] International Association for the Study of Pain. Painful periods. Undated research explainer of Slater et al. Supplied PDF, pages 1-4. This is a secondary explanation of reference 4, rather than a separate participant dataset.

[6] Hagy HMA. Menstrual Pain Trajectories and Their Psychological and Behavioral Predictors. MA thesis. Loyola University Chicago; 2021. Methods: supplied PDF pages 23-28. Predictor results: pages 43-47, especially Table 4 on page 47. The abstract emphasizes somatic symptoms; the detailed table additionally reports one depression contrast. https://ecommons.luc.edu/luc_theses/4410/

[7] Tu FF, Hellman KM, Darnell SE, et al. A multidimensional appraisal of early menstrual pain experience. American Journal of Obstetrics and Gynecology. 2024;230(5):550.e1-550.e10. Supplied file nihms-1963694.pdf; baseline predictor table on PDF page 20. https://doi.org/10.1016/j.ajog.2024.01.017

[8] Jukic AMZ, Weinberg CR, Baird DD, Hornsby PP, Wilcox AJ. Measuring Menstrual Discomfort: A comparison of interview and diary data. Epidemiology. 2008;19(6):846-850. Supplied file nihms87949.pdf; methods and results on PDF pages 2-5. https://doi.org/10.1097/EDE.0b013e318187ac9e

[9] Mitsuhashi R, Sawai A, Kiyohara K, Shiraki H, Nakata Y. Factors Associated with the Prevalence and Severity of Menstrual-Related Symptoms: A Systematic Review and Meta-Analysis. International Journal of Environmental Research and Public Health. 2023;20(1):569. Published online December 29, 2022. https://doi.org/10.3390/ijerph20010569

[10] Matthewman G, Lee A, Kaur JG, Daley AJ. Physical activity for primary dysmenorrhea: a systematic review and meta-analysis of randomized controlled trials. American Journal of Obstetrics and Gynecology. 2018;219(3):255.e1-255.e20. https://doi.org/10.1016/j.ajog.2018.04.001

[11] Tisch V, Konigorski S, Neumayer H. MPIS Study Data. Version 1.0. Zenodo; 2026. Dataset description, baseline codebook and observed-only source tables; source-imputed rows are excluded in our analysis. https://doi.org/10.5281/zenodo.21538147

[12] Patlar Akbulut F, Toktay B, Isik Orhan I, Yildirim E. PhysioPain Dataset. Version 4. Mendeley Data; 2025. Source counts and usable menstrual-pain labels were audited from the downloaded archive. https://doi.org/10.17632/mf2cgph9cy.4

[13] Pollard T, Moody BE, Lehman LW, et al. PhysioNet as a global platform for biomedical research. Nature Health. 2026;1:792-795. Platform citation requested by the mcPHASES repository. https://doi.org/10.1038/s44360-026-00096-z

[14] Kapanova A, Wang F, Wang V. Predicting menstrual pain using health and lifestyle factors. Project proposal presentation. Unpublished course material; supplied file Proposal project. (2).pdf. Analysis plan: slides 4-7. Milestones and optional-pilot contingency: slide 8.

