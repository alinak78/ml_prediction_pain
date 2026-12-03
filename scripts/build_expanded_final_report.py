from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
root=Path(__file__).resolve().parents[1]
s=(root/'reports/midpoint_checkpoint_report.md').read_text()
s=s.replace('# Menstrual pain prediction midpoint report','# Menstrual pain prediction final project report',1).replace('Project progress and presentation narrative','Expanded final project report based on the midpoint checkpoint',1)
s=s.replace('Analysis checkpoint: November 5, 2026 | Presentation: 6 minutes plus 2 minutes for questions','Report updated December 3, 2026 | Draft speaking target: 6 minutes plus 2 minutes for questions',1)
s=s.replace('We evaluate the five symptoms together as a feature block. The observed improvement supports the block under this evaluation; we have not established which individual symptom contributes independently.', 'We evaluated the five symptoms together as a feature block and subsequently performed exploratory individual-symptom removal and permutation analyses. None of the five removal intervals excludes zero, so an individual independent contribution has not been established.')
needle='### Models and evaluation implemented'
insert='''### Preprocessing sequence and leakage controls

1. **Validate source records:** check participant and study-day keys, normalize recorded ordinal diary labels, and retain only days with an observed cramp outcome. Remove exact duplicate sensor records and record the number removed in the cleaning audit. Missing target labels are excluded, not imputed.
2. **Apply sensor quality checks:** discard failed, NO_DATA and IN_PROGRESS Fitbit stress records. Values outside documented broad physiological bounds are set missing; HRV RMSSD must have coverage of at least 0.8. Main-sleep summaries are assigned to the day sleep ends, and distinct repeated daily measurements are aggregated with the median.
3. **Create a forecasting table:** construct one row per participant and target day. Join time-varying predictors using exact calendar day t−1, never the preceding available observation across a gap. Pain and the five symptom responses use ordinal diary coding; bleeding-history clocks use observed past data and stop at missing gaps. Fixed background attributes do not change by day. Retrospective phase and proprietary temperature-baseline features are excluded.
4. **Fit preprocessing inside the training data:** remove predictors with more than 60% missingness in each training fold, median-impute remaining missing predictor values, add missingness indicators, and scale the resulting features. The fitted preprocessing is then applied to the corresponding held-out participants. This prevents held-out data from determining filter choices, medians or scale parameters.
5. **Check the pipeline:** audit folds for participant overlap, confirm prediction coverage and compare replayed saved predictions. A separate development-only process selects decision thresholds; test outcomes do not select the threshold. The previously inspected cohort still limits the independence of the later holdout.

### Model choices and configurations

**Logistic regression** estimates an additive relationship between predictors and the modeled class score. We use balanced class weights and a maximum of 2,000 iterations. Coefficients offer a descriptive view of the fitted association; correlated and imputed inputs limit independent interpretation.

**Decision tree** uses nonlinear feature splits. The original tree uses maximum depth 4 and a minimum of 10 samples per leaf to limit complexity. **Random forest** combines 200 trees with maximum depth 6, a minimum of five samples per leaf, balanced subsampling and random seed 42. It can capture nonlinear patterns and interactions. These are fixed analysis settings, not a claim that an exhaustive search found optimal parameters.

**Reference rules** predict the majority class, repeat previous-day pain, or use prior flow timing. The matched feature-set analyses compare a pain-only forest with forests that add one feature group, using the same model family and data split. A full model and leave-one-domain-out analyses address whether improvements persist when other groups are present. Missing previous pain in the simple rule falls back to the training-majority class.

'''
s=s.replace(needle,insert+needle)
needle='## 5 Next steps and discussion'
results=(root/'reports/individual_symptom_analysis.md').read_text()
results=results[results.index('The full random forest'):]
s=s.replace(needle,'### Individual symptom contribution analysis completed December 3\n\n'+results+'\n'+needle)
a=s.index('### Final completion timeline');b=s.index('### Suggested six minute presentation allocation',a)
s=s[:a]+'''### Updated milestone timeline and remaining delivery work

The dates in the midpoint checkpoint were targets. The internal holdout and development-only threshold analysis were completed November 5, and individual symptom analysis was completed December 3. The original December 1 delivery target has passed; no submission or live rehearsal is recorded. The sequence below is a proposed plan, not a claim that an instructor has approved a new deadline.

| Sequence | Status or action | Completion evidence |
| --- | --- | --- |
| Completed November 5 | Retrospective internal holdout and threshold verification | Development-only thresholds and replayed test metrics verified |
| Completed December 3 | Individual symptom analysis and final draft materials | Five removal comparisons, participant-bootstrap intervals and permutation importance documented |
| Next | Team review of this report, references and presentation against the actual final rubric | Team confirms content, required format and any instructor feedback |
| After review | Rehearse the presentation and revise timing or speaking assignments | A timed run and agreed answers for questions |
| After rehearsal | Confirm the submission channel and current deadline, then submit | Receipt or confirmation from the course platform; restricted records excluded |

Independent prospective evaluation, calibration and prospective data-availability checks are future research, not completed project milestones. No new pilot data were collected.

'''+s[b:]
s=s.replace('### Project conclusion at midpoint','### Project conclusion')
s=s.replace('scripts/build_midpoint_report.py', 'scripts/build_expanded_final_report.py')
out=root/'reports/expanded_final_project_report.md';out.write_text(s)
d=Document();sec=d.sections[0];sec.top_margin=Inches(.75);sec.bottom_margin=Inches(.75)
normal=d.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(10);normal.paragraph_format.space_after=Pt(5)
title=d.styles['Title'];title.font.color.rgb=RGBColor(0,0,0)
for style in ['Heading 1','Heading 2','Heading 3']:
 d.styles[style].font.name='Calibri'
lines=s.splitlines();i=0
while i<len(lines):
 line=lines[i].strip()
 if not line:i+=1;continue
 if line.startswith('|'):
  rows=[]
  while i<len(lines) and lines[i].strip().startswith('|'):
   row=[v.strip() for v in lines[i].strip().strip('|').split('|')]
   if not all(set(v.replace(':','').strip()) <= {'-'} for v in row):rows.append(row)
   i+=1
  if rows:
   t=d.add_table(rows=0,cols=len(rows[0]));t.style='Light Shading Accent 1';t.autofit=True
   for n,row in enumerate(rows):
    tr=t.add_row(); tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    if n == 0: tr._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
    for c,v in zip(tr.cells,row):
     c.text=v;c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
     for p in c.paragraphs:
      for run in p.runs:run.font.size=Pt(8.5)
  continue
 if line.startswith('# '):d.add_heading(line[2:],0)
 elif line.startswith('### '):d.add_heading(line[4:],2)
 elif line.startswith('## '):d.add_heading(line[3:],1)
 elif line[0:3] in ('1. ','2. ','3. ','4. ','5. '):d.add_paragraph(line[3:].replace('**',''),style='List Number')
 else:d.add_paragraph(line.replace('**','').replace('`',''))
 i+=1
p=root/'output/reports/expanded_final_project_report.docx';d.save(p)
print(out,p)
