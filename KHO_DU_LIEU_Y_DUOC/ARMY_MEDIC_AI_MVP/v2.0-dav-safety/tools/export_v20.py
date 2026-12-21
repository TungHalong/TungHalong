"""Export only public documentary data; no application or patient database."""
import csv,json,sqlite3,sys,hashlib,shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import national_drugs_v20 as n,drug_evidence_v20 as e,withdrawal_v20 as w,company_v20 as co,market_drugs_v17 as m
ROOT=Path(__file__).resolve().parents[1]
def cell(x):
 if isinstance(x,(list,dict)):x=json.dumps(x,ensure_ascii=False,separators=(',',':'))
 return "'"+x if isinstance(x,str) and x[:1] in '=+-@\t\r' else x
def write(path,rows):
 with path.open('x',encoding='utf-8-sig',newline='') as f:
  out=csv.DictWriter(f,fieldnames=list(rows[0]));out.writeheader()
  for r in rows:out.writerow({k:cell(v) for k,v in r.items()})
def run(dst):
 dst=Path(dst);dst.mkdir(parents=True,exist_ok=False)
 s=n.export(dst/'national.sqlite',dst/'national.csv')
 with sqlite3.connect(dst/'national.sqlite') as c:
  e.setup(c);s['evidence_index']=e.stats(c)
  write(dst/'composition_index.csv',[{'composition_literal_NFC_whitespace_only':k,'documentary_row_count':v,'clinical_equivalence':'NOT_ESTABLISHED'} for k,v in c.execute("SELECT composition_key,count(*) FROM evidence_projection_v20 WHERE composition_key<>'' GROUP BY composition_key ORDER BY composition_key")])
  c.execute('CREATE TABLE public_company_observations_v20(id TEXT PRIMARY KEY,row_json TEXT NOT NULL,row_sha TEXT NOT NULL)')
  old=json.loads((ROOT/'data/market_v17/company_catalog.json').read_text());new=co.inputs()
  for r in new:co.validate(r)
  rows=old+new
  for r in rows:c.execute('INSERT INTO public_company_observations_v20 VALUES(?,?,?)',(r['id'],m.canonical(r),m.sha(r)))
  write(dst/'company_observations.csv',[dict(r,row_sha256=m.sha(r)) for r in rows])
  write(dst/'withdrawal_number_mentions.csv',[dict(r,row_sha256=m.sha(r)) for r in w.inputs()['rows']])
  s['company_observations']=len(rows)
  assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
  assert {x[0] for x in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}=={'national_dav_v19','national_additions_v20','withdrawal_mentions_v20','evidence_projection_v20','public_company_observations_v20'}
 for name in ['coverage.json','quarantine.json','withdrawal_mentions.json','company_additions.json']:
  shutil.copy2(ROOT/'data/national_v20'/name,dst/name)
 (dst/'stats.json').write_text(json.dumps(s,ensure_ascii=False,indent=2))
 (dst/'cumulative_coverage.json').write_text(json.dumps(n.coverage(),ensure_ascii=False,indent=2))
 shutil.copy2(ROOT/'DATA_DAV_V20.md',dst/'README.md')
 (dst/'SHA256SUMS.txt').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in sorted(dst.iterdir())))
 return s
if __name__=='__main__':print(json.dumps(run(sys.argv[1]),ensure_ascii=False,indent=2))
