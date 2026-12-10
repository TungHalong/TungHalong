#!/usr/bin/env python3
"""Create an offline, independent UI source package from the starter."""
import argparse,json,re,shutil,html
from pathlib import Path
B=Path(__file__).resolve().parent
T=json.loads((B/'design-tokens.json').read_text())['themes']; THEMES={x['id']:x['name'] for x in T}
PATTERNS=['registry','ledger','board','calendar','document','dashboard','portal','editorial']
a=argparse.ArgumentParser(description=__doc__);a.add_argument('--list-themes',action='store_true');a.add_argument('--id');a.add_argument('--title');a.add_argument('--pattern',choices=PATTERNS,default='registry');a.add_argument('--theme',default='armysteel');a.add_argument('--sections',nargs='+',default=['Danh mục A','Danh mục B','Danh mục C']);a.add_argument('--out');p=a.parse_args()
if p.list_themes:
 for k,v in THEMES.items(): print(k+'\t'+v)
 raise SystemExit(0)
if not p.id or not re.fullmatch(r'[a-z0-9_-]{1,80}',p.id):a.error('--id must match [a-z0-9_-]{1,80}')
if not p.title or not p.title.strip() or not p.out:a.error('--title and --out are required')
if p.theme not in THEMES:a.error('Unknown theme; use --list-themes')
if any(not s.strip() for s in p.sections) or len(set(p.sections))!=len(p.sections):a.error('Sections must be nonempty and unique')
out=Path(p.out).resolve();src=(B/'packages/starter').resolve()
if out.exists() or src in out.parents:a.error('Output must be a new folder outside the starter')
shutil.copytree(src,out)
profile={'id':p.id,'label':p.title,'pattern':p.pattern,'workspaceLabel':'Không gian nghiệp vụ','defaultTheme':p.theme,'sections':p.sections,'designName':'Custom Standalone UI','v13References':[]}
encoded=json.dumps(profile,ensure_ascii=False,indent=2)
(out/'ui/profile.json').write_text(encoded,encoding='utf-8');(out/'ui/profile.js').write_text('window.AH_PROFILE='+encoded+';\n',encoding='utf-8')
for name in ['demo.html','index.html']:
 f=out/name;f.write_text(re.sub(r'<title>.*?</title>',lambda m:'<title>'+html.escape(p.title)+' — UI độc lập</title>',f.read_text(),count=1),encoding='utf-8')
(out/'README.md').write_text(f'# {p.title}\n\nUI độc lập `{p.id}` · `{p.pattern}` · `{p.theme}`. Mở demo.html để xem giả lập, index.html để xem UI trống. Xem INTEGRATION.md.\n',encoding='utf-8')
print(out)
