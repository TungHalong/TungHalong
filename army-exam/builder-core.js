// Original offline blueprint builder. Demo only; checksum is not a signature.
const ExamBuilder=(function makeBuilder(){
 const keys=["category","topic","difficulty","competency","type"],shuffleTypes=["single","multi","audio_choice","video_choice","video_checkpoint"],plain=x=>x!==null&&typeof x==="object"&&!Array.isArray(x),int=(n,a,b)=>Number.isInteger(n)&&n>=a&&n<=b,txt=(s,n)=>typeof s==="string"&&s.trim().length>0&&s.length<=n,clone=x=>JSON.parse(JSON.stringify(x)),unique=a=>new Set(a).size===a.length,fail=m=>{throw Error(m)},own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
 const id=x=>typeof x==="string"&&/^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/.test(x)&&!["constructor","prototype","__proto__","toString","valueOf","hasOwnProperty"].includes(x);
 const canon=x=>x===null||typeof x!=="object"?JSON.stringify(x):Array.isArray(x)?"["+x.map(canon).join(",")+"]":"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";
 function checksum(x){let h=2166136261;const s=canon(x);for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return (h>>>0).toString(16).padStart(8,"0")}
 function freeze(x){if(x&&typeof x==="object"&&!Object.isFrozen(x)){for(const v of Object.values(x))freeze(v);Object.freeze(x)}return x}
 function normalize(b,E){
  if(!plain(b)||!txt(b.title,160)||!int(b.durationMinutes,1,180)||!int(b.formCount,1,10)||!["allow","disjoint"].includes(b.reuse)||typeof b.shuffleOptions!=="boolean"||!Array.isArray(b.rows)||!int(b.rows.length,1,25))fail("Ma trận: cần tên, 1–180 phút, 1–10 mã đề, 1–25 ô.");
  const rows=b.rows.map(r=>{
   if(!plain(r)||!id(r.id)||!int(r.count,1,100)||!int(r.points,1,100))fail("Ô ma trận cần mã, số câu và điểm nguyên từ 1 đến 100.");
   const out={id:r.id,count:r.count,points:r.points};
   for(const k of keys){if(!txt(r[k],120))fail("Thiếu bộ lọc "+k);out[k]=r[k].trim()}
   if(out.difficulty!=="*"&&!["easy","medium","hard"].includes(out.difficulty)||out.competency!=="*"&&!["recall","understand","apply"].includes(out.competency)||out.type!=="*"&&!E.types.includes(out.type))fail("Bộ lọc độ khó, năng lực hoặc dạng câu không hợp lệ.");
   return out;
  });
  if(!unique(rows.map(r=>r.id)))fail("Trùng mã ô ma trận.");
  const count=rows.reduce((s,r)=>s+r.count,0),maxPoints=rows.reduce((s,r)=>s+r.count*r.points,0);
  if(count>100||count*b.formCount>500||maxPoints>1000)fail("Tối đa 100 câu/mã, 500 lượt câu toàn gói, 1000 điểm/mã.");
  return {title:b.title.trim(),durationMinutes:b.durationMinutes,formCount:b.formCount,reuse:b.reuse,shuffleOptions:b.shuffleOptions,rows,count,maxPoints};
 }
 function eligible(state,S,E){
  const restored=S.restore(state);
  const entries=restored.records.filter(r=>S.last(r).phase==="approved_demo"&&S.last(r).entry.source.kind==="synthetic").map(r=>{const h=S.last(r);if(!E.validate(h.entry.question))fail("Câu đã duyệt thử không tương thích.");return {id:r.id,version:h.version,entry:clone(h.entry)}});
  if(entries.length>1000)fail("Nguyên mẫu xử lý tối đa 1000 câu đủ điều kiện.");
  return entries.sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0);
 }
 function matches(s,r){return keys.every(k=>r[k]==="*"||r[k]===(k==="type"?s.entry.question.type:s.entry[k]))}
 function available(pool,b){return b.rows.map(r=>({id:r.id,required:r.count*(b.reuse==="disjoint"?b.formCount:1),available:pool.filter(s=>matches(s,r)).length}))}
 function random(seed){let a=seed>>>0;return ()=>{a=(a+0x6d2b79f5)>>>0;let t=a;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return ((t^t>>>14)>>>0)/4294967296}}
 function shuffle(arr,rnd){const x=[...arr];for(let i=x.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[x[i],x[j]]=[x[j],x[i]]}return x}
 function allocate(pool,b,formIndices,rnd){
  const candidates=new Map(b.rows.map(r=>[r.id,shuffle(pool.filter(s=>matches(s,r)).map(s=>s.id),rnd)]));
  const slots=formIndices.flatMap(f=>b.rows.flatMap(r=>Array.from({length:r.count},(_,i)=>({f,row:r.id,index:i}))));
  const ordered=[...slots].sort((a,b)=>candidates.get(a.row).length-candidates.get(b.row).length);
  const owners=new Map(),assigned=new Map();
  function augment(slot,seen){
   for(const qid of candidates.get(slot.row)){
    if(seen.has(qid))continue;seen.add(qid);
    const prior=owners.get(qid);
    if(!prior||augment(prior,seen)){owners.set(qid,slot);assigned.set(slot,qid);return true}
   }
   return false;
  }
  for(const slot of ordered)if(!augment(slot,new Set()))fail("Không đủ tổ hợp câu hỏi cho ô "+slot.row+" của mã "+(slot.f+1)+". Kiểm tra các ô chồng lấn hoặc giảm yêu cầu một cách chủ động.");
  return slots.map(slot=>({f:slot.f,rowId:slot.row,questionId:assigned.get(slot)}));
 }
 function build(state,input,seed,S,E){
  if(!int(seed,0,4294967295))fail("Seed phải là số nguyên 0–4294967295.");
  const b=normalize(input,E),pool=eligible(state,S,E),rnd=random(seed);
  for(const x of available(pool,b))if(x.available<x.required)fail("Ô "+x.id+" thiếu câu: cần "+x.required+", có "+x.available+".");
  const fs=Array.from({length:b.formCount},(_,i)=>i),chosen=b.reuse==="disjoint"?allocate(pool,b,fs,rnd):fs.flatMap(f=>allocate(pool,b,[f],rnd)),map=new Map(pool.map(s=>[s.id,s]));
  const forms=fs.map(f=>({id:"M"+String(f+1).padStart(2,"0"),items:shuffle(chosen.filter(x=>x.f===f),rnd).map(({rowId,questionId})=>{
   const q=map.get(questionId).entry.question;
   return {rowId,questionId,optionOrder:b.shuffleOptions&&shuffleTypes.includes(q.type)?shuffle(q.options.map(o=>o.id),rnd):null};
  })}));
  const used=new Set(forms.flatMap(f=>f.items.map(i=>i.questionId)));
  const payload={schemaVersion:1,kind:"army-exam-locked-demo-package",status:"demo",seed,blueprint:b,bank:pool.filter(s=>used.has(s.id)),forms};
  if(JSON.stringify(payload).length>12e6)fail("Gói đề vượt 12 triệu ký tự; giảm số tư liệu nhúng.");
  return verify({...payload,checksum:checksum(payload)},S,E);
 }
 function verify(packet,S,E){
  if(!plain(packet)||packet.schemaVersion!==1||packet.kind!=="army-exam-locked-demo-package"||packet.status!=="demo"||!int(packet.seed,0,4294967295)||!Array.isArray(packet.bank)||!int(packet.bank.length,1,500)||!Array.isArray(packet.forms)||JSON.stringify(packet).length>12e6)fail("Gói đề không hợp lệ.");
  const {checksum:given,...payload}=packet;
  if(typeof given!=="string"||given!==checksum(payload))fail("Mã đối chiếu nội dung không khớp.");
  const b=normalize(packet.blueprint,E);if(canon(b)!==canon(packet.blueprint)||packet.forms.length!==b.formCount)fail("Ma trận không nhất quán.");
  const bank=new Map();
  for(const s of packet.bank){
   if(!plain(s)||!id(s.id)||bank.has(s.id)||!int(s.version,1,20000)||s.entry?.source?.kind!=="synthetic")fail("Ảnh chụp câu hỏi không hợp lệ.");
   const e=S.entry(s.entry);if(e.question.id!==s.id||!E.validate(e.question)||canon(e)!==canon(s.entry))fail("Nội dung câu hỏi không nhất quán.");
   bank.set(s.id,s);
  }
  const used=new Set(),seenGlobal=new Set(),rowMap=new Map(b.rows.map(r=>[r.id,r]));
  for(let f=0;f<packet.forms.length;f++){
   const form=packet.forms[f];
   if(!plain(form)||form.id!=="M"+String(f+1).padStart(2,"0")||!Array.isArray(form.items)||form.items.length!==b.count||!unique(form.items.map(i=>i?.questionId)))fail("Mã đề hoặc số câu không hợp lệ.");
   const counts=new Map(b.rows.map(r=>[r.id,0]));
   for(const i of form.items){
    if(!plain(i)||!bank.has(i.questionId)||!rowMap.has(i.rowId))fail("Tham chiếu câu hỏi hoặc ô không hợp lệ.");
    const s=bank.get(i.questionId),r=rowMap.get(i.rowId),q=s.entry.question;
    if(!matches(s,r))fail("Câu hỏi không đúng bộ lọc ma trận.");
    if(b.reuse==="disjoint"&&seenGlobal.has(s.id))fail("Trùng câu giữa các mã đề không cho phép dùng lại.");
    seenGlobal.add(s.id);used.add(s.id);counts.set(r.id,counts.get(r.id)+1);
    if(b.shuffleOptions&&shuffleTypes.includes(q.type)){const ids=q.options.map(o=>o.id);if(!Array.isArray(i.optionOrder)||i.optionOrder.length!==ids.length||!unique(i.optionOrder)||!i.optionOrder.every(v=>ids.includes(v)))fail("Thứ tự đáp án không hợp lệ.")}
    else if(i.optionOrder!==null)fail("Không được đảo phương án dạng này.");
   }
   for(const r of b.rows)if(counts.get(r.id)!==r.count)fail("Số lượng theo ô ma trận không đúng.");
  }
  if(used.size!==bank.size)fail("Gói chứa câu không dùng.");
  return freeze(clone(packet));
 }
 function materialize(packet,formId,S,E){
  const p=verify(packet,S,E),f=p.forms.find(f=>f.id===formId);if(!f)fail("Không tìm thấy mã đề.");
  const bank=new Map(p.bank.map(s=>[s.id,s])),rows=new Map(p.blueprint.rows.map(r=>[r.id,r]));
  const questions=f.items.map(i=>{const q=clone(bank.get(i.questionId).entry.question);q.maxPoints=rows.get(i.rowId).points;if(i.optionOrder){const opts=new Map(q.options.map(o=>[o.id,o]));q.options=i.optionOrder.map(id=>opts.get(id))}if(!E.validate(q))fail("Câu sau phân bổ không hợp lệ.");return q});
  return {questions,durationMinutes:p.blueprint.durationMinutes,formId:f.id,packageChecksum:p.checksum};
 }
 function overlaps(p){return p.forms.flatMap((a,i)=>p.forms.slice(i+1).map(b=>({a:a.id,b:b.id,shared:a.items.filter(q=>b.items.some(t=>t.questionId===q.questionId)).length,total:a.items.length})))}
 function distribution(p){const bank=new Map(p.bank.map(s=>[s.id,s]));return p.forms.map(f=>({id:f.id,rows:p.blueprint.rows.map(r=>({id:r.id,count:f.items.filter(i=>i.rowId===r.id).length,points:r.count*r.points})),difficulty:Object.fromEntries(["easy","medium","hard"].map(d=>[d,f.items.filter(i=>bank.get(i.questionId).entry.difficulty===d).length]))}))}
 function sampleState(questions,S){let state=S.blank(),at="2026-12-08T00:00:00.000Z";for(const q of questions){const group=q.id.startsWith("V3")?"Đa phương tiện":q.id.startsWith("S4")?"Nghiệp vụ giả lập":"Hành chính – dữ liệu";const entry={question:q,category:group,topic:group,difficulty:group==="Nghiệp vụ giả lập"?"medium":"easy",competency:group==="Nghiệp vụ giả lập"?"apply":"understand",source:{kind:"synthetic",title:"Câu mẫu tự biên soạn; duyệt mô phỏng",locator:"DEMO-V06"}};state=S.apply(state,q.id,"create",entry,at);state=S.apply(state,q.id,"submit",null,at);state=S.apply(state,q.id,"approve",null,at)}return state}
 function clock(deadline,now){return deadline===null?null:Math.max(0,Math.ceil((deadline-now)/1000))}
 return {keys,shuffleTypes,normalize,eligible,matches,available,build,verify,materialize,overlaps,distribution,sampleState,checksum,clock};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=ExamBuilder;
if(typeof window!=="undefined")window.ExamBuilder=ExamBuilder;
