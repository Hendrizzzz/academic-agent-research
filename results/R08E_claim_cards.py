"""R08E synthetic, deterministic prototype: multimodal claims -> student review cards.

NO media access or NLP. Input events are manually labelled synthetic evidence.
Run: python3 R08E_claim_cards.py --test
"""
from dataclasses import dataclass
import unittest
import sys


@dataclass(frozen=True)
class Claim:
    channel: str  # caption, on_screen, creator_post, official_task
    second: int
    field: str
    value: str
    speech_act: str = 'directive'  # directive, negated, historical, conditional


def card(claims, *, media_access=True, channels_seen=(), task_id='example'):
    """Conservative claim merge; NEVER asserts submission or total media coverage."""
    observed = tuple(sorted(set(channels_seen)))
    sources = [c for c in claims if c.speech_act == 'directive']
    by_field = {f: [c for c in sources if c.field == f]
                for f in sorted({c.field for c in sources})}
    result = []
    for field, group in by_field.items():
        values = sorted({c.value for c in group})
        official = [c for c in group if c.channel == 'official_task']
        official_values = sorted({c.value for c in official})
        witness = [f'{c.channel}@{c.second}s:{c.value}' for c in group]
        if len(values) > 1 or len(official_values) > 1:
            state, recommended = 'CONFLICT', 'Inspect sources; ask instructor before changing task'
        elif official:
            state, recommended = 'OFFICIAL_VALUE', 'Keep formal record; do not infer completion'
        else:
            state, recommended = 'MEDIA_CANDIDATE', 'Check current teacher instructions before acting'
        result.append(dict(field=field, value=values[0] if len(values) == 1 else None,
                           state=state, evidence=witness, next_action=recommended))
    if not media_access:
        coverage = 'BLOCKED'
    elif not observed:
        coverage = 'NONE_REVIEWED'
    elif not {'caption', 'on_screen'}.issubset(observed):
        coverage = 'PARTIAL'
    else:
        coverage = 'SELECTED_CHANNELS_REVIEWED_NOT_FULL_VIDEO'
    return dict(task=task_id, coverage=coverage, claims=result,
                no_directive_note=('No directive in reviewed evidence; NOT proof of no task'
                                   if not result else None),
                can_auto_submit=False)


def demo():
    events = [
        Claim('caption', 68, 'deadline', 'Friday'),
        Claim('on_screen', 70, 'deadline', 'Thursday'),
        Claim('creator_post', 0, 'file_format', 'PDF'),
        Claim('caption', 112, 'upload', 'now', 'negated'),
    ]
    print('MEDIA ACTION CARD / synthetic example (not an extracted video)')
    outcome = card(events, channels_seen=('caption', 'on_screen', 'creator_post'))
    print('Coverage:', outcome['coverage'])
    for row in outcome['claims']:
        print(f"{row['state']}: {row['field']} = {row['value'] or 'DISPUTED'}")
        print('  Evidence:', ' | '.join(row['evidence']))
        print('  Next:', row['next_action'])
    print('Auto-submit:', outcome['can_auto_submit'])


class PrototypeChecks(unittest.TestCase):
    def test_media_caption_slide_conflict(self):
        c = card([Claim('caption', 18, 'deadline', 'Friday'),
                  Claim('on_screen', 19, 'deadline', 'Thursday')],
                 channels_seen=('caption', 'on_screen'))
        self.assertEqual(c['claims'][0]['state'], 'CONFLICT')
        self.assertIsNone(c['claims'][0]['value'])

    def test_media_formal_conflict(self):
        c = card([Claim('official_task', 0, 'deadline', 'Monday'),
                  Claim('caption', 70, 'deadline', 'Friday')], channels_seen=('caption',))
        self.assertEqual(c['claims'][0]['state'], 'CONFLICT')

    def test_negation_is_not_action(self):
        c = card([Claim('caption', 10, 'upload', 'today', 'negated')], channels_seen=('caption',))
        self.assertEqual(c['claims'], [])
        self.assertIn('NOT proof', c['no_directive_note'])

    def test_old_deadline_is_not_new_due(self):
        c = card([Claim('caption', 10, 'deadline', 'Friday', 'historical')], channels_seen=('caption',))
        self.assertEqual(c['claims'], [])

    def test_conditional_is_not_commitment(self):
        c = card([Claim('caption', 10, 'attendance', 'required', 'conditional')], channels_seen=('caption',))
        self.assertEqual(c['claims'], [])

    def test_visual_only_still_candidate(self):
        c = card([Claim('on_screen', 5, 'format', 'PDF')], channels_seen=('on_screen',))
        self.assertEqual(c['claims'][0]['state'], 'MEDIA_CANDIDATE')
        self.assertEqual(c['coverage'], 'PARTIAL')

    def test_formal_agrees_media(self):
        c = card([Claim('official_task', 0, 'deadline', 'Monday'),
                  Claim('caption', 4, 'deadline', 'Monday')], channels_seen=('caption',))
        self.assertEqual(c['claims'][0]['state'], 'OFFICIAL_VALUE')
        self.assertFalse(c['can_auto_submit'])

    def test_blocked_not_clear(self):
        c = card([], media_access=False)
        self.assertEqual(c['coverage'], 'BLOCKED')
        self.assertIsNotNone(c['no_directive_note'])

    def test_stale_media_vs_official_format(self):
        c = card([Claim('on_screen', 5, 'format', 'PPTX'),
                  Claim('official_task', 0, 'format', 'PDF')], channels_seen=('on_screen',))
        self.assertEqual(c['claims'][0]['state'], 'CONFLICT')

    def test_every_case_never_submits(self):
        for claims in ([], [Claim('caption', 3, 'deadline', 'today')]):
            self.assertFalse(card(claims)['can_auto_submit'])


if __name__ == '__main__':
    if '--test' in sys.argv:
        unittest.main(argv=[sys.argv[0]], verbosity=2)
    else:
        demo()
