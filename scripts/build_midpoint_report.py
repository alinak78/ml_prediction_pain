"""Create the cited midpoint report from verified aggregate project results.

Run with the bundled workspace Python. Model fitting is not repeated here.
"""
import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/reports'
OUT.mkdir(parents=True, exist_ok=True)
saved = json.loads((ROOT / 'reports/literature_factor_results.json').read_text())
initial = json.loads((ROOT / 'reports/initial_results.json').read_text())
holdout_path = ROOT / 'reports/holdout_results.json'
holdout = json.loads(holdout_path.read_text()) if holdout_path.exists() else None
metrics = {(r['dataset'], r['model']): r for r in saved['metrics']}
original = {r['model']: r for r in initial['metrics']}
paired = {(r['dataset'], r['model'], r['reference'], r['metric']): r
          for r in saved['paired_differences']}

blocks = []


def h(text, level=1):
    blocks.append(('h', level, text))


def p(text):
    blocks.append(('p', text))


def table(headers, rows, widths):
    blocks.append(('table', headers, rows, widths))


def page(force=False):
    if force:
        blocks.append(('page',))


def interval(model, reference, metric='average_precision', dataset='mcphases'):
    r = paired[dataset, model, reference, metric]
    return f"[{r['delta_ci_low']:+.3f}, {r['delta_ci_high']:+.3f}]"


def modelrow(label, model, dataset='mcphases'):
    r = metrics[dataset, model]
    return [label, f"{r['average_precision']:.3f}", f"{r['balanced_accuracy']:.3f}", f"{r['macro_f1']:.3f}"]


blocks += [('title', 'Menstrual pain prediction midpoint report'),
           ('subtitle', 'Project progress and presentation narrative')]
h('Title slide')
p('Predicting menstrual pain using health and lifestyle factors')
p('Team: Alina Kapanova, Fiona Wang and Vicky Wang')
p('Analysis checkpoint: ' + ('November 5' if holdout else 'November 1') + ', 2026 | Presentation: 6 minutes plus 2 minutes for questions')
p('We have completed the core data processing, model comparison and evaluation. Prior-day bodily symptoms add ranking information beyond prior-day pain severity in the original mcPHASES cross-validation analysis, while classification gains are mixed. Pain history remains a strong reference. ' + ('A November 5 retrospective participant holdout also shows a numerical symptom AP gain, but its adjusted interval includes zero; bleeding history has the highest AP among the prespecified test forests. ' if holdout else '') + 'Our evidence supports a multifactor forecasting analysis with explicit limits on generalization and clinical use.')
h('1 Background')
h('Problem and research question', 2)
p('Menstrual pain can disrupt study, work and daily activities. A systematic review of 38 studies involving 21,573 young women estimated dysmenorrhea prevalence at 71.1%; separate pooled estimates found 20.1% reporting school or university absence and 40.9% reporting impaired classroom performance or concentration. These estimates describe the review populations, rather than the prevalence in our dataset [1].')
p('Our research question is: do prior-day bodily symptoms, sleep, stress or mood, physical activity, bleeding history and wearable physiology add predictive information beyond previous-day cramp severity? We predict whether the following study day has an observed moderate-or-higher cramp label, using features from exact day t-1; missing days are never bridged.')
h('Approach and research foundation', 2)
p('We combine existing Fitbit Sense measurements with daily symptom diaries, build one participant-day record and evaluate logistic regression, a decision tree and random forests on held-out participants. Wearable menstrual-cycle research motivates testing physiological features, but detecting fertility or cycle phase does not establish pain-prediction performance [2,3].')
p('The four supplied sources refine our hypotheses. Slater et al. studied 432 Raine participants and linked menstrual pain with experimental pain sensitivity after adjustment; the IASP article explains that study [4,5]. Hagy analyzed 157 adults over two years: somatic symptoms distinguished some pain trajectories, while the detailed predictor table also contained one depression contrast; sleep and catastrophizing contrasts were not significant [6].')
p('Tu et al. followed the EMPATHY adolescent cohort, with 149 first-period and 114 fourth-month diaries. Baseline psychological, parental and laboratory sensitivity measures did not distinguish subsequent pain groups [7]. Jukic et al. compared recalled discomfort with daily diaries; the main frequency analysis included 324 participants and agreement was modest. This supports careful diary-based measurement and bleeding timing [8]. Together, these studies motivate testing domains without assuming every factor must improve prediction.')

