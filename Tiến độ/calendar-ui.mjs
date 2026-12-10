import {calendar as M} from './calendar-model.mjs';
import {workspaceRoles,resolveWorkspaceRole} from './role-suggestions.mjs';
import {policy} from './policy.mjs';
const el=(t,s,c)=>{const n=document.createElement(t);if(s!=null)n.textContent=s;if(c)n.className=c;return n};
const svg=(t,a={},s)=>{const n=document.createElementNS('http://www.w3.org/2000/svg',t);for(const [k,v] of Object.entries(a))n.setAttribute(k,String(v));if(s!=null)n.textContent=s;return n};
const btn=(s,f,c)=>{const b=el('button',s,c);b.type='button';b.onclick=f;return b};
const labels={accepted:'Đã nghiệm thu',active:'Đang thực hiện',pending:'Chờ nghiệm thu',late:'Quá hạn',draft:'Chờ duyệt',locked:'Kỳ khóa, chưa xong',canceled:'Đã hủy'};
const colors={accepted:'#477d50',active:'#407ca1',pending:'#a77c28',late:'#b1443d',draft:'#a77c28',locked:'#858c83',canceled:'#858c83'};
const keys=['all','accepted','active','draft','pending','late','other'];
const names={all:'Tổng nhiệm vụ',accepted:'Đã nghiệm thu',active:'Đang thực hiện',draft:'Chờ duyệt',pending:'Chờ nghiệm thu',late:'Quá hạn',soon:'Sắp đến hạn',other:'Khóa kỳ / hủy'};
export function dueSoon(r,asOf){return !!asOf&&!r.closed&&['active','rework','submitted'].includes(r.stage)&&r.due>=asOf&&r.due<=M.add(asOf,2)}
export function matches(r,k,asOf){return k==='all'||(k==='soon'?dueSoon(r,asOf):k==='waiting'?['draft','pending'].includes(r.status):k==='other'?['locked','canceled'].includes(r.status):r.status===k)}
export function statusDistribution(rows){const total=rows.length;return keys.slice(1).map(k=>{const n=rows.filter(r=>matches(r,k)).length;return {k,n,pct:total?100*n/total:0}})}
export function registrationScope(role,entryMonth){if(!/^\d{4}-(0[1-9]|1[0-2])$/.test(entryMonth))throw Error('Kỳ nhập sai');return {role:role==='all'||role==='__unresolved'?'':role,month:entryMonth}}

