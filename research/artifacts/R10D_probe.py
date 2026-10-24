#!/usr/bin/env python3
"""R10D synthetic smoke probe: no student data/network; python-docx + LibreOffice + PyMuPDF."""
from pathlib import Path
from datetime import datetime, timezone
import os, subprocess, json, hashlib, shutil, zipfile, re
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
import fitz

OUT=Path(__file__).resolve().parent / 'R10D_probe_output';OUT.mkdir(exist_ok=True)
LO=shutil.which('libreoffice') or shutil.which('soffice')
assert LO, 'LibreOffice required'
EXPECTED=['SYNTHETIC ESSAY QUALITY CHECK','Evidence ledger','Accessibility and citations','References','Mañana – naïve façade','Kwan (2024)']

def set_cell_shading(cell):
    tcPr=cell._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'F0F0F0');tcPr.append(sh)

def build(mode):
    d=Document(); section=d.sections[0];section.top_margin=Inches(.8);section.bottom_margin=Inches(.8)
    section.left_margin=Inches(.85);section.right_margin=Inches(.85)
    styles=d.styles; styles['Normal'].font.name='Liberation Serif';styles['Normal'].font.size=Pt(11)
    styles['Normal'].paragraph_format.space_after=Pt(6)
    if mode!='naive':
        for name,sz in [('Title',18),('Heading 1',14),('Heading 2',12)]:
            styles[name].font.name='Liberation Serif';styles[name].font.size=Pt(sz)
    def para(s,role=None):
        p=d.add_paragraph(s,style=role if mode!='naive' else None)
        if mode=='naive' and role:
            for r in p.runs:r.bold=True;r.font.size=Pt(14 if role!='Heading 2' else 12)
        return p
    para('SYNTHETIC ESSAY QUALITY CHECK','Title')
    para('Not schoolwork. Fixture authored exclusively for a format/output experiment.')
    para('Evidence ledger','Heading 1')
    para('Mañana – naïve façade is a typography marker; this paragraph intentionally includes non-ASCII punctuation.')
    para('According to Kwan (2024), an imaginary result demonstrates citation-link and bibliography checks. No real study is being asserted.')
    para('Accessibility and citations','Heading 1')
    para('The table tests long rows and multi-page continuation. A formatter must not infer citation correctness from the mere presence of an author-year string.')
    t=d.add_table(rows=1, cols=3);t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for c,s in zip(t.rows[0].cells,['Checkpoint','Signal','Notes']):c.text=s;set_cell_shading(c)
    if mode!='naive':
        trPr=t.rows[0]._tr.get_or_add_trPr();e=OxmlElement('w:tblHeader');e.set(qn('w:val'),'true');trPr.append(e)
    for i in range(1,26):
        row=t.add_row().cells
        row[0].text=f'F{i:02d}';row[1].text=['table','footnote','citation','headings','long link'][i%5]
        row[2].text=f'Synthetic item {i}: compare semantic structure with visible formatting; verify extractability and margin fit. '
        if i%4==0:row[2].text+='Repeated text creates a longer cell with wrapping and page-flow implications.'
    if mode=='structured_repaired':
        for row in t.rows:
            for cell in row.cells:
                for cp in cell.paragraphs: cp.paragraph_format.space_after=Pt(0)
    para('References','Heading 1')
    para('Kwan, A. (2024). Imaginary Evidence Ledger. Fixture Press. (Synthetic reference — not a real source.)')
    if mode=='structured_repaired':
        p=d.add_paragraph('Link target: ')
        link='https://example.org/r10d/verification'
        rid=p.part.relate_to(link,RT.HYPERLINK,is_external=True)
        h=OxmlElement('w:hyperlink');h.set(qn('r:id'),rid)
        run=OxmlElement('w:r');txt=OxmlElement('w:t');txt.text=link;run.append(txt);h.append(run);p._p.append(h)
        p.add_run(' (illustrative, not a scholarly citation).')
    else: para('Link target: https://example.org/r10d/verification (illustrative, not a scholarly citation).')
    footer=section.footer.paragraphs[0];footer.text='R10D synthetic fixture • verify rendered PDF';footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p=OUT / f'{mode}.docx';d.save(p);return p