page()
h('2 Data set and sensing')
h('Primary dataset and analysis cohort', 2)
p('We use mcPHASES version 1.0.0, a University of Toronto dataset hosted on PhysioNet. The released study contains 42 Canadian young adults, with 20 returning for a second collection interval. It provides 23 linked tables spanning physiology, hormones and daily experiences [2,13]. Our analysis counts come from the downloaded files, rather than from the advertised sensor-sample total.')
table(['Item', 'Verified size or decision'], [
    ['Released files', '23 CSV tables; approximately 3.68 GB extracted'],
    ['Primary interval', '2022; 42 participants'],
    ['Daily diary records', '3,698 participant-days'],
    ['Usable observed cramp targets', '3,320 days; missing outcomes excluded'],
    ['Outcome distribution', '517 moderate-or-higher days (15.6%); 2,803 lower-pain days'],
    ['Later interval', '2024 has only 7 observed cramp labels; excluded from primary modeling'],
    ['Bodily symptom coverage', 'Prior-day symptom fields available on 3,084 of 3,320 target days (92.9%)'],
], [2.1, 4.9])
p('The binary target is 1 for Moderate, High or Very High cramps and 0 for Not at all, Very Low/Little or Low cramps. This is a project grouping of recorded responses, rather than a validated clinical cutoff.')
h('Sensing hardware and measurements', 2)
p('The original study used Fitbit Sense smartwatches and a custom smartphone diary. Fitbit outputs include heart rate, sleep, activity, temperature, respiration, HRV and device stress metrics. The broader release also includes Mira hormone measurements and, in the first interval, Dexcom G6 glucose monitoring; those measurements are outside our selected forecasting predictors [2]. We have collected no new participant or pilot sensor data.')
table(['Feature domain', 'Count', 'Candidate inputs in the expanded model'], [
    ['Pain history', '1', 'Previous-day ordinal cramp severity'],
    ['Bodily symptoms', '5', 'Headache, fatigue, bloating, indigestion, breast soreness'],
    ['Stress and mood', '2', 'Self-reported stress and mood swings'],
    ['Sleep', '7', 'Difficulty, duration, awake minutes, efficiency, score, deep sleep, restlessness'],
    ['Activity', '4', 'Sedentary, light, moderate and vigorous activity minutes'],
    ['Bleeding history', '3', 'Flow intensity and two observed-flow timing clocks'],
    ['Background', '2', 'Approximate age and age at menarche'],
    ['Wearable physiology', '5', 'Resting heart rate, HRV RMSSD, respiratory rate, nightly skin temperature, Fitbit stress score'],
], [1.3, .6, 5.1])
p('The full specification has 29 candidate predictors. Training-fold missingness filtering retains 28 in every fold; the newly defined bleeding-onset clock is sufficiently observed in only one of five folds. Thus, 29 is the offered feature count, rather than complete coverage in every fitted model.')
h('Representativeness and measurement limits', 2)
p('Recruitment was through Greater Toronto Area advocacy groups, with eligibility restrictions including no recent hormonal contraceptive use [2]. The cohort is small and selected. Device nonwear, diary adherence and unequal numbers of reports can influence results. Income is absent from the actual demographic table, and only one gender category has sufficient representation for the existing subgroup audit. These data do not establish population-wide fairness or performance across ages, devices or clinical diagnoses.')

page()
h('The five bodily symptoms and why we use them', 2)
p('All five symptoms are present in the original hormones_and_selfreport.csv diary table. We encode the ordered responses from 0 to 5: Not at all, Very Low/Little, Low, Moderate, High and Very High. Each predictor uses the exact previous study day. These are self-reported symptom intensities, separate from the wearable signals and from the cramp outcome.')
h('Headache', 2)
p('The headaches field records reported head discomfort. We include it to test whether a nonpelvic pain symptom adds information about broader bodily symptom burden beyond cramps alone. Raine considered multisite pain, and the adult trajectory thesis examined somatic symptoms [4,6]. These findings motivate the domain; they do not establish that an individual headache report independently predicts next-day cramps or diagnoses migraine.')
h('Fatigue', 2)
p('The fatigue field records tiredness or low energy as reported in the diary. It adds the participant’s experience alongside measured sleep and activity. We test whether that experience carries information that duration or movement alone misses. This is a hypothesis informed by research on bodily symptoms and sleep [6,7,9]; fatigue may also reflect prior pain or other circumstances, so we do not assign it a causal direction.')
h('Bloating', 2)
p('The bloating field captures reported abdominal fullness or swelling. It gives the model another aspect of symptom experience besides the intensity of cramps. Including it tests whether a broader symptom pattern helps forecasting, consistent with the somatic-symptom domain in the thesis and EMPATHY [6,7]. We do not treat bloating as a hormone measurement, a confirmed cycle-phase label or a diagnosis.')
h('Indigestion', 2)
p('The indigestion field records digestive discomfort under that diary label. It tests whether gastrointestinal symptom context adds information to prior cramps, sleep and wearable physiology. The wider somatic-symptom literature motivates investigating this domain [6,7]. The recorded field does not identify a gastrointestinal disease, and the cited studies do not prove that this individual mcPHASES item improves prediction.')
h('Breast soreness', 2)
p('The sorebreasts field records breast soreness or tenderness. We include it as another co-occurring symptom that might help characterize the participant’s recent symptom pattern. That is an exploratory extension of the broader symptom-burden rationale [6,7]. It is not a substitute for measured hormone concentrations, and its presence does not establish a particular menstrual phase.')
h('What the evidence allows us to conclude', 2)
p('We evaluate the five symptoms together as a feature block. The observed improvement supports the block under this evaluation; we have not established which individual symptom contributes independently. Our diary items are not equivalent to the BSI-18 somatization scale used in the thesis or the CSSI-24 used in EMPATHY [6,7]. The thesis supports further investigation, while EMPATHY provides important null evidence. Stress and mood swings likewise cannot be renamed as validated anxiety or depression scores.')
p('Sleep, stress, bleeding and activity remain separate domains. Mitsuhashi et al. report associations involving stress, sleep and menstrual characteristics; exercise-intervention evidence also motivates attention to activity, but treatment effects and next-day predictive utility are different questions [9,10].')

