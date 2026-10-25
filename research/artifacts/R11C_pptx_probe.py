#!/usr/bin/env python3
"""R11C reproducible synthetic native-vs-flattened PPTX probe. No student data.
Requires python-pptx, Pillow, LibreOffice, pdftoppm; never uploads files.
"""
from pathlib import Path
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
import subprocess, json, zipfile, re, sys

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('R11C_test')
OUT.mkdir(parents=True, exist_ok=True)
icon = OUT / 'synthetic-icon.png'
im = Image.new('RGB', (200, 200), '#DAE9F8'); d = ImageDraw.Draw(im)
d.ellipse((32, 32, 168, 168), fill='#0C4A6E'); d.line([(75, 100), (94, 119), (130, 77)], fill='#F8FAFC', width=12); im.save(icon)

prs = Presentation(); prs.slide_width = Inches(13.33); prs.slide_height= Inches(7.5)
blank = prs.slide_layouts[6]
def text(s, value, x,y,w,h, size=22, color=(22,42,62)):
    sh=s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    sh.text_frame.text=value; sh.text_frame.word_wrap=True
    for p in sh.text_frame.paragraphs:
        for r in p.runs: r.font.size=Pt(size);r.font.color.rgb=RGBColor(*color)
    return sh

def notes(s, message): s.notes_slide.notes_text_frame.text = message

def title(s, heading, subtitle):
    text(s, heading, .7,.5,12,1,36)
    text(s, subtitle, .7,1.52,11,.6,17,(60,85,100))

s=prs.slides.add_slide(blank); title(s,'Field Study: Accessible Slides','Synthetic practice deck · native PowerPoint objects')
text(s, 'Goal: explain a three-step workflow clearly',1,2.7,11,1,28)
text(s, 'Editable text • reusable notes • separate graphic',1,4.1,11,1,21)
notes(s,'Introduce the synthetic task. Do not treat any figures as real student data.')
s=prs.slides.add_slide(blank); title(s,'Workflow','Three individually editable step cards')
for j,(heading,details) in enumerate([('1 · Discover','Read requirements'),('2 · Build','Draft native shapes'),('3 · Verify','Inspect render and notes')]):
    x=.7+4.15*j
    box=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(2.5), Inches(3.7), Inches(2.25))
    box.fill.solid(); box.fill.fore_color.rgb=RGBColor(216,234,248);box.line.color.rgb=RGBColor(216,234,248)
    text(s,heading,x+.2,2.84,3.35,.7,24)
    text(s,details,x+.2,3.72,3.35,.6,16)
notes(s,'Each card remains a separate native rectangle plus text boxes.')
s=prs.slides.add_slide(blank); title(s,'Editability & accessibility','Synthetic values; icon is illustrative, not source evidence')
data=CategoryChartData(); data.categories=['Baseline','Revised'];data.add_series('Dummy count',[8,12])
s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(.75),Inches(2.2),Inches(7),Inches(4),data)
p=s.shapes.add_picture(str(icon),Inches(9.3),Inches(2.6),height=Inches(2.1))
p._element._nvXxPr.cNvPr.set('descr','Checkmark icon: synthetic workflow is verified')
text(s,'Native editable chart',1.6,6.35,6,.5,15)
notes(s,'Explain that the numbers are invented; the chart and picture are distinct objects.')

native=OUT/'native.pptx'; prs.save(native)

def inspect(path):
    p=Presentation(path); slides=[]
    for ix,s in enumerate(p.slides,1):
        diag={'slide':ix,'text_shapes':sum(bool(z.has_text_frame and z.text.strip()) for z in s.shapes),
              'charts':sum(z.has_chart for z in s.shapes),
              'pictures':sum(z.shape_type==13 for z in s.shapes),
              'notes': bool(s.has_notes_slide and s.notes_slide.notes_text_frame and s.notes_slide.notes_text_frame.text.strip()),
              'meaningful_alt_pictures':sum(bool((z._element._nvXxPr.cNvPr.get('descr') or '').strip() and not re.search(r'\.(png|jpe?g|svg)$',z._element._nvXxPr.cNvPr.get('descr'),re.I)) for z in s.shapes if z.shape_type==13),
              'geometry_outside':sum(z.left<0 or z.top<0 or z.left+z.width>p.slide_width or z.top+z.height>p.slide_height for z in s.shapes)}
        slides.append(diag)
    with zipfile.ZipFile(path) as z:
        invalid=z.testzip()
        xml=''.join(z.read(n).decode('utf8','replace') for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n))
    return {'filename':path.name,'slides':slides,'openxml_zip_ok':invalid is None,'text_xml_nodes':xml.count('<a:t>')}

