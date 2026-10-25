#!/usr/bin/env python3
"""R11D synthetic slide quality / editability probe. No LMS, network, or private data."""
from pathlib import Path
import json, subprocess, hashlib, re, sys
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'output'
OUT.mkdir(parents=True,exist_ok=True)
DARK = RGBColor(17,37,59)
BLUE = RGBColor(32,83,143)
TEAL = RGBColor(0,111,105)
WHITE = RGBColor(255,255,255)
INK = RGBColor(30,49,64)
FONT = 'DejaVu Sans'
fixture = {
  'scope':'Synthetic teaching scenario; no student/school identifiers or private content.',
  'scenario':'Fictional Course Q group cybersecurity case study',
  'source_versions':[{'channel':'assignment PDF','instruction':'10–15-minute presentation plus Q&A','status':'earlier'},
                     {'channel':'later Stream announcement','instruction':'8-minute case, 8-minute Q&A, 4-minute transition','status':'later; conflict needs explicit reconciliation'}],
  'academic_rules':['compare two ethical frameworks','cite two credible sources','slides editable where requested','one designated uploader; others acknowledge, do not duplicate upload'],
  'figures':['Synthetic self-authored icon; no downloaded images or licensed assets'],
  'expected_slide_titles':['Case framing','Tradeoffs: two perspectives','Sources and speaking plan'],
  'speaker_note_markers':['do not invent citations','ask group speaker to validate','do not answer live Q&A for student'],
  'qa_thresholds':{'min_slide_titles':3,'expected_native_chart_count':1,'require_notes_all':True,'require_alt_all_images':True,'expected_text_boxes_min':5,'screening_contrast_min':4.5}
}
(ROOT/'fixture.json').write_text(json.dumps(fixture,indent=2)+'\n')

def textbox(slide,text,x,y,w,h,size=19,bold=False,color=INK):
    sh=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=sh.text_frame;tf.word_wrap=True;tf.margin_left=Inches(.07);tf.margin_top=Inches(.04)
    p=tf.paragraphs[0];p.text=text;p.font.name=FONT;p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=color
    return sh

def base_slide(prs,title,idx):
    s=prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid();s.background.fill.fore_color.rgb=WHITE
    band=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,0,0,prs.slide_width,Inches(.86))
    band.fill.solid();band.fill.fore_color.rgb=DARK;band.line.fill.background()
    textbox(s,title,.50,.10,10.8,.55,26,True,WHITE)
    textbox(s,f'SYNTHETIC TEST FIXTURE   •   {idx}/3',.55,7.03,6.6,.24,10,False,BLUE)
    return s

def make_icon(path):
    img=Image.new('RGBA',(300,300),(255,255,255,0));d=ImageDraw.Draw(img)
    d.polygon([(150,15),(273,68),(251,212),(150,284),(49,212),(27,68)],fill=(0,111,105,255))
    d.line([(85,150),(131,201),(221,94)],fill=(255,255,255,255),width=22,joint='curve')
    img.save(path)