page()
h('3 Milestones and analysis')
h('Proposal milestones completed', 2)
p('The proposal named acquisition, cleaning, feature engineering, three classifiers, participant-level evaluation, explainability and bias analysis. Its wearable pilot was optional [14]. The core analysis was completed in October; the literature-based symptom extension and supplementary dataset experiments were completed on November 1.')
table(['Proposal milestone', 'Original target', 'Completed work or final scope'], [
    ['Download and explore mcPHASES', 'Oct 9', 'Completed Oct 24 after account access was resolved; files and schemas inventoried'],
    ['Cleaning and feature engineering', 'Oct 23', 'Core pipeline completed Oct 24; exact-day predictors and quality audit saved'],
    ['Implement ML models', 'Nov 13', 'Core logistic regression, decision tree and forest completed Oct 24'],
    ['Cross-validation and evaluation', 'Nov 24', 'Core participant-grouped results, baselines and uncertainty completed in October'],
    ['Explainability and bias analysis', 'Dec 2', 'Initial coefficients, permutation importance and supported subgroup audit completed in October'],
    ['Results and visualizations', 'Dec 4', 'Core results completed in October; wearable follow-up Oct 29; literature extension Nov 1'],
    ['Optional pilot and comparison', 'Oct to Nov', 'No pilot collected; excluded from final delivery scope, consistent with the proposal contingency'],
], [2.0, .8, 4.2])
h('Cleaning and feature construction', 2)
p('We validate diary labels and participant-day keys, exclude missing cramp outcomes and remove exact duplicated sensor records. Device-status checks reject failed, NO_DATA and IN_PROGRESS stress scores. Broad quality bounds mark implausible physiology as missing, and HRV requires at least 0.8 coverage. Main-sleep summaries are indexed by sleep end day; distinct repeated summaries use daily medians.')
p('All changing predictors are joined from exact day t-1. Missing days are not bridged by taking the previous available row. Bleeding clocks use only observed history; the new onset clock requires an adjacent-day transition to light-or-heavier flow and resets after gaps or missing flow. Retrospective phase labels, proprietary temperature-baseline deviations and missing pain outcomes are not used to fill future information.')
h('Models and evaluation implemented', 2)
p('Logistic regression provides an additive model; the decision tree captures simple nonlinear splits; the random forest captures interactions. The main forest uses 200 trees, maximum depth 6, minimum leaf size 5, balanced subsampling and seed 42. Logistic regression uses balanced classes; the original tree has depth 4 and minimum leaf size 10. We selected the proposal’s binary task because the more severe categories are sparse.')
p('Five-fold GroupKFold keeps each participant entirely within one test fold. Feature filtering above 60% missingness, median imputation with indicators and scaling are fitted within training folds. Baselines include majority class, prior pain and prior-flow timing. The extension compares each feature block, the full model, seven models omitting one block and models without cramp history. Settings and decision thresholds remain fixed.')
p('Evaluation includes average precision, macro F1, balanced accuracy, ROC-AUC and confusion counts. We use 2,000 paired participant-bootstrap resamples of fixed held-out predictions. Interpretation uses logistic coefficients and held-out permutation importance; SHAP was proposed but is not part of the completed interpretation. The existing demographic audit concerns the original models and supports only sufficiently represented groups. All ' + ('35' if holdout else '30') + ' software tests pass; saved original model predictions reproduce to a tolerance of 1e-12.')

page()
h('4 Initial results')
h('Original proposed classifier comparison', 2)
p('The original 21-feature analysis evaluates the three proposed classifiers against simple references on the same 3,320 labeled days. These are pooled out-of-fold results, with participants held out. Scores run from 0 to 1, with larger values better.')
table(['Model or reference', 'Macro F1', 'Balanced accuracy', 'ROC AUC'],
      [[label, f"{original[k]['macro_f1']:.3f}", f"{original[k]['balanced_accuracy']:.3f}", f"{original[k]['roc_auc']:.3f}"] for label,k in [
          ('Majority class', 'majority'), ('Prior flow timing', 'flow_timing_proxy'),
          ('Previous-day pain rule', 'previous_pain'), ('Logistic regression', 'logistic_regression'),
          ('Decision tree', 'decision_tree'), ('Random forest', 'random_forest')]],
      [3.7, 1.0, 1.3, 1.0])
