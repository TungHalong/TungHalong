import {policy} from './policy.mjs';
import {resolveWorkspaceRole} from './role-suggestions.mjs';
import {activeSources,sourceProposals} from './source-registry.mjs';
const cp=x=>JSON.parse(JSON.stringify(x)),req=(x,m)=>{if(!x)throw Error(m)},norm=x=>String(x??'').normalize('NFC').trim().replace(/\s+/g,' ').toLocaleLowerCase('vi');
const date=d=>{req(typeof d==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(d)&&Number.isFinite(Date.parse(d+'T00:00:00Z'))&&new Date(d+'T00:00:00Z').toISOString().slice(0,10)===d,'Ngày sai');return d};
const month=m=>{req(typeof m==='string'&&/^\d{4}-(0[1-9]|1[0-2])$/.test(m),'Kỳ sai');return m};
const demo=s=>{req(typeof s==='string'&&/^DEMO-[A-Z0-9_-]{1,80}$/.test(s),'Cần mã giả lập DEMO-...');return s};
const fields=['target','measure'],registry=s=>s.knowledge??{schema:1,next:1,entries:[]};
export function initKnowledge(s){if(!s.knowledge)s.knowledge=registry(s);req(s.knowledge.schema===1&&Array.isArray(s.knowledge.entries),'Kho tri thức không tương thích');return s}
function catalogMatch(s,t){
 const v=s.policy?policy.bound(s,t.month):null,ref=t.definitionRef;
 const p=v?.pack.products.find(p=>p.id===ref?.product),d=v?.pack.duties.find(d=>d.id===p?.duty);
 if(v?.status!=='confirmed_demo'||!p||!d||ref.version!==v.id||ref.id!==d.id||!d.roles.includes(ref.role)||resolveWorkspaceRole(t.owner,v.pack)!==ref.role||norm(t.title)!==norm(d.name)||norm(t.output)!==norm(p.name)||!s.policy.links.some(l=>l.task===t.id&&l.version===v.id&&l.product===p.id))return null;
 return {version:v.id,role:ref.role,product:p.id,title:d.name,output:p.name};
}
export function captureCandidates(s,day){
 date(day);return s.tasks.filter(t=>t.stage==='accepted'&&t.accepted?.ref&&t.accepted.day<=day&&t.taskSpec?.synthetic===true&&fields.some(k=>typeof t.taskSpec[k]==='string'&&t.taskSpec[k].trim())&&catalogMatch(s,t)&&!registry(s).entries.some(e=>e.originTask===t.id)).map(t=>({id:t.id,title:t.title,month:t.month,accepted:t.accepted.day}));
}
function currentOrigin(s,e,day){
 const t=s.tasks.find(t=>t.id===e.originTask);if(!t||t.stage!=='accepted'||!t.accepted?.ref||t.accepted.day>day)return false;
 const context=catalogMatch(s,t);if(!context||['version','role','product','title','output'].some(k=>context[k]!==e[k]))return false;
 return (e.sourceVersions??[]).every(r=>activeSources(s,day).some(d=>d.id===r.id&&d.revision===r.revision));
}
export function applyKnowledge(state,c,day){
 date(day);req(c.synthetic===true&&c.confirmed===true&&c.expectedSequence===state.sequence,'Chưa xác nhận hoặc dữ liệu đã đổi');
 const s=initKnowledge(cp(state)),r=s.knowledge;let e;
 if(c.type==='knowledge_capture'){
  req(r.entries.length<1000,'Kho đã đạt giới hạn');req(captureCandidates(s,day).some(t=>t.id===c.task),'Chỉ lấy hồ sơ đã nghiệm thu, khớp danh mục và chưa đưa vào kho');
  const t=s.tasks.find(t=>t.id===c.task);e={id:'KM-'+r.next++,revision:1,status:'draft',...catalogMatch(s,t),originTask:t.id,originMonth:t.month,originAccepted:t.accepted.day,created:day,content:Object.fromEntries(fields.map(k=>[k,t.taskSpec[k]??null])),sourceVersions:[...new Map((t.sourceRegistration?.sourceRefs??[]).map(x=>[x.id+'@'+x.revision,{id:x.id,revision:x.revision}])).values()],synthetic:true};r.entries.push(e);
 }else{
  e=r.entries.find(x=>x.id===c.id&&x.revision===c.revision);req(e,'Không tìm thấy mẫu');
  if(c.type==='knowledge_approve'){
   req(e.status==='draft'&&currentOrigin(s,e,day),'Mẫu không còn đủ điều kiện');
   const reviewer=demo(c.reviewer),evidence=demo(c.evidence),until=month(c.validThrough);req(until>=day.slice(0,7),'Mẫu đã hết hạn');
   Object.assign(e,{status:'approved_demo',reviewer,evidence,approvedOn:day,validThrough:until});
  }else if(c.type==='knowledge_withdraw'){
   req(['draft','approved_demo'].includes(e.status),'Mẫu đã thu hồi');Object.assign(e,{status:'withdrawn',withdrawnOn:day,withdrawal:{reviewer:demo(c.reviewer),evidence:demo(c.evidence)}});
  }else throw Error('Lệnh kho mẫu không hỗ trợ');
 }
 s.events.push({seq:++s.sequence,day,type:c.type,task:e.originTask,details:{id:e.id,revision:e.revision,status:e.status}});
 return {state:s,result:{created:c.type==='knowledge_capture'?1:0,updated:c.type==='knowledge_capture'?0:1,skipped:0}};
}
function available(s,m,day){
 month(m);date(day);const v=s.policy?policy.bound(s,m):null;
 if(v?.status!=='confirmed_demo'||s.closed.includes(m)||s.kpi?.baselines?.some(x=>x.month===m)||s.policy?.snapshots?.some(x=>x.month===m)||s.review?.snapshots?.some(x=>x.month===m))return [];
 return registry(s).entries.filter(e=>e.status==='approved_demo'&&e.approvedOn<=day&&e.approvedOn.slice(0,7)<=m&&e.validThrough>=m&&e.version===v.id&&currentOrigin(s,e,day));
}
export function knowledgeChoices(s,m,day,values,key){
 if(!fields.includes(key))return [];
 const v=s.policy?policy.bound(s,m):null,role=resolveWorkspaceRole(values.owner,v?.pack),rows=sourceProposals(s,m,day).rows;
 return available(s,m,day).filter(e=>e.role===role&&norm(e.title)===norm(values.title)&&norm(e.output)===norm(values.output)&&e.content[key]&&!rows.some(r=>r.role===e.role&&r.product===e.product&&(r.conflict||r[key]!=null))).map(e=>({value:e.content[key],label:e.content[key],note:'Mẫu tham khảo '+e.id+' v'+e.revision+' · '+e.originTask+' · không phải chỉ tiêu bắt buộc',knowledge:{id:e.id,revision:e.revision}}));
}
export function knowledgeTemplates(s,m,day){
 const rows=sourceProposals(s,m,day).rows;
 return available(s,m,day).filter(e=>!rows.some(r=>r.role===e.role&&r.product===e.product)).map(e=>({id:e.id,revision:e.revision,role:e.role,title:e.title,output:e.output,content:cp(e.content),originTask:e.originTask}));
}
export function validateKnowledgeRefs(s,c,day){
 if(c.knowledgeRefs==null)return [];
 req(typeof c.knowledgeRefs==='object'&&!Array.isArray(c.knowledgeRefs)&&Object.keys(c.knowledgeRefs).every(k=>fields.includes(k)),'Tham chiếu mẫu sai');
 const out=[];for(const [k,ref] of Object.entries(c.knowledgeRefs)){
  req(c.kind!=='carry','Không dùng mẫu cho chuyển tiếp');
  const match=knowledgeChoices(s,c.month,day,{owner:c.owner,title:c.title,output:c.output},k).find(x=>x.knowledge.id===ref?.id&&x.knowledge.revision===ref.revision&&x.value===String(c.taskSpec?.[k]??'').trim());req(match,'Mẫu '+k+' đã đổi, hết hạn hoặc có nguồn ưu tiên');
  const e=registry(s).entries.find(x=>x.id===ref.id&&x.revision===ref.revision);out.push({field:k,id:e.id,revision:e.revision,originTask:e.originTask,reviewedOn:day,synthetic:true});
 }return out;
}
