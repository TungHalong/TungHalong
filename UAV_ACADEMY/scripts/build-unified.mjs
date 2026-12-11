// V0.21 deterministic offline assembly. Node.js, no dependencies.
import {readFileSync,writeFileSync} from 'node:fs';
function addSafety(base,p15,p17){
 const out=JSON.parse(JSON.stringify(base));
 for(const pk of [p15,p17]){
  for(const [id,s] of Object.entries(pk.sources)){if(out.sources[id]&&out.sources[id].url!==s.url)throw Error("source id collision "+id);out.sources[id]={...s}}
  for(const k of ["defense","scenarios","lessons","quiz"]){const prior=new Set(out[k].map(x=>x.id));for(const row of pk[k]??[]){if(prior.has(row.id))throw Error("duplicate "+k+":"+row.id);prior.add(row.id);out[k].push({...row})}}
 }
 out.safety_glossary=p17.glossary.map(x=>({...x,review_status:"pending_specialist_review"}));
 out.safetyCard={...p17.safetyCard};
 out.review_policy={status:"pending_specialist_review",note:"Học liệu phòng thủ dân sự và tình huống giả lập đang chờ thẩm định chuyên môn. Không thay thế chỉ dẫn khẩn cấp của cơ quan có thẩm quyền."};
 out.version="0.21.0-safety";
 out.date="2026-12-11";
 const refs=[...out.defense,...out.scenarios,...out.lessons,...out.quiz,...out.safety_glossary].filter(x=>x.source);
 if(refs.some(x=>!out.sources[x.source]||(x.safety_source&&!out.sources[x.safety_source])))throw Error("source integrity");
 if(out.safetyCard.sources.some(x=>!out.sources[x]))throw Error("card source integrity");
 return out;
}
function applySpecPatch(first,patch){
 const m=first.match(/const DATA=(.*?);const engine=/s);if(!m)throw Error("Missing UAV catalog");
 const data=JSON.parse(m[1]);const seen=new Set();
 for(const [id,s] of Object.entries(patch.sources)){if(data.sources[id]&&JSON.stringify(data.sources[id])!==JSON.stringify(s))throw Error("source collision "+id);if(!Array.isArray(s)||!s[1].startsWith("https://"))throw Error("bad source "+id);data.sources[id]=s}
 for(const row of patch.rows){const r=data.records.find(x=>x.id===row.record_id);const p=data.spec_profiles[row.record_id];if(!r||r.domain!=="civil"||r.name!==row.name||!p||!data.sources[row.source_id]||seen.has(row.record_id))throw Error("invalid patch record "+row.record_id);seen.add(row.record_id);
 for(const [key,value] of Object.entries(row.fields)){if(!["weight","dimensions","stabilization","video","slow","photo_format","video_format","photo","sensor"].includes(key)||!p.fields[key]||p.fields[key].value!==null||typeof value!=="string"||!value.trim())throw Error("invalid or nonempty field "+row.record_id+":"+key);p.fields[key]={value,source_id:row.source_id,checked_on:patch.date,status:"manufacturer_published"}}
 const n=Object.values(p.fields).filter(x=>x.value!==null).length;p.status=n===9?"complete_fields":n?"partial_verified":"pending_review";
 }
 return first.replace(m[0],()=> "const DATA="+JSON.stringify(data).replace(/</g,"\\u003c")+";const engine=");
}
function validateIdentityReference(ref){
 if(!ref||ref.schema!=="academy-identity-reference/1"||ref.verified!==false||ref.source_row_count!==216||ref.records.length!==216)throw Error("invalid identity dataset");
 const ids=new Set();
 for(const r of ref.records){
  if(Object.keys(r).sort().join(",")!=="id,kind,label,origin_claim,review_status,source_row"||ids.has(r.id)||r.review_status!=="unverified_user_input"||!Number.isInteger(r.source_row)||r.source_row<1||r.source_row>216||typeof r.origin_claim!=="string"||!r.origin_claim.trim()||!["description_only","designation_claim","possible_multiple_designations"].includes(r.kind)||!(r.label===null||typeof r.label==="string")||(r.label===null)!==(r.kind==="description_only"))throw Error("invalid identity row "+r.id);
  ids.add(r.id);
 }
 if(new Set(ref.records.map(r=>r.source_row)).size!==216||ref.records.filter(r=>r.origin_claim==="Việt Nam").length!==16)throw Error("identity coverage");
 return JSON.parse(JSON.stringify(ref));
}

