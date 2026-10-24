#!/usr/bin/env python3
import csv,pathlib,sys,collections
root=pathlib.Path(__file__).resolve().parent.parent
with (root/'manifest.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
ids={r['id'] for r in rows};errors=[]
if len(ids)!=len(rows):errors.append('Duplicate task IDs')
for r in rows:
 p=root/r['prompt_file']
 if not p.is_file() or len(p.read_text(encoding='utf-8'))<500:errors.append('Missing/inadequate '+r['id'])
 if r['status']!='unstarted':errors.append('Incorrect status '+r['id'])
 ds=[x for x in r['depends_on'].split(',') if x]
 if (r['kind']=='investigation')==bool(ds):errors.append('Wrong independence/gating '+r['id'])
 if any(x not in ids for x in ds):errors.append('Unknown prereq '+r['id'])
actual=dict(collections.Counter(r['kind'] for r in rows));expected={'investigation':350,'reconciliation':70,'cross_audit':24}
if actual!=expected:errors.append('Wrong counts '+str(actual))
print('PASS' if not errors else 'FAIL',len(rows),'rows',actual)
for e in errors:print(e)
sys.exit(bool(errors))
