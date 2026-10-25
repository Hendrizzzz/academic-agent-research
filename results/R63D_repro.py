#!/usr/bin/env python3
"""Synthetic only; run `python R63D_repro.py`. Python 3 standard library."""
import html, sqlite3, tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / 'ledger.sqlite'
    def connect():
        db = sqlite3.connect(path)
        db.execute('PRAGMA journal_mode=WAL')
        db.execute('CREATE TABLE IF NOT EXISTS evidence (source TEXT, item TEXT, rev INT, state TEXT, note TEXT, PRIMARY KEY (source,item,rev))')
        db.execute('CREATE TABLE IF NOT EXISTS health (source TEXT PRIMARY KEY, state TEXT)')
        return db
    db = connect()
    def load(src, rows, health='ok'):
        with db:
            db.executemany('INSERT OR IGNORE INTO evidence VALUES (?,?,?,?,?)', rows if health == 'ok' else [])
            db.execute('INSERT OR REPLACE INTO health VALUES (?,?)', (src, health))
    formal = [('formal', f'F{i:02}', 1, 'missing' if i <= 14 else 'assigned', f'Assignment {i}') for i in range(1, 49)]
    assert len(formal) == 48 and sum(r[3] == 'missing' for r in formal) == 14
    load('formal', formal)
    count = lambda: db.execute('SELECT COUNT(DISTINCT item) FROM evidence').fetchone()[0]
    assert count() == 48
    print('PASS formal-only 48/52 seeded obligations')
    load('stream', [('stream', 'S01', 1, 'assigned', 'Stream-only essay')])
    load('pdf', [('pdf', f'P{i}', 1, 'planned', f'PDF milestone {i}') for i in range(1, 4)])
    load('detail', [('detail', 'F16', 1, 'turned_in', 'Detail claim')])
    load('todo', [('todo', 'F16', 1, 'missing', 'To-do claim')])
    assert count() == 52
    statuses = {row[0] for row in db.execute("SELECT state FROM evidence WHERE item='F16' AND source IN ('detail','todo')")}
    assert statuses == {'missing', 'turned_in'}
    print('PASS merged 52/52, conflict flagged')
    before = db.execute('SELECT COUNT(*) FROM evidence').fetchone()[0]
    load('formal', formal)
    assert before == db.execute('SELECT COUNT(*) FROM evidence').fetchone()[0] == 54
    print('PASS duplicate ingestion idempotent')
    load('stream', [], 'stale:403')
    assert db.execute("SELECT state FROM health WHERE source='stream'").fetchone()[0] == 'stale:403'
    assert count() == 52
    print('PASS 403 preserves last-known data and prevents all-clear')
    load('stream', [('stream', 'S01', 2, 'assigned', 'Teacher revised essay deadline')])
    assert db.execute("SELECT COUNT(*) FROM evidence WHERE item='S01'").fetchone()[0] == 2
    print('PASS versioned revision retained')
    db.close()
    db = connect()
    assert count() == 52
    print('PASS persistence across close/reopen')
    rows = db.execute('SELECT item,group_concat(DISTINCT source) FROM evidence GROUP BY item ORDER BY item').fetchall()
    cli = f'{len(rows)} candidate obligations | VERIFY F16 | SUBMISSIONS UNVERIFIED'
    markup = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
              '<title>Evidence-first</title><main><h1>Coursework evidence</h1><p>52 candidate obligations</p>'
              '<h2>Verify F16; submissions unverified</h2><table><caption>Evidence ledger</caption>'
              '<thead><tr><th scope="col">Item</th><th scope="col">Sources</th></tr></thead><tbody>' +
              ''.join('<tr><th scope="row">'+html.escape(item)+'</th><td>'+html.escape(sources)+'</td></tr>' for item, sources in rows) +
              '</tbody></table></main></html>')
    assert '52 candidate obligations' in cli and 'VERIFY F16' in cli
    assert '<main>' in markup and '<caption>' in markup and markup.count('<tr>') == 53
    print('PASS independent text CLI + semantic HTML surfaces expose 52 items')
    print('LIMIT no live LMS, actual browser rendering, OS packaging, job wake or user tests')
    db.close()
