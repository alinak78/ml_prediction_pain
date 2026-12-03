# November 5 retrospective holdout presentation update

These notes describe the new saved run. They are separate from the older reviewed PowerPoint and its matching notes; its slides have not yet been revised to include these results.

## Results addition

“We added a participant-separated test evaluation, using 33 people for development and nine for testing. All preprocessing and threshold selection used development data only.

On 741 test days, adding symptoms raised random-forest average precision from 0.377 to 0.460. However, the interval adjusted for four comparisons includes zero. Bleeding history reached 0.494, while physiology remained uncertain.

At the fixed threshold, symptoms produced 12 fewer false alarms but missed four more higher-pain days. Thresholds chosen using development data did not eliminate this classification tradeoff.”

## Replacement limitation sentence

“We added a participant-separated internal test and adjusted four feature comparisons. Because this cohort informed earlier analyses, the findings remain exploratory and still require independent validation. They do not establish causation or clinical readiness.”

## Updated conclusion

“Bodily symptoms and bleeding history can add information for ranking next-day cramp risk, but their relative strength varies across evaluations, and classification improvements remain inconsistent.”

## Remaining work

“The retrospective holdout and training-only threshold analysis are complete. By November 15, we will examine individual symptom contributions; by November 25, verify and explain the threshold results; and by December 1, finalize figures, references, the report and presentation.”

## Questions to prepare

- **Is this an independent test set?** It is separate from fitting and threshold selection in the new run, but all participants were included in earlier inspected analyses. Call it a retrospective internal holdout, not an untouched independent test cohort.
- **Why are the numbers different from 0.526 and 0.623?** Those are pooled five-fold cross-validation results across all 42 participants. The new scores use a single nine-person test group with a lower positive prevalence, 10.8% rather than 15.6%. Do not compare AP across these evaluations as if they measure improvement over time.
- **Are symptoms now statistically confirmed?** No. The symptom-forest AP difference is +0.083 with an adjusted interval of [-0.027, +0.140], and the cohort was previously inspected. This does not confirm a generalizable effect.
- **Was the decision threshold chosen on test data?** No. Five-fold participant-grouped development validation chose 0.46 for both the pain-severity and symptom forests. No test-driven threshold changes were made.
- **Does adding a test set establish causality or clinical validity?** No. Observational forecasting and retrospective internal testing do not establish causes, treatment effects or clinical readiness.