export function boardView(state,anchor,mode,asOf,role='all',filter='all',query=''){
 const p=M.period(anchor,mode),packs=new Map(),roles=new Map(workspaceRoles().map(r=>[r.id,r]));
 const pack=m=>{if(!packs.has(m))packs.set(m,state.policy?policy.bound(state,m)?.pack??null:null);return packs.get(m)};
 const rows=M.project(state,p,asOf,(owner,m)=>resolveWorkspaceRole(owner,pack(m)));
 for(const m of new Set(rows.map(r=>r.month)))for(const r of workspaceRoles(pack(m)))roles.set(r.id,r);
 if(rows.some(r=>r.role==='__unresolved'))roles.set('__unresolved',{id:'__unresolved',name:'Đầu mối chưa ánh xạ'});
 const scoped=rows.filter(r=>role==='all'||r.role===role),summary=M.summarize(scoped),norm=s=>String(s??'').normalize('NFC').toLocaleLowerCase('vi'),q=norm(query).trim();
 const visible=scoped.filter(r=>matches(r,filter,asOf)&&(!q||[r.title,r.id,r.owner,r.output].some(s=>norm(s).includes(q))));
 return {p,rows,summary,visible,roles:[...roles.values()],cards:keys.map(k=>({k,n:scoped.filter(r=>matches(r,k,asOf)).length})),distribution:statusDistribution(scoped),soon:scoped.filter(r=>dueSoon(r,asOf)).length,roleCounts:[...roles.values()].map(r=>({...r,summary:M.summarize(rows.filter(x=>x.role===r.id))}))};
}
export function createCalendarUI(root,{openTask,openRegistration}={}){
 let state,mode='month',anchor='',asOf='',entryMonth='',role='all',filter='all',query='';
 root.classList.add('calendar-live');
 const toolbar=el('div',null,'cal-toolbar'),modes=el('div',null,'cal-modes'),date=el('input'),select=el('select'),range=el('strong',null,'cal-range'),modeButtons=[];
 date.type='date';date.min='2000-01-01';date.max='2099-12-31';date.setAttribute('aria-label','Ngày tham chiếu');select.setAttribute('aria-label','Chức danh');
 function change(x){if(M.valid(x)&&x>='2000-01-01'&&x<='2099-12-31')anchor=x;render()}
 for(const [k,n] of [['day','Ngày'],['week','Tuần'],['month','Tháng'],['year','Năm']]){const b=btn(n,()=>{mode=k;render()});b.dataset.mode=k;modes.append(b);modeButtons.push(b)}
 const prev=btn('‹',()=>change(M.shift(anchor,mode,-1))),next=btn('›',()=>change(M.shift(anchor,mode,1)));prev.setAttribute('aria-label','Kỳ trước');next.setAttribute('aria-label','Kỳ sau');
 date.onchange=()=>change(date.value);select.onchange=()=>{role=select.value;filter='all';render()};toolbar.append(modes,prev,date,next,btn('Hôm nay',()=>change(asOf)),select,range);
 const note=el('p',null,'cal-note'),cards=el('div',null,'cal-metrics'),panel=el('article',null,'cal-panel'),heading=el('div',null,'cal-heading'),search=el('input'),count=el('span',null,'cal-note');
 search.type='search';search.placeholder='Tìm nhiệm vụ…';search.setAttribute('aria-label','Tìm nhiệm vụ');search.oninput=()=>{query=search.value;render()};
 heading.append(el('h3','Tiến độ công việc'),count,search);
 const scroll=el('div',null,'cal-scroll'),table=el('table',null,'cal-table');scroll.append(table);
 panel.append(heading,el('p','Thanh: từ duyệt đến hạn · ◆ Hạn hiện hành · │ Hạn gốc đổi · ● Mốc xác nhận · ✓ Nghiệm thu · Nét đứt đỏ: quá hạn','cal-note'),scroll);
 const insights=el('div',null,'board-insights'),dist=el('article',null,'board-dist'),distBar=el('div',null,'board-dist-bar'),legend=el('div',null,'board-dist-legend'),action=el('article',null,'board-next'),scope=el('p',null,'cal-note'),soon=btn('',()=>{filter='soon';render()},'board-soon');
 dist.append(el('h3','Phân bố nhiệm vụ'),distBar,legend);action.append(el('h3','Đăng ký và xử lý nhanh'),scope,soon);
 const buttons=el('div',null,'board-quick-buttons');if(openRegistration)for(const [route,label] of [['source','Chọn từ nguồn'],['semi','Tự đề xuất'],['pro','Chuyên nghiệp']])buttons.append(btn(label,()=>openRegistration(route,registrationScope(role,entryMonth))));action.append(buttons);insights.append(dist,action);
 const bottom=el('div',null,'cal-bottom'),ringPanel=el('article'),ring=el('div',null,'cal-ring'),ringNote=el('p',null,'cal-note'),rolesPanel=el('article'),roles=el('div',null,'cal-roles');ringPanel.append(el('h3','Tỷ lệ nghiệm thu'),ring,ringNote);rolesPanel.append(el('h3','Nhiệm vụ từng chức danh'),roles);bottom.append(ringPanel,rolesPanel);
 const dialog=el('dialog',null,'cal-dialog'),detail=el('div'),actions=el('div',null,'compact'),close=btn('Đóng',()=>dialog.close(),'cal-secondary');dialog.setAttribute('aria-label','Chi tiết nhiệm vụ');dialog.append(detail,actions);actions.append(close);root.append(toolbar,note,cards,insights,panel,bottom,dialog);
 function inspect(r){
  detail.replaceChildren(el('h2',r.title),el('p',r.id+' · '+r.owner+' · '+labels[r.status]),el('p','Sản phẩm: '+r.output),el('p','Căn cứ: '+r.source),el('p','Đăng ký: '+M.fmt(r.created)+' · Duyệt: '+M.fmt(r.approved)),el('p','Hạn gốc: '+M.fmt(r.originalDue)+' · Hạn hiện hành: '+M.fmt(r.due)),el('p','Nộp: '+M.fmt(r.submitted)+' · Nghiệm thu: '+M.fmt(r.accepted)),el('p','Mốc xác nhận: '+r.verifiedPct+'%'+(r.prior?' · Chuyển tiếp từ '+r.prior:'')));
  const t=state.tasks.find(x=>x.id===r.id);detail.append(el('p','Chỉ tiêu: '+(t?.taskSpec?.target??'Chưa ghi nhận')),el('p','Biện pháp: '+(t?.taskSpec?.measure??'Chưa ghi nhận')));if(t?.sourceRegistration){const refs=el('details');refs.append(el('summary','Nguồn liên kết'));for(const f of t.sourceRegistration.sourceRefs)refs.append(el('p',f.reference+' v'+f.revision+' · '+f.locator));detail.append(refs)}
  const list=el('ul');for(const m of r.milestones)list.append(el('li',m.title+' · '+M.fmt(m.due)+' · '+m.weight+'% · '+(m.verified?'Xác nhận '+M.fmt(m.verified):'Chưa xác nhận')));detail.append(list);actions.replaceChildren(close);
  if(openTask)actions.prepend(btn(r.closed?'Mở hồ sơ kỳ khóa':'Mở hồ sơ / xử lý',()=>{dialog.close();openTask(r.id,r.month)}));
  if(!dialog.open)dialog.showModal();
 }
 function timeline(p,w,r=null){
  const height=r?40:34,s=svg('svg',{viewBox:'0 0 '+w+' '+height,preserveAspectRatio:'none','aria-hidden':'true'});let x=0;
  for(const c of p.columns){const a=c.len/p.len*w;if(c.weekend)s.append(svg('rect',{x,y:0,width:a,height,fill:'#e8eee5'}));s.append(svg('line',{x1:x,y1:0,x2:x,y2:height,stroke:'#d7e1d5'}));if(!r)s.append(svg('text',{x:x+a/2,y:21,'font-size':11,'text-anchor':'middle',fill:'#405647'},c.label));x+=a}if(!r)return s;
  const now=M.point(asOf,p);if(now!=null)s.append(svg('line',{x1:now*w,y1:0,x2:now*w,y2:40,stroke:'#a68a4c','stroke-dasharray':'3 3'}));
  const box=r.plan?M.clip(r.plan.start,r.plan.end,p):null;if(box)s.append(svg('rect',{x:box.left*w,y:11,width:box.width*w,height:17,rx:3,fill:colors[r.status]??'#858c83'}));
  const late=r.overdue?M.clip(r.overdue.start,r.overdue.end,p):null;if(late)s.append(svg('rect',{x:late.left*w,y:11,width:late.width*w,height:17,fill:'#f7e1dd',stroke:'#b1443d','stroke-dasharray':'4 3'}));
  const mark=(d,k)=>{const pos=M.point(d,p);if(pos==null)return;const x=pos*w;if(k==='old')s.append(svg('line',{x1:x,y1:2,x2:x,y2:38,stroke:'#b38b3f','stroke-dasharray':'3 2','stroke-width':2}));else if(k==='due')s.append(svg('path',{d:'M'+x+' 4 l4 5 -4 5 -4 -5 Z',fill:'#334b39'}));else if(k==='verified')s.append(svg('circle',{cx:x,cy:33,r:3.3,fill:'#285c38',stroke:'#fff'}));else s.append(svg('text',{x,y:9,'font-size':12,fill:'#285c38','font-weight':700,'text-anchor':'middle'},'✓'))};
  if(r.originalDue!==r.due)mark(r.originalDue,'old');mark(r.due,'due');for(const m of r.milestones)mark(m.verified,'verified');mark(r.accepted,'accepted');return s;
 }
 function render(){if(!state)return;try{
  const v=boardView(state,anchor,mode,asOf,role,filter,query),p=v.p,s=v.summary;
  if(role!=='all'&&!v.roles.some(r=>r.id===role)){role='all';return render()}
  date.value=anchor;range.textContent=M.fmt(p.start)+(p.start===p.end?'':' – '+M.fmt(p.end));for(const b of modeButtons)b.setAttribute('aria-pressed',String(b.dataset.mode===mode));
  select.replaceChildren();for(const r of [{id:'all',name:'Toàn cơ quan'},...v.roles]){const o=el('option',r.name);o.value=r.id;select.append(o)}select.value=role;
  note.textContent='Trạng thái tại '+M.fmt(asOf)+' · Kỳ xem không tái lập lịch sử · Kỳ nhập: '+entryMonth+' · '+(s.chains!==s.total?s.chains+' chuỗi nhiệm vụ / '+s.total+' hồ sơ · ':'')+'Quá hạn được ưu tiên khi phân nhóm. Dữ liệu giả lập.';
  cards.replaceChildren();for(const a of v.cards){if(a.k==='other'&&a.n===0&&filter!=='other')continue;const b=btn('',()=>{filter=a.k;render()},'cal-metric cal-'+a.k);b.setAttribute('aria-pressed',String(filter===a.k));b.append(el('span',names[a.k]),el('strong',a.n));cards.append(b)}
  distBar.replaceChildren();legend.replaceChildren();for(const a of v.distribution){const color=a.k==='other'?'#858c83':colors[a.k]??'#858c83';if(a.n){const part=el('div');part.style.flexGrow=String(a.n);part.style.background=color;part.title=names[a.k]+': '+a.n;distBar.append(part)}const b=btn(names[a.k]+' · '+a.n,()=>{filter=a.k;render()},'board-legend-item');b.setAttribute('aria-pressed',String(filter===a.k));const dot=el('span');dot.style.background=color;b.prepend(dot);legend.append(b)}if(!s.total)distBar.append(el('span','Chưa có dữ liệu'));
  soon.disabled=false;for(const b of buttons.querySelectorAll('button'))b.disabled=false;
  scope.textContent='Kỳ đăng ký '+entryMonth+' · '+(v.roles.find(x=>x.id===role)?.name??'Toàn cơ quan')+(p.start.slice(0,7)!==entryMonth||p.end.slice(0,7)!==entryMonth?' · khác kỳ xem; không tự đổi kỳ nhập':'');
  soon.replaceChildren(el('strong',v.soon),el('span','Việc đến hạn hôm nay và 2 ngày tới'));soon.setAttribute('aria-pressed',String(filter==='soon'));
  count.textContent=v.visible.length+' / '+s.total+' hồ sơ';table.className='cal-table cal-'+mode;
  const w=Math.max(620,p.columns.length*31),head=el('thead'),tr=el('tr'),ht=el('th',null,'cal-axis');ht.append(timeline(p,w));tr.append(el('th','Nhiệm vụ / đầu mối'),el('th','Mốc xác nhận'),ht);head.append(tr);const body=el('tbody');
  for(const r of v.visible){const tr=el('tr'),td=el('td'),b=btn(r.title,()=>inspect(r),'cal-name');b.append(el('small',r.owner+' · '+labels[r.status]));td.append(b);const prog=el('td',null,'cal-progress'),pr=el('progress');pr.max=100;pr.value=r.verifiedPct;pr.setAttribute('aria-label','Mốc xác nhận');prog.append(el('strong',r.approved?r.verifiedPct+'%':'—'));if(r.approved)prog.append(pr);const t=el('td',null,'cal-axis'),hit=btn('',()=>inspect(r),'cal-hit');hit.setAttribute('aria-label',r.title+' · hạn '+M.fmt(r.due));hit.append(timeline(p,w,r));t.append(hit);tr.append(td,prog,t);body.append(tr)}
  if(!v.visible.length){const tr=el('tr'),td=el('td',s.total?'Không có nhiệm vụ phù hợp.':'Chưa có nhiệm vụ trong kỳ xem.');td.colSpan=3;tr.append(td);body.append(tr)}table.replaceChildren(head,body);
  const den=s.total-s.counts.draft-s.counts.canceled,rate=s.acceptedRate??0,label=s.acceptedRate==null?'—':rate.toLocaleString('vi-VN',{maximumFractionDigits:1})+'%',rs=svg('svg',{viewBox:'0 0 160 112',role:'img','aria-label':'Tỷ lệ nghiệm thu '+label});rs.append(svg('circle',{cx:80,cy:55,r:39,fill:'none',stroke:'#dce6d8','stroke-width':14}));if(den)rs.append(svg('circle',{cx:80,cy:55,r:39,fill:'none',stroke:'#477d50','stroke-width':14,pathLength:100,'stroke-dasharray':rate+' '+(100-rate),transform:'rotate(-90 80 55)'}));rs.append(svg('text',{x:80,y:60,'text-anchor':'middle','font-size':23,'font-weight':800,fill:'#304c37'},label));ring.replaceChildren(rs);ringNote.textContent=s.counts.accepted+' nghiệm thu / '+den+' hồ sơ đã duyệt, không hủy. Không phải điểm KPI.';
  roles.replaceChildren();for(const z of v.roleCounts){const b=btn('',()=>{role=role===z.id?'all':z.id;filter='all';render()},'cal-role');b.setAttribute('aria-pressed',String(role===z.id));b.append(el('span',z.name),el('strong',z.summary.total),el('small',z.summary.counts.accepted+' xong · '+z.summary.counts.late+' quá hạn'));roles.append(b)}
 }catch(e){note.textContent='Lỗi lịch: '+e.message;cards.replaceChildren();table.replaceChildren();ring.replaceChildren();ringNote.textContent='';roles.replaceChildren();distBar.replaceChildren();legend.replaceChildren();scope.textContent='Không có dữ liệu hợp lệ';soon.replaceChildren(el('span','Không xác định'));soon.disabled=true;for(const b of buttons.querySelectorAll('button'))b.disabled=true}}
 return {draw(s,m,d){state=s;asOf=d;if(!anchor||m!==entryMonth){anchor=m===d.slice(0,7)?d:m+'-01';entryMonth=m}render()}};
}
