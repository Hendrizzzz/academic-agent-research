#!/usr/bin/env python3
import sys,csv,pathlib
root=pathlib.Path(__file__).resolve().parent.parent
with (root/'manifest.csv').open(encoding='utf-8',newline='') as f:rs=list(csv.DictReader(f))
if len(sys.argv)!=2:raise SystemExit('Usage: python tools/start_result.py R01A')
r=next((r for r in rs if r['id']==sys.argv[1]),None)
if not r:raise SystemExit('Unknown task ID')
p=root/r['result_file'];p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise SystemExit('Already exists')
s=(root/'results/REPORT_TEMPLATE.md').read_text(encoding='utf-8').replace('REPLACE_WITH_TASK_ID',r['id'])
p.write_text(s,encoding='utf-8');print(p)
