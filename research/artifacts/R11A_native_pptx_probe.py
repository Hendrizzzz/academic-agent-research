"""R11A synthetic editable-PPTX probe. python-pptx==1.0.2 and Pillow.
No real student data; creates editable, flattened, and deliberately defective decks.
Run: python R11A_native_pptx_probe.py [output-directory]
"""
from pathlib import Path
import json,sys,zipfile
from collections import Counter
from PIL import Image,ImageDraw
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE_TYPE,MSO_SHAPE

OUT=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/r11a')
OUT.mkdir(parents=True,exist_ok=True)
W,H=13.333,7.5

im=Image.new('RGB',(620,320),'white')
d=ImageDraw.Draw(im)
d.rectangle([80,30,175,280],fill='#437A9D')
d.rectangle([235,95,330,280],fill='#D59B3F')
d.rectangle([390,170,485,280],fill='#4A8E65')
image_file=OUT/'synthetic-bars.png'
im.save(image_file)

prs=Presentation()
prs.slide_width=Inches(W);prs.slide_height=Inches(H)
blank=prs.slide_layouts[6]
s=prs.slides.add_slide(blank)
t=s.shapes.add_textbox(Inches(.8),Inches(.55),Inches(11.7),Inches(.8))
t.name='Title: Results';t.text='Results: testable claims'
t.text_frame.paragraphs[0].font.size=Pt(34)
b=s.shapes.add_textbox(Inches(.9),Inches(1.7),Inches(6.3),Inches(3))
b.name='Body: Three checks'
b.text='Native text survives editing.\nThe notes belong to this slide.\nA picture needs meaningful alt text.'
for p in b.text_frame.paragraphs:p.font.size=Pt(22)
pic=s.shapes.add_picture(str(image_file),Inches(8),Inches(1.8),width=Inches(4.1))
pic.name='Illustration: Three bars'
pic._element._nvXxPr.cNvPr.set('descr','Three descending bars showing a mock trend; invented demonstration data.')
s.notes_slide.notes_text_frame.text='Presenter note: explain this is synthetic, not schoolwork.'

s2=prs.slides.add_slide(blank)
t=s2.shapes.add_textbox(Inches(.8),Inches(.55),Inches(11.7),Inches(.8))
t.name='Title: Next steps';t.text='Next steps: verify the output'
for x,color,name in [(1.0,RGBColor(37,84,118),'Inspect'),(4.7,RGBColor(174,104,27),'Render'),(8.4,RGBColor(32,130,88),'Review')]:
 shape=s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(x),Inches(2.2),Inches(3.3),Inches(1.6))
 shape.fill.solid();shape.fill.fore_color.rgb=color
 tf=shape.text_frame;tf.text=name;tf.paragraphs[0].font.size=Pt(26)
s2.notes_slide.notes_text_frame.text='Presenter note: a structural pass does not prove readable presentation.'
prs.save(OUT/'native.pptx')

# Negative control: a .pptx with one full-slide raster and zero native editable text.
flat=Presentation();flat.slide_width=Inches(W);flat.slide_height=Inches(H)
canvas=Image.new('RGB',(1280,720),'#ffffff')
fd=ImageDraw.Draw(canvas)
fd.text((70,70),'Results: testable claims',fill='#0a0a0a')
fd.rectangle((750,180,1200,550),fill='#437a9d')
canvas.save(OUT/'flattened.png')
slide=flat.slides.add_slide(flat.slide_layouts[6])
slide.shapes.add_picture(str(OUT/'flattened.png'),0,0,width=flat.slide_width,height=flat.slide_height)
flat.save(OUT/'flattened.pptx')

# Defective control: off-canvas element and misleading filename-only alt text.
bad=Presentation();bad.slide_width=Inches(W);bad.slide_height=Inches(H)
z=bad.slides.add_slide(bad.slide_layouts[6])
over=z.shapes.add_textbox(Inches(12.9),Inches(2),Inches(3),Inches(1))
over.text='Out of bounds'
z.shapes.add_picture(str(image_file),Inches(1),Inches(2),width=Inches(2))
bad.save(OUT/'defective.pptx')

def inspect(filename):
 p=Presentation(filename);counts=Counter()
 out_of_bounds=[];missing_alt=[];empty_title=[]
 for idx,sl in enumerate(p.slides,1):
  title_candidates=[]
  for shape in sl.shapes:
   if shape.has_text_frame and shape.text.strip():counts['native_text_shapes']+=1
   if shape.shape_type==MSO_SHAPE_TYPE.PICTURE:
    counts['pictures']+=1
    descr=shape._element._nvXxPr.cNvPr.get('descr','')
    if not descr.strip() or descr.strip().lower()==image_file.name.lower():
     missing_alt.append([idx,shape.name])
   if shape.name.startswith('Title:') and shape.has_text_frame and shape.text.strip():
    title_candidates.append(shape.text.strip())
   if shape.left<0 or shape.top<0 or shape.left+shape.width>p.slide_width+10 or shape.top+shape.height>p.slide_height+10:
    out_of_bounds.append([idx,shape.name])
  if not title_candidates:empty_title.append(idx)
  if sl.has_notes_slide and sl.notes_slide.notes_text_frame and sl.notes_slide.notes_text_frame.text.strip():
   counts['slides_with_notes']+=1
 with zipfile.ZipFile(filename) as z:
  crc_error=z.testzip()
  counts['slide_xml_files']=sum(n.startswith('ppt/slides/slide') and n.endswith('.xml') for n in z.namelist())
 return {'file':Path(filename).name,'slide_count':len(p.slides),'counts':dict(counts),'off_canvas':out_of_bounds,'missing_picture_alt':missing_alt,'missing_named_title':empty_title,'zip_crc_ok':crc_error is None}

results={x:inspect(OUT/f'{x}.pptx') for x in ('native','flattened','defective')}
assert results['native']['counts']['native_text_shapes']>=5
assert results['native']['counts']['slides_with_notes']==2
assert not results['native']['off_canvas'] and not results['native']['missing_picture_alt']
assert results['flattened']['counts'].get('native_text_shapes',0)==0
assert results['defective']['off_canvas'] and results['defective']['missing_picture_alt']
(OUT/'results.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
