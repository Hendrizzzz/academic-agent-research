#!/usr/bin/env python3
"""R30D synthetic crash/replay test. Stdlib-only. No network, LMS, or school data."""
import json, os, sqlite3, subprocess, sys, tempfile
from pathlib import Path

STAGES = ("before_send", "after_remote", "after_ack")

def connect(path):
    db = sqlite3.connect(path)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA synchronous=FULL")
    return db

def init(root):
    with connect(root / 'local.db') as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS intents (
          action_key TEXT PRIMARY KEY, source_version INTEGER NOT NULL,
          approved INTEGER NOT NULL, status TEXT NOT NULL,
          attempts INTEGER NOT NULL DEFAULT 0, receipt TEXT);
        CREATE TABLE IF NOT EXISTS tasks (
          source TEXT NOT NULL, item TEXT NOT NULL, version INTEGER NOT NULL,
          detail TEXT NOT NULL, PRIMARY KEY(source,item));
        CREATE TABLE IF NOT EXISTS coverage (
          source TEXT PRIMARY KEY, complete INTEGER NOT NULL,
          error TEXT NOT NULL DEFAULT '');
        """)
        db.execute("INSERT OR IGNORE INTO intents(action_key,source_version,approved,status) VALUES ('SYN-CARD:turn-in:v1',1,1,'READY')")
    with connect(root / 'remote.db') as db:
        db.execute("CREATE TABLE IF NOT EXISTS submissions (serial INTEGER PRIMARY KEY AUTOINCREMENT, action_key TEXT, receipt TEXT)")

def worker(root, stage):
    """Intentionally hard-exit to emulate a dead process at a precise boundary."""
    with connect(root / 'local.db') as local:
        local.execute("UPDATE intents SET status='IN_FLIGHT', attempts=attempts+1 WHERE action_key='SYN-CARD:turn-in:v1'")
    if stage == 'before_send': os._exit(29)
    # Simulates a destination WITHOUT an idempotency key: each POST creates a row.
    with connect(root / 'remote.db') as remote:
        remote.execute("INSERT INTO submissions(action_key,receipt) VALUES ('SYN-CARD:turn-in:v1','remote-receipt-001')")
    if stage == 'after_remote': os._exit(29)
    with connect(root / 'local.db') as local:
        local.execute("UPDATE intents SET status='CONFIRMED', receipt='remote-receipt-001' WHERE action_key='SYN-CARD:turn-in:v1'")
    if stage == 'after_ack': os._exit(29)

def resume(root, remote_reachable=True, auth_ok=True, remote_version=1):
    """Reconcile in-flight actions; never redo a non-idempotent external POST."""
    with connect(root / 'local.db') as local:
        key, version, approved, state, attempts, receipt = local.execute(
            "SELECT action_key,source_version,approved,status,attempts,receipt FROM intents").fetchone()
        if state == 'CONFIRMED': return 'CONFIRMED'
        if not auth_ok:
            local.execute("UPDATE intents SET status='LOGIN_REQUIRED' WHERE action_key=?", (key,))
            return 'LOGIN_REQUIRED'
        if remote_version != version:
            local.execute("UPDATE intents SET status='REAPPROVAL_REQUIRED' WHERE action_key=?", (key,))
            return 'REAPPROVAL_REQUIRED'
        if not remote_reachable:
            local.execute("UPDATE intents SET status='UNKNOWN_REMOTE' WHERE action_key=?", (key,))
            return 'UNKNOWN_REMOTE'
        with connect(root / 'remote.db') as remote:
            found = remote.execute("SELECT receipt FROM submissions WHERE action_key=?", (key,)).fetchall()
        if len(found) == 1:
            local.execute("UPDATE intents SET status='CONFIRMED',receipt=? WHERE action_key=?", (found[0][0],key))
            return 'CONFIRMED'
        # Zero matching rows does not disprove an in-flight request in an eventually consistent LMS.
        local.execute("UPDATE intents SET status='UNKNOWN_REMOTE' WHERE action_key=?", (key,))
        return 'UNKNOWN_REMOTE'

def scan(root, pages, fail_after_page=None):
    """Synthetic, version-ordered event ingestion with durable incomplete coverage."""
    with connect(root / 'local.db') as local:
        local.execute("INSERT INTO coverage(source,complete,error) VALUES ('SYN-CLASSROOM',0,'in_progress') ON CONFLICT(source) DO UPDATE SET complete=0,error='in_progress'")
        for index,page in enumerate(pages,1):
            for item,version,detail in page:
                local.execute("""INSERT INTO tasks(source,item,version,detail) VALUES ('SYN-CLASSROOM',?,?,?)
                     ON CONFLICT(source,item) DO UPDATE SET version=excluded.version,detail=excluded.detail
                     WHERE excluded.version > tasks.version""",(item,version,detail))
            if fail_after_page == index:
                local.execute("UPDATE coverage SET error='page_timeout',complete=0 WHERE source='SYN-CLASSROOM'")
                return 'INCOMPLETE'
        local.execute("UPDATE coverage SET error='',complete=1 WHERE source='SYN-CLASSROOM'")
    return 'COMPLETE'

def get_state(root):
    with connect(root / 'local.db') as local, connect(root / 'remote.db') as remote:
        local_row = local.execute("SELECT status,attempts,receipt FROM intents").fetchone()
        remote_count = remote.execute('SELECT COUNT(*) FROM submissions').fetchone()[0]
        return dict(status=local_row[0],attempts=local_row[1],receipt=local_row[2],remote_posts=remote_count)

def crash(root, stage):
    p = subprocess.run([sys.executable,__file__, '--worker',str(root),stage],capture_output=True,text=True)
    assert p.returncode == 29, f'unexpected worker exit {p.returncode}: {p.stderr}'
    return p.returncode

def one(stage, **kwargs):
    with tempfile.TemporaryDirectory(prefix='r30d-') as tmp:
        root=Path(tmp); init(root)
        code=crash(root,stage)
        result=resume(root,**kwargs)
        observed=get_state(root)
        return dict(stage=stage,exit_code=code,recovery=result,**observed)

def main():
    checks=[]
    for stage,expected,posts in [("before_send","UNKNOWN_REMOTE",0),("after_remote","CONFIRMED",1),("after_ack","CONFIRMED",1)]:
        x=one(stage)
        assert (x['recovery'],x['remote_posts'],x['attempts']) == (expected,posts,1)
        checks.append({"case":stage,"result":"PASS","observed":x})
    for name,kw,want in [
        ('destination_unreachable',{'remote_reachable':False},'UNKNOWN_REMOTE'),
        ('expired_browser_login',{'auth_ok':False},'LOGIN_REQUIRED'),
        ('changed_requirements',{'remote_version':2},'REAPPROVAL_REQUIRED')]:
        x=one('after_remote',**kw)
        assert (x['recovery'],x['remote_posts'])==(want,1)
        checks.append({"case":name,"result":"PASS","observed":x})
    with tempfile.TemporaryDirectory(prefix='r30d-') as tmp:
        root=Path(tmp); init(root)
        pages=[[('SYN-CARD',1,'formal task'),('SYN-CONFLICT',2,'detail disagrees with to-do')],
               [('SYN-STREAM',1,'ungraded stream-only requirement'),('SYN-PDF',1,'later milestone')]]
        assert scan(root,pages,1)=='INCOMPLETE'
        with connect(root/'local.db') as db:
            assert db.execute('SELECT complete FROM coverage').fetchone()[0]==0
            count_first=db.execute('SELECT COUNT(*) FROM tasks').fetchone()[0]
        assert count_first==2
        assert scan(root,pages)=='COMPLETE'
        assert scan(root,pages)=='COMPLETE'
        scan(root,[[('SYN-CARD',0,'outdated stale version')]])
        with connect(root/'local.db') as db:
            n=db.execute('SELECT COUNT(*) FROM tasks').fetchone()[0]
            version=db.execute("SELECT version FROM tasks WHERE item='SYN-CARD'").fetchone()[0]
        assert n==4 and version==1
        checks.append({'case':'partial_page_resume_dedup_stale_replay','result':'PASS',
            'observed':{'partial_count':count_first,'reconciled_count':n,'stale_version_preserved':version,
                        'coverage_incomplete_during_partial':True}})
    # Deliberately bad recovery baseline: second POST after remote committed but ack was lost.
    with tempfile.TemporaryDirectory(prefix='r30d-') as tmp:
        root=Path(tmp); init(root); crash(root,'after_remote')
        with connect(root/'remote.db') as remote:
            remote.execute("INSERT INTO submissions(action_key,receipt) VALUES ('SYN-CARD:turn-in:v1','remote-receipt-002')")
        x=get_state(root); assert x['remote_posts']==2
        checks.append({'case':'naive_replay_negative_control','result':'PASS',
                       'observed':{'duplicate_remote_posts':2,'illustrative_only':True}})
    summary={'investigated_at':'2026-10-25','kind':'synthetic process-crash SQL fixture; no live LMS/browser',
             'python':sys.version.split()[0],'cases':len(checks),'passed':sum(c['result']=='PASS' for c in checks),
             'checks':checks}
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--worker': worker(Path(sys.argv[2]),sys.argv[3])
    else: main()
