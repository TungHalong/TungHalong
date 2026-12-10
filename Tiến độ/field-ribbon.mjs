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
  menu.open=false;
  menu.ontoggle=()=>{
   if(!menu.open)return;
   for(const other of form.querySelectorAll('.suggest-field > details[open]'))if(other!==menu)other.open=false;
   choices.replaceChildren();
   const options=suggestions({key,form,pack,state,month,control});
   if(!options.length)choices.textContent=key==='prior'?'Chọn loại Chuyển tiếp để xem các nhiệm vụ kỳ trước đủ điều kiện.':key==='milestones'?'Chọn hạn hoàn thành trong kỳ để tạo mốc 100%.':'Chưa có mục phù hợp trong cấu hình kỳ này.';
   for(const {value,label} of options){
    const button=document.createElement('button');button.type='button';button.textContent=label;
    button.onclick=()=>{control.value=value;control.dispatchEvent(new Event('input',{bubbles:true}));control.dispatchEvent(new Event('change',{bubbles:true}));menu.open=false;control.focus()};
    choices.append(button);
   }
  };
 }
 if(!form.dataset.suggestionListeners){
  form.dataset.suggestionListeners='1';
  form.addEventListener('input',()=>{for(const menu of form.querySelectorAll('.suggest-field > details[open]'))menu.open=false});
 }
}
