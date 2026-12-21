"""Create standalone public data exports; never include an application database."""
import json,csv,sqlite3,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import national_drugs_v19 as n,drug_evidence_v19 as e
def run(dst):
 dst=Path(dst);dst.mkdir(parents=True,exist_ok=False)
 s=n.export(dst/'national.sqlite',dst/'national.csv')
 with sqlite3.connect(dst/'national.sqlite') as c:
  e.setup(c);s['evidence_index']=e.stats(c)
  with (dst/'composition_index.csv').open('x',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f);w.writerow(['composition_literal_NFC_whitespace_only','documentary_row_count','clinical_equivalence'])
   for k,count in c.execute("SELECT composition_key,count(*) FROM evidence_projection_v19 WHERE composition_key<>'' GROUP BY composition_key ORDER BY composition_key"):
    w.writerow([("'"+k if k[:1] in '=+-@\t\r' else k),count,'NOT_ESTABLISHED'])
  assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
  assert {x[0] for x in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}=={'national_dav_v19','evidence_projection_v19'}
 (dst/'stats.json').write_text(json.dumps(s,ensure_ascii=False,indent=2))
 (dst/'coverage_v19.json').write_text(json.dumps(n.coverage(),ensure_ascii=False,indent=2))
 return s
if __name__=='__main__':print(json.dumps(run(sys.argv[1]),ensure_ascii=False,indent=2))