p('All three classifiers exceed the majority reference, but the prior-pain rule has the highest macro F1 in this comparison. The original forest reaches 0.770 macro F1 versus 0.781 for prior pain. Its higher AUC does not establish better classification at the chosen decision rule; the rule itself supplies only a hard binary ranking score.')
h('Expanded multifactor comparison', 2)
p('The new comparisons retain the same cohort and folds and use ordinal prior-day cramp severity as the main incremental reference. This preserves more history information than a binary pain flag and makes the added-feature comparison more informative.')
table(['Forest inputs', 'Average precision', 'Balanced accuracy', 'Macro F1'],
      [modelrow(label, name) for label,name in [
          ('Binary pain history reference', 'rf_history_binary'),
          ('Ordinal pain severity', 'rf_history_severity'),
          ('Pain severity plus bodily symptoms', 'rf_history_plus_somatic'),
          ('Pain severity plus bleeding history', 'rf_history_plus_bleeding'),
          ('Pain severity plus wearable physiology', 'rf_history_plus_physiology'),
          ('Full model with 29 candidate features', 'rf_full'),
          ('Full model excluding cramp history', 'rf_no_pain_history')]],
      [3.7, 1.1, 1.2, 1.0])
p('Average precision summarizes how well the scores rank positive days across score cutoffs; its prevalence reference is 0.156. Balanced accuracy averages sensitivity and specificity. Macro F1 averages the two class F1 scores. Ranking and fixed-threshold classification answer different questions, and the scores have not been established as calibrated clinical probabilities.')
h('Main finding and error tradeoff', 2)
p('Adding the five bodily symptoms raises AP from 0.526 to 0.623, an increase of 0.096, with a conditional paired 95% interval of ' + interval('rf_history_plus_somatic', 'rf_history_severity') + '. Balanced accuracy changes from 0.804 to 0.795 and macro F1 from 0.754 to 0.761. At the fixed rule, the symptom model detects 364 of 517 positive days and generates 317 false positives; severity alone detects 382 and generates 369. Thus, the symptom model produces 52 fewer false positives while missing 18 more positive days. This explains why ranking improves while balanced accuracy decreases.')

page()
h('Which other domains add information', 2)
p('Bleeding history increases AP from 0.526 to 0.576; the paired interval for the change is ' + interval('rf_history_plus_bleeding', 'rf_history_severity') + '. Physiology gives AP 0.550, but its paired interval includes zero. Sleep, activity, stress or mood and background attributes have smaller or uncertain AP changes. These are tests of candidate domains, not evidence that every feature is beneficial.')
p('The full model reaches AP 0.602 versus 0.526 for severity alone, with a paired interval of ' + interval('rf_full', 'rf_history_severity') + '. Its balanced accuracy is lower at 0.781. Against the original 21-feature forest (AP 0.555), the full model’s AP improvement is uncertain: paired interval ' + interval('rf_full', 'rf_original21') + '.')
p('In leave-one-domain-out comparisons, the full model has AP 0.602 versus 0.547 without bodily symptoms; the interval for that difference is ' + interval('rf_full', 'rf_full_without_somatic') + ', which includes zero. The stronger pain-only block comparison therefore does not establish a unique somatic contribution after all other features are present. Bleeding history contributes a smaller AP change within the full model, with interval ' + interval('rf_full', 'rf_full_without_bleeding') + '.')
p('The forest excluding previous-day cramps still achieves AP 0.495, balanced accuracy 0.718 and macro F1 0.714. Other measured domains contain signal under this evaluation, while pain history remains valuable. The full logistic model has AP 0.537 versus 0.528 for pain severity alone, so the forest’s improvement is not consistent across model families.')
h('Supplementary datasets and separate experiments', 2)
p('MPIS provides a separately fitted next-day forecasting analysis using observed diaries [11]. Its published 2,160-row grid includes 1,856 imputed rows, which we exclude from both predictors and outcomes. The primary observed control-phase cohort has 105 consecutive-day pairs from 14 people, including 14 pain outcomes at our project threshold of at least 4 out of 10. It contains no wearable measurements.')
table(['MPIS logistic inputs', 'Average precision', 'Balanced accuracy', 'Macro F1'],
      [modelrow(label, name, 'mpis_control_only') for label,name in [
          ('Pain history', 'lr_history'), ('Pain plus clinical reproductive attributes', 'lr_history_clinical'),
          ('Full literature model', 'lr_full_literature')]], [3.7, 1.1, 1.2, 1.0])
p('The clinical block adds menarche age, cycle length, period duration, live births, reported endometriosis and adenomyosis status, and nonmenstrual pain frequency. Its balanced-accuracy gain has a paired interval of ' + interval('lr_history_clinical', 'lr_history', metric='balanced_accuracy', dataset='mpis_control_only') + '. In the stricter pre-intervention-only sensitivity, balanced accuracy is approximately 0.745 for both models. Source timing and provenance inconsistencies, possible intervention carry-over and unverified participant non-overlap limit interpretation.')
p('PhysioPain supplies a separate current-pain experiment using Empatica E4 recordings and lifestyle surveys [12]. Our usable contrast has 17 participants: 8 with moderate-or-higher menstrual pain, 1 with mild menstrual pain and 8 no-pain controls. Lifestyle logistic balanced accuracy is 0.646, wearable logistic 0.465 and combined logistic 0.472. Adding wearables did not help that model. These short recordings cannot validate next-day forecasting, and neither supplementary analysis evaluates a frozen mcPHASES model externally.')

