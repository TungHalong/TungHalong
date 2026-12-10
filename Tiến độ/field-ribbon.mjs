import {fieldReview,wordingGuides} from './wording-review.mjs';
import {contextualChoices} from './registration-modes.mjs';
import {policy} from './policy.mjs';
import {wardDraft,roleDisplay,recommendations} from './role-suggestions.mjs';
import {resolveSeat} from './seats.mjs';

const defaults=wardDraft();
const distinct=values=>[...new Set(values.filter(Boolean))];
export function suggestions({key,form,pack,state,month,control}){
 const f=form.elements;
 if(control.options)return [...control.options].filter(o=>o.value&&!o.disabled).map(o=>({value:o.value,label:o.textContent}));
 const role=resolveSeat(f.owner?.value||'',pack.roles);
 const roles=role?[role]:pack.roles.map(r=>r.id);
 const items=roles.flatMap(id=>recommendations(pack,id));
 const end=new Date(Date.UTC(+month.slice(0,4),+month.slice(5,7),0)).getUTCDate();
 const dates=[month+'-15',month+'-'+end];
 let values=[];
 if(control.dataset.field){
  if(control.type==='date')values=dates;
  else if(control.type==='number')values=['1','2','3'];
  else values=['DEMO · '+control.closest('label').firstChild.textContent.trim()];
 }else switch(key){
  case 'owner':case 'issuer':values=pack.roles.map(r=>roleDisplay(r,pack.roles));break;
  case 'title':values=items.map(x=>x.title);break;
  case 'output':{
   const matched=items.filter(x=>x.title===f.title?.value);
   values=(matched.length?matched:items).map(x=>x.output);break;
  }
  case 'source':values=['DEMO · Kế hoạch công tác tháng '+month,'DEMO · Phiếu giao nhiệm vụ tháng '+month];break;
  case 'quantity':values=['1','2','3','5'];break;
  case 'coefficient':values=['1','0.5','1.5'];break;
  case 'prior':values=state.tasks.filter(t=>f.kind.value==='carry'&&t.month<month&&state.closed.includes(t.month)&&!['accepted','draft','canceled'].includes(t.stage)&&!state.tasks.some(x=>x.prior===t.id&&x.stage!=='canceled')).map(t=>t.id);break;
  case 'due':values=dates;break;
  case 'milestones':{
   const due=f.due.value;
   if(due&&due.startsWith(month+'-'))values=[(f.output.value||'Sản phẩm cuối').replace(/[|\r\n]/g,' ')+' | '+due+' | 100'];
   break;
  }
 }
 return distinct(values).map(value=>({value,label:value}));
}

export function attachFieldRibbons(form,state,month){
 const pack=policy.bound(state,month)?.pack??defaults;
 for(const control of form.querySelectorAll('input,select,textarea')){
  const label=control.closest('label');
  if(!label||control.disabled||control.type==='file')continue;
  const key=control.name||control.dataset.field;
  if(!key)continue;
  let wrapper=label.parentElement;
  if(!wrapper.classList.contains('suggest-field')){
   wrapper=document.createElement('div');wrapper.className='suggest-field';
   label.before(wrapper);wrapper.append(label);
   const menu=document.createElement('details'),summary=document.createElement('summary');
   summary.textContent='Gợi ý';summary.setAttribute('aria-label','Gợi ý cho '+label.firstChild.textContent.trim());
   menu.append(summary,document.createElement('div'));wrapper.append(menu);
  }
  const menu=wrapper.lastElementChild,choices=menu.lastElementChild;
  const isRegister=form.id==='register';
  if(isRegister&&!control.dataset.contextClick&&!control.options){control.dataset.contextClick='1';control.addEventListener('click',()=>{if(form.dataset.registrationMode==='semi'&&!control.disabled)menu.open=true})}
  menu.open=false;
  menu.ontoggle=()=>{
   if(!menu.open){choices.replaceChildren();return}
   if(isRegister&&form.dataset.registrationMode==='auto'){menu.open=false;return}
   for(const other of form.querySelectorAll('.suggest-field > details[open]'))if(other!==menu)other.open=false;
   choices.replaceChildren();
   const values=()=>Object.fromEntries(new FormData(form));
   const context=isRegister&&!control.options?contextualChoices({key,values:values(),state,month,day:document.getElementById('day').value,custom:!!control.dataset.field}):null;
   const options=context?context.items:suggestions({key,form,pack,state,month,control});
   if(isRegister&&wordingGuides[key]){const g=document.createElement('p');g.textContent=wordingGuides[key];choices.append(g);if(control.value)for(const issue of fieldReview(key,values(),{month})){const p=document.createElement('p');p.textContent=issue.message;choices.append(p)}}
   if(context?.message){const note=document.createElement('p');note.textContent=context.message;choices.append(note)}
   if(context?.sourceRoute){const link=document.createElement('button');link.type='button';link.textContent='Mở đăng ký theo nguồn đã xác nhận';link.onclick=()=>form.dispatchEvent(new Event('registration:source'));choices.append(link)}
   if(!options.length&&!context?.message)choices.textContent='Chưa có mục phù hợp trong cấu hình kỳ này.';
   for(const {value,label,note,knowledge} of options){
    const button=document.createElement('button');button.type='button';button.textContent=label+(note?' · '+note:'');
    button.onclick=()=>{if(!menu.open)return;if(control.value&&control.value!==value&&!confirm('Thay nội dung của riêng trường này?'))return;control.value=value;control.dispatchEvent(new Event('input',{bubbles:true}));control.dispatchEvent(new Event('change',{bubbles:true}));if(isRegister)form.dispatchEvent(new CustomEvent('registration:sample-field',{detail:{key,knowledge:knowledge??null,value}}));menu.open=false;control.focus()};
    choices.append(button);
   }
   if(isRegister&&['title','output'].includes(key)&&options.length>1){const ai=document.createElement('button');ai.type='button';ai.textContent='AI nội bộ xếp gợi ý';const result=document.createElement('p');result.setAttribute('role','status');choices.append(ai,result);ai.onclick=async()=>{const list=options.slice(0,8),snapshot=JSON.stringify(values()),query=[values().owner,values().title,values().output].filter(Boolean).join(' ').slice(0,500);if(!query){result.textContent='Chọn ngữ cảnh trước.';return}ai.disabled=true;try{const r=await fetch('/api/assistant/rank',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query,items:list.map(x=>x.label.slice(0,450))})});const a=await r.json();if(!menu.open||!choices.contains(ai)||JSON.stringify(values())!==snapshot||document.getElementById('month').value!==month)return;result.textContent=r.ok&&a.status==='ok'&&Number.isInteger(a.choice)&&a.choice>=1&&a.choice<=list.length?'AI ưu tiên: '+list[a.choice-1].label+' · Chọn nút tương ứng nếu phù hợp.':'AI không có lựa chọn tin cậy; dùng danh mục.'}catch{if(menu.open&&choices.contains(ai))result.textContent='AI cục bộ chưa sẵn sàng; vẫn chọn thủ công.'}finally{ai.disabled=false}}}
  };
 }
 if(!form.dataset.suggestionListeners){
  form.dataset.suggestionListeners='1';
  form.addEventListener('input',()=>{for(const menu of form.querySelectorAll('.suggest-field > details[open]'))menu.open=false});
 }
}
