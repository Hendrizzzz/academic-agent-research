"""R57E Coverage Passport: deterministic zero-dependency synthetic UX/logic probe.
Run: python3 R57E_coverage_passport.py
No real school data, credentials, requests, inference, or write actions.
"""
from dataclasses import dataclass
from typing import Tuple

CHANNELS = ('formal', 'stream', 'files', 'comments', 'external')

@dataclass(frozen=True)
class Claim:
    obligation: str
    channel: str
    label: str
    status: str = 'unknown'
    verified_receipt: bool = False
    ai_text_forbidden: bool = False


def summarize(claims: Tuple[Claim, ...], checked: Tuple[str, ...]):
    """A coverage claim is only as broad as channels checked; no extraction implied."""
    gaps = sorted(set(CHANNELS) - set(checked))
    tasks = {}
    for claim in claims:
        if claim.channel not in checked:
            continue
        tasks.setdefault(claim.obligation, []).append(claim)
    alerts = []
    for obligation, versions in sorted(tasks.items()):
        states = {c.status for c in versions}
        evidence = ', '.join(sorted({c.channel for c in versions}))
        if len(states) > 1:
            alerts.append(f'CONFLICT: {obligation} [{evidence}] -> {sorted(states)}')
        if any(c.ai_text_forbidden for c in versions):
            alerts.append(f'HUMAN-ONLY: {obligation} (no AI-written text)')
        if 'submitted' in states and not any(c.verified_receipt for c in versions):
            alerts.append(f'UNVERIFIED: {obligation} (status alone is not a receipt)')
        if not all(c.verified_receipt for c in versions):
            alerts.append(f'OPEN/VERIFY: {obligation} from {evidence}')
    return {
        'coverage': 'INCOMPLETE' if gaps else 'CHECKED (not guaranteed exhaustive)',
        'unchecked_channels': gaps,
        'alerts': alerts,
        'safe_all_clear': not gaps and not alerts,
        'count': len(tasks),
    }


def tests():
    # Invented labels, not a transcription of private student records.
    c = lambda key, ch, status='assigned', **kw: Claim(key, ch, key, status, **kw)
    all_checked = CHANNELS
    cases = {
      'stream-only': ((c('essay', 'stream'),), all_checked,
                      lambda r: r['count']==1 and not r['safe_all_clear']),
      'pdf-future': ((c('project milestone', 'files'),), all_checked,
                     lambda r: any('project milestone' in x for x in r['alerts'])),
      'status-conflict': ((c('exam', 'formal','submitted'), c('exam', 'comments','missing')),
                          all_checked, lambda r: any(x.startswith('CONFLICT') for x in r['alerts'])),
      'personal-authorship': ((c('journal', 'formal', ai_text_forbidden=True),), all_checked,
                              lambda r: any(x.startswith('HUMAN-ONLY') for x in r['alerts'])),
      'partial-scan': ((), ('formal',), lambda r: r['coverage']=='INCOMPLETE' and not r['safe_all_clear']),
      'submission-no-receipt': ((c('group deliverable','formal','submitted'),), all_checked,
                                lambda r: any(x.startswith('UNVERIFIED') for x in r['alerts'])),
      'receipt-confirmed': ((c('quiz','formal','submitted',verified_receipt=True),), all_checked,
                            lambda r: r['safe_all_clear']),
      'suppressed-unchecked-source': ((c('hidden essay','stream'),), ('formal',),
                                     lambda r: r['count']==0 and not r['safe_all_clear']),
    }
    for name, (claims, checked, predicate) in cases.items():
        result = summarize(claims, checked)
        assert predicate(result), (name, result)
        print('PASS', name, '->', result['coverage'])
    demo = summarize((c('essay','stream'), c('team artifact','formal','submitted'),
                      c('team artifact','comments','missing'), c('capstone date','files'),
                      c('reflection','formal',ai_text_forbidden=True)), ('formal','stream','files','comments'))
    print('\nPROTOTYPE SCREEN')
    print('Coverage Passport |', demo['coverage'])
    print('Unchecked:', ', '.join(demo['unchecked_channels']) or 'none')
    for item in demo['alerts']:
        print(' -', item)
    print('\n8 synthetic assertions passed; does NOT measure recall or actual Classroom integration.')


if __name__ == '__main__':
    tests()