def build_native(path,broken=False):
    prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
    s=base_slide(prs,'Case framing',1)
    textbox(s,'Fictional incident: a vendor exposed anonymous test telemetry.',.6,1.25,8.7,.70,22,True)
    textbox(s,'Decision: disclose immediately, investigate first, or phase notification?',.6,2.08,10.8,.78,20)
    textbox(s,'Earlier guide: 10–15 min talk + Q&A',.65,3.12,6.6,.6,20,color=BLUE)
    textbox(s,'Later post: 8 min case + 8 min Q&A + 4 min transition',.65,3.8,11.7,.7,19,color=TEAL)
    textbox(s,'Status: timing conflict — confirm with teacher; never silently choose.',.65,5.22,11.8,.85,17,True)
    if not broken:s.notes_slide.notes_text_frame.text='Source versioning: do not invent citations. Confirm the newer speaking slot with the instructor.'
    s=base_slide(prs,'Tradeoffs: two perspectives',2)
    textbox(s,'Consequences lens',.58,1.24,5,.52,20,True)
    textbox(s,'Reduce likely harm; early warning may help affected parties.',.60,1.78,5.70,1.22,17)
    textbox(s,'Duties lens',7.03,1.24,4.6,.52,20,True)
    textbox(s,'Respect consent, transparent notice and stakeholder rights.',7.03,1.78,5.65,1.10,17)
    icon=OUT/'self_authored_shield.png'
    p=s.shapes.add_picture(str(icon),Inches(.68),Inches(3.25),width=Inches(1.70))
    if not broken:
        p._element.xpath('.//p:cNvPr')[0].set('descr','Teal shield with white checkmark; decorative confirmation icon.')
    data=CategoryChartData();data.categories=['Evidence','Stakeholders','Judgment'];data.add_series('Synthetic rubric weight',[30,35,35])
    chart=s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED,Inches(4.13),Inches(3.26),Inches(7.48),Inches(2.73),data).chart
    chart.has_legend=False;chart.has_title=False
    chart.value_axis.minimum_scale=26 if broken else 0
    textbox(s,'Illustrative rubric weights; NOT teacher-provided',4.1,6.12,7.7,.35,13,color=BLUE)
    if not broken:s.notes_slide.notes_text_frame.text='These weights are fictional, not marks. Ask group speaker to validate the sources and reasoning.'
    s=base_slide(prs,'Sources and speaking plan',3)
    textbox(s,'Source register (placeholders, not research citations):',.65,1.25,10.9,.55,19,True)
    textbox(s,'[S1] Original PDF requirements — access and version to verify',.65,1.98,11.8,.59,18)
    textbox(s,'[S2] Later announcement — date, authority and timing to verify',.65,2.67,11.8,.59,18)
    textbox(s,'Q&A ownership: presenter rehearses; assistant supplies questions, not live answers.',.65,3.65,11.83,1.0,17)
    textbox(s,'Upload: designated group owner only; require destination receipt.',.65,5.06,11.8,.72,19,True,TEAL)
    if broken:
        textbox(s,'INTENTIONALLY OFF-CANVAS',12.6,6.2,3,.7,15)
        textbox(s,'LOW CONTRAST INJECTION',.65,6.2,7.2,.5,15,False,RGBColor(230,230,230))
    else:s.notes_slide.notes_text_frame.text='Do not answer live Q&A for the student. Confirm one uploader and a remote receipt.'
    prs.save(path)

def flatten(native,target):
    native_pdf=OUT/(native.stem+'.pdf')
    cmd=['libreoffice','-env:UserInstallation=file:///tmp/lo_r11d_probe','--headless','--convert-to','pdf','--outdir',str(OUT),str(native)]
    proc=subprocess.run(cmd,check=True,capture_output=True,text=True,timeout=70)
    if not native_pdf.exists():raise RuntimeError(f'No PDF {proc.stdout} {proc.stderr}')
    subprocess.run(['pdftoppm','-f','1','-l','3','-scale-to-x','1600','-scale-to-y','-1','-png','-r','120',str(native_pdf),str(OUT/'frame')],check=True,capture_output=True,timeout=50)
    frames=sorted(OUT.glob('frame-*.png'))
    prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
    for f in frames:
        sl=prs.slides.add_slide(prs.slide_layouts[6]);sl.shapes.add_picture(str(f),0,0,width=prs.slide_width,height=prs.slide_height)
    prs.save(target)
    return frames,proc.stdout.strip()

