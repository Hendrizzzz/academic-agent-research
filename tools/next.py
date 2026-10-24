#!/usr/bin/env python3
import argparse,csv,pathlib,collections
ROOT=pathlib.Path(__file__).resolve().parent.parent
def manifest(archive=False):
 path=ROOT/('manifest.csv' if archive else 'research/ACTIVE_MANIFEST.csv')
 with path.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def done(id):
 p=ROOT/'results'/f'{id}.md'
 if not p.is_file():return False
 s=p.read_text(encoding='utf-8')
 return s.startswith('---') and 'status: done' in s.splitlines() and len(s.splitlines())>=24 and 'Not started.' not in s
def ready(kind=None,archive=False):
 for r in manifest(archive):
  if kind and r['kind']!=kind:continue
  if done(r['id']):continue
  if all(done(dep) for dep in r['depends_on'].split(',') if dep):yield r
def balanced(rows):
 pri={'P0':0,'P1':1,'P2':2,'P3':3}
 queue=[]
 for level in sorted({r['priority'] for r in rows},key=lambda p:pri.get(p,9)):
  by=collections.OrderedDict()
  for row in sorted((r for r in rows if r['priority']==level),key=lambda r:r['id']):
   by.setdefault(row.get('track') or row['domain'],[]).append(row)
  while any(by.values()):
   for key in list(by):
    if by[key]:queue.append(by[key].pop(0))
 return queue
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--kind',choices=['investigation','synthesis','cross_audit','reconciliation'])
 p.add_argument('--limit',type=int,default=16)
 p.add_argument('--archive',action='store_true',help='Original archived 444-unit research bank')
 args=p.parse_args()
 items=balanced(list(ready(args.kind,archive=args.archive)))
 print(f'{len(items)} ready; {len(manifest(args.archive))} total manifest entries; showing {min(len(items),args.limit)}')
 for r in items[:args.limit]:
  print(r['id'],r['priority'],r.get('track','archive'),r['title'],r['prompt_file'])
