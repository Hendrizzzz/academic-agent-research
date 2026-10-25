#!/usr/bin/env python3
"""R16E: offline/synthetic, zero-spend route-and-receipt proof of concept.
Run: python R16E_route_probe.py --test; python R16E_route_probe.py --demo
No imports beyond stdlib, no vendor API calls, credentials, or school data.
"""
from dataclasses import dataclass
from typing import FrozenSet
import json
import sys
import unittest

@dataclass(frozen=True)
class Worker:
    name: str
    lane: str                 # deterministic | local | free | subscription | consumer_web
    formats: FrozenSet[str]
    operations: FrozenSet[str]
    max_tokens: int
    auth_ok: bool = True
    quota_ok: bool = True
    fresh_probe: bool = True # simulation of an authenticated preflight/valid limit evidence
    paid_metered: bool = False

@dataclass(frozen=True)
class Task:
    title: str
    operation: str           # index | reason | code | submit
    format: str = 'text'
    tokens: int = 2000
    sensitivity: str = 'private_school' # public | sanitized | private_school
    source_state: str = 'verified'       # verified | stale | conflicting
    external_release: bool = False      # explicit permission + vendor policy assessed
    human_required: bool = False
    destination_ack: bool = False
    required_surfaces: FrozenSet[str] = frozenset()  # source coverage contract
    observed_surfaces: FrozenSet[str] = frozenset()

@dataclass(frozen=True)
class Decision:
    mode: str
    worker: str
    evidence: str
    reason: str

# Deliberately only a mock inventory; NOT assertions of real account access or capacity.
DEFAULT = [
    Worker('local_parser','deterministic', frozenset({'text'}), frozenset({'index'}), 1_000_000),
    Worker('local_small','local',frozenset({'text'}),frozenset({'reason','code'}),8000,auth_ok=False),
    Worker('opencode_free','free',frozenset({'text'}),frozenset({'reason','code'}),32000),
    Worker('antigravity_free','free',frozenset({'text','image'}),frozenset({'reason','code'}),32000),
    Worker('gemini_api_free','free',frozenset({'text','image'}),frozenset({'reason'}),32000),
    Worker('plus_codex','subscription',frozenset({'text','image'}),frozenset({'reason','code'}),32000),
    Worker('gemini_consumer_web','consumer_web',frozenset({'text'}),frozenset({'reason'}),32000),
    Worker('metered_api','subscription',frozenset({'text'}),frozenset({'reason'}),32000,paid_metered=True),
]

def route(task: Task, workers=DEFAULT) -> Decision:
    if task.operation == 'submit':
        return Decision('manual_gate','none','destination read-back needed',
                        'Model output is not proof of submission; authorized adapter + acknowledgement required.')
    if task.human_required:
        return Decision('manual_gate','none','human participant required',
                        'No model can substitute for real personal/team participation.')
    if not task.required_surfaces.issubset(task.observed_surfaces):
        missing=','.join(sorted(task.required_surfaces-task.observed_surfaces))
        return Decision('source_recheck','none',f'missing surface: {missing}',
                        'A successful model call cannot compensate for uninspected sources.')
    if task.source_state != 'verified':
        return Decision('source_recheck','none',task.source_state,
                        'Recheck task source/contradictory status before drafting.')
    # Stable ordering is a design assumption to test, not a provider capability score.
    for w in workers:
        if w.paid_metered or w.lane == 'consumer_web':
            continue
        if not (w.auth_ok and w.quota_ok and w.fresh_probe):
            continue
        if task.operation not in w.operations or task.format not in w.formats:
            continue
        if task.tokens > w.max_tokens:
            continue
        if task.sensitivity == 'private_school' and w.lane not in ('local','deterministic') and not task.external_release:
            continue
        return Decision('run',w.name,'preflight simulated; artifact read-back NOT yet proven',
                        f'{w.lane} lane; zero incremental model charge assumed by fixture only')
    return Decision('manual_gate','none','no eligible worker',
                    'Never upgrade to metered API or assume consumer web UI is automatable.')

def validate_execution(decision: Decision, exit_code: int, tool_denied: bool,
                       artifact_readback: bool) -> str:
    """Treat exit=0 as necessary but insufficient, especially for soft-denied CLI tools."""
    if decision.mode != 'run':
        return 'NOT_RUN'
    if exit_code != 0 or tool_denied or not artifact_readback:
        return 'UNVERIFIED'
    return 'VERIFIED_LOCAL_OUTPUT'  # not LMS submission!

