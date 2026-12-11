import {policy} from './policy.mjs';
import {wardDraft,roleDisplay} from './role-suggestions.mjs';
import {resolveSeat} from './seats.mjs';

const demo=wardDraft();
const fold=s=>s.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'').replaceAll('đ','d');
const words=s=>new Set(fold(s).match(/[a-z0-9]+/g)||[]);
const node=(tag,text)=>{const e=document.createElement(tag);if(text)e.textContent=text;return e};

export function shortlist(pack,query,owner){
 const selected=resolveSeat(owner,pack.roles);
 const codes=fold(query).match(/\bbc\d{2}\b/g)||[];
 const tokens=words(query),rows=[];
 for(const role of pack.roles){
  if((owner&&selected!==role.id)||(codes.length&&!codes.includes(fold(role.id))))continue;
  for(const duty of pack.duties.filter(x=>x.roles.includes(role.id))){
   for(const product of pack.products.filter(x=>x.duty===duty.id)){
    const vocabulary=words(duty.name+' '+product.name+' '+role.name);
    const score=[...tokens].filter(t=>vocabulary.has(t)).length;
    rows.push({owner:roleDisplay(role,pack.roles),title:duty.name,output:product.name,score});
   }
  }
 }
 return rows.sort((a,b)=>b.score-a.score).filter(x=>x.score||selected||codes.length).slice(0,8);
}

export function explicitFields(query,month){
 const fields={},s=fold(query);
 const q=s.match(/\b(?:so luong|sl)\s*[:=]?\s*(\d+)\b(?![.,]\d)/);
 if(q&&+q[1]>=1&&+q[1]<=10000)fields.quantity=q[1];
 const m=s.match(/\bhan(?: hoan thanh)?\s*[:=]?\s*(?:ngay\s*)?(\d{1,2})[/-](\d{1,2})(?:[/-](\d{4}))?\b/);
 if(m){
  const due=(m[3]||month.slice(0,4))+'-'+m[2].padStart(2,'0')+'-'+m[1].padStart(2,'0');
  const d=new Date(due+'T00:00:00Z');
  if(due.startsWith(month+'-')&&Number.isFinite(+d)&&d.toISOString().startsWith(due))fields.due=due;
 }
 return fields;
}

export function mountAssistant(form,getState,getMonth){
 const section=node('section');section.className='draft-assistant';
 const heading=node('h3','Trợ lý soạn phiếu'),label=node('label','Mô tả nhiệm vụ giả lập');
 const input=node('textarea');input.rows=2;input.maxLength=500;input.placeholder='BC11 đối chiếu sổ văn bản, số lượng 2, hạn 20/12';label.append(input);
 const btn=node('button','Đề xuất phiếu'),local=node('button','Nhờ AI trên máy chọn');
 btn.type=local.type='button';const status=node('p');status.setAttribute('role','status');
 const preview=node('div');section.append(heading,label,btn,local,status,preview);form.before(section);
 let generation=0;
 function clear(){generation++;preview.replaceChildren();status.textContent='';local.disabled=false}
 input.oninput=clear;document.getElementById('month').addEventListener('change',clear);
 form.addEventListener('input',clear);
 async function suggest(useAI){
  clear();
  const ticket=generation,month=getMonth(),state=getState(),version=policy.bound(state,month),pack=version?.pack??demo;
  const query=input.value.trim(),owner=form.elements.owner.value;
  const valid=()=>ticket===generation&&getMonth()===month&&getState()===state&&form.elements.owner.value===owner&&!state.closed.includes(month);
  if(!query||state.closed.includes(month)){status.textContent='Nhập mô tả và chọn kỳ đang mở.';return}
  const rows=shortlist(pack,query,owner);
  if(!rows.length){status.textContent='Chưa tìm thấy công việc phù hợp. Kiểm tra đầu mối hoặc thêm từ khóa.';return}
  let index=0,note='Đối chiếu từ khóa trong danh mục.';
  if(useAI){
   local.disabled=true;status.textContent='Mô hình trên máy đang đọc các lựa chọn…';
   try{
    const response=await fetch('/api/assistant/rank',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query,items:rows.map(x=>(x.owner+' | '+x.title+' | '+x.output).slice(0,450))})});
    const r=await response.json();
    if(!valid()){if(ticket===generation)clear();return}
    if(r.status==='ok'&&r.choice>0&&r.choice<=rows.length){index=r.choice-1;note='AI đề xuất lựa chọn '+r.choice+' · '+r.model+'.'}
    else note=r.status==='ok'?'AI chưa xác định được mục phù hợp. Chọn thủ công từ danh sách.':'AI trên máy đang bận hoặc chưa sẵn sàng. Hiển thị kết quả theo từ khóa.';
   }catch{note='Chưa kết nối được mô hình cục bộ. Hiển thị kết quả theo từ khóa.'}
   if(ticket===generation)local.disabled=false;
  }
  if(!valid())return;
  status.textContent=note+' Nguồn: '+(version?'cấu hình kỳ '+version.id:'danh mục đề xuất giả lập')+'.';
  const pick=node('select'),choose=node('label','Công việc trong danh mục');choose.append(pick);
  rows.forEach((r,i)=>{const o=node('option',(i+1)+'. '+r.owner+' · '+r.title);o.value=i;pick.append(o)});pick.selectedIndex=index;
  const fields=node('div'),apply=node('button','Áp dụng các ô đã chọn');apply.type='button';preview.append(choose,fields,apply);
  function display(){
   fields.replaceChildren();const {title,output,owner}=rows[pick.selectedIndex],parsed=explicitFields(query,month);
   const proposed={title,output,owner,...parsed};
   if(parsed.due)proposed.milestones=output.replace(/[|\r\n]/g,' ')+' | '+parsed.due+' | 100';
   const labels={title:'Nhiệm vụ',output:'Sản phẩm',owner:'Đầu mối',quantity:'Số lượng',due:'Hạn',milestones:'Mốc cuối'};
   for(const [key,value] of Object.entries(proposed)){
    const l=node('label'),c=node('input');c.type='checkbox';c.dataset.key=key;c.value=value;
    const current=form.elements[key].value;c.checked=!current||current===value;
    l.append(c,' '+labels[key]+' · '+value+(current&&value!==current?' (đang có: '+current+')':''));fields.append(l);
   }
  }
  pick.onchange=display;display();
  apply.onclick=()=>{
   if(!valid()){clear();status.textContent='Phiếu hoặc kỳ đã đổi. Hãy tạo lại đề xuất.';return}
   const choices=[...fields.querySelectorAll('input:checked')];
   if(!choices.length){status.textContent='Chọn ít nhất một ô.';return}
   for(const c of choices)form.elements[c.dataset.key].value=c.value;
   form.dispatchEvent(new Event('input',{bubbles:true}));
   status.textContent='Đã điền '+choices.length+' ô. Kiểm tra căn cứ và các trường còn lại trước khi lưu.';
  };
 }
 btn.onclick=()=>suggest(false);local.onclick=()=>suggest(true);
 return {hasUnsaved:()=>!!input.value.trim(),discardDraft(){input.value='';clear()}};
}