if holdout:
    page(force=True)
    h('Retrospective participant holdout added November 5', 2)
    d, t = holdout['development'], holdout['test']
    fixed = {r['model']: r for r in holdout['metrics'] if r['rule'] == 'fixed_0.5'}
    selected = {r['model']: r for r in holdout['metrics'] if r['rule'] == 'development_selected'}
    contrasts = [r for r in holdout['paired_differences'] if r['rule'] == 'fixed_0.5' and r['metric'] == 'average_precision']
    labels = {'rf_history': 'RF pain severity', 'rf_symptoms': 'RF pain plus symptoms',
              'rf_bleeding': 'RF pain plus bleeding', 'rf_physiology': 'RF pain plus physiology',
              'lr_history': 'LR pain severity', 'lr_symptoms': 'LR pain plus symptoms'}
    p(f'We added a fixed participant-separated development/test evaluation. Development uses {d["participants"]} participants and {d["days"]:,} days, including {d["positive_days"]} higher-pain days. Testing uses {t["participants"]} participants and {t["days"]:,} days, including {t["positive_days"]} higher-pain days ({t["positive_prevalence"]:.1%}). Participant overlap is zero. The split was determined once from participant IDs with seed 42 and was not retried based on outcomes.')
    p('All 42 participants were already included in inspected earlier analyses. This is therefore a retrospective internal holdout, not an untouched final test set or independent validation. The model specifications and protocol were fixed before fitting this run, after earlier cohort inspection. The earlier cross-validation scores above and the test scores below describe different evaluations and must not be mixed.')
    p('Six fixed model specifications test pain severity alone and added symptom, bleeding or physiology blocks. Five-fold participant-grouped validation uses only the 33 development participants. Missingness filtering, imputation and scaling are fit within training folds. Decision thresholds maximize development out-of-fold balanced accuracy on a fixed grid, with the same procedure for matched history models. Final estimators and thresholds were saved before test scoring.')
    table(['Test model at threshold 0.5', 'Average precision', 'Balanced accuracy', 'Macro F1'],
          [[labels[name], f'{r["average_precision"]:.3f}', f'{r["balanced_accuracy"]:.3f}', f'{r["macro_f1"]:.3f}']
           for name, r in fixed.items()], [3.7, 1.1, 1.2, 1.0])
    p('The test AP reference is 0.108. Adding symptoms raises random-forest AP from 0.377 to 0.460. At threshold 0.5, the symptom forest detects 43 of 80 higher-pain days with 43 false positives, compared with 47 detected and 55 false positives for severity alone. Thus, it removes 12 false alarms but misses four more higher-pain days; balanced accuracy decreases from 0.752 to 0.736. Bleeding history reaches AP 0.494, the highest among these prespecified forests, showing that the leading domain varies across evaluations.')
    h('Multiplicity adjustment and training only threshold results', 2)
    p('We used 10,000 paired participant-cluster bootstrap resamples of fixed test predictions. Four declared AP contrasts receive Bonferroni-adjusted percentile intervals, each at 98.75% confidence for nominal 95% family coverage. With only nine test participants, these are approximate exploratory intervals. This correction covers these four contrasts, not historical feature searches or descriptive classification metrics.')
    table(['AP comparison with matched history model', 'Change', 'Adjusted interval'],
          [[labels[r['model']], f'{r["delta"]:+.3f}',
            f'[{r["bonferroni_ci_low"]:+.3f}, {r["bonferroni_ci_high"]:+.3f}]'] for r in contrasts],
          [4.0, .8, 2.2])
    p('The symptom-forest and physiology-forest intervals include zero. Bleeding-forest and symptom-logistic intervals remain positive in this conditional calculation; the latter adds only symptoms and differs from the earlier full-feature logistic analysis. These comparisons are not confirmed effects in a new population.')
    p('Development validation selected threshold 0.46 for both history and symptom forests. The symptom forest then detects 45 higher-pain days with 51 false positives, for test balanced accuracy 0.743; the history forest remains at 0.752. This threshold adjustment does not establish better classification than pain history. AP is unchanged by the threshold. Equal weighting of test participants preserves the AP ordering: severity 0.365, symptoms 0.447, bleeding 0.479 and physiology 0.407. Full results and the saved protocol are documented in reports/retrospective_holdout_analysis.md and reports/holdout_results.json.')

