// The four groups are exclusive. A box is never promoted to a model.
export function geometryLevel(r){
  if(r.structure?.glb && r.structure.mesh) return "mesh";
  if(r.measures?.some(m=>m.kind==="khung" && m.values.length===3 && m.values.every(v=>Number.isFinite(v)&&v>0))) return "box";
  if(r.measures?.some(m=>m.values.length>0 && m.values.every(v=>Number.isFinite(v)&&v>0))) return "partial";
  return "missing";
}
export function normalizeLabel(s){
  return String(s??'').normalize('NFD').toLowerCase().replace(/đ/g,'d')
    .replace(/[\u0300-\u036f]/g,'').replace(/[^\p{L}\p{N}]/gu,'');
}
export function reconcile(candidates,records){
  const people=new Set(), ids=new Set();
  for(const r of records){
    if(!r.id||ids.has(r.id))throw Error('Duplicate or empty record ID');
    ids.add(r.id);
  }
  return candidates.map(c=>{
    if(!c.candidate_id||people.has(c.candidate_id))throw Error('Duplicate or empty candidate ID');
    people.add(c.candidate_id);
    const name=normalizeLabel(c.name);
    if(!name)throw Error('Missing candidate name');
    const rows=records.filter(r=>r.d===c.category);
    const match=(r,n)=>[n,normalizeLabel(r.maker)+n].includes(normalizeLabel(r.name));
    let hits=rows.filter(r=>match(r,name));
    let result=hits.length===1?'exact':hits.length?'ambiguous':'unmatched';
    if(!hits.length && c.name.includes('/')){
      const parts=c.name.split('/').map(normalizeLabel).filter(Boolean);
      hits=rows.filter(r=>parts.some(x=>match(r,x)));
      if(hits.length)result='combined';
    }
    if(!hits.length){
      // Only suggest a product family when the catalogue explicitly uses a hyphenated suffix.
      hits=rows.filter(r=>r.name.includes('-') && match({name:r.name.slice(0,r.name.lastIndexOf('-')),maker:r.maker},name));
      if(hits.length)result='family';
    }
    return {...c,result,records:hits.map(r=>r.id),reviewRequired:true};
  });
}
export function csvText(rows){
  const safe=v=>{
    let t=String(v??'');
    if(/^[\s\uFEFF]*[=+\-@]/.test(t))t="'"+t;
    return '"'+t.replaceAll('"','""')+'"';
  };
  return '\uFEFF'+rows.map(row=>row.map(safe).join(',')).join('\r\n')+'\r\n';
}
export function readReview(raw,sourceIds){
  if(typeof raw!=='string'||raw.length>300000)throw Error("Dữ liệu quá lớn");
  const p=JSON.parse(raw);
  if(!p||p.schema!=='atlas-review/1'||!Array.isArray(p.rows)||p.rows.length>sourceIds.length)throw Error('Sai cấu trúc');
  const records=Object.create(null);
  for(const r of p.rows){
    if(!r||!sourceIds.includes(r.id)||Object.hasOwn(records,r.id)||
      !['pending','check','hold','match'].includes(r.value)||
      typeof r.note!=='string'||r.note.length>500)throw Error("Sai mã hoặc nội dung");
    records[r.id]={id:r.id,value:r.value,note:r.note};
  }
  return records;
}
