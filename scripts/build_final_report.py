from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
root=Path(__file__).resolve().parents[1]
lines=(root/'reports/final_project_report.md').read_text().splitlines()
d=Document(); sec=d.sections[0]; sec.header.paragraphs[0].text='Menstrual pain prediction | Final project report'
styles=d.styles; styles['Title'].font.color.rgb=RGBColor(0,0,0); styles['Normal'].font.name='Calibri'; styles['Normal'].font.size=Pt(10.5)
styles['Normal'].paragraph_format.space_after=Pt(6)
for line in lines:
 if not line.strip(): continue
 if line.startswith('# '): d.add_heading(line[2:],0)
 elif line.startswith('## '): d.add_heading(line[3:],1)
 elif line.startswith('| ---'): continue
 elif line.startswith('|'):
  cells=[x.strip() for x in line.strip('|').split('|')]
  if not hasattr(d,'_last_table'): pass
  if not getattr(d,'_table_active',False):
   table=d.add_table(rows=0,cols=len(cells)); table.style='Light Shading Accent 1'; active=True
  row=table.add_row().cells
  for c,v in zip(row,cells): c.text=v
  d._table_active=True
 else:
  d._table_active=False; d.add_paragraph(line)
d.save(root/'output/reports/final_project_report.docx')
