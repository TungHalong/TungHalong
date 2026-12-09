import {kpi} from './kpi.mjs';
import {forms} from './forms.mjs';
export const review = (function makeReview(kpi,forms){
 const cp=x=>JSON.parse(JSON.stringify(x)),req=(v,m)=>{if(!v)throw Error(m)},own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
 const txt=(x,n=250)=>{req(typeof x==="string"&&x.trim()&&x.length<=n,"Thiếu hoặc sai nội dung");return x.trim()};
 const month=x=>{req(typeof x==="string"&&/^\d{4}-(0[1-9]|1[0-2])$/.test(x),"Tháng không hợp lệ");return x};
 const date=x=>{req(typeof x==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(x),"Ngày không hợp lệ");const d=new Date(x+"T00:00:00Z");req(Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===x,"Ngày không hợp lệ");return x};
 const demo=x=>{req(typeof x==="string"&&/^DEMO-[A-Z0-9_-]{1,40}$/.test(x),"Chỉ mã giả lập DEMO-...");return x};
 const key=x=>{req(typeof x==="string"&&/^[a-z][a-z0-9_]{0,39}$/.test(x)&&!["constructor","prototype","__proto__"].includes(x),"Mã trường/mẫu sai");return x};
 const names=["Chỉ huy trưởng","Phó Chỉ huy trưởng","Chính trị viên","Chính trị viên phó","Trợ lý Tác huấn","Trợ lý Quân lực","Trợ lý Chính trị",null,null,null,null,null];
 function init(s){
  kpi.init(s);
  if(!s.review)s.review={schema:1,roleVersions:[{version:1,status:"draft",slots:names.map((title,i)=>({id:"CD"+String(i+1).padStart(2,"0"),title,source:i<7?(i===2||i===3||i===6?"3593/QĐ-CT":"1126/QĐ-TM"):null,verified:false}))}],units:[],links:[],templateDrafts:[],snapshots:[],audit:[],next:1};
  req(s.review.schema===1,"Schema review sai");return s
 }
 const slotVersion=(s,n)=>s.review.roleVersions.find(v=>v.version===n);
 const activeRoles=(s,m)=>s.review.roleVersions.filter(v=>v.status==="confirmed"&&v.effective<=m).sort((a,b)=>b.effective.localeCompare(a.effective))[0]??null;
 const audit=(s,d,type,details)=>s.review.audit.push({seq:s.review.audit.length+1,day:d,type,details:cp(details)});
 const result=s=>({state:s,result:{created:0,updated:0,skipped:0}});
 function normalize(fields){
  req(Array.isArray(fields)&&fields.length<=100,"Tối đa 100 trường");const used=new Set();
  return fields.map(f=>{const k=key(f.key);req(!used.has(k),"Trùng trường");used.add(k);req(["text","textarea","number","date","boolean","select"].includes(f.type),"Kiểu trường không hỗ trợ");const options=f.type==="select"?f.options:[];req(Array.isArray(options)&&options.length<=50&&(f.type!=="select"||options.length>0),"Danh sách chọn sai");const opts=options.map(x=>txt(x,100));req(new Set(opts).size===opts.length,"Trùng lựa chọn");return {key:k,label:txt(f.label,120),section:txt(f.section||"Chuyên ngành",120),subsection:txt(f.subsection||"Thông tin",120),type:f.type,required:f.required===true,options:opts}});
 }
 function profile(year){req(Number.isInteger(year)&&year>=2026&&year<=2100,"Năm sai");return year===2026?{year,basis:"366-QĐ/TW; 2772-CV/BTCTW",generalFramework:"30",workFramework:"70",automaticOfficialScore:false}:{year,basis:"227-QĐ/TW; hướng dẫn quân đội cần xác minh",generalFramework:"Không chấm điểm nhóm tiêu chí chung",workFramework:null,automaticOfficialScore:false}}
 function apply(state,c,d){
  date(d);let s=init(cp(state));const r=s.review;
  if(!c.type.startsWith("review_"))return kpi.apply(s,c,d);
  req(c.synthetic===true,"Chỉ thao tác dữ liệu giả lập");
  if(c.type==="review_role_edit"){
   const v=r.roleVersions.find(v=>v.status==="draft");req(v,"Tạo phiên bản mới trước khi sửa");const x=v.slots.find(x=>x.id===c.id);req(x,"Mã chức danh sai");x.title=txt(c.title,120);x.source=txt(c.source);x.verified=false;audit(s,d,c.type,{id:x.id,version:v.version});
  }else if(c.type==="review_role_revision"){
   req(!r.roleVersions.some(v=>v.status==="draft"),"Đã có bản nháp");const p=r.roleVersions.at(-1);r.roleVersions.push({version:p.version+1,status:"draft",slots:p.slots.map(x=>({...x,verified:false}))});audit(s,d,c.type,{version:p.version+1});
  }else if(c.type==="review_role_confirm"){
   const v=r.roleVersions.find(v=>v.status==="draft"),m=month(c.effective);req(v&&v.slots.length===12&&v.slots.every(x=>x.title&&x.source),"Chưa đủ 12 chức danh và nguồn");req(new Set(v.slots.map(x=>x.title.toLowerCase())).size===12,"Trùng chức danh");req(m>=d.slice(0,7)&&!r.roleVersions.some(x=>x.status==="confirmed"&&x.effective>=m)&&!r.links.some(x=>x.month>=m),"Không hồi tố hoặc thay kỳ đã gắn");v.status="confirmed";v.effective=m;v.ref=txt(c.ref);v.confirmedDay=d;v.slots.forEach(x=>x.verified=false);audit(s,d,c.type,{version:v.version,effective:m,ref:v.ref});
  }else if(c.type==="review_unit"){
   const id=demo(c.id);req(!r.units.some(x=>x.id===id),"Trùng mã tập thể");req(["chi_bo","dang_bo"].includes(c.kind),"Loại tập thể sai");r.units.push({id,kind:c.kind,label:txt(c.label,120),ref:txt(c.ref)});audit(s,d,c.type,{id});
  }else if(c.type==="review_link"){
   const t=s.tasks.find(t=>t.id===c.task);req(t&&t.stage!=="canceled"&&!s.closed.includes(t.month),"Nhiệm vụ không tồn tại/đã khóa/hủy");req(!r.links.some(x=>x.task===t.id),"Nhiệm vụ đã gắn; không nhân đôi");req(r.units.some(u=>u.id===c.unit),"Tập thể chưa khai báo");const l={task:t.id,month:t.month,unit:c.unit,day:d,ref:txt(c.ref),owner:null,slot:null,roleVersion:null};
   if(c.slot){const v=activeRoles(s,t.month);req(v&&v.slots.some(x=>x.id===c.slot),"Danh mục chức danh chưa xác nhận cho kỳ");l.owner=demo(c.owner);req(l.owner===t.owner,"Mã đầu mối phải khớp nhiệm vụ");l.slot=c.slot;l.roleVersion=v.version}
   r.links.push(l);audit(s,d,c.type,{task:t.id,unit:l.unit,slot:l.slot});
  }else if(c.type==="review_template_draft"){
   const id=key(c.form),scope=c.scope;req(["collective","individual","shared"].includes(scope),"Phạm vi mẫu sai");const old=s.forms.templates.find(x=>x.id===id)?.versions.at(-1);req(!r.templateDrafts.some(x=>x.form===id&&x.status==="draft"),"Đã có bản nháp mẫu này");
   const fields=normalize(c.fields);req(fields.length>0,"Cần trường mới");const prev=old?.fields??[];req(fields.every(f=>!prev.some(p=>p.key===f.key)),"Trường thêm trùng với mẫu gốc");
   const rec={id:"M"+r.next++,form:id,name:txt(c.name,120),scope,domain:txt(c.domain,120),source:txt(c.source,500),baseVersion:old?.version??0,fields:normalize([...prev,...fields]),status:"draft",created:d};r.templateDrafts.push(rec);audit(s,d,c.type,{id:rec.id,form:id,baseVersion:rec.baseVersion});
  }else if(c.type==="review_template_publish"){
   const draft=r.templateDrafts.find(x=>x.id===c.id&&x.status==="draft");req(draft,"Bản nháp không tồn tại");const old=s.forms.templates.find(x=>x.id===draft.form)?.versions.at(-1);req((old?.version??0)===draft.baseVersion,"Mẫu gốc đã đổi, cần rà soát lại");const ref=txt(c.ref);
   const out=kpi.apply(s,{type:"form_template",id:draft.form,name:draft.name,fields:draft.fields},d);s=out.state;const record=s.review.templateDrafts.find(x=>x.id===draft.id);record.status="published_demo";record.publishedVersion=s.forms.templates.find(x=>x.id===draft.form).versions.at(-1).version;record.ref=ref;record.publishedDay=d;audit(s,d,c.type,{id:record.id,version:record.publishedVersion});return out;
  }else if(c.type==="review_snapshot"){
   const m=month(c.month);req(m<=d.slice(0,7),"Không chốt kỳ tương lai");req(!r.snapshots.some(x=>x.month===m),"Đã có bản chốt, không ghi đè");const ref=txt(c.ref);r.snapshots.push({month:m,day:d,ref,data:summary(s,m)});audit(s,d,c.type,{month:m,ref});
  }else throw Error("Lệnh không hỗ trợ");
  return result(s)
 }
 function summary(state,m){
  const s=init(cp(state));month(m);const r=s.review,ts=s.tasks.filter(t=>t.month===m),byId=new Map(ts.map(t=>[t.id,t]));
  const links=r.links.filter(l=>l.month===m&&byId.has(l.task));
  const count=ls=>{const tasks=ls.map(l=>byId.get(l.task));const active=tasks.filter(t=>!["draft","canceled"].includes(t.stage));return {linked:tasks.length,draft:tasks.filter(t=>t.stage==="draft").length,canceled:tasks.filter(t=>t.stage==="canceled").length,approved:active.length,accepted:active.filter(t=>t.stage==="accepted").length,pendingReview:active.filter(t=>t.stage==="submitted").length}};
  const mismatch=links.filter(l=>l.owner&&byId.get(l.task).owner!==l.owner).map(l=>l.task);
  const valid=links.filter(l=>l.owner&&!mismatch.includes(l.task));
  const personKeys=[...new Set(valid.map(l=>JSON.stringify([l.unit,l.owner,l.slot,l.roleVersion])))];
  return {month:m,profile:profile(Number(m.slice(0,4))),collectives:r.units.map(u=>({id:u.id,kind:u.kind,...count(links.filter(l=>l.unit===u.id))})),individuals:personKeys.map(k=>{const [unit,owner,slot,roleVersion]=JSON.parse(k);return {unit,owner,slot,roleVersion,title:slotVersion(s,roleVersion)?.slots.find(x=>x.id===slot)?.title??null,...count(valid.filter(l=>JSON.stringify([l.unit,l.owner,l.slot,l.roleVersion])===k))}}),unlinked:ts.filter(t=>!links.some(l=>l.task===t.id)).length,ownerMismatch:mismatch,officialRating:null}
 }
 return {init,apply,summary,profile,activeRoles};
})(kpi,forms);