def convert(path, tagged):
    target=OUT / ('tagged' if tagged else 'default');target.mkdir(exist_ok=True)
    filter_='pdf:writer_pdf_Export:{"UseTaggedPDF":{"type":"boolean","value":"true"},"ExportBookmarks":{"type":"boolean","value":"true"}}' if tagged else 'pdf'
    proc=subprocess.run([LO,'-env:UserInstallation=file:///tmp/r10d_lo_'+path.stem+('t' if tagged else 'd'),'--headless','--convert-to',filter_,'--outdir',str(target),str(path)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=90)
    out=target/(path.stem+'.pdf'); assert out.exists(),f'conversion failed: {proc.stdout}\n{proc.stderr}'
    return out,proc.stdout

def inspect_docx(path):
    doc=Document(path);styles=[p.style.name for p in doc.paragraphs]
    with zipfile.ZipFile(path) as z:xml=z.read('word/document.xml').decode()
    return {'headings_style_count':sum(x in ('Heading 1','Heading 2') for x in styles), 'title_style_count':styles.count('Title'),'table_header_flag':bool(re.search(r'<w:tblHeader\b',xml)),'paragraphs':len(doc.paragraphs)}

def inspect_pdf(path):
    doc=fitz.open(path);text='\n'.join(p.get_text() for p in doc)
    outliers=[];page_words=[]
    for idx,page in enumerate(doc):
        words=page.get_text('words');page_words.append(len(words))
        for w in words:
            if w[0]<-0.5 or w[1]<-0.5 or w[2]>page.rect.width+0.5 or w[3]>page.rect.height+0.5:
                outliers.append([idx+1,w[:5]])
    from pypdf import PdfReader
    pdf=PdfReader(str(path));root=pdf.trailer['/Root']
    from collections import Counter
    roles=Counter()
    def walk_tags(node,depth=0):
        if depth>50:return
        try: node=node.get_object()
        except Exception: pass
        if isinstance(node,list):
            for item in node:walk_tags(item,depth+1)
        elif isinstance(node,dict):
            if '/S' in node:roles[str(node['/S'])]+=1
            if '/K' in node:walk_tags(node['/K'],depth+1)
    if '/StructTreeRoot' in root:walk_tags(root['/StructTreeRoot'])
    return {'pages':len(doc),'pdf_bytes':path.stat().st_size,'all_expected_markers_present':all(x in text for x in EXPECTED),
            'missing_markers':[x for x in EXPECTED if x not in text],'link_annotations':sum(len(p.get_links()) for p in doc),
            'pdf_bookmark_entries':len(doc.get_toc()),'pdf_struct_tree_present':'/StructTreeRoot' in root,
            'pdf_markinfo':str(root.get('/MarkInfo','none')),'pdf_roles':dict(roles),'outside_page_words':len(outliers),'per_page_word_count':page_words}

result={'run_date_utc':datetime.now(timezone.utc).isoformat(),'tool_versions':{'libreoffice':subprocess.run([LO,'--version'],capture_output=True,text=True).stdout.strip(),'pymupdf':fitz.VersionBind},'fixture':'Synthetic only; 25 table rows, citation and bilingual glyph markers; three DOCX strategies (naive, structured, structured with table-spacing and hyperlink repair).'}
for mode in ['naive','structured','structured_repaired']:
    docx=build(mode);result[mode]={'docx_sha256':hashlib.sha256(docx.read_bytes()).hexdigest(),'docx':inspect_docx(docx)}
    for tagged in [False,True]:
        pdf,stdout=convert(docx,tagged);result[mode]['tagged_pdf' if tagged else 'default_pdf']=inspect_pdf(pdf)
log=OUT/'run_log.json';log.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2,ensure_ascii=False))
