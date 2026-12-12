// Original, dependency-free educational bibliography intake. No network or file access.
export function stageEducationalReferences(raw, allowedUrls) {
  if(typeof raw!=="string"||raw.length>1000000)return {accepted:[],errors:[{row:null,code:"INVALID_INPUT_SIZE"}],readyForPublication:false};
  let rows;try{rows=JSON.parse(raw.replace(/^\uFEFF/,""));}catch{return {accepted:[],errors:[{row:null,code:"INVALID_JSON"}],readyForPublication:false};}
  if(!Array.isArray(rows)||rows.length>1000)return {accepted:[],errors:[{row:null,code:"INVALID_BATCH"}],readyForPublication:false};
  const allowed=new Set(allowedUrls),ids=new Set(),urls=new Set(),accepted=[],errors=[];
  const required=["id","title","publisher","url","category","rights","status","checked_on"];
  for(let i=0;i<rows.length;i++){
    const row=rows[i],err=(code)=>errors.push({row:i+1,code});
    if(!row||typeof row!=="object"||Array.isArray(row)||Object.keys(row).length!==required.length||!required.every(k=>Object.prototype.hasOwnProperty.call(row,k))){err("INVALID_FIELDS");continue;}
    if(!required.every(k=>typeof row[k]==="string")){err("INVALID_TYPES");continue;}
    const r=Object.fromEntries(required.map(k=>[k,row[k].trim().normalize("NFC")]));
    if(!/^EDU-[0-9]{3,6}$/.test(r.id)){err("INVALID_ID");continue;}
    if(!r.title||r.title.length>300||!r.publisher||r.publisher.length>150||/[\x00-\x1f\x7f<>]/.test(r.title+r.publisher)||/^[=+@-]/.test(r.title)||/^[=+@-]/.test(r.publisher)){err("INVALID_LABEL");continue;}
    if(!/^https:\/\/[A-Za-z0-9.-]+\/[^\s]*$/.test(r.url)||!allowed.has(r.url)){err("URL_NOT_REVIEWED");continue;}
    if(!["education","science","metadata"].includes(r.category)){err("INVALID_CATEGORY");continue;}
    if(r.rights!=="reference_only"||r.status!=="pending_human_review"){err("REVIEW_GATE");continue;}
    if(!/^\d{4}-\d{2}-\d{2}$/.test(r.checked_on)){err("INVALID_DATE");continue;}
    const d=new Date(r.checked_on+"T00:00:00Z");
    if(!Number.isFinite(d.getTime())||d.toISOString().slice(0,10)!==r.checked_on){err("INVALID_DATE");continue;}
    if(ids.has(r.id)){err("DUPLICATE_ID");continue;}
    if(urls.has(r.url)){err("DUPLICATE_URL");continue;}
    ids.add(r.id);urls.add(r.url);accepted.push({...r,local_asset:null});
  }
  return {accepted,errors,readyForPublication:false};
}
