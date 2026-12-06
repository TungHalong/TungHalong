import {forms} from './forms.mjs';
const $=id=>document.getElementById(id);
const el=(tag,text,cls)=>{const x=document.createElement(tag);if(text!==undefined)x.textContent=text;if(cls)x.className=cls;return x};
const option=(v,l)=>{const x=el('option',l);x.value=v;return x};
function fillSelect(e,items,preferred){const prev=preferred??e.value;e.replaceChildren(...items.map(x=>option(x[0],x[1])));if(items.some(x=>x[0]===prev))e.value=prev}
function button(title,fn){const b=el('button',title);b.type='button';b.onclick=fn;return b}
function input(type,v='',placeholder=''){const e=el('input');e.type=type;e.value=v??'';e.placeholder=placeholder;return e}
function lab(title,control){const l=el('label',title);l.append(control);return l}
function cell(x){const td=el('td');td.append(x);return td}
function control(f,v,locked=false){
 let e;
 if(f.type==='select'||f.type==='boolean'){
  e=el('select');e.append(option('','— Chưa chọn —'));
  for(const k of f.type==='boolean'?['true','false']:f.options)e.append(option(k,f.type==='boolean'?(k==='true'?'Có':'Không'):k));
  if(v!==null&&v!==undefined)e.value=String(v);
 }else if(f.type==='textarea'){e=el('textarea');e.rows=2;e.value=v??''}
 else{e=input(f.type==='number'?'number':f.type==='date'?'date':'text',v);if(f.type==='number')e.step='any'}
 e.dataset.field=f.key;e.dataset.kind=f.type;e.required=f.required&&!locked;e.disabled=locked;
 return lab(f.label+(f.required?' *':'')+(locked?' (liên kết)':''),e)
}
function collect(root){
 const out={};
 for(const e of root.querySelectorAll('[data-field]')){
  if(e.disabled)continue;
  const v=e.value;
  out[e.dataset.field]=v===''?null:e.dataset.kind==='number'?Number(v):e.dataset.kind==='boolean'?v==='true':v;
 }
 return out;
}
function fieldsInto(root,fields,values={},locked=[]){
 root.replaceChildren();const groups=new Map();
 for(const f of fields){
  const k=f.section+'\u0000'+f.subsection;
  if(!groups.has(k)){
   const g=el('fieldset'),legend=el('legend',f.section+' / '+f.subsection),body=el('div',undefined,'fields');
   g.append(legend,body);root.append(g);groups.set(k,body)
  }
  groups.get(k).append(control(f,values[f.key],locked.includes(f.key)))
 }
 if(!fields.length)root.append(el('p','Chưa có trường mở rộng.'));
}
export function mountDesigner({getState,getMonth,mutate,show}){
 let selectedRecord=null,selectedTask=null,editorVersion='',registrationVersion='',recordKey='',extensionKey='',lastMonth='',loaded=false;
 const tpl=()=>getState().forms?.templates||[];
 const rules=()=>getState().forms?.rules||[];
 const selectedTemplate=()=>$('templateSelect').value;
 const templateItems=(withTask=true)=>tpl().filter(x=>withTask||x.id!=='task').map(x=>[x.id,x.versions.at(-1).name+' (v'+x.versions.at(-1).version+')']);
 function row(f={}){
  const tr=el('tr');
  const k=input('text',f.key||'','ma_truong'),name=input('text',f.label||'','Tên trường'),section=input('text',f.section||'Thông tin chung'),sub=input('text',f.subsection||'Nội dung');
  const type=el('select');for(const x of ['text','textarea','number','date','boolean','select'])type.append(option(x,({text:'Văn bản',textarea:'Văn bản dài',number:'Số',date:'Ngày',boolean:'Có/không',select:'Danh sách chọn'})[x]));type.value=f.type||'text';
  const req=input('checkbox');req.checked=!!f.required;
  const opts=input('text',(f.options||[]).join(' | '),'A | B | C');
  const up=button('↑',()=>{if(tr.previousElementSibling)tr.parentNode.insertBefore(tr,tr.previousElementSibling)});
  const down=button('↓',()=>{if(tr.nextElementSibling)tr.parentNode.insertBefore(tr.nextElementSibling,tr)});
  const actions=el('div',undefined,'compact');actions.append(up,down,button('Xóa',()=>tr.remove()));
  for(const x of [k,name,section,sub,type,req,opts,actions])tr.append(cell(x));
  tr.readField=()=>({key:k.value.trim(),label:name.value,section:section.value,subsection:sub.value,type:type.value,required:req.checked,options:opts.value.split('|').map(x=>x.trim()).filter(Boolean)});
  $('templateRows').append(tr);
 }
 function loadEditor(){
  const id=selectedTemplate();$('templateRows').replaceChildren();
  if(id==='__new__'){
   $('templateId').value='';$('templateId').readOnly=false;$('templateName').value='';editorVersion='new';row();return;
  }
  const v=forms.latest(getState(),id);$('templateId').value=id;$('templateId').readOnly=true;$('templateName').value=v.name;editorVersion=id+':'+v.version;
  v.fields.forEach(row);
  $('templateNote').textContent=id==='task'?'Chỉ chỉnh sửa trường mở rộng; trường hệ thống được bảo vệ.':'Mẫu v'+v.version+'; lưu sẽ tạo phiên bản mới, không thay bản ghi cũ.';
 }
 function mapRow(p={}){
  const tr=el('tr'),from=el('select'),to=el('select');
  const s=getState(),a=$('ruleFrom').value,b=$('ruleTo').value;
  for(const f of forms.fields(s,a))from.append(option(f.key,f.label+' ['+f.key+']'));
  for(const f of forms.fields(s,b))to.append(option(f.key,f.label+' ['+f.key+']'));
  if(p.from)from.value=p.from;if(p.to)to.value=p.to;
  tr.append(cell(from),cell(to),cell(button('Xóa',()=>tr.remove())));
  tr.readMap=()=>({from:from.value,to:to.value});$('mapRows').append(tr);
 }
 function loadMap(){
  $('mapRows').replaceChildren();
  const a=$('ruleFrom').value,b=$('ruleTo').value;
  if(!a||!b)return;
  const r=rules().find(x=>x.from===a&&x.to===b);
  if(r)r.revisions.at(-1).map.forEach(mapRow);
 }
 function renderRuleList(){
  $('ruleList').replaceChildren();
  for(const r of rules()){
   const box=el('div',undefined,'entry compact');
   box.append(el('span',r.from+' → '+r.to+' · v'+r.revisions.at(-1).version+' · '+(r.enabled?'Đang bật':'Đã tắt')),button(r.enabled?'Tắt':'Bật',()=>mutate({type:'form_rule_toggle',id:r.id,enabled:!r.enabled})));
   $('ruleList').append(box);
  }
 }
 function renderRecords(force=false){
  const s=getState(),id=$('recordForm').value,m=getMonth();
  if(!id)return;
  if(!s.forms.records.some(r=>r.id===selectedRecord&&r.form===id&&r.month===m))selectedRecord=null;
  const v=forms.recordView(s,id,selectedRecord),key=id+':'+(selectedRecord||'new')+':'+v.schema.version+':'+m;
  $('recordRows').replaceChildren();
  for(const r of s.forms.records.filter(r=>r.form===id&&r.month===m)){
   const tr=el('tr'),root=forms.rootTask(s,r);
   if(r.id===selectedRecord)tr.className='selected';
   for(const x of [r.id,'v'+r.version,root||r.link?.source||'Nhập tay',Object.entries(r.values).slice(0,4).map(([k,v])=>k+': '+(v??'—')).join(' · ')])tr.append(el('td',x));
   tr.onclick=()=>{selectedRecord=r.id;renderRecords(true)};$('recordRows').append(tr);
  }
  if(force||key!==recordKey){
   fieldsInto($('recordFields'),v.schema.fields,v.record?.values||{},v.locked);recordKey=key;
  }else{
   for(const e of $('recordFields').querySelectorAll('[data-field]'))if(e.disabled)e.value=v.record?.values[e.dataset.field]??'';
  }
  $('recordTitle').textContent=(v.record?'Bản ghi '+v.record.id:'Bản ghi mới')+' · '+v.schema.name+' · v'+v.schema.version;
  $('recordSave').disabled=s.closed.includes(m);
 }
 function renderTask(selected){
  const s=getState();const latest=forms.latest(s,'task');
  if(registrationVersion!==String(latest.version)){
   fieldsInto($('registerExtra'),latest.fields);registrationVersion=String(latest.version);
  }
  const t=s.tasks.find(x=>x.id===selected&&x.month===getMonth());selectedTask=t?.id||null;
  $('taskExtraSection').hidden=!t;
  if(t){
   const v=forms.taskExtension(s,t.id),key=t.id+':'+v.schema.version;
   if(key!==extensionKey){fieldsInto($('taskExtraFields'),v.schema.fields,v.values);extensionKey=key}
   $('taskExtraSave').disabled=s.closed.includes(t.month)||!v.schema.fields.length;
   $('taskExtraTitle').textContent=t.id+' · Mẫu v'+v.schema.version;
  }else extensionKey='';
 }
 function render(selected){
  const s=getState();if(!s.forms)return;
  const old=$('templateSelect').value;
  fillSelect($('templateSelect'),[...templateItems(),['__new__','+ Tạo mẫu mới']],old||'task');
  const id=selectedTemplate();
  const ev=id==='__new__'?'new':id+':'+forms.latest(s,id).version;
  if(!loaded||editorVersion!==ev)loadEditor();
  const prevFrom=$('ruleFrom').value,prevTo=$('ruleTo').value;
  fillSelect($('ruleFrom'),templateItems(),prevFrom||'task');fillSelect($('ruleTo'),templateItems(false),prevTo||'reminder');
  if(!loaded||prevFrom!==$('ruleFrom').value||prevTo!==$('ruleTo').value)loadMap();
  renderRuleList();renderTask(selected);
  const prev=$('recordForm').value;
  fillSelect($('recordForm'),templateItems(false),prev||'reminder');
  if(lastMonth!==getMonth()){selectedRecord=null;recordKey='';lastMonth=getMonth()}
  renderRecords(!loaded||prev!==$('recordForm').value);loaded=true;
 }
 $('templateSelect').onchange=loadEditor;
 $('addField').onclick=()=>row();
 $('templateEditor').onsubmit=async e=>{
  e.preventDefault();
  const id=$('templateId').value.trim(),name=$('templateName').value,fields=[...$('templateRows').children].map(x=>x.readField());
  if(await mutate({type:'form_template',id,name,fields})){ $('templateSelect').value=id;loadEditor();loadMap(); }
 };
 $('ruleFrom').onchange=loadMap;$('ruleTo').onchange=loadMap;
 $('addMap').onclick=()=>{try{mapRow()}catch(e){show(e.message)}};
 $('ruleEditor').onsubmit=async e=>{e.preventDefault();await mutate({type:'form_rule',from:$('ruleFrom').value,to:$('ruleTo').value,map:[...$('mapRows').children].map(x=>x.readMap())})};
 $('syncForms').onclick=()=>mutate({type:'form_sync'});
 $('recordForm').onchange=()=>{selectedRecord=null;renderRecords(true)};
 $('newRecord').onclick=()=>{selectedRecord=null;renderRecords(true)};
 $('recordEditor').onsubmit=async e=>{e.preventDefault();const success=await mutate({type:'form_record',form:$('recordForm').value,id:selectedRecord,month:getMonth(),values:collect($('recordFields'))});if(success){recordKey='';renderRecords(true)}};
 $('taskExtraEditor').onsubmit=async e=>{e.preventDefault();if(selectedTask){const success=await mutate({type:'form_task_fields',id:selectedTask,values:collect($('taskExtraFields'))});if(success){extensionKey='';renderTask(selectedTask)}}};
 return {render,registrationValues:()=>collect($('registerExtra'))};
}
