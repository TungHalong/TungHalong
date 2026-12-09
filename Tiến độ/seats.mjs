import {policy} from './policy.mjs';
import {core} from './core.mjs';
import {wardDraft,roleDisplay,recommendations} from './role-suggestions.mjs';
const defaults=wardDraft();
const node=(tag,text)=>{const e=document.createElement(tag);if(text!=null)e.textContent=text;return e};
const norm=s=>String(s??'').normalize('NFC').trim().toLocaleLowerCase('vi');
export function resolveSeat(owner,roles){
 const value=norm(owner);
 const exact=roles.find(r=>norm(r.id)===value);
 if(exact)return exact.id;
 const matches=roles.filter(r=>norm(roleDisplay(r,roles))===value);
 return matches.length===1?matches[0].id:null;
}
export function drawSeats({state,month,day,openTask}){
 const panel=document.getElementById('seatPanel');
 if(!panel)return;
 const pack=policy.bound(state,month)?.pack??defaults;
 const roles=pack.roles, tasks=state.tasks.filter(t=>t.month===month);
 const options=document.getElementById('seatOwners');
 options.replaceChildren(...roles.map(r=>{const o=node('option');o.value=roleDisplay(r,roles);return o}));
 const buckets=new Map(roles.map(r=>[r.id,[]])),unassigned=[];
 for(const t of tasks)(buckets.get(resolveSeat(t.owner,roles))??unassigned).push(t);
 panel.replaceChildren(node('h2','Theo dõi theo chức danh'));
 const menu=node('div');menu.className='seat-menu';panel.append(menu);
 function link(key,title,count){
  const a=node('a',title);a.href='#seats/'+key;
  a.append(node('small',count+' nhiệm vụ'));menu.append(a);
  if(location.hash==='#seats/'+key)a.setAttribute('aria-current','page');
 }
 for(const r of roles)link(r.id,roleDisplay(r,roles),buckets.get(r.id).length);
 if(unassigned.length)link('~','Chưa khớp chức danh',unassigned.length);
 const key=location.hash.slice(1).split('/')[1],role=roles.find(r=>r.id===key);
 if(!role&&key!=='~')return;
 const rows=role?buckets.get(key):unassigned;
 const title=role?roleDisplay(role,roles):'Chưa khớp chức danh';
 const detail=node('article');detail.className='seat-detail';panel.append(detail);
 detail.append(node('h3',title+' · '+month));
 const closed=state.closed.includes(month);
 const accepted=rows.filter(t=>t.stage==='accepted').length;
 const late=rows.filter(t=>['active','rework','submitted'].includes(t.stage)&&t.due<day).length;
 detail.append(node('p',rows.length+' nhiệm vụ · '+accepted+' đã nghiệm thu · '+late+' đang quá hạn'));
 if(role){
  const button=node('button','Đăng ký nhiệm vụ cho vị trí này');button.disabled=closed;
  button.onclick=()=>{
   const field=document.getElementById('register').elements.owner;
   if(field.value&&field.value!==title&&!confirm('Đổi đầu mối trên phiếu đang nhập?'))return;
   field.value=title;location.hash='register';
  };detail.append(button);
 }
 if(rows.length){
  const wrap=node('div');wrap.className='seat-scroll';const table=node('table');wrap.append(table);detail.append(wrap);
  const head=node('tr');for(const col of ['Nhiệm vụ','Sản phẩm','Hạn','Trạng thái',''])head.append(node('th',col));table.append(head);
  for(const t of [...rows].sort((a,b)=>a.due.localeCompare(b.due))){
   const tr=node('tr');for(const value of [t.title,t.output,t.due,core.status(t,day)])tr.append(node('td',value));
   const cell=node('td'),b=node('button','Mở');b.onclick=()=>openTask(t.id);cell.append(b);tr.append(cell);table.append(tr);
  }
 }else detail.append(node('p','Chưa có nhiệm vụ trong tháng đã chọn.'));
 if(role){
  const list=node('ul');for(const item of recommendations(pack,key))list.append(node('li',item.title+' · '+item.output));
  if(list.children.length)detail.append(node('h4','Gợi ý nhiệm vụ và sản phẩm'),list);
 }
}
