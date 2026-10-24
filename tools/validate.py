#!/usr/bin/env python3
import csv,pathlib,collections,sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
def rows(path):
 with (ROOT/path).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
active=rows('research/ACTIVE_MANIFEST.csv')
archive=rows('manifest.csv')
errors=[]
expected={'investigation':250,'synthesis':50,'cross_audit':16}
kinds=dict(collections.Counter(r['kind'] for r in active))
if kinds!=expected:errors.append('Active counts: '+str(kinds))
if len(archive)!=444:errors.append('Original idea bank changed: '+str(len(archive)))
allids={r['id'] for r in active}
if len(allids)!=316:errors.append('Duplicate active IDs')
for r in active:
 p=ROOT/r['prompt_file']
 if not p.is_file() or len(p.read_text(encoding='utf-8'))<500:errors.append('Missing or weak prompt: '+r['id'])
 deps=[x for x in r['depends_on'].split(',') if x]
 if (r['kind']=='investigation')==bool(deps):errors.append('Incorrect dependency shape: '+r['id'])
 if any(x not in allids for x in deps):errors.append('Broken dependency: '+r['id'])
 if r['status']!='unstarted':errors.append('Unsupported status: '+r['id'])
t=dict(collections.Counter(r['track'] for r in active if r['kind']=='investigation'))
want=dict(classroom=30,experience=25,ux=35,product=25,web=30,models=20,stack=20,continuity=20,delivery=15,safety=15,invention=15)
if t!=want:errors.append('Wrong topic allocation '+str(t))
print('PASS' if not errors else 'FAIL', 'Active',len(active),kinds,'Archive',len(archive))
for e in errors:print('ERROR',e)
sys.exit(bool(errors))
