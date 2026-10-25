#!/usr/bin/env python3
"""Offline synthetic AV evidence-gap smoke test; no OCR, network or school data.
Needs ffmpeg/ffprobe, Pillow and OpenCV. Run: python R61A_probe.py
"""
from pathlib import Path
from PIL import Image, ImageDraw
import subprocess, json, re, cv2

DIR = Path('/tmp/r61a_av_probe')
DIR.mkdir(exist_ok=True)
SCENES = [('Lecture topic', '#13375a'), ('Due: THURSDAY', '#b23d30'), ('Upload: PDF + references', '#19805a')]
for i, (label, color) in enumerate(SCENES):
    im=Image.new('RGB',(640,360),color)
    ImageDraw.Draw(im).text((60,160),label,fill='white',stroke_width=1)
    im.save(DIR/f'slide{i}.png')
ffconcat = 'ffconcat version 1.0\n'
for i in range(3):
    ffconcat += f"file '{DIR}/slide{i}.png'\nduration 2\n"
ffconcat += f"file '{DIR}/slide2.png'\n"
(DIR/'slides.ffconcat').write_text(ffconcat)
subprocess.run(['ffmpeg','-y','-loglevel','error','-safe','0','-f','concat','-i',str(DIR/'slides.ffconcat'),'-vf','fps=1','-c:v','mpeg4',str(DIR/'lecture.mp4')],check=True)
vtt='WEBVTT\n\n00:00:00.500 --> 00:00:01.500\nWelcome to this lesson.\n\n00:00:02.500 --> 00:00:03.500\nThe quiz is on WEDNESDAY.\n'
(DIR/'lecture.vtt').write_text(vtt)
(DIR/'h5p.json').write_text(json.dumps({'interactiveVideo':{'interactions':[{'startTime':4.5,'type':'multi-choice','question':'Select the required citation style'}]}}))
cue_regex=re.compile(r'(\d\d):(\d\d):(\d\d)\.(\d{3}) --> (\d\d):(\d\d):(\d\d)\.(\d{3})\n([^\n]+)')
def ms(parts):
    a,b,c,d=map(int,parts);return ((a*60+b)*60+c)*1000+d
cues=[{'start_ms':ms(m.groups()[:4]),'end_ms':ms(m.groups()[4:8]),'text':m.group(9)} for m in cue_regex.finditer(vtt)]
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','json',str(DIR/'lecture.mp4')]))
cap=cv2.VideoCapture(str(DIR/'lecture.mp4'))
frames=[]
for t in [0.5,2.5,4.5]:
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000)
    ok,f=cap.read(); assert ok, f'cannot seek to {t}s'
    frames.append(f)
cap.release()
# Different slide backgrounds intentionally make this a scene-change test, NOT OCR.
diff=[float(cv2.absdiff(frames[i],frames[i-1]).mean()) for i in [1,2]]
scene_times=[.5,2.5,4.5]
undocumented_scenes=[t for t in scene_times if not any(c['start_ms']<=t*1000<c['end_ms'] for c in cues)]
h5p=json.loads((DIR/'h5p.json').read_text())
quiz=h5p['interactiveVideo']['interactions']
assert len(cues)==2 and len(frames)==3 and min(diff)>15
assert undocumented_scenes==[4.5] and len(quiz)==1
# Human-authored test oracle: caption says WEDNESDAY, visual fixture says THURSDAY.
assert 'WEDNESDAY' in cues[1]['text'] and 'THURSDAY' in SCENES[1][0]
output={'date':'2026-10-25','evidence_class':'synthetic local execution (not real LMS)','video_duration_s':float(probe['format']['duration']),'caption_cues':len(cues),'distinct_sampled_scenes':len(frames),'scene_mean_pixel_diffs':[round(x,2) for x in diff],'scene_without_caption_seconds':undocumented_scenes,'manual_oracle_speech_visual_due_conflict':True,'timed_interaction_outside_vtt':len(quiz),'ground_truth_visual_text':[x[0] for x in SCENES],'caveat':'Frame diff detects change, not actual slide meaning; no ASR/OCR/provider/live LMS access tested.'}
print(json.dumps(output,indent=2))
