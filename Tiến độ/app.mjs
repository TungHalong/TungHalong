import {draftSignature,hasDraft,periodDecision,mayClearSaved,clearFormDraft} from './draft-session.mjs';
import {mountKnowledge} from './knowledge-ui.mjs';
import {exportReport,reportCSV} from './task-projection.mjs';
import {mountRegistrationModes,mountSpecificationCheck} from './registration-modes.mjs';
import {mountSourceUI} from './source-ui.mjs';
import {mountQuickRegistration} from './quick-registration.mjs';
import {mountAssistant} from './assistant.mjs';
import {attachFieldRibbons} from './field-ribbon.mjs';
import {drawBank} from './bank.mjs';
import {drawSeats} from './seats.mjs';
import {setupBoard,drawBoard,navigate} from './dashboard.mjs';
import {core} from './core.mjs';
import {workflow} from './workflow.mjs';
import {mountPolicy} from './policy-ui.mjs';
import {mountKPI} from './kpi-ui.mjs';
import {forms} from './forms.mjs';
import {mountDesigner} from './forms-ui.mjs';
const $=id=>document.getElementById(id);
const today=()=>new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Ho_Chi_Minh',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
let state=workflow.init(core.blank()), revision=0, selected=null, busy=false, loaded=false, loading=false;
const show=(msg)=>{$('message').textContent=msg;const p=$('policyFeedback');if(p)p.textContent=msg};
const text=(tag,value,cls)=>{const e=document.createElement(tag);e.textContent=value;if(cls)e.className=cls;return e};
const day=()=>today();
const month=()=>$('month').value;
const designer=mountDesigner({getState:()=>state,getMonth:month,mutate,show});
$('day').value=day();$('month').value=day().slice(0,7);let entryMonth=month();
async function load(){if(busy||loading){show('Đang tải hoặc lưu.');return}loading=true;loaded=false;try{const r=await fetch('/api/state');if(!r.ok)throw Error('Không tải được dữ liệu');const j=await r.json();state=workflow.init(j.state||core.blank());revision=j.revision;loaded=true;render();show('Dữ liệu cục bộ đã tải.');const projected=forms.integrate(state,{type:'form_sync'},day(),core);if(projected.result.created||projected.result.updated)await mutate({type:'form_sync'})}catch(e){loaded=false;show(e.message)}finally{loading=false}}
async function mutate(command){
  if(busy||!loaded){show('Chưa sẵn sàng hoặc đang lưu');return false}busy=true;
  try{const {state:next,result}=workflow.apply(state,command,day());const r=await fetch('/api/state',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({revision,state:next})});const j=await r.json();if(!r.ok)throw Error(j.error||'Lỗi lưu');state=next;revision=j.revision;try{render()}catch(e){loaded=false;show('Đã lưu nhưng lỗi hiển thị: '+e.message+'. Tải lại trước khi tiếp tục.');return true}show('Đã lưu thao tác. Luồng: '+(result?.created??0)+' mới, '+(result?.updated??0)+' cập nhật, '+(result?.skipped??0)+' không tương thích phiên bản.');return true}
  catch(e){show('Không lưu: '+e.message);return false}finally{busy=false}
}
let quickRegistration=null,sourceUI=null,registrationModes=null,knowledgeUI=null;
function render(){
 const r=core.report(state,month(),day());$('day').value=day();
 renderSeats();
 drawBank(state,month(),mutate);
 drawBoard(state,month(),day(),r);
 const stats=$('stats');stats.replaceChildren();
 for(const [label,val] of [['Đã duyệt đăng ký',r.totalTasks],['Chờ duyệt đăng ký',r.drafts],['Đã nghiệm thu',r.acceptedTasks],['Quá hạn chưa xong',r.overdue],['Chờ kiểm tra',r.pendingReview],['Kế hoạch / thực tế',fmt(r.planPct)+' / '+fmt(r.actualPct)],['Đạt mốc đến hạn',fmt(r.dueMilestonePct)],['Đúng hạn nghiệm thu',fmt(r.onTimePct)]]){
 const b=text('div','');b.append(text('span',label),text('strong',String(val)));stats.append(b)
 }
 const body=$('tasks');body.replaceChildren();
 for(const t of state.tasks.filter(t=>t.month===month())){
 const tr=document.createElement('tr');if(t.id===selected)tr.className='selected';
 const st=core.status(t,day());for(const [i,v] of [t.id,t.title,t.owner,t.due,core.planned(t,day())+'% / '+core.progress(t)+'%',st].entries())tr.append(text('td',v,i===5?(st.includes('Quá hạn')||st.includes('Chậm')?'late':t.stage==='accepted'?'ok':''):''));
 tr.onclick=()=>{if(selected!==t.id)$('action').reset();selected=t.id;render()};body.append(tr);
 }
 const t=state.tasks.find(t=>t.id===selected&&t.month===month());
 $('selected').textContent=t?t.id+' — '+t.title+(t.assignment?' · '+t.assignment.issuer+' giao cho '+t.assignment.recipient+' ngày '+t.assignment.day:''):'Chọn một nhiệm vụ';
 $('milestoneText').textContent=t?t.milestones.map(m=>m.id+': '+m.title+' ('+m.weight+'%, '+m.due+', '+(m.verified?'đã xác nhận':'chưa xác nhận')+')').join(' • ')+(t.sourceRegistration?' · Nguồn: '+t.sourceRegistration.sourceRefs.map(x=>x.reference+' v'+x.revision+' '+x.locator).join('; '):''):'';
 $('taskSpecSummary').textContent=t?'Chỉ tiêu: '+(t.taskSpec?.target??'Chưa ghi nhận')+' · Biện pháp: '+(t.taskSpec?.measure??'Chưa ghi nhận'):'';
 $('wordingSummary').textContent=t?(t.wordingReview?'Rà soát câu chữ lúc đăng ký ('+t.wordingReview.version+'): '+t.wordingReview.issues.filter(x=>x.level==='review').length+' nội dung cần đối chiếu; không phải điểm KPI.':'Hồ sơ cũ chưa có bản rà soát câu chữ.'):'';
 $('action').querySelector('button').disabled=!t||state.closed.includes(month());
 $('register').querySelector('button[type=submit]').disabled=state.closed.includes(month());
 $('snapshots').replaceChildren(...state.snapshots.filter(x=>x.month===month()).map(x=>text('div',x.label+' · '+x.day+' · KH '+fmt(x.data.planPct)+' · TH '+fmt(x.data.actualPct)+' · '+x.ref,'entry')));
 $('events').replaceChildren(...state.events.slice(-50).reverse().map(e=>text('div',e.day+' · '+e.type+' · '+(e.task||'Kỳ')+' · '+JSON.stringify(e.details),'entry')));
 designer.render(selected);
 for(const id of ['register','assignForm'])attachFieldRibbons($(id),state,month());
 kpiUI.render();
 policyUI.render();
 knowledgeUI?.render();
 registrationModes?.render();
}
function fmt(v){return v==null?'—':v+'%'}
$('register').onsubmit=async e=>{e.preventDefault();if(busy||!loaded){show('Chưa sẵn sàng hoặc đang lưu');return}const form=e.target,f=Object.fromEntries(new FormData(form)),signature=draftSignature(form);try{
 const issues=specCheck.check();if(!confirm((issues.length?'Nội dung cần rà soát:\n'+issues.join('\n')+'\n\n':'')+'Xác nhận nội dung giả lập đã kiểm tra. Chỉ lưu nháp, chưa phê duyệt?'))return;
 const lines=f.milestones.trim().split('\n').filter(x=>x.trim());const ms=lines.length?lines.map(x=>{const p=x.split('|').map(y=>y.trim());if(p.length!==3)throw Error('Mỗi dòng mốc cần đúng 3 trường');return {title:p[0],due:p[1],weight:Number(p[2])}}):[{title:'Sản phẩm cuối',due:f.due,weight:100}];
 const saved=await mutate({...f,type:'register',month:entryMonth,quantity:Number(f.quantity),coefficient:Number(f.coefficient),milestones:ms,taskSpec:{target:f.target||null,measure:f.measure||null,confirmed:true},knowledgeRefs:knowledgeUI?.references(),formValues:designer.registrationValues()});if(mayClearSaved(form,signature,saved)){clearFormDraft(form);specCheck.refresh()}
 }catch(err){show(err.message)}};