function validateIdentityReview(review,identity){
 if(review.schema!=="academy-identity-review/1"||!Array.isArray(review.reviews))throw Error("bad review schema");
 const seen=new Set(),levels=["variant_names_confirmed","historical_variant_confirmed","exact_name_confirmed","secondary_name_match","reported_name"];
 for(const [k,s] of Object.entries(review.sources)){if(!s.title||!s.kind||!/^https:\/\//.test(s.url))throw Error("bad review source "+k)}
 for(const r of review.reviews){if(!identity.records.some(x=>x.id===r.record_id)||seen.has(r.record_id)||!levels.includes(r.level)||!r.names.length||!r.refs.length||!r.refs.every(k=>review.sources[k])||r.checked_on!==review.date||!r.note)throw Error("bad review row "+r.record_id);seen.add(r.record_id)}
 return JSON.parse(JSON.stringify(review));
}
function buildUnified(airHtml,extHtml,core,p15,p17,patch,identity,review){
 const first=applySpecPatch(airHtml.match(/<script>([\s\S]*?)<\/script>/)?.[1],patch),ext=extHtml.match(/<script>([\s\S]*?)<\/script>/)?.[1];if(!first||!ext)throw Error("Missing script");
 const data=addSafety(JSON.parse(ext.match(/const DATA=(.*?);\nfunction makeApi/s)[1]),p15,p17);
 data.identity_reference=validateIdentityReference(identity);
 data.identity_review=validateIdentityReview(review,data.identity_reference);
 const end=ext.lastIndexOf('for(const [t,fn] of [["Trang chủ"');if(end<0)throw Error("Extension startup missing");
 let body=ext.slice(ext.indexOf("function makeApi("),end).replace('const api=makeApi(DATA),root=document.getElementById("view"),nav=document.getElementById("nav");','const api=makeApi(DATA),root=airUi.view;').replace('const score=el("p"),values=DATA.checklist.map(()=>false);','const score=el("p"),values=familyProgress;').replace('c.type="checkbox";c.onchange=()=>{values[i]=c.checked;render()}','c.type="checkbox";c.checked=values[i];c.onchange=()=>{values[i]=c.checked;render()}');
 body=body.replace('data.sources).length===40','data.sources).length==='+Object.keys(data.sources).length).replace('data.defense.length===22','data.defense.length===38').replace('h.domain===x).length===5','h.domain===x).length===9').replace('data.scenarios.length===12','data.scenarios.length===36').replace('data.lessons.length===20','data.lessons.length===34').replace('data.quiz.length===22','data.quiz.length===46').replace('q.answer])))===22','q.answer])))===46');
 if(!body.includes("root=airUi.view")||!body.includes("values=familyProgress"))throw Error("Bridge patch failed");
 const tracks=[
 {id:"public",title:"Người dân và gia đình",lessons:["L1","L4","L7","L8","L13","L19"],scenarios:["S01","S09","S12"],questions:["Q4","Q5","Q8","Q11","Q16","Q19"]},
 {id:"school",title:"Học sinh và nhà trường",lessons:["L1","L5","L6","L9","L20"],scenarios:["S02","S09","S11"],questions:["Q1","Q6","Q7","Q14","Q17","Q22"]},
 {id:"coast",title:"Ven biển, ngư dân và khách du lịch",lessons:["L2","L4","L8","L12","L15","L17"],scenarios:["S05","S06","S07","S08"],questions:["Q2","Q5","Q12","Q16","Q18","Q21"]},
 {id:"educator",title:"Cán bộ tuyên truyền",lessons:["L10","L11","L14","L16","L18","L20"],scenarios:["S04","S10","S11","S12"],questions:["Q9","Q10","Q15","Q17","Q20","Q22"]}];
 tracks.push({id:"airborne-risk",title:"Nguy cơ vật thể bay và vật nổ",lessons:p17.lessons.map(x=>x.id),scenarios:p17.scenarios.map(x=>x.id),questions:p17.quiz.map(x=>x.id)});
 const safeJson=o=>JSON.stringify(o).replace(/</g,"\\u003c");
 const second=`const Academy=((air,airUi)=>{\nconst DATA=${safeJson(data)};\nconst familyProgress=DATA.checklist.map(()=>false);\n${body}\n${core}\nreturn createUnifiedAcademy(air,DATA,{root,nav:document.getElementById("academy-nav"),airNav:airUi.nav,stats:document.getElementById("stats"),el,btn,link,start,catalog,defenseView,safety,scenariosView,prepView,legalView,learning,quiz,media,tracks:${safeJson(tracks)},encycloDetail:airUi.encycloDetail,modelView:airUi.modelView,mediaDetail:airUi.mediaDetail,historyDetail:airUi.historyDetail});\n})(DATA,{view:v,nav,encycloDetail,modelView,mediaDetail,historyDetail});`;
 let out=airHtml.slice(0,airHtml.indexOf("<script>")).replace("<title>UAV ACADEMY</title>","<title>UNMANNED SYSTEMS ACADEMY V0.21</title>").replace("<h1>UAV ACADEMY</h1><p>Phổ cập kiến thức hàng không không người lái · V0.11</p>","<h1>UNMANNED SYSTEMS ACADEMY</h1><p>UAV · UGV · USV · UUV | Bách khoa và phòng thủ dân sự · V0.21</p>").replace('<nav id="nav" aria-label="Phân hệ"></nav>','<nav id="academy-nav" aria-label="Điều hướng chính"></nav><nav id="nav" aria-label="Học liệu UAV"></nav>').replace("</style>","[hidden]{display:none!important}#academy-nav{border-bottom:2px solid #b99e68;padding-bottom:10px}#view label{display:block;padding:5px}#view details,#view fieldset{margin:10px 0;padding:12px;border:1px solid #cbd5ce;border-radius:8px}#view textarea{width:100%;font:13px monospace}#view button:focus-visible,#academy-nav button:focus-visible{outline:3px solid #b99e68;outline-offset:2px}</style>");
 if(!out.includes('id="academy-nav"'))throw Error("Main navigation patch failed");
 return out+"<script>"+first+"</script><script>"+second+"</script></body></html>\n";
}
const read=p=>readFileSync(new URL(p,import.meta.url),'utf8');
const out=buildUnified(read('../legacy/index-v0.11.html'),read('../multidomain/index.html'),read('../core/unified.js'),JSON.parse(read('../research/defense_civil_safety_v0.15.json')),JSON.parse(read('../research/airborne_explosive_risk_education_v0.17.json')),JSON.parse(read('../research/civil_spec_patch_v0.19.json')),JSON.parse(read('../research/identity_reference_v0.20.json')),JSON.parse(read('../research/identity_review_v0.21.json')));
writeFileSync(new URL('../index.html',import.meta.url),out);
console.log('Built V0.21: '+out.length+' characters');
