#!/usr/bin/env python3
"""Generate a 12-s synthetic lecture video with a 1-s slide-only conflict.
Test sparse fixed screenshots against change-triggered frames. Needs OpenCV.
NO downloaded/third-party media. No OCR/ASR/semantic inference evaluated.
"""
import cv2
import numpy as np
from pathlib import Path

out = Path(__file__).parent / "synthetic_lecture.mp4"
sidecar = Path(__file__).parent / "synthetic_lecture.vtt"
sidecar.write_text("WEBVTT\n\n00:00:01.000 --> 00:00:08.000\nSubmit on FRIDAY.\n", encoding="utf-8")
fps, duration, size = 4, 12, (320, 180)
writer = cv2.VideoWriter(str(out), cv2.VideoWriter_fourcc(*"mp4v"), fps, size)
assert writer.isOpened(), "OpenCV mp4v encoder unavailable"
for i in range(fps * duration):
    t = i / fps
    slide = 3.0 <= t < 4.0
    frame = np.full((180, 320, 3), 235 if slide else 55, np.uint8)
    if slide:
        cv2.putText(frame, "DUE THURSDAY", (25, 90), cv2.FONT_HERSHEY_SIMPLEX, .65, (0, 0, 0), 2)
    else:
        cv2.putText(frame, "Lecture: read/listen", (16, 90), cv2.FONT_HERSHEY_SIMPLEX, .53, (255, 255, 255), 1)
    writer.write(frame)
writer.release()
cap = cv2.VideoCapture(str(out))
assert cap.isOpened(), "generated video could not be decoded"
frames = []
while True:
    ok, frame = cap.read()
    if not ok: break
    frames.append(frame)
cap.release()
assert len(frames) == fps*duration, f"decoded {len(frames)} not {fps*duration} frames"
fixed_times = [0.0, 5.0, 10.0]
fixed_idxs = [int(fps * t) for t in fixed_times]
slide_idxs = [i for i in range(len(frames)) if 3 <= i / fps < 4]
change_idxs = [i for i in range(1, len(frames)) if float(np.mean(cv2.absdiff(frames[i], frames[i-1]))) > 30]
fixed_hits = sorted(set(fixed_idxs) & set(slide_idxs))
change_hits = sorted(set(change_idxs) & set(slide_idxs))
assert len(fixed_hits) == 0, "fixed sampler unexpectedly saw the transient slide"
assert len(change_hits) > 0, "scene difference failed to select slide onset"
print(f"VIDEO generated_frames={len(frames)} fps={fps} secs={duration} codec=mp4v")
print(f"VIDEO visual_cue_time=[3.0,4.0) conflicting_caption='Submit on FRIDAY' slide='DUE THURSDAY'")
print(f"VIDEO fixed_sample_sec={fixed_times} visual_cue_hits={len(fixed_hits)}")
print(f"VIDEO scene_delta_threshold=30 cut_candidates_sec={[i/fps for i in change_idxs]} visual_cue_hits={len(change_hits)}")
print("VIDEO caveat=No OCR and no model tested; only coverage of a transient visual cue")