page()
h('5 Next steps and discussion')
h('Issues encountered and how we handled them', 2)
p('Access delayed the original download, and the later mcPHASES interval had too few observed cramp labels for a meaningful final test. We used the authorized extraction and retained 2022 as the primary cohort. Missing sensors and diaries required explicit quality rules and training-only imputation. Class imbalance required balanced metrics and simple baselines. Correlated symptoms and physiology required block comparisons rather than interpreting a large feature list as evidence of independent effects.')
p('The evidence remains exploratory. The cohorts have already been inspected, and no untouched independent final test set exists. ' + ('The new retrospective holdout separates fitting and testing within this run and adjusts four AP comparisons, but cannot remove earlier cohort inspection or feature selection. Original cross-validation intervals remain unadjusted. ' if holdout else 'Bootstrap comparisons have no multiplicity adjustment. ') + 'Bootstrap intervals condition on saved predictions without refitting. Repeated daily records do not increase the number of independent participants. Prior pain can influence symptoms, sleep and activity, and common diary reporting may contribute to correlations. Actual report or upload availability at forecast time is not established. We do not infer causes, treatment effects, diagnosis or clinical readiness.')
h('Project conclusion at midpoint', 2)
p('We have implemented a reproducible multifactor menstrual-pain forecasting analysis. The original cross-validation analysis finds its clearest additional ranking information in the bodily symptom block. ' + ('In the retrospective holdout, the symptom gain is numerical and uncertain after adjustment, while bleeding history has the highest AP among the prespecified forests. ' if holdout else 'Bleeding history also helps ranking. ') + 'Broader classification and supplementary-cohort gains are inconsistent. We report both the added information and the limits, rather than selecting one metric to claim universal improvement.')
page(force=True)
h('Final completion timeline', 2)
p('The October core milestones and November 1 extensions are complete. ' + ('A retrospective participant holdout and development-only threshold evaluation were completed November 5. Individual bodily symptom contribution analysis remains due November 15; threshold-result verification and final explanation review are due November 25. ' if holdout else 'Two targeted analyses remain: evaluating each bodily symptom’s contribution by November 15 and evaluating training-only classification thresholds by November 25. ') + 'Final review, reporting, rehearsal and submission are due December 1, 2026. These analyses use the existing mcPHASES data and remain exploratory. New participant collection, restricted-data applications, prospective deployment and external clinical validation remain outside this final course scope.')
table(['Due date', 'Remaining task', 'Completion evidence'], [
    ['November 15, 2026', 'Evaluate individual bodily symptom contributions', 'Per-symptom removal comparisons and a held-out importance chart, with participant-level uncertainty and correlated symptoms discussed'],
    ['November 25, 2026', 'Verify threshold results and explain the tradeoffs' if holdout else 'Evaluate training-only classification thresholds', 'Review the November 5 saved test confusion matrices and training-only threshold decisions; confirm that classification gains remain mixed' if holdout else 'Outer held-out confusion matrices and metric table; thresholds selected only in inner grouped validation, with the same procedure for the pain-history baseline'],
    ['December 1, 2026', 'Review figures, metric labels and symptom explanations', 'Every displayed value matches the saved aggregate run'],
    ['December 1, 2026', 'Finalize report, references and presentation text', 'Consistent claims, correct citations and clear study limitations'],
    ['December 1, 2026', 'Rehearse and review the six minute presentation', 'Timed run and prepared responses for two minutes of questions'],
    ['December 1, 2026', 'Submit final report, code and presentation', 'Final files packaged; restricted participant data excluded'],
], [1.3, 2.65, 3.05])
h('Suggested six minute presentation allocation', 2)
table(['Required section', 'Speaking time'], [
    ['Title slide', '15 seconds'], ['Background', '45 seconds'],
    ['Data set and sensing including the five symptoms', '75 seconds'],
    ['Milestones and analysis', '55 seconds'], ['Initial results', '110 seconds'],
    ['Next steps and discussion', '60 seconds'], ['Total presentation', '360 seconds'],
], [5.5, 1.5])

