#!/usr/bin/env python3
"""R08A: synthetic-only multimodal evidence gate; no network, AI, or user data."""
import json
import unittest
from dataclasses import dataclass

@dataclass(frozen=True)
class Cue:
    field: str
    value: str
    modality: str  # 'speech' or 'frame'
    timestamp_s: float
    reviewed: bool = True
    authorized: bool = True


def assess(access, cues, field, require='either'):
    """Assess *already extracted* cues; DOES NOT validate transcription/OCR accuracy."""
    if access != 'available':
        return {'state': 'unavailable', 'reason': access, 'evidence': []}
    supported = [c for c in cues if c.field == field and c.authorized]
    modalities = {c.modality for c in supported}
    if not supported:
        return {'state': 'unknown', 'reason': 'no authorized evidence', 'evidence': []}
    if require == 'visual' and 'frame' not in modalities:
        return {'state': 'needs_visual_review', 'reason': 'speech cannot prove onscreen content', 'evidence': []}
    if require == 'spoken' and 'speech' not in modalities:
        return {'state': 'needs_speech_review', 'reason': 'image cannot prove spoken content', 'evidence': []}
    if require == 'both' and modalities != {'speech', 'frame'}:
        return {'state': 'needs_cross_modal_review', 'reason': 'both modalities required', 'evidence': []}
    values = {c.value.strip().casefold() for c in supported}
    refs = [{'at_s': c.timestamp_s, 'modality': c.modality, 'value': c.value} for c in supported]
    if len(values) > 1:
        return {'state': 'conflict', 'reason': 'extracted cues disagree', 'evidence': refs}
    if any(not c.reviewed for c in supported):
        return {'state': 'provisional', 'reason': 'auto transcript/OCR not checked', 'evidence': refs}
    return {'state': 'supported_by_cues', 'reason': 'human-reviewed cues agree', 'evidence': refs}


class EvidenceGateTests(unittest.TestCase):
    def test_reviewed_speech(self):
        self.assertEqual(assess('available', [Cue('topic','tensors','speech',15)], 'topic')['state'], 'supported_by_cues')
    def test_visual_not_derived_from_caption(self):
        self.assertEqual(assess('available', [Cue('formula','E=mc2','speech',12)], 'formula', 'visual')['state'], 'needs_visual_review')
    def test_cross_modality_agreement(self):
        self.assertEqual(assess('available', [Cue('due','Friday','speech',20),Cue('due','Friday','frame',25)], 'due','both')['state'], 'supported_by_cues')
    def test_on_screen_deadline_conflict(self):
        self.assertEqual(assess('available', [Cue('due','Friday','speech',20),Cue('due','Monday','frame',25)], 'due','both')['state'], 'conflict')
    def test_login_gated_is_not_empty(self):
        self.assertEqual(assess('login_required', [], 'assignment')['state'], 'unavailable')
    def test_deleted_is_not_completed(self):
        self.assertEqual(assess('deleted', [], 'assignment')['state'], 'unavailable')
    def test_unreviewed_asr_not_final(self):
        self.assertEqual(assess('available', [Cue('topic','matrices','speech',4, reviewed=False)], 'topic')['state'], 'provisional')
    def test_unauthorized_frame_is_ignored(self):
        self.assertEqual(assess('available', [Cue('due','Friday','frame',5, authorized=False)], 'due')['state'], 'unknown')
    def test_screenshot_not_audio(self):
        self.assertEqual(assess('available', [Cue('teacher_says','quiz','frame',9)], 'teacher_says','spoken')['state'], 'needs_speech_review')
    def test_both_required(self):
        self.assertEqual(assess('available', [Cue('diagram','x','frame',9)], 'diagram','both')['state'], 'needs_cross_modal_review')
    def test_no_cues_is_unknown_not_negative(self):
        self.assertEqual(assess('available', [], 'due')['state'], 'unknown')

if __name__ == '__main__':
    unittest.main(verbosity=2)
