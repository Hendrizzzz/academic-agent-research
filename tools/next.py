#!/usr/bin/env python3
import csv,pathlib,argparse
ROOT=pathlib.Path(__file__).resolve().parent.parent
def manifest():
 with (ROOT/'manifest.csv').open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def done(id):
 p=ROOT/'results'/f'{id}.md'
 if not p.is_file():return False
 s=p.read_text(encoding='utf-8')
 return s.startswith('---') and 'status: done' in s.splitlines() and len(s.splitlines())>=24 and 'Not started.' not in s
def ready(kind=None):
 for r in manifest():
  if kind and kind!=r['kind']:continue
  if done(r['id']):continue
  if all(done(x) for x in r['depends_on'].split(',') if x):yield r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--kind',choices=['investigation','reconciliation','cross_audit']);p.add_argument('--limit',type=int,default=12);a=p.parse_args();r=list(ready(a.kind));print(len(r),'ready')
 for x in r[:a.limit]:print(x['id'],x['priority'],x['title'],x['prompt_file'])
