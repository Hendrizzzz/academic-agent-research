#!/usr/bin/env python3
"""NWB05 synthetic, read-only, zero-network fixture + parser regression probe.

Run: python NWB05_fixture_probe.py [output_dir]
Dependencies: pip install pymupdf python-docx Pillow pytesseract opencv-python reportlab
System tools: tesseract, ffmpeg. Does not access school accounts or models.
"""
import json, re, sys, subprocess, platform, importlib.metadata
from pathlib import Path
from collections import defaultdict

import fitz, cv2, pytesseract
from docx import Document
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from reportlab.pdfgen import canvas

OUT=Path(sys.argv[1] if len(sys.argv)>1 else "NWB05_fixture_output")
OUT.mkdir(parents=True, exist_ok=True)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FACTS={
 'digital.pdf': [('Due','2026-11-03'),('Submit','DOCX'),('Rubric','Evidence 40%'),('Constraint','cite two sources')],
 'scanned.pdf': [('Due','2026-11-06'),('Submit','PDF'),('Rubric','Method 30%')],
 'brief.docx': [('Due','2026-11-04'),('Submit','PDF'),('Rubric','Clarity 35%'),('Constraint','include two peers')],
 'clear.png': [('Due','2026-11-08'),('Submit','JPG'),('Rubric','Diagram 25%')],
 'skew.png': [('Due','2026-11-09'),('Rubric','Logic 20%')],
 'lecture.mp4': [('Due','2026-11-10'),('Rubric','Delivery 15%'),('Constraint','review with peer')],
 'revision.pdf': [('Due','2026-11-12'),('Submit','PDF')],
}
DECOYS={'revision.pdf':[('Due','2026-11-01')]}

def font(size): return ImageFont.truetype(FONT,size)
def page_img(lines, size=(1100,750), bg='white', fg='black'):
    im=Image.new('RGB',size,bg); d=ImageDraw.Draw(im)
    for i,t in enumerate(lines): d.text((60,70+i*100),t,font=font(43),fill=fg)
    return im

def add_lines_pdf(path, pages):
    c=canvas.Canvas(str(OUT/path),pagesize=(612,792))
    for lines in pages:
        for i,text in enumerate(lines): c.setFont('Helvetica',15); c.drawString(42,740-i*48,text)
        c.showPage()
    c.save()

# Synthetic media; all teachers, course names, dates and tasks are invented.
add_lines_pdf('digital.pdf',[['SYNTHETIC - research assignment','Due: 2026-11-03','Submit: DOCX','Rubric: Evidence 40%','Constraint: cite two sources']])
page_img(['SYNTHETIC SCANNED PAGE','Due: 2026-11-06','Submit: PDF','Rubric: Method 30%'],size=(1100,850)).save(OUT/'_scan.png',dpi=(200,200))
Image.open(OUT/'_scan.png').save(OUT/'scanned.pdf',resolution=200)
add_lines_pdf('revision.pdf', [['SYNTHETIC PROJECT - old plan','Due: 2026-11-01','Submit: PDF'],['SYNTHETIC CHANGE NOTICE','The previous date is superseded.','Due: 2026-11-12']])
doc=Document(); doc.add_heading('Synthetic group brief',0); doc.add_paragraph('Due: 2026-11-04')
table=doc.add_table(rows=0,cols=2); table.style='Table Grid'
for k,v in [('Submit','PDF'),('Rubric','Clarity 35%')]:
    cells=table.add_row().cells; cells[0].text=k; cells[1].text=v
doc.add_paragraph('Constraint: include two peers')
doc.save(OUT/'brief.docx')
page_img(['SYNTHETIC PHOTO','Due: 2026-11-08','Submit: JPG','Rubric: Diagram 25%']).save(OUT/'clear.png')
skew=page_img(['SYNTHETIC PHONE PHOTO','Due: 2026-11-09','Rubric: Logic 20%'],bg='#eeeeec',fg='#565656')
skew=skew.rotate(7,expand=False,fillcolor='#eeeeec'); skew.save(OUT/'skew.png')
frames=[page_img(['SYNTHETIC VIDEO','Due: 2026-11-10'],size=(960,540)),page_img(['SYNTHETIC VIDEO','Rubric: Delivery 15%'],size=(960,540))]
cv_frames=[cv2.cvtColor(__import__('numpy').array(im),cv2.COLOR_RGB2BGR) for im in frames]
writer=cv2.VideoWriter(str(OUT/'_silent.mp4'),cv2.VideoWriter_fourcc(*'mp4v'),2,(960,540))
assert writer.isOpened(),'OpenCV MP4 writer unavailable'
for _ in range(6): writer.write(cv_frames[0])
for _ in range(6): writer.write(cv_frames[1])
writer.release()
(OUT/'_captions.srt').write_text('1\n00:00:03,000 --> 00:00:05,900\nConstraint: review with peer\n',encoding='utf-8')
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(OUT/'_silent.mp4'),'-i',str(OUT/'_captions.srt'),'-map','0:v','-map','1:s','-c:v','copy','-c:s','mov_text',str(OUT/'lecture.mp4')]
subprocess.run(cmd,check=True)