def read_details(path):
    p=Presentation(path);n_text=n_shapes=n_chart=n_pic=n_alt=n_bounds=n_notes=0
    filename_alt=0;chart_axis_truncated=0;low_contrast=[]
    empty_notes=[];slide_titles=[];overhang=[]
    for i,sl in enumerate(p.slides,1):
        ts=[str(sh.text) for sh in sl.shapes if sh.has_text_frame and sh.text.strip()]
        slide_titles.append(ts[0][:100] if ts else '(none)')
        for sh in sl.shapes:
            n_shapes+=1
            if sh.has_text_frame and sh.text.strip():n_text+=1
            if sh.has_chart:
                n_chart+=1
                if (sh.chart.value_axis.minimum_scale or 0)>0:chart_axis_truncated+=1
            if sh.shape_type==13:
                n_pic+=1
                if sh._element.xpath('.//p:cNvPr'):
                    desc=sh._element.xpath('.//p:cNvPr')[0].get('descr','').strip()
                    if desc.lower().endswith(('.png','.jpg','.jpeg','.gif','.svg','.webp')) and '/' not in desc and ' ' not in desc:filename_alt+=1
                    elif len(desc)>12:n_alt+=1
            if sh.has_text_frame and sh.text.strip() and sh.top>=Inches(.86):
                for para in sh.text_frame.paragraphs:
                    for run in para.runs:
                        fc=run.font.color if (run.font.color and run.font.color.type is not None) else para.font.color
                        if fc and fc.type is not None:
                            try:
                                rgb=fc.rgb
                                if rgb:
                                    def linear(v):
                                        z=v/255;return z/12.92 if z<=.04045 else ((z+.055)/1.055)**2.4
                                    l=.2126*linear(rgb[0])+.7152*linear(rgb[1])+.0722*linear(rgb[2])
                                    contrast=1.05/(l+.05)
                                    if contrast<3.0 if (run.font.size and run.font.size.pt>=18) else contrast<4.5:
                                        low_contrast.append({'slide':i,'text':run.text[:35],'ratio':round(contrast,2)})
                            except (ValueError,TypeError):pass
            if sh.left<0 or sh.top<0 or sh.left+sh.width>p.slide_width+5000 or sh.top+sh.height>p.slide_height+5000:
                n_bounds+=1;overhang.append({'slide':i,'name':sh.name})
        if sl.has_notes_slide and sl.notes_slide.notes_text_frame:
            n_notes_increment=1 if sl.notes_slide.notes_text_frame.text.strip() else 0
        else:n_notes_increment=0
        n_notes+=n_notes_increment
        if not n_notes_increment:empty_notes.append(i)
    return {'slides':len(p.slides),'text_shapes':n_text,'total_shapes':n_shapes,'native_charts':n_chart,'images':n_pic,'images_with_meaningful_alt':n_alt,'images_with_filename_as_alt':filename_alt,'charts_with_nonzero_y_minimum':chart_axis_truncated,'low_contrast_candidates':low_contrast,'notes_slides_with_text':n_notes,'missing_notes_slides':empty_notes,'objects_outside_slide':n_bounds,'overhang':overhang,'titles':slide_titles,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size}

def run():
    icon=OUT/'self_authored_shield.png';make_icon(icon)
    native=OUT/'native_editable.pptx';broken=OUT/'intentional_failures.pptx';flat=OUT/'flattened_control.pptx'
    build_native(native);build_native(broken,True)
    frames,lo_log=flatten(native,flat)
    v={'native':read_details(native),'flattened':read_details(flat),'deliberately_broken':read_details(broken)}
    results={'investigated_at':'2026-10-25','environment':{'python':sys.version.split()[0],'python_pptx':__import__('pptx').__version__,'libreoffice':subprocess.run(['libreoffice','--version'],capture_output=True,text=True).stdout.strip(),'render_backend':'LibreOffice headless -> PDF -> pdftoppm PNG; NOT Microsoft PowerPoint or Google Slides'},'input':'fixture.json','variants':v,'lo_render_log':lo_log,'raster_frames':len(frames),'screening_scope':'OpenXML structural checks; not screen-reader test, PowerPoint/Slides edit-save parity or human quality review.','unexpected_findings':['python-pptx defaults image description to filename: nonempty descr is false positive','Automatic chart axis started at 26; good native version sets zero']}
    a={'native_three_slides':v['native']['slides']==3,'native_has_editable_text':v['native']['text_shapes']>=5,'native_chart_is_native':v['native']['native_charts']==1,'native_notes_all':v['native']['notes_slides_with_text']==3,'native_image_alt':v['native']['images_with_meaningful_alt']==1,'flat_zero_editable_text':v['flattened']['text_shapes']==0,'flat_zero_notes':v['flattened']['notes_slides_with_text']==0,'broken_missing_notes_detected':v['deliberately_broken']['notes_slides_with_text']==0,'broken_missing_image_alt_detected':v['deliberately_broken']['images_with_meaningful_alt']==0,'broken_axis_baseline_detected':v['deliberately_broken']['charts_with_nonzero_y_minimum']==1,'native_zero_axis_baseline':v['native']['charts_with_nonzero_y_minimum']==0,'broken_low_contrast_detected':len(v['deliberately_broken']['low_contrast_candidates'])>=1,'broken_offcanvas_detected':v['deliberately_broken']['objects_outside_slide']>=1}
    results['assertions']=a;results['pass_count']=sum(a.values());results['assertion_count']=len(a)
    (ROOT/'execution_log.json').write_text(json.dumps(results,indent=2)+'\n')
    print(json.dumps(results,indent=2))
    assert all(a.values()),'Some smoke assertions failed'

if __name__=='__main__':run()
