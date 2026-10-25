from pathlib import Path
import json
from datetime import datetime, timezone
from docx import Document
from pptx import Presentation
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from PIL import Image, ImageDraw
import fitz
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent / 'r06d_fixture_generated'
ROOT.mkdir(exist_ok=True)

FACTS = {
    'pdf_demo_required': 'PROTOTYPE_DEMO_REQUIRED',
    'pdf_repo_link': 'REPOSITORY_LINK_REQUIRED',
    'docx_apa7': 'APA_7_REQUIRED',
    'docx_sources6': 'MIN_6_SCHOLARLY_SOURCES',
    'docx_ai_declaration': 'AI_DECLARATION_APPENDIX_REQUIRED',
    'pptx_presentation8': 'PRESENTATION_8_MINUTES',
    'pptx_qa5': 'QA_5_MINUTES',
    'pptx_all_members': 'EVERY_MEMBER_ANSWERS',
    'form_turnitin': 'TURNITIN_RECEIPT_REQUIRED',
    'form_filename': 'FILENAME_LASTNAME_PROJECT_PDF',
    'scan_supervisor': 'SIGNED_SUPERVISOR_APPROVAL_REQUIRED',
    'scan_appendix_photo': 'APPENDIX_B_PHOTO_REQUIRED',
    'version_current': 'VIDEO_DURATION_15_MINUTES',
    'version_old': 'VIDEO_DURATION_10_MINUTES',
}

# 1) digital PDF
p = ROOT/'project_brief.pdf'
c = canvas.Canvas(str(p), pagesize=letter)
c.drawString(72, 720, 'Project brief')
c.drawString(72, 690, FACTS['pdf_demo_required'])
c.drawString(72, 670, FACTS['pdf_repo_link'])
c.save()

# 2) DOCX with rubric requirements only in a table
p = ROOT/'rubric.docx'
d = Document(); d.add_heading('Rubric', 1)
t = d.add_table(rows=4, cols=2)
rows = [('Criterion','Requirement'), ('Citation style', FACTS['docx_apa7']), ('Sources', FACTS['docx_sources6']), ('Disclosure', FACTS['docx_ai_declaration'])]
for r,(a,b) in zip(t.rows, rows): r.cells[0].text=a; r.cells[1].text=b
d.save(p)

# 3) PPTX with two critical facts in speaker notes
p = ROOT/'presentation_rules.pptx'
prs=Presentation(); s=prs.slides.add_slide(prs.slide_layouts[1]); s.shapes.title.text='Presentation rules'; s.placeholders[1].text=FACTS['pptx_presentation8']
ns=s.notes_slide; ns.notes_text_frame.text = FACTS['pptx_qa5'] + '\n' + FACTS['pptx_all_members']
prs.save(p)

# 4) External-form-like HTML: requirements in form control attributes/options, not visible text nodes
p = ROOT/'external_form.html'
p.write_text('''<!doctype html><html><body><h1>Submission form</h1>
<label for="evidence">Evidence</label><input id="evidence" name="evidence" placeholder="TURNITIN_RECEIPT_REQUIRED">
<label for="name">File naming</label><input id="name" name="filename" value="FILENAME_LASTNAME_PROJECT_PDF" type="hidden">
<select name="policy" style="display:none"><option selected>FORM_POLICY_CURRENT</option></select>
</body></html>''', encoding='utf-8')

# 5) scanned/image-only PDF
img = Image.new('RGB',(1200,700),'white'); dr=ImageDraw.Draw(img)
dr.text((50,120), FACTS['scan_supervisor'], fill='black')
dr.text((50,220), FACTS['scan_appendix_photo'], fill='black')
p = ROOT/'scanned_appendix.pdf'; img.save(p, 'PDF', resolution=150)

# 6) old/current versions of the same logical guide
for fn, token in [('guide_v1.pdf', FACTS['version_old']), ('guide_v2.pdf', FACTS['version_current'])]:
    p=ROOT/fn; c=canvas.Canvas(str(p), pagesize=letter); c.drawString(72,720,'Video rule'); c.drawString(72,690,token); c.save()