def no_caption_video_text(path):
    cap=cv2.VideoCapture(str(path)); texts=[]; n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    for at in [0, max(0,n-2)]:
        cap.set(cv2.CAP_PROP_POS_FRAMES,at); ok,fr=cap.read()
        if ok:
            rgb=cv2.cvtColor(fr,cv2.COLOR_BGR2RGB)
            texts.append(pytesseract.image_to_string(Image.fromarray(rgb),config='--psm 6'))
    cap.release(); return '\n'.join(texts)

def subtitles(path):
    run=subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(path),'-map','0:s:0','-f','srt','-'],capture_output=True,text=True,check=False)
    return '\n'.join(line for line in run.stdout.splitlines() if not re.match(r'^\s*(?:\d+|\d\d:\d\d:\d\d[,\.]\d+\s*-->)\s*$',line) and '-->' not in line)

def extraction(source, mode):
    p=OUT/source
    if p.suffix=='.pdf':
        with fitz.open(p) as pdf:
            segments=[]
            for page in pdf:
                text=page.get_text('text',sort=True)
                if mode=='routed' and not text.strip():
                    pix=page.get_pixmap(matrix=fitz.Matrix(300/72,300/72))
                    from io import BytesIO
                    text=pytesseract.image_to_string(Image.open(BytesIO(pix.tobytes('png'))),config='--psm 6')
                segments.append(text)
            return '\n'.join(segments)
    if p.suffix=='.docx':
        d=Document(p)
        if mode=='naive': return '\n'.join(x.text for x in d.paragraphs)
        chunks=[]
        for item in d.iter_inner_content():
            if hasattr(item,'rows'):
                for row in item.rows:
                    cells=[cell.text.strip() for cell in row.cells]
                    if len(cells)>=2: chunks.append(cells[0]+': '+cells[1])
            else: chunks.append(item.text)
        return '\n'.join(chunks)
    if p.suffix=='.png':
        return '' if mode=='naive' else pytesseract.image_to_string(Image.open(p),config='--psm 6')
    if p.suffix=='.mp4':
        return '' if mode=='naive' else no_caption_video_text(p)+'\n'+subtitles(p)
    raise AssertionError(source)

FIELD_RE=re.compile(r'(?i)\b(Due|Submit|Rubric|Constraint)\s*:\s*([^\r\n]+)')
def norm(v): return ' '.join(re.findall(r'[a-z0-9]+',str(v).lower()))
def candidates(raw):
    return sorted(set((m.group(1).title(), norm(m.group(2))) for m in FIELD_RE.finditer(raw)))

def run(mode):
    global_tp=global_fp=global_fn=0; per=[]; conflicts=[]
    for source, pairs in FACTS.items():
        got=set(candidates(extraction(source,mode)))
        gold=set((k,norm(v)) for k,v in pairs)
        tp=len(got & gold); fp=len(got-gold); fn=len(gold-got)
        global_tp+=tp; global_fp+=fp; global_fn+=fn
        per.append(dict(source=source,expected=len(gold),extracted=len(got),tp=tp,fp=fp,fn=fn,found=sorted([list(x) for x in got]),missing=sorted([list(x) for x in gold-got])))
        if source=='revision.pdf':
            due=[v for k,v in got if k=='Due']
            conflicts.append(dict(source=source,observed_due_values=due,conflict=len(due)>1,earliest_candidate_due=min(due) if due else None))
    return dict(tp=global_tp,fp=global_fp,fn=global_fn,precision=round(global_tp/(global_tp+global_fp),4) if global_tp+global_fp else None,recall=round(global_tp/(global_tp+global_fn),4) if global_tp+global_fn else None,per_source=per,conflict=conflicts)

version={}
for dep in ['pymupdf','python-docx','Pillow','pytesseract','opencv-python','reportlab']:
    try: version[dep]=importlib.metadata.version(dep)
    except importlib.metadata.PackageNotFoundError: version[dep]='unknown'
for cmd,name in [(['tesseract','--version'],'tesseract'),(['ffmpeg','-version'],'ffmpeg')]:
    p=subprocess.run(cmd,capture_output=True,text=True,check=False);version[name]=(p.stdout or p.stderr).splitlines()[0]
metrics=dict(benchmark='NWB05 synthetic unit fixtures (not a population estimate)',date='2026-10-25',platform=platform.platform(),versions=version,ground_truth={k:[{'key':kk,'value':v} for kk,v in vs] for k,vs in FACTS.items()},decoys={k:[{'key':kk,'value':v} for kk,v in vs] for k,vs in DECOYS.items()},naive=run('naive'),routed=run('routed'),video_audio_evaluated=False,manual_semantic_adjudication=False)
(OUT/'NWB05_metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
(OUT/'NWB05_ground_truth.json').write_text(json.dumps({'positive':metrics['ground_truth'],'decoys':metrics['decoys']},indent=2)+'\n')
print(json.dumps({k:{kk:metrics[k][kk] for kk in ['tp','fp','fn','precision','recall']} for k in ['naive','routed']},indent=2))
for row in metrics['routed']['per_source']:
    print(row['source'], 'TP',row['tp'],'FP',row['fp'],'FN',row['fn'],'missing',row['missing'],'found',row['found'])