class ProbeTests(unittest.TestCase):
    def t(self, name, operation='reason', **kw):
        return Task(name,operation,**kw)
    def only(self, name, **kw):
        return [w for w in DEFAULT if w.name == name]
    def test_index_is_deterministic(self):
        self.assertEqual(route(self.t('card','index')).worker,'local_parser')
    def test_private_with_no_local_model_blocks(self):
        self.assertEqual(route(self.t('coursework')).mode,'manual_gate')
    def test_explicitly_released_can_use_free(self):
        self.assertEqual(route(self.t('sanitized rubric',sensitivity='sanitized')).worker,'opencode_free')
    def test_quota_429_falls_to_next_verified_free(self):
        workers=[Worker(**{**w.__dict__,'quota_ok':False}) if w.name=='opencode_free' else w for w in DEFAULT]
        self.assertEqual(route(self.t('public',sensitivity='public'),workers).worker,'antigravity_free')
    def test_all_free_exhausted_can_use_subscription_only_if_unmetered(self):
        workers=[Worker(**{**w.__dict__,'quota_ok':False}) if w.lane=='free' else w for w in DEFAULT]
        self.assertEqual(route(self.t('redacted',sensitivity='sanitized'),workers).worker,'plus_codex')
    def test_private_requires_explicit_release_even_for_plus(self):
        w=self.only('plus_codex')
        self.assertEqual(route(self.t('school'),w).mode,'manual_gate')
        self.assertEqual(route(self.t('school',external_release=True),w).worker,'plus_codex')
    def test_must_recheck_changed_pdf(self):
        self.assertEqual(route(self.t('milestone',source_state='stale',sensitivity='public')).mode,'source_recheck')
    def test_conflicting_status_not_model_decision(self):
        self.assertEqual(route(self.t('submission',source_state='conflicting')).mode,'source_recheck')
    def test_external_submission_not_worker(self):
        self.assertEqual(route(self.t('Turnitin','submit',destination_ack=False)).mode,'manual_gate')
    def test_group_personal_participation_not_generated(self):
        self.assertEqual(route(self.t('reflection',human_required=True)).mode,'manual_gate')
    def test_hidden_stream_blocks_false_all_clear(self):
        t=self.t('Stream-only essay',sensitivity='sanitized',
                 required_surfaces=frozenset({'classwork','stream'}),
                 observed_surfaces=frozenset({'classwork'}))
        self.assertEqual(route(t).mode,'source_recheck')
    def test_web_is_not_an_api(self):
        self.assertEqual(route(self.t('browser',sensitivity='public'),self.only('gemini_consumer_web')).mode,'manual_gate')
    def test_paid_api_never_selected(self):
        self.assertEqual(route(self.t('request',sensitivity='public'),self.only('metered_api')).mode,'manual_gate')
    def test_no_fresh_preflight_no_free(self):
        w=Worker(**{**self.only('opencode_free')[0].__dict__,'fresh_probe':False})
        self.assertEqual(route(self.t('request',sensitivity='public'),[w]).mode,'manual_gate')
    def test_context_oversize_does_not_silently_truncate(self):
        self.assertEqual(route(self.t('long',sensitivity='public',tokens=40000),self.only('opencode_free')).mode,'manual_gate')
    def test_vision_filters_text_only_worker(self):
        self.assertEqual(route(self.t('diagram',sensitivity='public',format='image')).worker,'antigravity_free')
    def test_exit_zero_tool_denied_not_verified(self):
        d=route(self.t('public',sensitivity='public'))
        self.assertEqual(validate_execution(d,0,True,True),'UNVERIFIED')
    def test_exit_zero_without_readback_not_verified(self):
        d=route(self.t('public',sensitivity='public'))
        self.assertEqual(validate_execution(d,0,False,False),'UNVERIFIED')
    def test_artifact_readback_success_not_submission(self):
        d=route(self.t('public',sensitivity='public'))
        self.assertEqual(validate_execution(d,0,False,True),'VERIFIED_LOCAL_OUTPUT')

if __name__=='__main__':
    if '--test' in sys.argv:
        unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        fixtures=[
            Task('formal assignment card','index'),
            Task('Stream-only essay instructions','reason',sensitivity='private_school'),
            Task('redacted Stream requirement','reason',sensitivity='sanitized',
                 required_surfaces=frozenset({'classwork','stream'}),
                 observed_surfaces=frozenset({'classwork'})),
            Task('multi-stage PDF future milestone','reason',source_state='stale'),
            Task('To-do vs detail mismatch','reason',source_state='conflicting'),
            Task('external hand-in','submit'),
            Task('group presentation','reason',human_required=True),
        ]
        print(json.dumps([dict(task=t.title,**route(t).__dict__) for t in fixtures],indent=2))
