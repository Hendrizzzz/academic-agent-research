#!/usr/bin/env python3
"""R10A synthetic, non-schoolwork DOCX/PDF capability probe. Run: python R10A_probe.py"""
from pathlib import Path
import json, subprocess
from docx import Document
from docx.shared import Inches, Pt
from PIL import Image, ImageDraw
from pypdf import PdfReader
from weasyprint import HTML
import fitz

root=Path(__file__).resolve().parent / "R10A_probe_out"
root.mkdir(exist_ok=True)
base=root/'synthetic.docx'; outdir=root/'lo-default'; tagged=root/'lo-tagged'
outdir.mkdir(exist_ok=True); tagged.mkdir(exist_ok=True)
im=Image.new('RGB',(500,180),'white'); d=ImageDraw.Draw(im)
d.rectangle((10,20,480,145),outline='black',width=3)
d.line((30,120,175,40,320,70,460,30),fill='black',width=4)
im.save(root/'chart.png')
doc=Document(); sec=doc.sections[0]; sec.top_margin=Inches(1); sec.bottom_margin=Inches(1)
doc.core_properties.title='Synthetic R10A test'
normal=doc.styles['Normal']; normal.font.name='Liberation Serif';normal.font.size=Pt(12); normal.paragraph_format.line_spacing=2
doc.add_heading('Synthetic Research Report',0)
doc.add_paragraph('This document contains no classroom data.')
doc.add_heading('Methods',level=1)
doc.add_paragraph('In-text citation (Test, 2026) links to a manually authored reference; it is NOT a live citation field.')
doc.add_heading('Findings',level=2)
doc.add_picture(str(root/'chart.png'),width=Inches(4))
doc.add_paragraph('Figure 1. Synthetic chart. Alt-text metadata was NOT added; flag this for QA.')
doc.add_paragraph('Table 1. Synthetic observations')
t=doc.add_table(rows=1,cols=3);t.style='Table Grid'
t.rows[0].cells[0].text='Item';t.rows[0].cells[1].text='Observation';t.rows[0].cells[2].text='Note'
for i in range(24):
 c=t.add_row().cells
 c[0].text=f'Item {i+1}';c[1].text='Test result '+('wrapped text '*7);c[2].text='Pass pending'
doc.add_heading('References',level=1)
doc.add_paragraph('Test, A. (2026). Synthetic item. https://example.org/source')
doc.save(base)
cmd1=subprocess.run(['libreoffice','-env:UserInstallation=file:///tmp/r10a_lo_probe_profile','--headless','--convert-to','pdf:writer_pdf_Export','--outdir',str(outdir),str(base)],capture_output=True,text=True,timeout=40)
filter_str='pdf:writer_pdf_Export:{"UseTaggedPDF":{"type":"boolean","value":"true"},"ExportBookmarks":{"type":"boolean","value":"true"}}'
cmd2=subprocess.run(['libreoffice','-env:UserInstallation=file:///tmp/r10a_lo_probe_profile2','--headless','--convert-to',filter_str,'--outdir',str(tagged),str(base)],capture_output=True,text=True,timeout=40)
html='<html lang="en"><head><meta charset="utf-8"><title>Synthetic R10A test</title><style>@page{size:letter;margin:1in;}body{font:12pt Georgia;line-height:1.6}table{border-collapse:collapse;width:100%}td,th{border:1px solid;padding:4px}</style></head><body><h1>Synthetic Research Report</h1><p>In-text citation (Test, 2026). This is not a live citation.</p><h2>Results</h2><img src="chart.png" alt="Synthetic line chart with four rising and falling points" style="width:4in"><table><thead><tr><th>Item</th><th>Observation</th></tr></thead><tbody>'+''.join(f'<tr><td>Item {i+1}</td><td>Test result wrapped text wrapped text</td></tr>' for i in range(24))+'</tbody></table><h2>References</h2><p>Test, A. (2026). Synthetic item. <a href="https://example.org/source">Example source</a>.</p></body></html>'
(root/'synthetic.html').write_text(html,encoding='utf-8')
HTML(string=html,base_url=str(root)).write_pdf(root/'weasy-ua.pdf',pdf_variant='pdf/ua-1')
res={'date':'2026-10-25','fixture':'Synthetic only; no school sources or remote calls',
'versions':{'libreoffice':subprocess.run(['libreoffice','--version'],capture_output=True,text=True).stdout.strip(),'python-docx':__import__('docx').__version__,'weasyprint':__import__('weasyprint').__version__},
'document':{'docx_bytes':base.stat().st_size,'has_footnotes_creation_method':hasattr(doc,'add_footnote'),'has_alt_text_in_source':False},
'commands':{'default':{'returncode':cmd1.returncode,'stdout':cmd1.stdout.strip(),'stderr':cmd1.stderr.strip()},'tagged':{'returncode':cmd2.returncode,'stdout':cmd2.stdout.strip(),'stderr':cmd2.stderr.strip()}},'exports':{}}
for key,path in [('lo-default',outdir/'synthetic.pdf'),('lo-tagged',tagged/'synthetic.pdf'),('weasy-ua',root/'weasy-ua.pdf')]:
 try:
  pdf=PdfReader(str(path));docpdf=fitz.open(path)
  alltext='\n'.join(p.get_text() for p in docpdf)
  res['exports'][key]={'bytes':path.stat().st_size,'pages':len(pdf.pages),'struct_tree_present':'/StructTreeRoot' in pdf.trailer['/Root'],
    'page_text_contains':{x:x in alltext for x in ['Synthetic Research Report','Table 1' if key!='weasy-ua' else 'Results','References','Item 24']},
    'bookmarks_count':len(docpdf.get_toc()),'link_annotations':sum(len(p.get_links()) for p in docpdf),'pdf_title':docpdf.metadata.get('title')}
 except Exception as e:res['exports'][key]={'error':str(e)}
(root/'results.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps(res,indent=2))
