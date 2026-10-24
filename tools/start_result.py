#!/usr/bin/env python3
import pathlib,csv,sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
with (ROOT/'research/ACTIVE_MANIFEST.csv').open(encoding='utf-8',newline='') as f:records=list(csv.DictReader(f))
if len(sys.argv)!=2:raise SystemExit('Usage: python tools/start_result.py R31A')
row=next((r for r in records if r['id']==sys.argv[1]),None)
if row is None:raise SystemExit('Unknown active task ID')
p=ROOT/row['result_file'];p.parent.mkdir(parents=True,exist_ok=True)
if p.exists():raise SystemExit('Result already exists')
content=(ROOT/'results/REPORT_TEMPLATE.md').read_text(encoding='utf-8').replace('REPLACE_WITH_TASK_ID',row['id'])
p.write_text(content,encoding='utf-8')
print(p)
