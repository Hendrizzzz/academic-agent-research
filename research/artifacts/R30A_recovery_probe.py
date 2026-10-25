"""R30A synthetic crash/recovery fixture. Stdlib only; never contacts an LMS.
Run: python R30A_recovery_probe.py --selftest
"""
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS intent (
 id TEXT PRIMARY KEY, target TEXT NOT NULL, account TEXT NOT NULL,
 revision TEXT NOT NULL, digest TEXT NOT NULL, owner TEXT NOT NULL,
 phase TEXT NOT NULL CHECK (phase IN
 ('prepared','in_flight','verified','needs_review','blocked')),
 receipt TEXT);
CREATE TABLE IF NOT EXISTS remote_effect (
 effect INTEGER PRIMARY KEY AUTOINCREMENT, target TEXT, account TEXT,
 digest TEXT, owner TEXT, revision TEXT);
"""

def db(path):
    c = sqlite3.connect(path)
    c.execute('PRAGMA journal_mode=WAL')
    c.executescript(SCHEMA)
    return c

def stage(c, key='op-1', target='courseX/taskY', account='student-A', revision='r1',
          digest='sha256:aaa', owner='student-A'):
    with c:
        c.execute('INSERT OR IGNORE INTO intent VALUES (?,?,?,?,?,?,?,NULL)',
                  (key, target, account, revision, digest, owner, 'prepared'))

def dispatch(path, crash=False):
    c = db(path)
    row = c.execute('SELECT target,account,revision,digest,owner,phase FROM intent WHERE id=?',
                    ('op-1',)).fetchone()
    assert row and row[5] == 'prepared'
    with c:
        c.execute("UPDATE intent SET phase='in_flight' WHERE id='op-1'")
    # This is deliberately a NON-idempotent fake remote endpoint.
    with c:
        c.execute('INSERT INTO remote_effect(target,account,revision,digest,owner) VALUES (?,?,?,?,?)', row[:5])
    if crash:
        os._exit(77)  # simulate lost HTTP response / process death after effect
    with c:
        c.execute("UPDATE intent SET phase='in_flight' WHERE id='op-1'")

def recover(c, account='student-A', revision='r1', owner='student-A', readable=True):
    """Never dispatch from recovery. Exact-match remote reconciliation only."""
    key, target, old_account, old_revision, digest, old_owner, phase, _ = c.execute(
        'SELECT * FROM intent WHERE id=?', ('op-1',)).fetchone()
    if phase == 'verified':
        return 'verified'
    if (account, revision, owner) != (old_account, old_revision, old_owner):
        next_phase = 'blocked'  # revoked login, amended rubric, changed team owner
        receipt = None
    elif not readable:
        next_phase = 'needs_review'  # auth expired, MFA, unsupported read-back
        receipt = None
    elif phase == 'prepared':
        next_phase = 'needs_review'  # conservative: no dispatch after restart
        receipt = None
    else:
        matching = c.execute('SELECT effect FROM remote_effect WHERE target=? AND account=? AND digest=? AND owner=? AND revision=?',
                             (target, account, digest, owner, revision)).fetchall()
        wrong = c.execute('SELECT count(*) FROM remote_effect WHERE target=? AND account=? AND (digest!=? OR owner!=? OR revision!=?)',
                          (target, account, digest, owner, revision)).fetchone()[0]
        if len(matching) == 1 and wrong == 0:
            next_phase = 'verified'
            receipt = json.dumps({'synthetic_remote_effect': matching[0][0], 'digest': digest})
        else:
            next_phase = 'needs_review'  # zero, multiple, or contradictory remote effects
            receipt = None
    with c:
        c.execute('UPDATE intent SET phase=?, receipt=? WHERE id=?', (next_phase, receipt, key))
    return next_phase

def test():
    cases=[]
    with tempfile.TemporaryDirectory(prefix='r30a_') as d:
        p=str(Path(d)/'journal.sqlite3')
        c=db(p)
        stage(c)
        c.close()
        proc=subprocess.run([sys.executable, __file__, '--crash', p], capture_output=True)
        assert proc.returncode == 77, proc.returncode
        c=db(p)
        assert c.execute('SELECT phase FROM intent').fetchone()[0] == 'in_flight'
        assert recover(c) == 'verified'
        assert c.execute('SELECT count(*) FROM remote_effect').fetchone()[0] == 1
        assert recover(c) == 'verified'
        cases.append('crash-after-remote-effect: verified on fresh process, no duplicate')
        c.close()
    for case, opts, expected in [
        ('expired-auth', {'readable':False}, 'needs_review'),
        ('changed-account', {'account':'student-B'}, 'blocked'),
        ('changed-requirements', {'revision':'r2'}, 'blocked'),
        ('changed-team-owner', {'owner':'teammate-B'}, 'blocked'),
    ]:
        with tempfile.TemporaryDirectory() as d:
            c=db(str(Path(d)/'x.sqlite'))
            stage(c)
            with c:
                c.execute("UPDATE intent SET phase='in_flight' WHERE id='op-1'")
            assert recover(c, **opts) == expected
            assert c.execute('SELECT count(*) FROM remote_effect').fetchone()[0] == 0
            cases.append(case + ': '+expected)
            c.close()
    with tempfile.TemporaryDirectory() as d:
        c=db(str(Path(d)/'x.sqlite'))
        stage(c)
        stage(c)  # duplicate discovery/event replay
        assert c.execute('SELECT count(*) FROM intent').fetchone()[0] == 1
        cases.append('duplicate-source-event: one intent')
        with c:
            c.execute("UPDATE intent SET phase='in_flight' WHERE id='op-1'")
            c.execute("INSERT INTO remote_effect(target,account,revision,digest,owner) VALUES ('courseX/taskY','student-A','r1','sha256:OTHER','student-A')")
        assert recover(c) == 'needs_review'
        cases.append('mismatched-artifact: never claims verified')
        c.close()
    with tempfile.TemporaryDirectory() as d:
        c=db(str(Path(d)/'x.sqlite'))
        stage(c)
        with c:
            c.execute("UPDATE intent SET phase='in_flight' WHERE id='op-1'")
        assert recover(c) == 'needs_review'
        cases.append('unknown-remote-outcome: never blind-resubmits')
        c.close()
    print(json.dumps({'synthetic_cases_passed':len(cases), 'cases':cases}, indent=2))

if __name__ == '__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--crash':
        dispatch(sys.argv[2],crash=True)
    elif len(sys.argv)>1 and sys.argv[1]=='--selftest':
        test()
    else:
        print(__doc__)