manifest={
  'logical_sources':{
    'video_guide':[
      {'path':'guide_v1.pdf','modified_at':'2026-09-01T09:00:00Z'},
      {'path':'guide_v2.pdf','modified_at':'2026-10-20T09:00:00Z'}
    ]
  },
  'ground_truth_tokens': FACTS
}
(ROOT/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')


def pdf_text(path):
    doc=fitz.open(path); return '\n'.join(page.get_text() for page in doc)

def baseline_extract(path):
    ext=path.suffix.lower()
    if ext=='.pdf': return pdf_text(path)
    if ext=='.docx':
        d=Document(path); return '\n'.join(p.text for p in d.paragraphs)
    if ext=='.pptx':
        prs=Presentation(path); out=[]
        for s in prs.slides:
            for sh in s.shapes:
                if hasattr(sh,'text'): out.append(sh.text)
        return '\n'.join(out)
    if ext=='.html':
        return BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser').get_text(' ', strip=True)
    return ''

def aware_extract(path):
    ext=path.suffix.lower(); meta={'status':'parsed','warnings':[]}
    if ext=='.pdf':
        doc=fitz.open(path); text='\n'.join(page.get_text() for page in doc)
        image_count=sum(len(page.get_images(full=True)) for page in doc)
        if len(text.strip()) < 20 and image_count:
            meta['status']='blocked_needs_ocr'; meta['warnings'].append('image-only PDF: OCR/vision required')
        return text,meta
    if ext=='.docx':
        d=Document(path); out=[p.text for p in d.paragraphs]
        for table in d.tables:
            for row in table.rows: out.append(' | '.join(c.text for c in row.cells))
        return '\n'.join(out),meta
    if ext=='.pptx':
        prs=Presentation(path); out=[]
        for s in prs.slides:
            for sh in s.shapes:
                if hasattr(sh,'text'): out.append(sh.text)
            if s.has_notes_slide:
                out.append(s.notes_slide.notes_text_frame.text)
        return '\n'.join(out),meta
    if ext=='.html':
        soup=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser'); out=[soup.get_text(' ', strip=True)]
        for tag in soup.find_all(['input','option','textarea']):
            for attr in ('placeholder','value','aria-label'):
                if tag.get(attr): out.append(tag.get(attr))
            if tag.name=='option' and tag.has_attr('selected'): out.append(tag.get_text(' ', strip=True))
        return '\n'.join(out),meta
    return '',meta

paths=[ROOT/x for x in ['project_brief.pdf','rubric.docx','presentation_rules.pptx','external_form.html','scanned_appendix.pdf','guide_v1.pdf','guide_v2.pdf']]
baseline={p.name:baseline_extract(p) for p in paths}
aware={}; statuses={}
for p in paths:
    txt,meta=aware_extract(p); aware[p.name]=txt; statuses[p.name]=meta

# Evaluate token recall, excluding old version token from current requirement recall.
required_keys=[k for k in FACTS if k!='version_old']
def recall(bundle):
    joined='\n'.join(bundle.values()); hits={k:(FACTS[k] in joined) for k in required_keys}; return hits
base_hits=recall(baseline); aware_hits=recall(aware)

# Version resolution: baseline has both rules and no version semantics; aware manifest selects latest and records conflict.
versions=manifest['logical_sources']['video_guide']; latest=max(versions,key=lambda x:x['modified_at']); latest_text=aware[latest['path']]
all_version_tokens=[(v['path'], FACTS['version_old'] in aware[v['path']], FACTS['version_current'] in aware[v['path']]) for v in versions]
version_result={
  'latest_path':latest['path'],
  'latest_token_present':FACTS['version_current'] in latest_text,
  'conflict_detected': any(old for _,old,_ in all_version_tokens) and any(cur for _,_,cur in all_version_tokens),
  'baseline_unresolved_conflict': FACTS['version_old'] in '\n'.join(baseline.values()) and FACTS['version_current'] in '\n'.join(baseline.values())
}

# Silent-source miss: source contains at least one required fact but extractor gets none and emits no warning.
source_fact_keys={
 'project_brief.pdf':['pdf_demo_required','pdf_repo_link'],
 'rubric.docx':['docx_apa7','docx_sources6','docx_ai_declaration'],
 'presentation_rules.pptx':['pptx_presentation8','pptx_qa5','pptx_all_members'],
 'external_form.html':['form_turnitin','form_filename'],
 'scanned_appendix.pdf':['scan_supervisor','scan_appendix_photo'],
 'guide_v2.pdf':['version_current'],
}
def silent_misses(bundle, with_status=False):
    out=[]
    for fn,keys in source_fact_keys.items():
        got=any(FACTS[k] in bundle[fn] for k in keys)
        flagged=with_status and statuses[fn]['warnings']
        if not got and not flagged: out.append(fn)
    return out

result={
 'generated_at':datetime.now(timezone.utc).isoformat(),
 'required_fact_count':len(required_keys),
 'baseline_hit_count':sum(base_hits.values()),
 'aware_hit_count':sum(aware_hits.values()),
 'baseline_recall':round(sum(base_hits.values())/len(required_keys),3),
 'aware_recall_without_ocr':round(sum(aware_hits.values())/len(required_keys),3),
 'baseline_missing_facts':[k for k,v in base_hits.items() if not v],
 'aware_missing_facts':[k for k,v in aware_hits.items() if not v],
 'baseline_silent_source_misses':silent_misses(baseline,False),
 'aware_silent_source_misses':silent_misses(aware,True),
 'aware_blocked_sources':{fn:m for fn,m in statuses.items() if m['status']!='parsed'},
 'version_result':version_result,
 'notes':[
   'No OCR was run; image-only PDF is intentionally treated as blocked, not silently empty.',
   'Fixture is synthetic and anonymized; tokens are exact-match ground truth for extraction coverage, not a semantic QA benchmark.'
 ]
}
(ROOT/'execution_log.json').write_text(json.dumps(result, indent=2),encoding='utf-8')
print(json.dumps(result, indent=2))
