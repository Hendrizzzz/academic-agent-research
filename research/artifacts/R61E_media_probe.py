#!/usr/bin/env python3
"""R61E controlled-media falsification probe; generated fixtures, not a real lecture.
Requires Python Pillow, ffmpeg, tesseract. Run: python R61E_media_probe.py
"""
from pathlib import Path
import json, re, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def run(*cmd):
    return subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True).stdout

def ocr_frames(video, fps, output_dir):
    prefix = output_dir / ('s' + str(fps))
    prefix.mkdir()
    run('ffmpeg', '-hide_banner', '-loglevel', 'error', '-i', str(video), '-vf', f'fps={fps}', str(prefix / '%03d.png'))
    chunks = []
    for frame in sorted(prefix.glob('*.png')):
        txt = run('tesseract', str(frame), 'stdout', '--psm', '6').upper()
        if txt.strip():
            chunks.append({'frame': frame.name, 'text': ' '.join(txt.split())})
    return chunks

def contains_friday(chunks):
    return any('FRIDAY' in row['text'] and ('17:00' in row['text'] or '5:00' in row['text']) for row in chunks)

def make_test_video(root):
    images = root / 'images'; images.mkdir()
    font = ImageFont.truetype(FONT, 62)
    # 10 fps, 4 seconds. Critical slide appears only 1.6–1.9 seconds.
    for idx in range(40):
        im = Image.new('RGB', (1280, 720), '#f2f4f8')
        d = ImageDraw.Draw(im)
        d.text((80, 110), 'CLASS UPDATE', font=font, fill='#14283a')
        text = 'SUBMIT FRIDAY 17:00' if 16 <= idx < 19 else 'Lecture continues'
        d.text((80, 280), text, font=font, fill='#14283a')
        im.save(images / f'{idx:03d}.png')
    video = root / 'lecture_synthetic.mp4'
    run('ffmpeg', '-hide_banner', '-loglevel', 'error', '-framerate', '10', '-i', str(images / '%03d.png'),
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-y', str(video))
    return video

def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        video = make_test_video(root)
        thin, dense = ocr_frames(video, 1, root), ocr_frames(video, 5, root)
        # This VTT is synthetic teacher speech, NOT speech recognition.
        spoken_vtt = 'WEBVTT\n\n00:00:01.000 --> 00:00:03.000\nSubmit Monday at 09:00.\n'
        spoken = re.search(r'Submit\s+(Monday|Friday)', spoken_vtt, re.I).group(1)
        result = {
            'kind': 'controlled synthetic media, real ffmpeg decoding + Tesseract OCR',
            'video_seconds': 4, 'flash_interval_seconds': [1.6, 1.9],
            'spoken_vtt_authored': spoken,
            'fps_1_detected_visual_friday': contains_friday(thin),
            'fps_5_detected_visual_friday': contains_friday(dense),
            'fps_5_conflicts_with_vtt': spoken.lower() != 'friday' and contains_friday(dense),
            'fps_1_frames': thin, 'fps_5_matching_frames': [r for r in dense if 'FRIDAY' in r['text']]
        }
        assert not result['fps_1_detected_visual_friday'], 'one-fps supposed to miss fleeting slide'
        assert result['fps_5_detected_visual_friday'], 'five-fps should recover fleeting slide'
        assert result['fps_5_conflicts_with_vtt'], 'different media must stay in disagreement state'
        print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
