// ARMY EXAM V0.4 original scenario and practice core
const ExamScenario=(function makeScenario(){
 const types=["scenario_branch","form_fill","dossier_audit"],plain=x=>x!==null&&typeof x==="object"&&!Array.isArray(x),finite=x=>typeof x==="number"&&Number.isFinite(x),text=(s,n=2000)=>typeof s==="string"&&s.trim().length>0&&s.length<=n,norm=s=>s.normalize("NFC").trim().replace(/\s+/g," ").toLocaleLowerCase("vi"),own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k),id=x=>typeof x==="string"&&/^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/.test(x)&&!["constructor","prototype","__proto__","toString","valueOf","hasOwnProperty"].includes(x),uniq=a=>new Set(a).size===a.length;
 const fail=m=>{throw Error(m)};
 const weight=w=>finite(w)&&w>0&&w<=100;
 const options=a=>Array.isArray(a)&&a.length>=2&&a.length<=12&&a.every(o=>plain(o)&&id(o.id)&&text(o.label,300))&&uniq(a.map(o=>o.id));
 const auditOptions=[{id:"ok",label:"Phù hợp"},{id:"error",label:"Có sai sót"},{id:"verify",label:"Cần xác minh"}];
 function graph(raw){
  if(!plain(raw)||!id(raw.start)||!Array.isArray(raw.nodes)||raw.nodes.length<2||raw.nodes.length>40)fail("Cây tình huống cần 2–40 nút, có mã bắt đầu.");
  if(!raw.nodes.every(n=>plain(n)&&id(n.id)&&text(n.prompt)&&typeof n.terminal==="boolean")||!uniq(raw.nodes.map(n=>n.id)))fail("Mã, nội dung hoặc loại nút không hợp lệ.");
  const nodes=raw.nodes.map(n=>{
   if(n.terminal){if(n.choices!==undefined&&(!Array.isArray(n.choices)||n.choices.length))fail("Nút kết thúc không được có lựa chọn.");return {id:n.id,prompt:n.prompt.trim(),terminal:true}}
   if(!Array.isArray(n.choices)||n.choices.length<2||n.choices.length>8||!n.choices.every(c=>plain(c)&&id(c.id)&&text(c.label,500)&&id(c.next)&&finite(c.points)&&c.points>=0&&c.points<=100&&text(c.feedback,500))||!uniq(n.choices.map(c=>c.id)))fail("Nút lựa chọn cần 2–8 nhánh hợp lệ; điểm 0–100, có giải thích.");
   return {id:n.id,prompt:n.prompt.trim(),terminal:false,choices:n.choices.map(c=>({id:c.id,label:c.label.trim(),next:c.next,points:c.points,feedback:c.feedback.trim()}))};
  });
  const map=new Map(nodes.map(n=>[n.id,n]));
  if(!map.has(raw.start)||map.get(raw.start).terminal)fail("Nút bắt đầu không hợp lệ.");
  const visited=new Set(),visiting=new Set(),memo=new Map();
  function walk(key){
   if(!map.has(key))fail("Nhánh tham chiếu nút không tồn tại.");
   if(visiting.has(key))fail("Cây có vòng lặp.");
   if(memo.has(key))return memo.get(key);
   visiting.add(key);visited.add(key);
   const n=map.get(key);
   const m=n.terminal?0:Math.max(...n.choices.map(c=>c.points+walk(c.next)));
   visiting.delete(key);memo.set(key,m);return m;
  }
  const max=walk(raw.start);
  if(visited.size!==nodes.length)fail("Cây có nút không thể truy cập.");
  if(max<=0)fail("Cần ít nhất một đường đi có điểm dương.");
  return {start:raw.start,nodes,max};
 }
 function fields(raw){
  if(!plain(raw)||!text(raw.context,5000)||!Array.isArray(raw.fields)||raw.fields.length<1||raw.fields.length>40||!raw.fields.every(f=>plain(f)&&id(f.id)&&text(f.label,500)&&weight(f.weight)&&text(f.feedback,500))||!uniq(raw.fields.map(f=>f.id)))fail("Biểu mẫu cần 1–40 trường có mã, nhãn, trọng số và giải thích.");
  return {context:raw.context.trim(),fields:raw.fields.map(f=>{
   const a={id:f.id,label:f.label.trim(),kind:f.kind,weight:f.weight,feedback:f.feedback.trim()};
   if(f.kind==="text"){if(!Array.isArray(f.answer)||!f.answer.length||f.answer.length>20||!f.answer.every(s=>text(s,500))||!uniq(f.answer.map(norm)))fail("Đáp án chữ không hợp lệ.");a.answer=f.answer.map(s=>s.trim())}
   else if(f.kind==="number"){if(!finite(f.answer)||Math.abs(f.answer)>1e12||!finite(f.tolerance)||f.tolerance<0||f.tolerance>1e12)fail("Đáp án số hoặc sai số không hợp lệ.");a.answer=f.answer;a.tolerance=f.tolerance}
   else if(f.kind==="choice"){if(!options(f.options)||!f.options.some(o=>o.id===f.answer))fail("Danh sách lựa chọn không hợp lệ.");a.options=f.options.map(o=>({id:o.id,label:o.label.trim()}));a.answer=f.answer}
   else fail("Loại trường không được hỗ trợ.");
   return a;
  })};
 }
 function audit(raw){
  if(!plain(raw)||!text(raw.context,5000)||!Array.isArray(raw.rows)||raw.rows.length<1||raw.rows.length>40||!raw.rows.every(r=>plain(r)&&id(r.id)&&text(r.label,1000)&&weight(r.weight)&&auditOptions.some(o=>o.id===r.answer)&&text(r.feedback,500))||!uniq(raw.rows.map(r=>r.id)))fail("Bảng rà soát cần 1–40 dòng, phân loại và giải thích hợp lệ.");
  return {context:raw.context.trim(),rows:raw.rows.map(r=>({id:r.id,label:r.label.trim(),weight:r.weight,answer:r.answer,feedback:r.feedback.trim()}))};
 }
 function normalize(q){
  if(!plain(q)||!types.includes(q.type)||!id(q.id)||!text(q.prompt,5000)||!text(q.explanation,5000)||!weight(q.maxPoints)||q.answer!==null&&q.answer!==undefined)fail("Thông tin câu thực hành không hợp lệ; answer phải null.");
  const def=q.type==="scenario_branch"?graph(q.definition):q.type==="form_fill"?fields(q.definition):audit(q.definition);
  return {id:q.id,type:q.type,prompt:q.prompt.trim(),maxPoints:q.maxPoints,status:"demo",explanation:q.explanation.trim(),source:typeof q.source==="string"?q.source:"",answer:null,definition:def};
 }
 function validate(q){try{return q.status==="demo"&&!!normalize(q)}catch{return false}}
 function trace(q,response){
  const g=graph(q.definition),map=new Map(g.nodes.map(n=>[n.id,n]));
  let node=map.get(g.start),earned=0,details=[];
  if(!Array.isArray(response)||response.length>g.nodes.length-1)return {valid:false,complete:false,node,earned:0,max:g.max,details:[]};
  for(const choice of response){
   if(node.terminal||typeof choice!=="string")return {valid:false,complete:false,node,earned:0,max:g.max,details:[]};
   const c=node.choices.find(v=>v.id===choice);
   if(!c)return {valid:false,complete:false,node,earned:0,max:g.max,details:[]};
   details.push({label:node.prompt+" — "+c.label,feedback:c.feedback,earned:c.points});
   earned+=c.points;node=map.get(c.next);
  }
  return {valid:true,complete:node.terminal,node,earned,max:g.max,details};
 }
 function fieldResult(f,v){
  if(f.kind==="text"){const valid=typeof v==="string"&&v.length<=500&&norm(v).length>0;return {valid,correct:valid&&f.answer.some(a=>norm(a)===norm(v))}}
  if(f.kind==="choice"){const valid=f.options.some(o=>o.id===v);return {valid,correct:valid&&v===f.answer}}
  const valid=(typeof v==="number"||typeof v==="string"&&/^[+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+)$/.test(v.trim()))&&Number.isFinite(Number(typeof v==="string"?v.trim().replace(",","."):v));
  if(!valid)return {valid:false,correct:false};
  const n=Number(typeof v==="string"?v.trim().replace(",","."):v);
  return {valid:true,correct:Math.abs(n-f.answer)<=f.tolerance+Number.EPSILON*Math.max(1,Math.abs(n),Math.abs(f.answer))*4};
 }
 function grade(q,r){
  if(!validate(q))fail("Invalid practice question");
  const x=normalize(q);let valid=false,earned=0,max=1,details=[];
  if(x.type==="scenario_branch"){
   const t=trace(x,r);valid=t.valid&&t.complete;earned=t.earned;max=t.max;details=t.details;
  }else{
   const items=x.type==="form_fill"?x.definition.fields:x.definition.rows;
   max=items.reduce((a,f)=>a+f.weight,0);
   valid=plain(r)&&Object.keys(r).length===items.length&&items.every(f=>own(r,f.id));
   if(valid){
    for(const f of items){
     const result=x.type==="form_fill"?fieldResult(f,r[f.id]):{valid:auditOptions.some(o=>o.id===r[f.id]),correct:r[f.id]===f.answer};
     if(!result.valid)valid=false;
     const pts=result.correct?f.weight:0;earned+=pts;details.push({label:f.label,feedback:f.feedback,earned:pts,max:f.weight});
    }
   }
  }
  const ratio=valid?Math.min(1,Math.max(0,earned/max)):0;
  return {valid,points:Number((ratio*x.maxPoints).toFixed(6)),maxPoints:x.maxPoints,correct:valid&&Math.abs(earned-max)<1e-9,details:valid?details:[]};
 }
 function wrap(base){
  const validateAll=q=>types.includes(q?.type)?validate(q):base.validate(q),gradeAll=(q,r)=>types.includes(q?.type)?grade(q,r):base.grade(q,r);
  function gradeExam(bank,responses){
   if(!Array.isArray(bank)||!bank.length||!bank.every(validateAll)||!uniq(bank.map(q=>q.id))||!plain(responses))fail("Invalid demo exam");
   const items=bank.map(q=>({id:q.id,...gradeAll(q,own(responses,q.id)?responses[q.id]:undefined)}));
   const points=Number(items.reduce((s,x)=>s+x.points,0).toFixed(6)),maxPoints=items.reduce((s,x)=>s+x.maxPoints,0);
   return {points,maxPoints,percent:Number((100*points/maxPoints).toFixed(2)),answered:items.filter(x=>x.valid).length,total:items.length,items};
  }
  return {types:[...base.types,...types],validate:validateAll,grade:gradeAll,gradeExam};
 }
 return {types,normalize,validate,grade,wrap,trace,fieldResult,auditOptions};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=ExamScenario;
if(typeof window!=="undefined")window.ExamScenario=ExamScenario;
