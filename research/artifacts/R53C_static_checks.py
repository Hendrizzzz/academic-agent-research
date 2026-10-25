from pathlib import Path
from bs4 import BeautifulSoup
import sys
p=Path(sys.argv[1] if len(sys.argv)>1 else 'R53C_accessible_task_reader.html')
text=p.read_text(encoding='utf-8')
s=BeautifulSoup(text,'html.parser')
ids={x.get('id') for x in s.find_all(id=True)}
checks=[]
def add(name,ok,detail=''): checks.append((name,bool(ok),detail))
add('page language declared', bool(s.html and s.html.get('lang')), str(s.html.get('lang') if s.html else None))
add('exactly one h1', len(s.find_all('h1'))==1, str(len(s.find_all('h1'))))
add('main landmark exists', s.find('main') is not None)
add('navigation is named', all(n.get('aria-label') or n.get('aria-labelledby') for n in s.find_all('nav')))
add('articles have valid accessible labels', all(a.get('aria-labelledby') in ids for a in s.find_all('article')))
add('native disclosure used', len(s.find_all('details'))>0 and all(d.find('summary') for d in s.find_all('details')))
add('all images have alt text', all(i.has_attr('alt') for i in s.find_all('img')), f"images={len(s.find_all('img'))}")
add('no script dependency', len(s.find_all('script'))==0, f"scripts={len(s.find_all('script'))}")
add('reduced-motion preference handled', '@media (prefers-reduced-motion: reduce)' in text)
add('forced-colors preference handled', '@media (forced-colors: active)' in text)
add('viewport metadata present', bool(s.find('meta',attrs={'name':'viewport'})))
add('skip link target exists', bool(s.select_one('a.skip[href="#main"]')) and 'main' in ids)
for name,ok,detail in checks:
    print(('PASS' if ok else 'FAIL'), '-', name, (f'({detail})' if detail else ''))
print(f"SUMMARY {sum(ok for _,ok,_ in checks)}/{len(checks)} checks passed")
sys.exit(0 if all(ok for _,ok,_ in checks) else 1)