page(force=True)
h('References')
p('Bracketed numbers identify supporting literature or data sources. Our own model scores are calculated from saved participant-held-out predictions. Published findings motivate candidate features; they do not establish effects for each individual diary item.')
references = [
    ('1', 'Armour M, Parry K, Manohar N, et al. The Prevalence and Academic Impact of Dysmenorrhea in 21,573 Young Women: A Systematic Review and Meta-Analysis. Journal of Women\'s Health. 2019;28(8):1161-1171.', 'https://doi.org/10.1089/jwh.2018.7615'),
    ('2', 'Lin B, Li JY, Kalani K, Truong K, Mariakakis A. mcPHASES: A Dataset of Physiological, Hormonal, and Self-reported Events and Symptoms for Menstrual Health Tracking with Wearables. Version 1.0.0. PhysioNet; 2025.', 'https://doi.org/10.13026/zx6a-2c81'),
    ('3', 'Goodale BM, Shilaih M, Falco L, Dammeier F, Hamvas G, Leeners B. Wearable Sensors Reveal Menses-Driven Changes in Physiology and Enable Prediction of the Fertile Window: Observational Study. Journal of Medical Internet Research. 2019;21(4):e13404.', 'https://doi.org/10.2196/13404'),
    ('4', 'Slater H, Paananen M, Smith AJ, et al. Heightened cold pain and pressure pain sensitivity in young female adults with moderate-to-severe menstrual pain. Pain. 2015;156(12):2468-2478.', 'https://doi.org/10.1097/j.pain.0000000000000317'),
    ('5', 'International Association for the Study of Pain. Painful periods. Undated research explainer of Slater et al. Supplied PDF, pages 1-4. This is a secondary explanation of reference 4, rather than a separate participant dataset.', None),
    ('6', 'Hagy HMA. Menstrual Pain Trajectories and Their Psychological and Behavioral Predictors. MA thesis. Loyola University Chicago; 2021. Methods: supplied PDF pages 23-28. Predictor results: pages 43-47, especially Table 4 on page 47. The abstract emphasizes somatic symptoms; the detailed table additionally reports one depression contrast.', 'https://ecommons.luc.edu/luc_theses/4410/'),
    ('7', 'Tu FF, Hellman KM, Darnell SE, et al. A multidimensional appraisal of early menstrual pain experience. American Journal of Obstetrics and Gynecology. 2024;230(5):550.e1-550.e10. Supplied file nihms-1963694.pdf; baseline predictor table on PDF page 20.', 'https://doi.org/10.1016/j.ajog.2024.01.017'),
    ('8', 'Jukic AMZ, Weinberg CR, Baird DD, Hornsby PP, Wilcox AJ. Measuring Menstrual Discomfort: A comparison of interview and diary data. Epidemiology. 2008;19(6):846-850. Supplied file nihms87949.pdf; methods and results on PDF pages 2-5.', 'https://doi.org/10.1097/EDE.0b013e318187ac9e'),
    ('9', 'Mitsuhashi R, Sawai A, Kiyohara K, Shiraki H, Nakata Y. Factors Associated with the Prevalence and Severity of Menstrual-Related Symptoms: A Systematic Review and Meta-Analysis. International Journal of Environmental Research and Public Health. 2023;20(1):569. Published online December 29, 2022.', 'https://doi.org/10.3390/ijerph20010569'),
    ('10', 'Matthewman G, Lee A, Kaur JG, Daley AJ. Physical activity for primary dysmenorrhea: a systematic review and meta-analysis of randomized controlled trials. American Journal of Obstetrics and Gynecology. 2018;219(3):255.e1-255.e20.', 'https://doi.org/10.1016/j.ajog.2018.04.001'),
    ('11', 'Tisch V, Konigorski S, Neumayer H. MPIS Study Data. Version 1.0. Zenodo; 2026. Dataset description, baseline codebook and observed-only source tables; source-imputed rows are excluded in our analysis.', 'https://doi.org/10.5281/zenodo.21538147'),
    ('12', 'Patlar Akbulut F, Toktay B, Isik Orhan I, Yildirim E. PhysioPain Dataset. Version 4. Mendeley Data; 2025. Source counts and usable menstrual-pain labels were audited from the downloaded archive.', 'https://doi.org/10.17632/mf2cgph9cy.4'),
    ('13', 'Pollard T, Moody BE, Lehman LW, et al. PhysioNet as a global platform for biomedical research. Nature Health. 2026;1:792-795. Platform citation requested by the mcPHASES repository.', 'https://doi.org/10.1038/s44360-026-00096-z'),
    ('14', 'Kapanova A, Wang F, Wang V. Predicting menstrual pain using health and lifestyle factors. Project proposal presentation. Unpublished course material; supplied file Proposal project. (2).pdf. Analysis plan: slides 4-7. Milestones and optional-pilot contingency: slide 8.', None),
]
for n, text, url in references:
    blocks.append(('reference', f'[{n}] {text}', url))

h('Project evidence and reproducibility', 2)
p('Primary counts and original classifier results: reports/initial_results.json and reports/runs/mcphases_2022. Expanded block comparisons, intervals, feature coverage and hashes: reports/literature_factor_results.json. Supplementary sources: reports/mpis_results.json and reports/physiopain_results.json. The source-to-feature mapping is in reports/literature_evidence.json. Detailed participant records remain in ignored local folders.')
if holdout:
    p('November 5 retrospective holdout: reports/holdout_results.json and reports/retrospective_holdout_analysis.md. Reproduce with .venv/bin/python -m src.holdout and .venv/bin/python -m scripts.report_holdout. The protocol, split, fitted estimators and individual predictions remain under ignored reports/runs/retrospective_holdout. Tests cover participant separation, development-only fitting, threshold selection and protocol preservation.')
p('Modeling commands: .venv/bin/python -m src.mcphases; .venv/bin/python -m src.mpis; .venv/bin/python -m src.literature_analysis. This report is rebuilt from saved aggregate results with the bundled Python running scripts/build_midpoint_report.py. Repository: https://github.com/alinak78/ml_prediction_pain. The saved local run files, rather than an assumption about the latest GitHub revision, support the new results.')


def hyperlink(paragraph, text, url):
    link = OxmlElement('w:hyperlink')
    rid = paragraph.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
    link.set(qn('r:id'), rid)
    run = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    color = OxmlElement('w:color'); color.set(qn('w:val'), '1E526C'); props.append(color)
    run.append(props)
    t = OxmlElement('w:t'); t.text = text; run.append(t); link.append(run)
    paragraph._p.append(link)


doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.top_margin = sec.bottom_margin = Inches(.65)
sec.left_margin = sec.right_margin = Inches(.75)
sec.footer_distance = Inches(.28)
for name in ['Normal', 'Title', 'Subtitle', 'Heading 1', 'Heading 2', 'Heading 3']:
    style = doc.styles[name]
    style.font.name = 'Arial'
    style.font.color.rgb = RGBColor(0, 0, 0)
    style._element.get_or_add_rPr().rFonts.set(qn('w:ascii'), 'Arial')
    style._element.rPr.rFonts.set(qn('w:hAnsi'), 'Arial')
