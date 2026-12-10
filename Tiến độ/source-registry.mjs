// Synthetic administrative source registry. Review is recorded, not cryptographic verification.
import {policy} from './policy.mjs';
import {resolveWorkspaceRole} from './role-suggestions.mjs';
const cp=x=>JSON.parse(JSON.stringify(x)),req=(v,m)=>{if(!v)throw Error(m)};
const txt=(x,n=300)=>{req(typeof x==='string'&&x.trim()&&x.length<=n,'Thiếu hoặc sai nội dung nguồn');return x.trim()};
const token=x=>{req(typeof x==='string'&&/^[A-Za-z0-9_-]{1,80}$/.test(x),'Mã nguồn/công việc không hợp lệ');return x};
const demo=x=>{const s=txt(x);req(s.startsWith('DEMO-'),'Chỉ chấp nhận mã/căn cứ DEMO- giả lập');return s};
const month=x=>{req(typeof x==='string'&&/^\d{4}-(0[1-9]|1[0-2])$/.test(x)&&+x.slice(0,4)>=2000&&+x.slice(0,4)<=2099,'Kỳ không hợp lệ');return x};
const date=x=>{req(typeof x==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&+x.slice(0,4)>=1999&&+x.slice(0,4)<=2100,'Ngày không hợp lệ');const d=new Date(x+'T00:00:00Z');req(Number.isFinite(+d)&&d.toISOString().slice(0,10)===x,'Ngày không hợp lệ');return x};
const add=(x,n)=>new Date(Date.parse(x+'T00:00:00Z')+n*86400000).toISOString().slice(0,10);
const endMonth=(y,m)=>new Date(Date.UTC(y,m,0)).toISOString().slice(0,10);
const pad=n=>String(n).padStart(2,'0'),norm=x=>String(x??'').normalize('NFC').trim().replace(/\s+/g,' ').toLocaleLowerCase('vi');
const integer=(v,a,b,m)=>{req(Number.isInteger(v)&&v>=a&&v<=b,m);return v};
function registry(s){const r=s.sourceRegistry??{schema:1,docs:[]};req(r.schema===1&&Array.isArray(r.docs),'Phiên bản kho nguồn không hỗ trợ');return r}
export function initSources(s){if(!s.sourceRegistry)s.sourceRegistry={schema:1,docs:[]};registry(s);return s}
function planRange(c,from,to){
 const y=+from.slice(0,4),m=+from.slice(5,7);
 if(c==='year')req(from===y+'-01-01'&&to===y+'-12-31','Kế hoạch năm phải đủ năm lịch');
 else if(c==='quarter')req([1,4,7,10].includes(m)&&from===y+'-'+pad(m)+'-01'&&to===endMonth(y,m+2),'Kế hoạch quý sai khoảng');
 else if(c==='month')req(from.endsWith('-01')&&to===endMonth(y,m),'Kế hoạch tháng sai khoảng');
 else if(c==='day')req(from===to,'Kế hoạch ngày phải đúng một ngày');
 else if(c==='week')req(new Date(from+'T00:00:00Z').getUTCDay()===1&&to===add(from,6),'Kế hoạch tuần từ thứ Hai đến Chủ nhật');
 else throw Error('Loại kỳ kế hoạch không hợp lệ');
}
export function validateSource(raw){
 req(raw&&typeof raw==='object'&&!Array.isArray(raw),'Nguồn không hợp lệ');
 const id=token(raw.id);demo(id);const kind=raw.kind,cycle=raw.cycle,issued=date(raw.issued),from=date(raw.from),to=date(raw.to);
 req(['resolution','plan','annual','duty'].includes(kind)&&from<=to,'Loại hoặc khoảng nguồn sai');
 if(kind==='plan')planRange(cycle,from,to);else req(cycle===kind,'Chu kỳ nguồn không phù hợp');
 req(Array.isArray(raw.entries)&&raw.entries.length>=1&&raw.entries.length<=100,'Mỗi nguồn cần 1–100 nội dung');
 const seen=new Set();
 const entries=raw.entries.map(e=>{
  req(e&&typeof e==='object'&&!Array.isArray(e),'Nội dung nguồn sai');
  const workKey=token(e.workKey);demo(workKey);
  const role=token(e.role),product=token(e.product),locator=txt(e.locator,160),quantity=integer(e.quantity,1,10000,'Số lượng sai'),coefficient=e.coefficient;
  req(Number.isFinite(coefficient)&&coefficient>=.1&&coefficient<=100&&Math.abs(coefficient*100-Math.round(coefficient*100))<1e-8,'Hệ số thử nghiệm sai');
  let out={workKey,role,product,locator,quantity,coefficient};
  for(const key of ['target','measure'])if(e[key]!=null&&e[key]!=='')out[key]=txt(e[key],2000);
  if(kind==='annual'){
   const m=integer(e.month,1,12,'Tháng lặp sai'),d=integer(e.day,1,31,'Ngày lặp sai');
   req(d<=+endMonth(2000,m).slice(8),'Ngày thường niên không tồn tại');
   req(['skip','last_day'].includes(e.leap),'Chọn cách xử lý năm không nhuận');
   out={...out,month:m,day:d,leap:e.leap};
  }else if(kind==='duty'){
   const d=integer(e.day,1,31,'Ngày chức trách định kỳ sai');req(['skip','last_day'].includes(e.leap),'Chọn xử lý tháng thiếu ngày');out={...out,day:d,leap:e.leap};
  }else{
   const due=date(e.due),occurrence=token(e.occurrence);
   req(due>=from&&due<=to,'Hạn nằm ngoài phạm vi nguồn');
   out={...out,due,occurrence};
  }
  const k=workKey+'/'+(out.occurrence??'annual');req(!seen.has(k),'Trùng mã lần thực hiện trong một nguồn');seen.add(k);return out;
 });
 return {id,kind,cycle,title:txt(raw.title),reference:demo(raw.reference),issuer:txt(raw.issuer,160),issued,from,to,entries};
}
export function applySourceCommand(state,c,day){
 date(day);req(c.synthetic===true&&c.confirmed===true&&c.expectedSequence===state.sequence,'Cần xác nhận nguồn giả lập hoặc dữ liệu đã thay đổi');
 const s=initSources(cp(state)),docs=s.sourceRegistry.docs;let affected=[];
 if(c.type==='source_import'){
  req(Array.isArray(c.documents)&&c.documents.length>=1&&c.documents.length<=20,'Nhập 1–20 nguồn mỗi nhóm');
  req(docs.length+c.documents.length<=500,'Kho nguồn vượt giới hạn phiên bản');
  const seen=new Set();
  for(const raw of c.documents){const x=validateSource(raw);req(x.issued<=day,'Ngày ban hành sau ngày ghi nhận');req(!seen.has(x.id),'Trùng nguồn trong nhóm');seen.add(x.id);
   const previous=docs.filter(d=>d.id===x.id).sort((a,b)=>b.revision-a.revision)[0];
   req(!previous||previous.status!=='draft','Còn bản nháp nguồn chưa xử lý');
   req((raw.expectedRevision??0)===(previous?.revision??0),'Phiên bản nguồn đã đổi');
   if(previous)req(previous.kind===x.kind,'Không đổi loại của mã nguồn');
   const record={...x,revision:(previous?.revision??0)+1,status:'draft',recordedOn:day};docs.push(record);affected.push({id:record.id,revision:record.revision});
  }
 }else if(['source_verify','source_discard','source_withdraw'].includes(c.type)){
  const reviewer=demo(c.reviewer),evidence=demo(c.evidence);
  req(Array.isArray(c.documents)&&c.documents.length>=1&&c.documents.length<=20,'Chọn 1–20 phiên bản nguồn');
  const seen=new Set();for(const k of c.documents){req(k&&Number.isInteger(k.revision),'Phiên bản sai');const id=token(k.id),tag=id+'/'+k.revision;req(!seen.has(tag),'Chọn trùng phiên bản');seen.add(tag);
   const r=docs.find(x=>x.id===id&&x.revision===k.revision);req(r,'Không tìm thấy nguồn');
   req(day>=r.recordedOn,'Ngày xác nhận trước ngày ghi nhận');
   if(c.type==='source_verify'){req(r.status==='draft','Chỉ xác nhận bản nháp');r.status='verified_demo';r.verifiedOn=day;r.reviewer=reviewer;r.evidence=evidence}
   else if(c.type==='source_discard'){req(r.status==='draft','Chỉ bỏ bản nháp');r.status='discarded';r.discardedOn=day;r.discardEvidence=evidence;r.discardReviewer=reviewer}
   else {req(r.status==='verified_demo'&&!r.withdrawnOn&&activeSources(s,day).some(x=>x.id===r.id&&x.revision===r.revision),'Chỉ thu hồi phiên bản đang sử dụng');req(day>=r.verifiedOn,'Ngày thu hồi trước ngày xác nhận');r.withdrawnOn=day;r.withdrawEvidence=evidence;r.withdrawReviewer=reviewer}
   affected.push({id:r.id,revision:r.revision});
  }
 }else throw Error('Lệnh kho nguồn không hỗ trợ');
 s.events.push({seq:++s.sequence,day,type:c.type,task:null,details:{documents:affected,synthetic:true}});
 return {state:s,result:{created:c.type==='source_import'?affected.length:0,updated:c.type==='source_import'?0:affected.length,skipped:0}};
}
export function activeSources(state,asOf){
 date(asOf);const latest=new Map();
 for(const d of registry(state).docs){if(d.status!=='verified_demo'||!d.verifiedOn||d.verifiedOn>asOf)continue;const prev=latest.get(d.id);if(!prev||prev.revision<d.revision)latest.set(d.id,d)}
 // A withdrawn latest revision is not replaced by an older revision.
 return [...latest.values()].filter(d=>!d.withdrawnOn||d.withdrawnOn>asOf);
}
function occurrence(d,e,y,m){
 if(d.kind==='duty'){const last=+endMonth(y,+m.slice(5,7)).slice(8);if(e.day>last&&e.leap==='skip')return null;const due=m+'-'+pad(Math.min(last,e.day));return due<d.from||due>d.to?null:{due,occurrence:m}}
 if(d.kind!=='annual')return {due:e.due,occurrence:e.occurrence};
 const last=+endMonth(y,e.month).slice(8);
 if(e.day>last&&e.leap==='skip')return null;
 const due=y+'-'+pad(e.month)+'-'+pad(Math.min(last,e.day));
 return due<d.from||due>d.to?null:{due,occurrence:String(y)};
}
export function sourceProposals(state,m,asOf){
 month(m);date(asOf);
 const v=state.policy?policy.bound(state,m):null,pack=v?.pack??null,locked=state.closed.includes(m),baselineLocked=!!state.kpi?.baselines?.some(b=>b.month===m);
 const groups=new Map(),y=+m.slice(0,4);
 for(const d of activeSources(state,asOf))for(const e of d.entries){const o=occurrence(d,e,y,m);if(!o)continue;
  const id=e.workKey+'/'+o.occurrence;if(!groups.has(id))groups.set(id,[]);
  groups.get(id).push({role:e.role,product:e.product,due:o.due,quantity:e.quantity,coefficient:e.coefficient,target:e.target??null,measure:e.measure??null,ref:{id:d.id,revision:d.revision,kind:d.kind,cycle:d.cycle,title:d.title,reference:d.reference,issuer:d.issuer,locator:e.locator,issued:d.issued,verifiedOn:d.verifiedOn,reviewer:d.reviewer,evidence:d.evidence,due:o.due,target:e.target??null,measure:e.measure??null}});
 }
 const rows=[];
 for(const [id,items] of groups){
  if(!items.some(x=>x.due.startsWith(m+'-')))continue;
  const a=items[0],sign=x=>JSON.stringify([x.role,x.product,x.due,x.quantity,x.coefficient]),baseConflict=items.some(x=>sign(x)!==sign(a));
  const fields=Object.fromEntries(['target','measure'].map(k=>{const provided=items.filter(x=>x[k]);const distinct=[...new Set(provided.map(x=>norm(x[k])))];return [k,{value:distinct.length===1?provided[0][k]:null,conflict:distinct.length>1,refs:provided.map(x=>x.ref)}]}));
  const conflict=baseConflict||fields.target.conflict||fields.measure.conflict;
  const product=pack?.products.find(x=>x.id===a.product),duty=pack?.duties.find(x=>x.id===product?.duty),role=pack?.roles.find(x=>x.id===a.role);
  const mapped=!!role&&!!duty?.roles.includes(role.id);
  const registered=state.tasks.filter(t=>t.sourceRegistration?.occurrenceId===id).map(t=>({id:t.id,stage:t.stage}));
  const similar=mapped?state.tasks.filter(t=>t.month===m&&t.stage!=='canceled'&&!registered.some(r=>r.id===t.id)&&resolveWorkspaceRole(t.owner,pack)===a.role&&norm(t.title)===norm(duty.name)).map(t=>t.id):[];
  const reasons=[];if(baseConflict)reasons.push('Mâu thuẫn nguồn: đầu mối, sản phẩm, hạn hoặc khối lượng');if(fields.target.conflict)reasons.push('Chỉ tiêu giữa các nguồn khác nhau; rà soát mã lần thực hiện');if(fields.measure.conflict)reasons.push('Biện pháp giữa các nguồn khác nhau; rà soát mã lần thực hiện');if(!mapped)reasons.push('Chưa ánh xạ danh mục đã xác nhận của kỳ');if(registered.length)reasons.push('Lần thực hiện đã có hồ sơ');if(locked||baselineLocked)reasons.push('Kỳ hoặc kế hoạch gốc đã khóa');
  rows.push({id,role:a.role,roleName:role?.name??a.role,product:a.product,title:duty?.name??id,output:product?.name??a.product,acceptance:product?.acceptance??null,due:a.due,quantity:a.quantity,coefficient:a.coefficient,refs:items.map(x=>x.ref),target:fields.target.value,measure:fields.measure.value,specRefs:{target:fields.target.refs,measure:fields.measure.refs},conflict,registered,similar,reasons,ready:reasons.length===0&&v?.status==='confirmed_demo'});
 }
 rows.sort((a,b)=>a.due.localeCompare(b.due)||a.id.localeCompare(b.id));
 return {month:m,asOf,version:v?.id??null,locked,baselineLocked,rows};
}
export function sourceRegistrationCommands(state,c,day){
 req(c.synthetic===true&&c.confirmed===true&&c.expectedSequence===state.sequence,'Phiếu chưa xác nhận hoặc dữ liệu đã đổi');
 req(Array.isArray(c.rows)&&c.rows.length>=1&&c.rows.length<=30,'Chọn 1–30 đề xuất');
 const v=sourceProposals(state,c.month,day);req(v.version&&v.version===c.version,'Danh mục kỳ đã đổi');
 const selected=new Set(),roles=new Set(),out=[];
 for(const sel of c.rows){req(sel&&typeof sel.id==='string'&&!selected.has(sel.id),'Đề xuất trùng hoặc sai');selected.add(sel.id);
  const r=v.rows.find(x=>x.id===sel.id);req(r?.ready,'Đề xuất không còn đủ điều kiện: '+sel.id);roles.add(r.role);req(roles.size===1,'Mỗi nhóm chỉ đăng ký một chức danh');
  req(!r.similar.length||sel.confirmSimilar===true,'Cần kiểm tra hồ sơ tương tự: '+r.id);
  const source='DEMO-SRC:'+r.id;
  out.push({command:{type:'bank_register',month:c.month,version:v.version,role:r.role,product:r.product,source,due:r.due,quantity:r.quantity,coefficient:r.coefficient,taskSpec:{target:r.target,measure:r.measure,confirmed:true}},provenance:{occurrenceId:r.id,sourceRefs:cp(r.refs),sourceDue:r.due,specRefs:cp(r.specRefs),policyVersion:v.version,confirmedOn:day,synthetic:true}});
 }
 return out;
}
// Fixtures are intentionally fictional and not legal or operational sources.
export function demoSources(m,day){
 month(m);date(day);const y=+m.slice(0,4),n=+m.slice(5,7),from=m+'-01',to=endMonth(y,n),base={issuer:'DEMO · Nguồn hành chính giả lập',issued:day,expectedRevision:0};
 const e={workKey:'DEMO-REPORT-'+m,occurrence:m,role:'bc11',product:'bc11_1_sp',locator:'Mục 1 (giả lập)',due:m+'-20',quantity:1,coefficient:1};
 const annual={workKey:'DEMO-ANNUAL-REVIEW',role:'bc11',product:'bc11_3_sp',locator:'Mục 2 (giả lập)',month:n,day:25,leap:'skip',quantity:1,coefficient:1};
 const doc=(id,kind,cycle,title,a,b,entries)=>({...base,id:'DEMO-'+id+'-'+m,reference:'DEMO-'+id+'-'+m,kind,cycle,title,from:a,to:b,entries});
 const q=Math.floor((n-1)/3)*3+1,weekStart=add(e.due,-((new Date(e.due+'T00:00:00Z').getUTCDay()+6)%7));
 return [doc('RES','resolution','resolution','Nghị quyết mẫu',y+'-01-01',y+'-12-31',[e]),doc('YEAR','plan','year','Kế hoạch năm mẫu',y+'-01-01',y+'-12-31',[e]),doc('QUARTER','plan','quarter','Kế hoạch quý mẫu',y+'-'+pad(q)+'-01',endMonth(y,q+2),[e]),doc('MONTH','plan','month','Kế hoạch tháng mẫu',from,to,[e,{...annual,due:m+'-25',occurrence:String(y)}]),doc('WEEK','plan','week','Kế hoạch tuần mẫu',weekStart,add(weekStart,6),[e]),doc('ANNUAL','annual','annual','Lịch thường niên mẫu',y+'-01-01',(y+1)+'-12-31',[annual])].map(d=>({...d,entries:d.entries.map(x=>d.kind==='annual'?x:({workKey:x.workKey,occurrence:x.occurrence,role:x.role,product:x.product,locator:x.locator,due:x.due,quantity:x.quantity,coefficient:x.coefficient}))}));
}
