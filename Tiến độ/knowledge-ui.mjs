import {captureCandidates,knowledgeTemplates} from './knowledge.mjs';
const el=(tag,text)=>{const n=document.createElement(tag);if(text!=null)n.textContent=text;return n};
const btn=(s,f)=>{const b=el('button',s);b.type='button';b.onclick=f;return b};
function field(parent,label,input){const l=el('label',label);l.append(input);parent.append(l);return input}
export function mountKnowledge(form,management,{getState,getMonth,getDay,mutate,show}){
 const panel=el('section');panel.className='quick-registration';panel.hidden=true;panel.append(el('h3','Mẫu nghiệp vụ đã duyệt'),el('p','Tham khảo cách diễn đạt, không lấy hạn, căn cứ hoặc định mức cũ.'));
 const list=el('div');list.className='quick-choices';panel.append(list);form.before(panel);
 const manage=el('details');manage.className='quick-registration';manage.append(el('summary','Thư viện tri thức đã duyệt (giả lập)'));
 const candidates=field(manage,'Hồ sơ đủ điều kiện',el('select')),reviewer=field(manage,'Mã người rà soát',el('input')),evidence=field(manage,'Mã minh chứng',el('input')),until=field(manage,'Mẫu dùng đến hết tháng',el('input'));until.type='month';reviewer.placeholder='DEMO-REVIEWER';evidence.placeholder='DEMO-CHECK';
 const docs=el('div');manage.append(btn('Đưa vào kho nháp',()=>execute({type:'knowledge_capture',task:candidates.value})),docs);management.append(manage);
 let refs={},pickedMonth=getMonth();
 function clearIfChanged(){if(pickedMonth!==getMonth()){refs={};pickedMonth=getMonth()}for(const [k,r] of Object.entries(refs))if(form.elements[k].value!==r.value||['owner','title','output'].some(f=>form.elements[f].value!==r.context[f]))delete refs[k]}
 function record(key,value,ref){if(!['target','measure'].includes(key))return;if(!ref){delete refs[key];return}refs[key]={...ref,value,context:Object.fromEntries(['owner','title','output'].map(k=>[k,form.elements[k].value]))};pickedMonth=getMonth()}
 form.addEventListener('input',clearIfChanged);form.addEventListener('change',clearIfChanged);form.addEventListener('reset',()=>{refs={}});
 form.addEventListener('registration:sample-field',e=>record(e.detail.key,e.detail.value,e.detail.knowledge));
 async function execute(c){if(confirm('Xác nhận thao tác với dữ liệu giả lập?'))await mutate({...c,synthetic:true,confirmed:true,expectedSequence:getState().sequence})}
 function fill(e){
  if(!knowledgeTemplates(getState(),getMonth(),getDay()).some(x=>x.id===e.id&&x.revision===e.revision)){show('Mẫu không còn phù hợp.');return}
  const v={owner:e.role,title:e.title,output:e.output,target:e.content.target??'',measure:e.content.measure??''};
  if(['source','due','milestones','prior'].some(k=>form.elements[k].value)||form.elements.kind.value!=='planned'||Object.entries(v).some(([k,x])=>form.elements[k].value&&form.elements[k].value!==x)){show('Phiếu đang có nội dung khác; lưu hoặc xóa thủ công trước khi chọn mẫu.');return}
  if(!confirm('Chuẩn bị phiếu nháp từ mẫu? Cần xác định căn cứ, hạn và khối lượng kỳ mới.'))return;
  form.dispatchEvent(new Event('registration:manual'));refs={};for(const [k,x] of Object.entries(v))form.elements[k].value=x;
  for(const k of ['target','measure'])if(v[k])record(k,v[k],{id:e.id,revision:e.revision});form.dispatchEvent(new Event('input',{bubbles:true}));form.elements.source.focus();show('Đã chuẩn bị phiếu, chưa đăng ký.');
 }
 function render(){
  clearIfChanged();const s=getState(),m=getMonth(),day=getDay(),chosen=candidates.value;candidates.replaceChildren();const empty=el('option','Chọn hồ sơ');empty.value='';candidates.append(empty);for(const t of captureCandidates(s,day)){const o=el('option',t.id+' · '+t.title+' · '+t.month);o.value=t.id;candidates.append(o)}if([...candidates.options].some(o=>o.value===chosen))candidates.value=chosen;if(!until.value)until.value=m;
  docs.replaceChildren();for(const e of [...(s.knowledge?.entries??[])].reverse()){const row=el('article');row.className='quick-card';row.append(el('strong',e.id+' · '+e.title),el('p',e.status+' · hồ sơ '+e.originTask),el('p','Chỉ tiêu: '+(e.content.target??'—')),el('p','Biện pháp: '+(e.content.measure??'—')));
   if(e.status==='draft')row.append(btn('Xác nhận mẫu',()=>execute({type:'knowledge_approve',id:e.id,revision:e.revision,reviewer:reviewer.value,evidence:evidence.value,validThrough:until.value})));
   if(e.status!=='withdrawn')row.append(btn('Thu hồi',()=>execute({type:'knowledge_withdraw',id:e.id,revision:e.revision,reviewer:reviewer.value,evidence:evidence.value})));docs.append(row)}
  list.replaceChildren();const templates=knowledgeTemplates(s,m,day);if(!templates.length)list.append(el('p','Chưa có mẫu phù hợp hoặc đã có nguồn ưu tiên.'));
  for(const e of templates){const row=el('article');row.className='quick-card';row.append(el('strong',e.title),el('p',e.role+' · '+e.id+' · '+e.originTask),el('p',e.output),el('p','Chỉ tiêu: '+(e.content.target??'—')),el('p','Biện pháp: '+(e.content.measure??'—')),btn('Chuẩn bị phiếu',()=>fill(e)));list.append(row)}
 }
 return {panel,render,references(){clearIfChanged();return Object.fromEntries(Object.entries(refs).map(([k,r])=>[k,{id:r.id,revision:r.revision}]))}};
}
