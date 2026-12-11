import {hasDraft,clearFormDraft} from './draft-session.mjs';
import {policy} from './policy.mjs';
import {core} from './core.mjs';
import {wardDraft,roleDisplay,recommendations,resolveWorkspaceRole,projectWorkspaces} from './role-suggestions.mjs';
const defaults=wardDraft();
const node=(tag,text)=>{const e=document.createElement(tag);if(text!=null)e.textContent=text;return e};
export function resolveSeat(owner,roles){
 const id=resolveWorkspaceRole(owner,{roles});
 return roles.some(r=>r.id===id)?id:null;
}
export function drawSeats({state,month,day,openTask}){
 const panel=document.getElementById('seatPanel');
 if(!panel)return;
 const version=policy.bound(state,month),pack=version?.pack??defaults;
 const view=projectWorkspaces(state,month,version),roles=view.roles;
 const options=document.getElementById('seatOwners');
 options.replaceChildren(...roles.map(r=>{const o=node('option');o.value=roleDisplay(r,roles);return o}));
 const buckets=new Map(roles.map(r=>[r.id,r.tasks])),unassigned=view.unresolved.tasks;
 const closeMonth=state.closed.includes(month);
 const tree=document.getElementById('seatTree');
 const opened=new Set([...tree.querySelectorAll('details[open]')].map(x=>x.dataset.id));
 tree.replaceChildren();
 function branch(id,label,items){
  const group=node('details');group.dataset.id=id;group.open=opened.has(id)||location.hash==='#seats/'+id;
  const summary=node('summary',label+' ('+items.length+')');group.append(summary);
  const overview=node('a','Mở phân hệ');overview.href='#seats/'+id;group.append(overview);
  for(const task of items){
   const b=node('button',task.title);b.type='button';b.title=task.id+' · '+task.due;b.onclick=()=>openTask(task.id);group.append(b);
  }
  if(!items.length)group.append(node('small','Chưa có việc trong tháng'));
  tree.append(group);
 }
 for(const r of roles)branch(r.id,roleDisplay(r,roles),buckets.get(r.id));
 if(unassigned.length)branch('~','Chưa khớp chức danh',unassigned);
 const picker=document.getElementById('ribbonSuggestions'),prior=picker.querySelector('select')?.value;
 picker.replaceChildren();
 const label=node('label','Chọn chức danh'),select=node('select');label.append(select);picker.append(label);
 for(const r of roles){const o=node('option',roleDisplay(r,roles));o.value=r.id;select.append(o)}
 const chosen=location.hash.startsWith('#seats/')?location.hash.slice(7):prior;
 if(roles.some(r=>r.id===chosen))select.value=chosen;
 const choices=node('div');picker.append(choices);
 function listSuggestions(){
  choices.replaceChildren();const r=roles.find(x=>x.id===select.value);
  const suggestions=r?recommendations(pack,r.id):[];
  if(!suggestions.length)choices.append(node('p','Chưa có gợi ý cho chức danh này.'));
  for(const item of suggestions){
   const b=node('button',item.title+' → '+item.output);b.type='button';b.disabled=closeMonth;
   b.onclick=()=>{
    const form=document.getElementById('register'),f=form.elements;
    if(hasDraft(form)&&!confirm('Thay toàn bộ phiếu chưa lưu bằng nhiệm vụ mẫu? Nội dung, chỉ tiêu, biện pháp, hạn và căn cứ cũ sẽ được bỏ.'))return;
    clearFormDraft(form);f.title.value=item.title;f.output.value=item.output;f.owner.value=r.id;f.source.value='';form.dispatchEvent(new Event('input',{bubbles:true}));
    picker.hidden=true;document.getElementById('register').dispatchEvent(new Event('registration:manual'));location.hash='register';setTimeout(()=>f.source.focus(),0);
   };choices.append(b);
  }
 }
 select.onchange=listSuggestions;listSuggestions();
 panel.replaceChildren(node('h2','Phân hệ chức danh'),node('p','12 phân hệ gốc · Kỳ '+month+' · Cấu hình '+(view.version??'chưa gắn')+' · Nhiệm vụ toàn cơ quan: '+view.agency.total));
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
 detail.append(node('h3',(role?.moduleId??'Chưa phân loại')+' · '+title+' · '+month));
 if(role?.staffingStatus==='pending_official_staffing')detail.append(node('p','Chính trị viên: chưa đối chiếu biểu biên chế chính thức.'));
 if(role&&!role.configured)detail.append(node('p','Chưa có cấu hình chức trách được gắn cho vị trí này trong kỳ; không tự suy diễn.'));
 if(!role)detail.append(node('p','Cần đối chiếu mã đầu mối; không tự gán sang chức danh khác.'));
 const closed=state.closed.includes(month);
 const accepted=rows.filter(t=>t.stage==='accepted').length;
 const late=rows.filter(t=>['active','rework','submitted'].includes(t.stage)&&t.due<day).length;
 detail.append(node('p',rows.length+' nhiệm vụ · '+accepted+' đã nghiệm thu · '+late+' đang quá hạn'));
 if(role){
  const button=node('button','Đăng ký nhiệm vụ cho vị trí này');button.disabled=closed;button.dataset.registerSeat='yes';
  button.onclick=()=>{
   const field=document.getElementById('register').elements.owner;
   if(field.value&&field.value!==role.id&&!confirm('Đổi đầu mối trên phiếu đang nhập? Kiểm tra lại nhiệm vụ, chỉ tiêu và sản phẩm.'))return;
   field.value=role.id;field.dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('register').dispatchEvent(new Event('registration:manual'));location.hash='register';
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
  if(list.children.length)detail.append(node('h4',version?'Danh mục nhiệm vụ và sản phẩm theo cấu hình':'Gợi ý nghiên cứu chưa xác nhận'),list);
 }
}
