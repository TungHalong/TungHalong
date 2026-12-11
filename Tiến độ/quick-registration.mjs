import {fieldReview,wordingLabels} from './wording-review.mjs';
import {policy} from './policy.mjs';
import {wardDraft,roleDisplay,resolveWorkspaceRole} from './role-suggestions.mjs';
const fold=x=>String(x??'').normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().replaceAll('đ','d');
const clean=x=>String(x??'').trim();
const validMonth=m=>typeof m==='string'&&/^\d{4}-(0[1-9]|1[0-2])$/.test(m);
const validDue=(d,m)=>typeof d==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(d)&&d.startsWith(m+'-')&&Number.isFinite(Date.parse(d+'T00:00:00Z'))&&new Date(d+'T00:00:00Z').toISOString().slice(0,10)===d;
const key=r=>JSON.stringify([r.role,r.product]);
const require=(x,m)=>{if(!x)throw Error(m)};
export function quickSuggestions(state,month,role,query=''){
 require(validMonth(month),'Kỳ đăng ký không hợp lệ');
 const version=state.policy?policy.bound(state,month):null,pack=version?.pack??wardDraft(),bound=!!version&&version.status==='confirmed_demo';
 const baselineLocked=!!state.kpi?.baselines?.some(x=>x.month===month),locked=state.closed.includes(month),tokens=[...new Set(fold(query).match(/[a-z0-9]+/g)||[])];
 const rows=[];
 for(const r of pack.roles){if(role!==r.id)continue;
  for(const d of pack.duties.filter(x=>x.roles.includes(r.id)))for(const p of pack.products.filter(x=>x.duty===d.id)){
   const vocabulary=new Set(fold(d.name+' '+p.name+' '+r.name).match(/[a-z0-9]+/g)||[]),score=tokens.filter(x=>vocabulary.has(x)).length;
   if(tokens.length&&!score)continue;
   const existing=state.tasks.filter(t=>t.month===month&&t.stage!=='canceled'&&(t.definitionRef?.id===d.id&&t.definitionRef?.role===r.id||resolveWorkspaceRole(t.owner,pack)===r.id&&fold(t.title)===fold(d.name)));
   const sources=[...new Set([d.source,p.source])].map(id=>pack.sources.find(s=>s.id===id)).filter(Boolean).map(s=>({id:s.id,number:s.number,issuer:s.issuer,clause:s.clause}));
   rows.push({role:r.id,owner:roleDisplay(r,pack.roles),duty:d.id,product:p.id,title:d.name,output:p.name,acceptance:p.acceptance,unit:p.unit,sources,existing:existing.map(t=>t.id),score});
  }
 }
 rows.sort((a,b)=>b.score-a.score||a.existing.length-b.existing.length||a.title.localeCompare(b.title,'vi')||a.product.localeCompare(b.product));
 // Existing references are choices, never assumed to authorize a new task.
 const knownSources=[...new Set(state.tasks.filter(t=>t.month===month&&!['draft','canceled'].includes(t.stage)&&clean(t.source)).map(t=>t.source))].slice(0,100);
 const [y,n]=month.split('-').map(Number),end=new Date(Date.UTC(y,n,0)).getUTCDate();
 return {month,version:bound?version.id:null,roles:pack.roles.map(r=>({id:r.id,name:roleDisplay(r,pack.roles)})),rows,knownSources,suggestedDates:[month+'-15',month+'-'+end],locked,baselineLocked,canSave:bound&&!locked&&!baselineLocked};
}
export function prepareQuickBatch(state,month,selection,common,{confirm=false}={}){
 require(Array.isArray(selection)&&selection.length>=1&&selection.length<=30,'Chọn từ 1 đến 30 nhiệm vụ mỗi lần');
 require(confirm===true,'Cần xác nhận nội dung phiếu');
 const view=quickSuggestions(state,month,selection[0].role);
 require(view.canSave,'Danh mục chưa xác nhận, kỳ hoặc kế hoạch gốc đã khóa');
 const seen=new Set(),rows=[];
 for(const [i,s] of selection.entries()){
  require(s&&s.role===selection[0].role,'Mỗi nhóm đăng ký chỉ có một chức danh');
  const p=view.rows.find(r=>r.role===s.role&&r.product===s.product);
  require(p,'Sản phẩm không còn trong danh mục kỳ này');
  require(!seen.has(key(p)),'Chọn trùng sản phẩm');seen.add(key(p));
  const source=clean(s.source??common.source),due=clean(s.due??common.due),quantity=Number(s.quantity??common.quantity),coefficient=Number(s.coefficient??common.coefficient);
  require(source&&source.length<=300,'Dòng '+(i+1)+': cần căn cứ được xác nhận');
  require(validDue(due,month),'Dòng '+(i+1)+': hạn không hợp lệ hoặc khác kỳ');
  require(Number.isInteger(quantity)&&quantity>=1&&quantity<=10000,'Dòng '+(i+1)+': số lượng không hợp lệ');
  require(Number.isFinite(coefficient)&&coefficient>=.1&&coefficient<=100&&Math.abs(coefficient*100-Math.round(coefficient*100))<1e-8,'Dòng '+(i+1)+': hệ số không hợp lệ');
  require(!p.existing.length||s.confirmExisting===true,'Dòng '+(i+1)+': có hồ sơ tương tự, cần rà soát và xác nhận riêng');
  require(!state.tasks.some(t=>t.month===month&&t.stage!=='canceled'&&clean(t.title).toLowerCase()===clean(p.title).toLowerCase()&&clean(t.source).toLowerCase()===source.toLowerCase()),'Dòng '+(i+1)+': trùng nhiệm vụ và căn cứ');
  rows.push({role:p.role,product:p.product,source,due,quantity,coefficient});
 }
 const titles=new Set();for(const r of rows){const p=view.rows.find(x=>x.product===r.product),k=JSON.stringify([clean(p.title).toLowerCase(),r.source.toLowerCase()]);require(!titles.has(k),'Các phiếu có cùng tên và căn cứ; tách hoặc rà soát');titles.add(k)}
 return {type:'bank_register_batch',synthetic:true,confirmed:true,month,version:view.version,expectedSequence:state.sequence,rows};
}
const el=(tag,text)=>{const n=document.createElement(tag);if(text!=null)n.textContent=text;return n};
const button=(text,action)=>{const b=el('button',text);b.type='button';b.onclick=action;return b};
function field(parent,title,control){const l=el('label',title);l.append(control);parent.append(l);return control}
function option(select,value,text){const o=el('option',text);o.value=value;select.append(o)}
export function mountQuickRegistration(form,{getState,getMonth,mutate,show}){
 const panel=el('section');panel.id='quickRegistration';panel.className='quick-registration';panel.append(el('h3','Đăng ký nhanh theo chức danh'));
 panel.append(el('p','Chọn công việc có sẵn, xác nhận căn cứ và hạn chung. Chỉ dùng dữ liệu hành chính giả lập.'));
 const tools=el('div');tools.className='quick-toolbar';const role=field(tools,'Chức danh',el('select')),query=field(tools,'Tìm công việc (không bắt buộc)',el('input'));query.maxLength=500;query.placeholder='Ví dụ: rà soát hồ sơ';panel.append(tools);
 const status=el('p');status.setAttribute('role','status');const choices=el('div');choices.className='quick-choices';const rank=button('AI nội bộ chọn gợi ý',()=>rankLocal());tools.append(rank);
 const common=el('div');common.className='quick-common';const source=field(common,'Căn cứ giao việc đã kiểm tra',el('input'));source.maxLength=300;const sourceList=field(common,'Hoặc chọn căn cứ đã ghi nhận',el('select'));const due=field(common,'Hạn hoàn thành chung',el('input'));due.type='date';const dates=field(common,'Chọn mốc ngày gợi ý',el('select'));
 const advanced=el('details');advanced.append(el('summary','Số lượng và hệ số thử nghiệm (mặc định 1 / 1)'));const quantity=field(advanced,'Số lượng',el('input')),coefficient=field(advanced,'Hệ số thử nghiệm',el('input'));quantity.type=coefficient.type='number';quantity.min='1';quantity.max='10000';quantity.step='1';quantity.value='1';coefficient.min='.1';coefficient.max='100';coefficient.step='.01';coefficient.value='1';
 const agree=el('input');agree.type='checkbox';const agreement=el('label');agreement.className='quick-confirm';agreement.append(agree,' Tôi đã kiểm tra căn cứ, hạn, sản phẩm, số lượng và hệ số thử nghiệm.');const count=el('span');const save=button('Lưu các nhiệm vụ nháp',()=>commit());const foot=el('div');foot.className='quick-footer';foot.append(count,save);panel.append(status,choices,common,advanced,agreement,foot);
 form.before(panel);let current=null,snapshot=null,period='',generation=0,busy=false,selected=new Set(),ack=new Set();
 function clearConfirm(){agree.checked=false;update()}
 function update(){count.textContent=selected.size+' nhiệm vụ đã chọn';save.disabled=busy||!current?.canSave||!selected.size||!agree.checked;rank.disabled=busy||!current?.rows.length||!clean(query.value)}
 function refresh(reset=false){
  generation++;const state=getState(),month=getMonth(),changed=snapshot!==state||period!==month;
  if(reset||changed){selected.clear();ack.clear();agree.checked=false}
  if(period!==month){source.value=due.value=query.value='';quantity.value=coefficient.value='1'}
  const chosen=role.value;snapshot=state;period=month;const base=quickSuggestions(state,month,'');
  role.replaceChildren();option(role,'','Chọn chức danh');for(const r of base.roles)option(role,r.id,r.name);role.value=base.roles.some(r=>r.id===chosen)?chosen:'';
  current=quickSuggestions(state,month,role.value,query.value);
  sourceList.replaceChildren();option(sourceList,'','Chọn căn cứ đã có');for(const s of current.knownSources)option(sourceList,s,s);sourceList.value='';
  dates.replaceChildren();option(dates,'','Chọn ngày, chưa xác nhận');for(const d of current.suggestedDates)option(dates,d,d);dates.value='';due.min=month+'-01';due.max=current.suggestedDates[1];
  status.textContent=current.locked?'Kỳ đã khóa.':current.baselineLocked?'Kế hoạch gốc đã khóa. Dùng luồng phát sinh nếu phù hợp.':!current.version?'Danh mục đề xuất chưa được xác nhận và gắn kỳ; chỉ xem, không lưu.':!role.value?'Chọn chức danh để xem nhiệm vụ.':'Nguồn danh mục '+current.version+' · '+current.rows.length+' đề xuất. Căn cứ danh mục không thay thế căn cứ giao việc.';
  drawRows();update()
 }
 function drawRows(){
  choices.replaceChildren();for(const r of current.rows){
   const card=el('article');card.className='quick-card';const c=el('input');c.type='checkbox';c.checked=selected.has(key(r));c.disabled=!current.canSave;const l=el('label');l.className='quick-title';l.append(c,' '+r.title);card.append(l,el('p','Sản phẩm: '+r.output));
   const details=el('details');details.append(el('summary','Căn cứ danh mục và tiêu chuẩn'),el('p',r.sources.map(s=>s.number+' · '+s.issuer+' · '+s.clause).join('; ')),el('p',r.acceptance));for(const k of ['title','output'])for(const x of fieldReview(k,r))details.append(el('p',wordingLabels[k]+': '+x.message));card.append(details);
   if(r.existing.length){const d=el('input');d.type='checkbox';d.checked=ack.has(key(r));const warn=el('label');warn.append(d,' Hồ sơ tương tự: '+r.existing.join(', ')+' — đã rà soát, là việc khác');card.append(warn);d.onchange=()=>{d.checked?ack.add(key(r)):ack.delete(key(r));clearConfirm()}}
   c.onchange=()=>{if(c.checked&&selected.size>=30){c.checked=false;status.textContent='Tối đa 30 nhiệm vụ mỗi nhóm.';return}c.checked?selected.add(key(r)):selected.delete(key(r));clearConfirm()};choices.append(card)
  }
 }
 role.onchange=()=>refresh(true);query.oninput=()=>refresh(true);sourceList.onchange=()=>{if(sourceList.value)source.value=sourceList.value;clearConfirm()};dates.onchange=()=>{if(dates.value)due.value=dates.value;clearConfirm()};for(const x of [source,due,quantity,coefficient])x.oninput=clearConfirm;agree.onchange=update;
 async function rankLocal(){
  const rows=current.rows.slice(0,8),ticket=++generation,st=snapshot,m=period,q=query.value.trim();if(!q||!rows.length)return;rank.disabled=true;status.textContent='Đang đối chiếu lựa chọn bằng AI cục bộ…';
  try{const r=await fetch('/api/assistant/rank',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:q,items:rows.map(x=>(x.title+' | '+x.output).slice(0,450))})});const a=await r.json();
   if(ticket!==generation||getState()!==st||getMonth()!==m)return;
   if(r.ok&&a.status==='ok'&&Number.isInteger(a.choice)&&a.choice>=1&&a.choice<=rows.length){const best=rows[a.choice-1];current.rows=[best,...current.rows.filter(x=>key(x)!==key(best))];drawRows();status.textContent='AI gợi ý mục đầu tiên. Người dùng tự lựa chọn; chưa lưu.'}
   else status.textContent='AI không sẵn sàng hoặc không chọn được. Giữ danh sách theo danh mục.';
  }catch{if(ticket===generation)status.textContent='Không kết nối AI cục bộ. Vẫn chọn thủ công được.'}finally{if(ticket===generation)update()}
 }
 async function commit(){
  if(busy)return;try{
   if(getState()!==snapshot||getMonth()!==period){refresh(true);throw Error('Dữ liệu đã đổi; kiểm tra lại đề xuất.')}
   const selection=current.rows.filter(r=>selected.has(key(r))).map(r=>({role:r.role,product:r.product,confirmExisting:ack.has(key(r))}));
   const command=prepareQuickBatch(snapshot,period,selection,{source:source.value,due:due.value,quantity:quantity.value,coefficient:coefficient.value},{confirm:agree.checked});
   busy=true;update();if(await mutate(command)){refresh(true);show('Đã lưu '+command.rows.length+' nhiệm vụ nháp. Chưa phê duyệt.');location.hash='tasks'}
  }catch(e){status.textContent=e.message;show(e.message)}finally{busy=false;update()}
 }
 function discardDraft(){generation++;selected.clear();ack.clear();source.value=due.value=query.value='';quantity.value=coefficient.value='1';agree.checked=false;update()}
 return {render:()=>refresh(false),open:()=>{refresh(false);panel.scrollIntoView({block:'start'});role.focus()},hasUnsaved:()=>selected.size>0||!!source.value||!!due.value||quantity.value!=='1'||coefficient.value!=='1',discardDraft};
}
