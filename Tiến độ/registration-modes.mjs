import {wordingReview,wordingLabels,reviewMessages} from './wording-review.mjs';
import {knowledgeChoices} from './knowledge.mjs';
import {policy} from './policy.mjs';
import {wardDraft,roleDisplay,resolveWorkspaceRole} from './role-suggestions.mjs';
import {sourceProposals} from './source-registry.mjs';
const norm=x=>String(x??'').normalize('NFC').trim().replace(/\s+/g,' ').toLocaleLowerCase('vi');
const fold=x=>norm(x).normalize('NFD').replace(/\p{M}/gu,'').replaceAll('đ','d');
const dateOk=(x,m)=>typeof x==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&x.startsWith(m+'-')&&Number.isFinite(Date.parse(x+'T00:00:00Z'))&&new Date(x+'T00:00:00Z').toISOString().slice(0,10)===x;
export const sourceFilters=[['all','Tất cả nguồn'],['resolution','Nghị quyết'],['year','Kế hoạch năm'],['quarter','Kế hoạch quý'],['month','Kế hoạch tháng'],['week','Kế hoạch tuần'],['day','Kế hoạch ngày'],['duty','Chức trách định kỳ'],['annual','Thường niên']];
export function filterProposals(view,type='all',role='',query=''){
 if(!sourceFilters.some(x=>x[0]===type))throw Error('Loại nguồn không hợp lệ');
 const tokens=fold(query).split(/\s+/).filter(Boolean);
 return view.rows.filter(r=>(!role||r.role===role)&&(type==='all'||r.refs.some(f=>f.cycle===type))&&tokens.every(t=>fold([r.title,r.output,r.roleName,...r.refs.map(f=>f.title+' '+f.reference)].join(' ')).includes(t)));
}
export function modeLayout(mode,autoRoute='source'){
 if(!['auto','semi','pro'].includes(mode)||!['source','catalog','library'].includes(autoRoute))throw Error('Chế độ không hợp lệ');
 return {source:mode==='auto'&&autoRoute==='source',catalog:mode==='auto'&&autoRoute==='catalog',library:mode==='auto'&&autoRoute==='library',form:mode!=='auto',advanced:mode==='pro',fieldClick:mode==='semi'};
}
const options=(xs,note='')=>[...new Map(xs.filter(x=>x.value!==''&&x.value!=null).map(x=>[String(x.value),{value:String(x.value),label:x.label??String(x.value),note:x.note??note}])).values()];
export function contextualChoices({key,values,state,month,day,custom=false}){
 const v=state.policy?policy.bound(state,month):null,pack=v?.pack??wardDraft(),note=v?.status==='confirmed_demo'?'Danh mục đã xác nhận giả lập '+v.id:'Danh mục mẫu chưa xác nhận';
 const role=resolveWorkspaceRole(values.owner,pack);
 const duties=role?pack.duties.filter(d=>d.roles.includes(role)):[];
 const exact=duties.filter(d=>norm(d.name)===norm(values.title));
 const products=pack.products.filter(p=>exact.some(d=>d.id===p.duty));
 const out=products.filter(p=>norm(p.name)===norm(values.output));
 const make=xs=>options(xs.map(x=>({value:x})),note);
 if(custom)return {items:[],message:'Trường mở rộng: nhập theo mẫu và hướng dẫn đã được xác nhận; không tự sinh giá trị.'};
 let items=[],message='';
 if(key==='owner'){items=options(pack.roles.map(r=>({value:r.id,label:roleDisplay(r,pack.roles)})),note)}
 else if(key==='title'){items=make(duties.map(d=>d.name));message='Chọn đầu mối hợp lệ trước.'}
 else if(key==='output'){items=make(products.map(p=>p.name));message='Chọn tên nhiệm vụ trong danh mục hoặc nhập sản phẩm thực tế.'}
 else if(key==='prior'){items=values.kind==='carry'?options(state.tasks.filter(t=>t.month<month&&state.closed.includes(t.month)&&!['accepted','draft','canceled'].includes(t.stage)&&!state.tasks.some(x=>x.prior===t.id&&x.stage!=='canceled')).map(t=>({value:t.id,label:t.id+' · '+t.title,note:'Hồ sơ kỳ trước chưa hoàn thành'}))):[];message='Chọn loại Chuyển tiếp để xem hồ sơ đủ điều kiện.'}
 else if(key==='milestones'){if(dateOk(values.due,month)&&norm(values.output))items=options([{value:String(values.output).replace(/[|\r\n]/g,' ')+' | '+values.due+' | 100',note:'Mốc cuối đề xuất; trọng số thử nghiệm, cần kiểm tra'}]);message='Xác định sản phẩm và hạn trước.'}
 else if(['source','due','quantity','coefficient','target','measure'].includes(key)){
  const matches=role&&exact.length&&out.length?sourceProposals(state,month,day).rows.filter(r=>r.ready&&!r.conflict&&r.role===role&&norm(r.title)===norm(values.title)&&norm(r.output)===norm(values.output)):[],hint='Có '+matches.length+' đề xuất nguồn đã xác nhận giả lập. Dùng Tự động → Nguồn nhiệm vụ để giữ đầy đủ liên kết, không tạo lại hồ sơ.';
  if(key==='target'||key==='measure'){const current=options(matches.filter(r=>r[key]).map(r=>({value:r[key],note:r.specRefs[key].map(f=>f.reference+' v'+f.revision+' · '+f.locator).join('; ')}))),samples=knowledgeChoices(state,month,day,values,key);return {items:current.length?current:samples,message:current.length?hint:samples.length?'Mẫu đã duyệt giả lập; chỉ tham khảo, cần kiểm tra kỳ mới.':'Chưa có nội dung đã xác nhận; không tự tạo chỉ tiêu hoặc biện pháp.'};}
  if(key==='source'){
   items=options(state.tasks.filter(t=>t.month===month&&t.original&&t.stage!=='canceled'&&role&&resolveWorkspaceRole(t.owner,pack)===role&&norm(t.title)===norm(values.title)&&t.source&&!t.sourceRegistration&&!String(t.source).startsWith('DEMO-SRC:')).map(t=>({value:t.source,note:'Căn cứ từng ghi nhận ở '+t.id+'; kiểm tra lại trước khi dùng'})));
   return {items,message:matches.length?hint:'Không tự tạo căn cứ. Nhập hoặc chọn căn cứ thực sự phù hợp đã kiểm tra.',sourceRoute:matches.length>0};
  }
  items=options(matches.map(r=>({value:r[key],note:r.refs.length+' nguồn đã xác nhận giả lập; không thay thế liên kết nguồn'})));
  if(key==='due'){message=matches.length?hint:'Chưa có hạn phù hợp từ nguồn. Chọn ngày theo văn bản đã kiểm tra.'}
  else if(!items.length){items=options([{value:'1',note:'Giá trị thử nghiệm, không phải định mức chính thức'}]);message='Không có định mức xác nhận; chỉ gợi ý giá trị thử nghiệm.'}
 }
 return {items,message:items.length&&key!=='due'&&key!=='quantity'&&key!=='coefficient'?'':message};
}
const el=(tag,value,cls)=>{const n=document.createElement(tag);if(value!=null)n.textContent=value;if(cls)n.className=cls;return n};
export function mountRegistrationModes(form,{sourceUI,quickRegistration,knowledgeUI=null}){
 const parent=form.parentElement,source=parent.querySelector('.source-registration'),catalog=parent.querySelector('#quickRegistration'),assistant=parent.querySelector('.draft-assistant'),word=parent.querySelector('.word-upload');
 if(!source||!catalog||!assistant||!word)throw Error('Thiếu phân hệ đăng ký hiện có');
 const bar=el('div',null,'registration-mode-bar'),heading=el('strong','Chế độ đăng ký'),buttons=el('div',null,'registration-mode-buttons'),description=el('p',null,'registration-mode-note'),routes=el('div',null,'registration-mode-buttons');
 const advanced=el('details',null,'registration-advanced');advanced.append(el('summary','Công cụ hỗ trợ: AI soạn phiếu / nhập Word'),assistant,word);form.after(advanced);
 bar.append(heading,buttons,description,routes);parent.querySelector('h2').after(bar);
 let mode='auto',autoRoute='source';const modeButtons=new Map(),routeButtons=new Map();
 const btn=(name,f)=>{const b=el('button',name);b.type='button';b.onclick=f;return b};
 for(const [id,name] of [['auto','Tự động'],['semi','Bán chuyên nghiệp'],['pro','Chuyên nghiệp']]){const b=btn(name,()=>setMode(id));modeButtons.set(id,b);buttons.append(b)}
 for(const [id,name] of [['source','Nguồn nhiệm vụ'],['catalog','Chức trách / danh mục'],['library','Mẫu đã duyệt']]){const b=btn(name,()=>{autoRoute=id;setMode('auto')});routeButtons.set(id,b);routes.append(b)}
 function closeMenus(){for(const d of form.querySelectorAll('.suggest-field > details')){d.open=false;d.lastElementChild.replaceChildren()}}
 function setMode(id){modeLayout(id,autoRoute);mode=id;closeMenus();apply();refresh()}
 function apply(){
  const v=modeLayout(mode,autoRoute);form.dataset.registrationMode=mode;
  source.hidden=!v.source;catalog.hidden=!v.catalog;if(knowledgeUI)knowledgeUI.panel.hidden=!v.library;form.hidden=!v.form;advanced.hidden=!v.advanced;routes.hidden=mode!=='auto';
  if(!v.advanced)advanced.open=false;
  for(const [k,b] of modeButtons)b.setAttribute('aria-pressed',String(k===mode));
  for(const [k,b] of routeButtons)b.setAttribute('aria-pressed',String(k===autoRoute));
  description.textContent=mode==='auto'?'Chọn nguồn hoặc chức trách, rà soát danh sách, lưu nháp.':mode==='semi'?'Bấm từng trường để mở gợi ý riêng. Chọn mới điền, không tự sửa các trường khác.':'Tự thiết lập phiếu; có thể mở gợi ý từng trường hoặc công cụ hỗ trợ.';
 }
 function refresh(){const v=modeLayout(mode,autoRoute);if(v.source)sourceUI.render();if(v.catalog)quickRegistration.render();if(v.library)knowledgeUI?.render()}
 form.addEventListener('registration:manual',()=>{if(mode==='auto')setMode('semi')});
 form.addEventListener('registration:source',()=>{autoRoute='source';setMode('auto')});
 form.addEventListener('registration:open',e=>{const {route,role}=e.detail??{};if(route==='source'){if(sourceUI.selectScope(role)===false)return;autoRoute='source';setMode('auto')}else if(['semi','pro'].includes(route)){setMode(route);if(role&&!form.elements.owner.value){form.elements.owner.value=role;form.elements.owner.dispatchEvent(new Event('input',{bubbles:true}))}form.elements.title.focus()}});
 apply();return {render:refresh,setMode};
}