for border in list(doc.styles.element.iter(qn('w:pBdr'))):
    border.getparent().remove(border)
normal = doc.styles['Normal']
normal.font.size = Pt(11)
normal.paragraph_format.line_spacing = 1.08
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.widow_control = True
for name, size, before, after in [('Title', 23, 0, 7), ('Subtitle', 12, 0, 10),
                                  ('Heading 1', 17, 10, 7), ('Heading 2', 12, 9, 5), ('Heading 3', 11, 7, 4)]:
    st = doc.styles[name]; st.font.size = Pt(size)
    st.paragraph_format.space_before = Pt(before); st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True
    if name != 'Subtitle': st.font.bold = True
doc.core_properties.title = 'Menstrual pain prediction midpoint report'
doc.core_properties.subject = 'Data processing, bodily symptoms, participant-held-out models and midpoint results'
doc.core_properties.author = 'Alina Kapanova, Fiona Wang and Vicky Wang'

footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = footer.add_run('Page '); r.font.size = Pt(9)
field = OxmlElement('w:fldSimple'); field.set(qn('w:instr'), 'PAGE'); footer._p.append(field)

markdown = []
for block in blocks:
    kind = block[0]
    if kind in ['title', 'subtitle']:
        doc.add_paragraph(block[1], style='Title' if kind == 'title' else 'Subtitle')
        markdown.append(('# ' if kind == 'title' else '') + block[1])
    elif kind == 'h':
        doc.add_heading(block[2], level=block[1]); markdown.append('#'*(block[1]+1)+' '+block[2])
    elif kind == 'p':
        doc.add_paragraph(block[1]); markdown.append(block[1])
    elif kind == 'page':
        doc.add_page_break()
    elif kind == 'reference':
        para = doc.add_paragraph(block[1]); para.paragraph_format.space_after = Pt(8)
        para.paragraph_format.keep_together = True
        for run in para.runs: run.font.size = Pt(10.5)
        if block[2]:
            para.add_run(' '); hyperlink(para, block[2], block[2])
        markdown.append(block[1] + (' ' + block[2] if block[2] else ''))
    elif kind == 'table':
        _, headers, rows, widths = block
        tab = doc.add_table(rows=1, cols=len(headers)); tab.autofit = False
        for i, width in enumerate(widths): tab.columns[i].width = Inches(width)
        for i, text in enumerate(headers): tab.rows[0].cells[i].text = text
        for row in rows:
            cells = tab.add_row().cells
            for i, text in enumerate(row): cells[i].text = str(text)
        for ri, row in enumerate(tab.rows):
            trpr = row._tr.get_or_add_trPr()
            cant = OxmlElement('w:cantSplit'); trpr.append(cant)
            if ri == 0:
                repeat = OxmlElement('w:tblHeader'); trpr.append(repeat)
            for ci, cell in enumerate(row.cells):
                cell.width = Inches(widths[ci]); cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                props = cell._tc.get_or_add_tcPr()
                margins = OxmlElement('w:tcMar')
                for side, val in [('top', 75), ('bottom', 75), ('left', 90), ('right', 90)]:
                    e = OxmlElement('w:'+side); e.set(qn('w:w'), str(val)); e.set(qn('w:type'), 'dxa'); margins.append(e)
                props.append(margins)
                shade = OxmlElement('w:shd'); shade.set(qn('w:fill'), 'DBE7EE' if ri == 0 else ('F3F6F8' if ri % 2 == 0 else 'FFFFFF')); props.append(shade)
                borders = OxmlElement('w:tcBorders')
                for side in ['top', 'left', 'bottom', 'right']:
                    edge = OxmlElement('w:'+side); edge.set(qn('w:val'), 'single'); edge.set(qn('w:sz'), '4'); edge.set(qn('w:color'), 'D9D9D9'); borders.append(edge)
                props.append(borders)
                for para in cell.paragraphs:
                    para.paragraph_format.space_after = Pt(0); para.paragraph_format.line_spacing = 1.0
                    if len(headers) == 4 and ci > 0: para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in para.runs: run.font.size = Pt(10); run.bold = ri == 0
        after = doc.add_paragraph(); after.paragraph_format.space_after = Pt(2); after.paragraph_format.space_before = Pt(0)
        after.paragraph_format.line_spacing = .3
        markdown.append('\n'.join(['| '+' | '.join(headers)+' |', '| '+' | '.join(['---']*len(headers))+' |'] +
                                    ['| '+' | '.join(str(c) for c in row)+' |' for row in rows]))

target = OUT / 'midpoint_checkpoint_report.docx'
doc.save(target)
(ROOT / 'reports/midpoint_checkpoint_report.md').write_text('\n\n'.join(markdown)+'\n')
(OUT / 'midpoint_report_content.json').write_text(json.dumps({'blocks': blocks, 'analysis_date': holdout['client_date'] if holdout else saved['client_date']}, indent=2))
print(target)
print('Saved matching report text and content audit.')
