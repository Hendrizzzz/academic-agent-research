#!/usr/bin/env python3
"""R61D local, synthetic, read-only media-access and channel-loss probe.
Requires Python 3, Pillow, ffmpeg, ffprobe; optionally espeak for synthetic speech.
No accounts, downloads, OCR, AI models, or student data. Run:
  python R61D_media_probe.py --out /tmp/r61d-run
"""
import argparse, hashlib, json, re, shutil, subprocess
from pathlib import Path
from PIL import Image, ImageDraw

SLIDE_TEXT = 'NEW INSTRUCTION: SUBMIT PDF BY FRIDAY 17:00'
CAPTION_TEXT = 'Welcome to the course. Today we discuss chapter two.'
VTT = f'WEBVTT\n\n00:00:00.000 --> 00:00:03.900\n{CAPTION_TEXT}\n'

def call(args):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def parse_vtt(p):
    contents = Path(p).read_text()
    return [(m.group(1), m.group(2), m.group(3).strip()) for m in re.finditer(
        r'(\d\d:\d\d:\d\d\.\d{3}) --> (\d\d:\d\d:\d\d\.\d{3})\n([^\n]+)', contents)]

def media_probe(out):
    out.mkdir(parents=True, exist_ok=True)
    assertions = []
    def check(name, actual, expected=True):
        ok = actual == expected
        assertions.append({'name': name, 'pass': ok, 'actual': actual})
        if not ok: raise AssertionError(f'{name}: {actual} != {expected}')

    # First frame contains spoken topic. Second frame contains a submission instruction.
    for idx, lines in [(0, ('WEEK 2 LECTURE', 'Chapter two overview')),
                       (1, ('WEEK 2 LECTURE', SLIDE_TEXT))]:
        im = Image.new('RGB', (640, 360), 'white')
        d = ImageDraw.Draw(im)
        for j, line in enumerate(lines): d.text((20, 90 + j * 70), line, fill='black')
        im.save(out / f'slide{idx}.png')
    (out / 'captions.vtt').write_text(VTT)
    if shutil.which('espeak'):
        call(['espeak', '-w', str(out / 'speech.wav'), CAPTION_TEXT])
        audio = ['-i', str(out / 'speech.wav')]
        audio_opts = ['-c:a', 'aac', '-af', 'apad']
        audio_mode = 'espeak generated speech (not transcribed)'
    else:
        audio = ['-f', 'lavfi', '-i', 'anullsrc=r=16000:cl=mono']
        audio_opts = ['-c:a', 'aac']
        audio_mode = 'synthetic silent audio (espeak unavailable)'
    # Video is genuinely encoded as 40 timed frames at 10 fps.
    for i in range(40):
        shutil.copyfile(out / ('slide0.png' if i < 20 else 'slide1.png'), out / f'frame_src_{i:03}.png')
    silent_mp4 = out / 'lecture.mp4'
    call(['ffmpeg', '-y', '-v', 'error', '-framerate', '10', '-i', str(out / 'frame_src_%03d.png'), *audio,
          '-map', '0:v:0', '-map', '1:a:0', '-pix_fmt', 'yuv420p',
          '-c:v', 'libx264', *audio_opts, '-t', '4', str(silent_mp4)])
    with_subs = out / 'lecture_captioned.mp4'
    call(['ffmpeg', '-y', '-v', 'error', '-i', str(silent_mp4), '-i', str(out / 'captions.vtt'),
          '-map', '0:v:0', '-map', '0:a:0', '-map', '1:0', '-c:v', 'copy', '-c:a', 'copy',
          '-c:s', 'mov_text', str(with_subs)])
    probe = json.loads(call(['ffprobe','-v','quiet','-show_streams','-of','json',str(with_subs)]).stdout)
    stream_types = [s['codec_type'] for s in probe['streams']]
    check('container has video, audio and actual subtitle streams', all(x in stream_types for x in ['video','audio','subtitle']))
    recovered = out / 'recovered.vtt'
    call(['ffmpeg','-y','-v','error','-i',str(with_subs),'-map','0:s:0','-f','webvtt',str(recovered)])
    check('recover embedded captions', CAPTION_TEXT in recovered.read_text())
    cues = parse_vtt(out/'captions.vtt')
    check('caption cue has source time span',len(cues)==1 and cues[0][0]=='00:00:00.000')
    check('caption-only misses visual assignment text',SLIDE_TEXT not in ' '.join(x[2] for x in cues))
    for t in (0.5, 2.5):
        call(['ffmpeg','-y','-v','error','-ss',str(t),'-i',str(silent_mp4),'-frames:v','1',str(out/f'frame_{t}.png')])
    a=Image.open(out/'frame_0.5.png'); b=Image.open(out/'frame_2.5.png')
    # Pixel proof detects change, not semantic recognition; see manual slide visual check.
    check('sampled video frames differ', a.tobytes()!=b.tobytes())
    # Simulated access decisions; no attempt to defeat permissions.
    cases = [
      {'id':'local-captioned','view':True,'download':True,'track':True, 'expect':'caption_export'},
      {'id':'local-no-captions','view':True,'download':True,'track':False, 'expect':'local_asr_optional'},
      {'id':'view-only-no-export','view':True,'download':False,'track':True,'expect':'view_link_only'},
      {'id':'protected-embedded-player','view':True,'download':False,'track':False,'expect':'human_witness'},
      {'id':'login-required','view':False,'download':False,'track':False,'expect':'blocked'},
      {'id':'transcript-visible-but-no-timecodes','view':True,'download':True,'track':True,'timecodes':False,'expect':'transcript_no_seek'},
      {'id':'local-audio-no-visual','view':True,'download':True,'track':False,'audio_only':True,'expect':'local_asr_optional'}]
    def route(c):
        if not c['view']: return 'blocked'
        if not c['download']: return 'view_link_only' if c.get('track') else 'human_witness'
        if c.get('track'): return 'transcript_no_seek' if c.get('timecodes') is False else 'caption_export'
        return 'local_asr_optional'
    for c in cases: check('route '+c['id'],route(c),c['expect'])
    summary={
      'investigated_at':'2026-10-25','scope':'synthetic local artifact tests, NOT real platform permission/ASR/OCR test',
      'environment': {'ffmpeg': call(['ffmpeg','-version']).stdout.splitlines()[0], 'audio_mode':audio_mode},
      'checks_passed':sum(int(x['pass']) for x in assertions), 'checks_total':len(assertions),
      'video_stream_types':stream_types,'caption_only_obligation_recall':'0/1 synthetic slide-only instruction',
      'physical_video_has_visual_change':True,'visual_text_understanding':'not tested / synthetic slide text author-known',
      'video_sha256': sha(with_subs),'subtitle_sha256':sha(out/'captions.vtt'),
      'source_rights_cases':cases,'assertions': assertions}
    (out/'test_log.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__ == '__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--out',default='/tmp/r61d-media-probe')
    media_probe(Path(ap.parse_args().out))