export function registrationIssues({values,state,month,day}){
 const v=state.policy?policy.bound(state,month):null,pack=v?.pack??wardDraft(),role=resolveWorkspaceRole(values.owner,pack),out=[];
 const duties=pack.duties.filter(d=>norm(d.name)===norm(values.title));
 if(duties.length&&(!role||!duties.some(d=>d.roles.includes(role))))out.push('Nhiệm vụ không khớp chức danh trong danh mục.');
 const known=pack.products.filter(p=>norm(p.name)===norm(values.output));
 if(duties.length&&known.length&&!known.some(p=>duties.some(d=>d.id===p.duty&&d.roles.includes(role))))out.push('Sản phẩm không khớp nhiệm vụ/chức danh.');
 const matches=sourceProposals(state,month,day).rows.filter(r=>r.role===role&&norm(r.title)===norm(values.title)&&norm(r.output)===norm(values.output));
 if(matches.some(r=>r.conflict))out.push('Nguồn nhiệm vụ đang có mâu thuẫn; cần đối chiếu.');
 if(matches.some(r=>r.ready))out.push('Có đề xuất đã xác nhận; ưu tiên luồng Tự động để giữ liên kết nguồn và tránh trùng hồ sơ.');
 if(matches.some(r=>r.registered.length))out.push('Đã có lần thực hiện liên kết nguồn; kiểm tra không tạo bản trùng.');
 if(matches.length&&values.due&&!matches.some(r=>r.due===values.due))out.push('Hạn nhập khác hạn nguồn.');
 for(const k of ['target','measure'])if(values[k]&&matches.some(r=>r[k])&&!matches.some(r=>norm(r[k])===norm(values[k])))out.push(k==='target'?'Chỉ tiêu nhập khác nội dung nguồn.':'Biện pháp nhập khác nội dung nguồn.');
 return out;
}
export function mountSpecificationCheck(form,getContext){
 const p=document.createElement('p');p.className='spec-check';p.setAttribute('role','status');
 const details=document.createElement('details');details.className='wording-check';const summary=document.createElement('summary');summary.textContent='Rà soát câu chữ và độ đầy đủ';const body=document.createElement('div');details.append(summary,body);form.querySelector('button[type=submit]').before(p,details);
 const view=()=>({ctx:getContext(),values:Object.fromEntries(new FormData(form))});
 function draw(){body.replaceChildren();if(!details.open)return;const {ctx,values}=view(),r=wordingReview(values,{month:ctx.month});const n=document.createElement('p');n.textContent='Quy tắc '+r.version+'; không phải điểm KPI hoặc xác nhận pháp lý.';body.append(n);if(!r.issues.length){const q=document.createElement('p');q.textContent='Chưa phát hiện vấn đề theo bộ quy tắc hiện tại.';body.append(q)}for(const x of r.issues){const q=document.createElement('p');q.textContent=wordingLabels[x.field]+': '+x.message;body.append(q)}}
 function refresh(){const {ctx,values}=view(),issues=registrationIssues({...ctx,values});p.textContent=issues.length?issues.join(' '):'Đối chiếu danh mục: chưa phát hiện mâu thuẫn rõ ràng. Không thay thế xác nhận nghiệp vụ.';if(details.open)draw();return issues}
 const check=()=>{const {ctx,values}=view();return [...refresh(),...reviewMessages(values,{month:ctx.month})]};
 details.ontoggle=draw;form.addEventListener('input',refresh);form.addEventListener('change',refresh);return {check,refresh};
}