$('action').onsubmit=e=>{e.preventDefault();const f=Object.fromEntries(new FormData(e.target));if(selected)mutate({...f,id:selected,moveLast:f.moveLast==='on'})};
$('snapshot').onsubmit=e=>{e.preventDefault();const f=Object.fromEntries(new FormData(e.target));mutate({...f,type:e.submitter?.value||'snapshot',month:month()})};
function pendingDrafts(){return hasDraft($('register'))||hasDraft($('assignForm'))||quickRegistration?.hasUnsaved()||sourceUI?.hasUnsaved()||boardUI?.hasUnsaved()||assistantUIs.some(u=>u.hasUnsaved())}
$('month').onchange=e=>{
 const requested=month(),dirty=!!pendingDrafts();let decision=periodDecision(entryMonth,requested,{busy:busy||loading,dirty});
 if(decision.reason==='confirm'&&confirm('Đổi tháng nhập liệu sẽ bỏ các phiếu và lựa chọn nhiệm vụ chưa lưu của kỳ hiện tại. Tiếp tục?'))decision=periodDecision(entryMonth,requested,{dirty,confirmed:true,busy:busy||loading});
 if(!decision.allow){$('month').value=entryMonth;e.stopImmediatePropagation();if(decision.reason!=='same')show(decision.reason==='busy'?'Đang tải hoặc lưu; giữ nguyên tháng.':'Giữ nguyên tháng nhập liệu và nội dung chưa lưu.');return}
 entryMonth=requested;selected=null;
 clearFormDraft($('register'));clearFormDraft($('assignForm'));$('action').reset();
 quickRegistration?.discardDraft();sourceUI?.discardDraft();boardUI?.discardDraft();for(const u of assistantUIs)u.discardDraft();
 render();
};
$('reload').onclick=load;
function download(name,content,mime){const b=new Blob([content],{type:mime}),u=URL.createObjectURL(b),a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
function csv(v){let s=String(v??'');if(/^\s*[=+\-@\t\r]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'}
$('csv').onclick=()=>{try{const r=exportReport(state,month(),day(),core);download('KPI-DEMO-'+month()+(r.locked?'-chot':'')+'.csv',reportCSV(r),'text/csv;charset=utf-8');if(r.legacy)show('Bản chốt cũ chưa có trường mở rộng; giữ nguyên dữ liệu, không suy diễn bổ sung.')}catch(e){show(e.message)}};
$('json').onclick=()=>download('KPI-DEMO-backup.json',JSON.stringify(state,null,2),'application/json');
if(!$('policyPanel')){const panel=document.createElement('section');panel.id='policyPanel';$('kpiPanel').before(panel)}
const policyUI=mountPolicy({getState:()=>state,getMonth:month,getDay:day,mutate,show,download});
const feedback=document.createElement('p');feedback.id='policyFeedback';feedback.setAttribute('role','status');feedback.setAttribute('aria-live','polite');$('policyPanel').prepend(feedback);
window.addEventListener('beforeunload',e=>{if(busy||policyUI.hasUnsaved?.()||pendingDrafts()){e.preventDefault();e.returnValue=''}});
function openSeatTask(id){if(selected!==id)$('action').reset();selected=id;location.hash='tasks';navigate('tasks');render();$('selected').scrollIntoView({block:'center'})}
function renderSeats(){drawSeats({state,month:month(),day:day(),openTask:openSeatTask})}
window.addEventListener('hashchange',()=>{if(loaded&&location.hash.startsWith('#seats'))renderSeats()});
const kpiUI=mountKPI({getState:()=>state,getMonth:month,getDay:day,mutate,download,show,selectTask:id=>{selected=id;location.hash='tasks';navigate('tasks');render();$('selected').scrollIntoView({block:'center'})}});
const boardUI=setupBoard({month,mutate,show,openTask:(id,taskMonth)=>{const task=state.tasks.find(t=>t.id===id&&t.month===taskMonth);if(!task){show('Không tìm thấy hồ sơ. Tải lại dữ liệu.');return}if(month()!==taskMonth){$('month').value=taskMonth;$('month').dispatchEvent(new Event('change'));if(month()!==taskMonth)return}openSeatTask(id)}});
const assistantUIs=['register','assignForm'].map(id=>mountAssistant($(id),()=>state,month));
quickRegistration=mountQuickRegistration($('register'),{getState:()=>state,getMonth:month,mutate,show});
sourceUI=mountSourceUI($('register'),{getState:()=>state,getMonth:month,getDay:day,mutate,show});
knowledgeUI=mountKnowledge($('register'),$('policyPanel'),{getState:()=>state,getMonth:month,getDay:day,mutate,show});
registrationModes=mountRegistrationModes($('register'),{sourceUI,quickRegistration,knowledgeUI});
const specCheck=mountSpecificationCheck($('register'),()=>({state,month:month(),day:day()}));
load();
