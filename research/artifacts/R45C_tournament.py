#!/usr/bin/env python3
"""R45C deterministic, read-only view tournament. No APIs, credentials or model needed."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def load_items(path):
    items = json.loads(Path(path).read_text(encoding='utf-8'))
    assert isinstance(items, list) and len({r['id'] for r in items}) == len(items)
    return items

def view(items, mode):
    if mode == 'calendar':
        return [r for r in items if r['source_type'] == 'formal' and r.get('due')]
    if mode == 'todo':
        return [r for r in items if r['source_type'] == 'formal']
    if mode == 'evidence':
        return items
    raise ValueError(mode)

def explain(r):
    states = r.get('states', {})
    inconsistent = len(set(states.values())) > 1
    if not r['access_ok']:
        certainty = 'UNREADABLE: check source manually'
    elif inconsistent:
        certainty = 'CONFLICT: inspect detail; no automatic closure'
    elif r.get('human_only'):
        certainty = 'HUMAN-ONLY: do not author/submit'
    else:
        certainty = 'DISCOVERED: action/receipt unverified'
    return f"{r['id']:>3} | {r['title']:<29} | {str(r.get('due') or 'unknown'):<10} | {certainty} | {r['source_type']}:{r['ref']}"

def render(items, mode):
    seen = view(items, mode)
    lines = [f'VIEW {mode} / {len(seen)} of {len(items)} fixture obligations (synthetic; not LMS coverage)']
    lines += [explain(r) for r in seen]
    if mode == 'evidence':
        lines += ['COVERAGE: formal, stream, pdf, comment, external; unreadable sources are NOT cleared']
    return '\n'.join(lines)

def self_test(items):
    assert len(items) == 9
    assert len(view(items, 'calendar')) == 3
    assert len(view(items, 'todo')) == 4
    assert len(view(items, 'evidence')) == 9
    s = render(items, 'evidence')
    assert 'STREAM-ONLY' in s and 'CONFLICT' in s and 'UNREADABLE' in s
    assert 'HUMAN-ONLY' in s and 'unknown' in s
    assert all(not r['ref'].startswith(('http://','https://')) for r in items)
    assert all('submitted' not in explain(r).lower() for r in items)
    print('PASS: 8 assertions covering visibility, uncertainty, human gates and source privacy')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fixture', default=str(ROOT/'R45C_fixture.json'))
    ap.add_argument('--mode', choices=['calendar', 'todo', 'evidence'], default='evidence')
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()
    items = load_items(args.fixture)
    if args.check:
        self_test(items)
    else:
        print(render(items, args.mode))

if __name__ == '__main__':
    main()
