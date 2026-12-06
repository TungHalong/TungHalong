import {engine} from './engine.mjs';
import {designer} from './designer.mjs';
export function mountVisual({getSpec,setSpec,say}){
 const $=id=>document.getElementById(id);
 const el=(tag,text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;return n};
 const safe=fn=>async()=>{try{await fn()}catch(e){say('Lỗi: '+e.message)}};
 const read=()=>engine.compile(getSpec()).spec;
 const options=(s,items,preferred=s.value)=>{
  s.replaceChildren(...items.map(([key,label])=>{const n=el('option',label);n.value=key;return n}));
  if(items.some(([k])=>k===preferred))s.value=preferred;
 };
 const dId=()=>$('vDoc').value;
 const fId=()=>$('vField').value;
 const getDoc=()=>read().documents.find(d=>d.id===dId());
 function fieldData(){
  const type=$('vType').value,f={id:$('vFieldId').value.trim(),label:$('vLabel').value.trim(),type,section:$('vSection').value,subsection:$('vSubsection').value};
  if(type==='table'){
   f.columns=$('vColumns').value.split('\n').filter(x=>x.trim()).map(line=>{
    const [id,type,...label]=line.split('|').map(x=>x.trim());
    if(!id||!type)throw Error('Mỗi cột: MA_COT|type|Tên cột');
    return {id,type,label:label.join('|')||id};
   });
  }
  return f;
 }
 function showField(){
  const d=getDoc(),f=d?.fields.find(x=>x.id===fId());
  $('vFieldId').value=f?.id||'';$('vFieldId').readOnly=!!f;
  $('vLabel').value=f?.label||'';$('vType').value=f?.type||'text';
  $('vSection').value=f?.section||'';$('vSubsection').value=f?.subsection||'';
  $('vColumns').value=f?.columns?.map(c=>[c.id,c.type,c.label].join('|')).join('\n')||'';
  $('vColumnsLabel').hidden=$('vType').value!=='table';
  for(const id of ['vDeleteField','vUp','vDown'])$(id).disabled=!f;
 }
 function showDoc(preferred){
  const d=getDoc();if(!d)return;
  $('vTitle').value=d.title;$('vBody').value=d.body;
  options($('vField'),[['','+ Thêm trường mới'],...d.fields.map(f=>[f.id,f.id+' — '+f.label])],preferred);
  showField();
 }
 function showRule(){
  const r=read().rules.find(x=>x.target===$('vTarget').value);
  $('vExpression').value=r?.expression||'';$('vReplace').checked=false;
  $('vDeleteRule').disabled=!r;
 }
 function selectRef(ref,role){
  if(role==='source')$('vSource').value=ref;
  else{$('vTarget').value=ref;showRule()}
 }
 function fillGraph(g){
  const wrap=$('vGraph');wrap.replaceChildren();
  for(const doc of g.documents){
   const card=el('article');card.className='flowcard';card.append(el('strong',doc.id+' · '+doc.title));
   for(const f of doc.fields){
    const row=el('div');row.className='fieldrow';
    const source=el('button',f.ref);source.type='button';source.className='linkfield';source.draggable=true;source.title='Chọn hoặc kéo nguồn sang trường đích';
    source.onclick=()=>selectRef(f.ref,'source');
    source.ondragstart=e=>{e.dataTransfer.setData('text/plain',f.ref);e.dataTransfer.effectAllowed='link'};
    const target=el('button','Đích');target.type='button';target.className='linktarget';target.onclick=()=>selectRef(f.ref,'target');
    row.ondragover=e=>e.preventDefault();row.ondrop=e=>{
     e.preventDefault();const from=e.dataTransfer.getData('text/plain');
     if(from===f.ref||!g.documents.some(d=>d.fields.some(x=>x.ref===from)))return;
     selectRef(from,'source');selectRef(f.ref,'target');
     $('vExpression').value='LAY('+from+')';say('Đã soạn liên kết; bấm Lưu quy tắc để kiểm tra và áp dụng.');
    };
    row.append(source,el('span',f.label+' · '+f.type+(f.input?' · nhập':' · tính')),target);card.append(row);
   }
   wrap.append(card);
  }
  const edges=$('vEdges');edges.replaceChildren(...g.edges.map(e=>el('li',e.source+' → '+e.target)));
 }
 function refresh(docId=dId(),fieldId=fId()){
  const s=read(),g=designer.graph(s);
  options($('vDoc'),s.documents.map(d=>[d.id,d.id+' — '+d.title]),docId);
  showDoc(fieldId);
  const all=g.documents.flatMap(d=>d.fields.map(f=>[f.ref,f.ref+' — '+f.label]));
  options($('vSource'),all);options($('vTarget'),all);showRule();fillGraph(g);
 }
 function commit(cmd,docId=dId(),fieldId=fId()){
  const s=designer.edit(read(),cmd);setSpec(s);refresh(docId,fieldId);say('Đã áp dụng thay đổi; cần kiểm thử lại trước khi khóa.');
 }
 $('vDoc').onchange=safe(()=>showDoc(''));
 $('vField').onchange=safe(showField);
 $('vType').onchange=()=>{$('vColumnsLabel').hidden=$('vType').value!=='table'};
 $('vAddDoc').onclick=safe(()=>{
  const id=$('vNewId').value.trim(),title=$('vNewTitle').value.trim();
  commit({type:'add_document',id,title,field:{id:'NOI_DUNG',label:'Nội dung',type:'text'}},id,'NOI_DUNG');
  $('vNewId').value='';$('vNewTitle').value='';
 });
 $('vSaveDoc').onclick=safe(()=>commit({type:'edit_document',id:dId(),title:$('vTitle').value,body:$('vBody').value}));
 $('vDeleteDoc').onclick=safe(()=>{if(confirm('Xóa văn bản '+dId()+'?'))commit({type:'delete_document',id:dId()})});
 $('vInsert').onclick=safe(()=>{if(!fId())throw Error('Chọn trường đã lưu');const b=$('vBody');b.setRangeText('{{'+fId()+'}}',b.selectionStart,b.selectionEnd,'end');b.focus();say('Đã chèn từ khóa, bấm Lưu bố cục.')});
 $('vSaveField').onclick=safe(()=>{const field=fieldData();commit({type:fId()?'edit_field':'add_field',document:dId(),field},dId(),field.id)});
 $('vDeleteField').onclick=safe(()=>{if(confirm('Xóa trường '+fId()+'?'))commit({type:'delete_field',document:dId(),id:fId()},dId(),'')});
 $('vUp').onclick=safe(()=>commit({type:'move_field',document:dId(),id:fId(),delta:-1}));
 $('vDown').onclick=safe(()=>commit({type:'move_field',document:dId(),id:fId(),delta:1}));
 $('vTarget').onchange=safe(showRule);
 $('vCopy').onclick=safe(()=>{$('vExpression').value='LAY('+$('vSource').value+')'});
 $('vSaveRule').onclick=safe(()=>commit({type:'put_rule',target:$('vTarget').value,expression:$('vExpression').value,replace:$('vReplace').checked}));
 $('vDeleteRule').onclick=safe(()=>{if(confirm('Gỡ quy tắc và chuyển đích thành trường nhập?'))commit({type:'delete_rule',target:$('vTarget').value})});
 $('vTextFile').onchange=safe(async()=>{const f=$('vTextFile').files[0];if(!f)return;if(f.size>120000)throw Error('Tệp TXT quá lớn');$('vText').value=await f.text();$('vTextFile').value=''});
 $('vImportText').onclick=safe(()=>{
  const id=$('vImportId').value.trim();
  const s=designer.importText(read(),id,$('vImportTitle').value,$('vText').value);
  setSpec(s);refresh(id,'');say('Đã nhập mẫu văn bản có từ khóa; kiểu mặc định là text, có thể đổi trong trình thiết kế.');
 });
 return {refresh};
}
