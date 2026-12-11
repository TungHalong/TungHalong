import {wordingReview,wordingLabels} from './wording-review.mjs';
import {sourceFilters,filterProposals} from './registration-modes.mjs';
import {sourceProposals,demoSources} from './source-registry.mjs';
const el=(t,s)=>{const n=document.createElement(t);if(s!=null)n.textContent=s;return n};
const btn=(s,f)=>{const b=el('button',s);b.type='button';b.onclick=f;return b};
function field(parent,label,control){const l=el('label',label);l.append(control);parent.append(l);return control}
function option(s,v,t){const o=el('option',t);o.value=v;s.append(o)}
export function bulkReadyRows(rows,role,limit=30){if(!role||!Number.isInteger(limit)||limit<1||limit>30)return [];return [...new Set(rows.filter(r=>r.role===role&&r.ready&&!r.similar.length&&!r.conflict&&!r.registered.length).map(r=>r.id))].slice(0,limit)}
export function mountSourceUI(form,{getState,getMonth,getDay,mutate,show}){
 const panel=el('section');panel.className='quick-registration source-registration';panel.append(el('h3','Đăng ký từ nguồn đã xác nhận'),el('p','Nghị quyết · kế hoạch · thường niên. Chỉ dữ liệu DEMO, xác nhận nội bộ mô phỏng, không phải xác thực văn bản chính thức.'));
 const status=el('p');status.setAttribute('role','status');const role=field(panel,'Chức danh',el('select')),list=el('div');list.className='quick-choices';
 const type=field(panel,'Loại nguồn nhiệm vụ',el('select')),query=field(panel,'Tìm theo nội dung (không bắt buộc)',el('input'));query.maxLength=300;for(const [k,n] of sourceFilters)option(type,k,n);
 const agree=el('input');agree.type='checkbox';const label=el('label');label.className='quick-confirm';label.append(agree,' Đã kiểm tra nguồn, sản phẩm, thời hạn, số lượng và hệ số từng nhiệm vụ.');
 const save=btn('Lưu nhiệm vụ đã chọn (nháp)',()=>register()),bulk=btn('Chọn nhóm đủ điều kiện',()=>{if(busy||!view)return;const subset=filterProposals(view,type.value||'all',role.value,query.value);for(const id of bulkReadyRows(subset,role.value)){if(selected.size>=30)break;selected.add(id)}invalidate();render()}),clear=btn('Bỏ chọn',()=>{if(busy)return;selected.clear();ack.clear();invalidate();render()});const batch=el('div');batch.className='source-batch-tools';batch.append(bulk,clear);panel.append(status,batch,list,label,save);
 const manager=el('details');manager.append(el('summary','Quản lý và xác nhận kho nguồn (nâng cao)'));
 const input=field(manager,'Nhập nhóm nguồn JSON giả lập',el('textarea'));input.rows=6;input.maxLength=500000;
 const demo=btn('Nạp ví dụ giả lập',()=>{input.value=JSON.stringify(demoSources(getMonth(),getDay()),null,2);consent.checked=false});
 const consent=el('input');consent.type='checkbox';const cl=el('label');cl.className='quick-confirm';cl.append(consent,' Xác nhận nội dung nhập hoàn toàn giả lập.');input.oninput=()=>{consent.checked=false};
 const importer=btn('Ghi nguồn nháp',()=>runImport());manager.append(demo,cl,importer);
 const docs=el('div');const reviewFields=el('div');reviewFields.className='quick-common';const reviewer=field(reviewFields,'Mã người rà soát giả lập',el('input'));reviewer.placeholder='DEMO-REVIEWER';const evidence=field(reviewFields,'Mã minh chứng đối chiếu giả lập',el('input'));evidence.placeholder='DEMO-CHECK';manager.append(reviewFields,docs);panel.append(manager);form.before(panel);
 let state=null,month='',day='',view=null,selected=new Set(),ack=new Set(),busy=false;
 const update=()=>{save.disabled=busy||!agree.checked||!selected.size;save.textContent='Lưu '+selected.size+' nhiệm vụ nháp';clear.disabled=busy||!selected.size;bulk.disabled=busy||!view||selected.size>=30||!bulkReadyRows(filterProposals(view,type.value||'all',role.value,query.value),role.value).some(id=>!selected.has(id))};
 function invalidate(){agree.checked=false;update()}
 function render(){
  const s=getState(),m=getMonth(),d=getDay();if(state!==s||month!==m||day!==d){selected.clear();ack.clear();agree.checked=false}state=s;month=m;day=d;view=sourceProposals(s,m,d);
  const subset=filterProposals(view,type.value||'all','',query.value);const choice=role.value;role.replaceChildren();option(role,'','Chọn chức danh');for(const r of new Map(subset.map(r=>[r.role,r])).values())option(role,r.role,r.roleName);if(choice&&![...role.options].some(o=>o.value===choice))option(role,choice,choice+' · không có đề xuất phù hợp');role.value=choice;
  const scoped=subset.filter(r=>!role.value||r.role===role.value);
  status.textContent=scoped.length+' đề xuất phù hợp bộ lọc trong kỳ '+m+' · '+scoped.filter(r=>r.ready).length+' đủ điều kiện · '+(view.version?'Danh mục '+view.version:'Chưa gắn danh mục kỳ');
  list.replaceChildren();for(const r of subset.filter(x=>x.role===role.value)){
   const card=el('article');card.className='quick-card';const box=el('input');box.type='checkbox';box.checked=selected.has(r.id);box.disabled=!r.ready||busy;const title=el('label');title.className='quick-title';title.append(box,' '+r.title);
   card.append(title,el('p','Sản phẩm: '+r.output),el('p','Hạn '+r.due+' · SL '+r.quantity+' · HS '+r.coefficient+' (thử nghiệm)'),el('p',r.refs.length+' nguồn liên kết'));
   card.append(el('p','Chỉ tiêu: '+(r.target??'Chưa có nội dung nguồn thống nhất')),el('p','Biện pháp: '+(r.measure??'Chưa có nội dung nguồn thống nhất')));
   const details=el('details');details.append(el('summary','Xem căn cứ và xác nhận'));for(const a of r.refs)details.append(el('p',a.title+' · '+a.reference+' · v'+a.revision+' · '+a.locator+' · '+a.evidence));if(r.acceptance)details.append(el('p',r.acceptance));for(const k of ['target','measure'])for(const f of r.specRefs[k])details.append(el('p',(k==='target'?'Chỉ tiêu':'Biện pháp')+': '+f[k]+' · '+f.reference+' v'+f.revision+' · '+f.locator));const wording=wordingReview({title:r.title,owner:r.role,source:r.refs.map(x=>x.reference).join('; '),output:r.output,due:r.due,target:r.target,measure:r.measure},{month:m,scope:'source'});const check=el('details');check.append(el('summary','Rà soát câu chữ (không sửa nguồn)'));for(const x of wording.issues)check.append(el('p',wordingLabels[x.field]+': '+x.message));if(!wording.issues.length)check.append(el('p','Chưa phát hiện vấn đề theo quy tắc.'));card.append(details,check);
   if(r.reasons.length)card.append(el('p',r.reasons.join('; ')));
   if(r.similar.length){const c=el('input');c.type='checkbox';c.checked=ack.has(r.id);const l=el('label');l.append(c,' Đã rà soát hồ sơ tương tự: '+r.similar.join(', '));c.onchange=()=>{c.checked?ack.add(r.id):ack.delete(r.id);invalidate()};card.append(l)}
   box.onchange=()=>{if(box.checked&&selected.size>=30){box.checked=false;return}box.checked?selected.add(r.id):selected.delete(r.id);invalidate()};list.append(card);
  }
  docs.replaceChildren();for(const r of [...(s.sourceRegistry?.docs??[])].reverse()){
   const row=el('article');row.className='quick-card';row.append(el('strong',r.title+' · '+r.id+' v'+r.revision),el('p',r.kind+' / '+r.cycle+' · '+r.status+(r.withdrawnOn?' · đã thu hồi':'')),el('p',r.from+' – '+r.to+' · '+r.entries.length+' nội dung'));
   const types=r.status==='draft'?[['source_verify','Xác nhận giả lập'],['source_discard','Bỏ nháp']]:r.status==='verified_demo'&&!r.withdrawnOn?[['source_withdraw','Thu hồi']]:[];
   for(const [type,title] of types)row.append(btn(title,()=>execute({type,documents:[{id:r.id,revision:r.revision}],reviewer:reviewer.value,evidence:evidence.value})));
   docs.append(row);
  }update();
 }
 async function execute(command){if(busy)return false;busy=true;update();try{const ok=await mutate({...command,synthetic:true,confirmed:true,expectedSequence:getState().sequence});if(ok){render();return true}return false}finally{busy=false;update()}}
 async function runImport(){try{if(!consent.checked)throw Error('Xác nhận dữ liệu giả lập trước khi nhập');const documents=JSON.parse(input.value);if(await execute({type:'source_import',documents})){input.value='';consent.checked=false}}catch(e){show(e.message);status.textContent=e.message}}
 async function register(){if(busy||!agree.checked)return;try{if(state!==getState()||month!==getMonth()||day!==getDay()){render();throw Error('Nguồn hoặc kỳ đã thay đổi; kiểm tra lại.')}const rows=view.rows.filter(r=>selected.has(r.id)).map(r=>({id:r.id,confirmSimilar:ack.has(r.id)}));if(await execute({type:'source_register_batch',month,version:view.version,rows})){show('Đã lưu '+rows.length+' hồ sơ nháp từ nguồn; chưa phê duyệt.');location.hash='tasks'}}catch(e){show(e.message);status.textContent=e.message}}
 const changeFilter=()=>{selected.clear();ack.clear();invalidate();render()};role.onchange=type.onchange=query.oninput=changeFilter;agree.onchange=update;
 function selectScope(id=''){if(busy){show('Đang lưu; chưa đổi phạm vi.');return false}if(id!==role.value||type.value!=='all'||query.value){if(selected.size&&!confirm('Đổi phạm vi lựa chọn? Danh sách chưa lưu sẽ được bỏ chọn.'))return false;selected.clear();ack.clear();agree.checked=false;type.value='all';query.value='';if(id&&![...role.options].some(o=>o.value===id))option(role,id,id);role.value=id}render();return true}
 function discardDraft(){selected.clear();ack.clear();agree.checked=false;invalidate()}
 return {render,selectScope,hasUnsaved:()=>selected.size>0,discardDraft};
}