# LibreOffice is a compatibility smoke-test, NOT Microsoft PowerPoint verification.
cmd=['libreoffice','-env:UserInstallation=file:///tmp/lo_r11c_synth','--headless','--convert-to','pdf','--outdir',str(OUT),str(native)]
p=subprocess.run(cmd, capture_output=True, text=True, timeout=50)
if p.returncode: raise RuntimeError(f'LibreOffice failed: {p.stderr}')
pdf=OUT/'native.pdf'
subprocess.run(['pdftoppm','-f','1','-l','3','-png','-r','110',str(pdf),str(OUT/'render')],check=True,stdout=subprocess.DEVNULL)
frames=sorted(OUT.glob('render-*.png'))
assert len(frames)==3, len(frames)
flatten=Presentation();flatten.slide_width=prs.slide_width;flatten.slide_height=prs.slide_height
for frame in frames:
    s=flatten.slides.add_slide(flatten.slide_layouts[6]);s.shapes.add_picture(str(frame),0,0,width=flatten.slide_width,height=flatten.slide_height)
    s.notes_slide.notes_text_frame.text='Synthetic flattened-view counterpart; visible objects are not text-editable.'
flat=OUT/'flattened.pptx';flatten.save(flat)

# Intentional geometry fault: automated QA must find this.
fault=Presentation(str(native));text(fault.slides[0],'INTENTIONAL OVERFLOW',12.5,7.1,2,1)
fault_path=OUT/'overflow_fixture.pptx';fault.save(fault_path)

# Actual edit and reopen.
edit=Presentation(str(native)); original=edit.slides[0].shapes[0].text
edit.slides[0].shapes[0].text=original.replace('Field Study','Revised Study')
edit_path=OUT/'native_edited.pptx';edit.save(edit_path)
edit_verified='Revised Study' in Presentation(str(edit_path)).slides[0].shapes[0].text
res={'environment':{'python_pptx':__import__('pptx').__version__,'render_engine':'LibreOffice headless','fixture':'synthetic; no student information'},
     'native':inspect(native),'flattened':inspect(flat),'overflow_fixture':inspect(fault_path)}
res['assertions']={
 'native_text_mutation_roundtrip':edit_verified,
 'native_all_slides_have_text':all(x['text_shapes']>0 for x in res['native']['slides']),
 'native_notes':all(x['notes'] for x in res['native']['slides']),
 'native_editable_chart':sum(x['charts'] for x in res['native']['slides'])==1,
 'native_alt_text_on_demo_icon':sum(x['meaningful_alt_pictures'] for x in res['native']['slides'])==1,
 'flattened_no_meaningful_alt':sum(x['meaningful_alt_pictures'] for x in res['flattened']['slides'])==0,
 'flattened_has_zero_text_shapes':all(x['text_shapes']==0 for x in res['flattened']['slides']),
 'flattened_notes_present':all(x['notes'] for x in res['flattened']['slides']),
 'native_in_bounds':all(x['geometry_outside']==0 for x in res['native']['slides']),
 'fault_detected':res['overflow_fixture']['slides'][0]['geometry_outside']>0,
 'all_pptx_valid_zip':all(res[k]['openxml_zip_ok'] for k in ['native','flattened','overflow_fixture'])}
(OUT/'qa.json').write_text(json.dumps(res,indent=2))
print(json.dumps(res,indent=2))
assert all(res['assertions'].values()), 'A required assertion failed.'
