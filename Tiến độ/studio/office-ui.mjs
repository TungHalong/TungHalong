import {engine} from './engine.mjs';
export function mountOffice({getSpec,getInput,setSpec,say,refresh}){
 const $=id=>document.getElementById(id);
 let template=null, info=null;
 const guarded=fn=>async()=>{try{await fn()}catch(e){say('Office: '+e.message)}};
 const request=async(path,payload)=>{
  const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  if(!r.ok){let error='HTTP '+r.status;try{error=(await r.json()).error||error}catch{}throw Error(error)}
  return r;
 };
 function consent(){if(!$('officeSynthetic').checked)throw Error('Chỉ sử dụng tài liệu giả lập; cần xác nhận')}
 async function readFile(f){
  if(f.size<1||f.size>6*1024*1024)throw Error('Tệp tối đa 6 MiB');
  const bytes=new Uint8Array(await f.arrayBuffer());let binary='';
  for(let i=0;i<bytes.length;i+=16384)binary+=String.fromCharCode(...bytes.subarray(i,i+16384));
  return btoa(binary);
 }
 $('officeScan').onclick=guarded(async()=>{
  consent();const f=$('officeFile').files[0];if(!f)throw Error('Chọn mẫu');
  template=null;info=null;$('officeReport').textContent='';$('officeScan').disabled=true;
  try{
   const kind=f.name.toLowerCase().endsWith('.docx')?'docx':f.name.toLowerCase().endsWith('.xlsx')?'xlsx':f.name.toLowerCase().endsWith('.pdf')?'pdf':null;
   if(!kind)throw Error('Chỉ DOCX, XLSX hoặc PDF');
   const data=await readFile(f),result=await (await request('/api/office/scan',{synthetic:true,kind,data})).json();
   if($('officeFile').files[0]!==f)throw Error('Tệp đã thay đổi; quét lại');
   template={kind,data};info=result;
   if(kind==='pdf'){
    $('officeReport').textContent='SHA-256: '+info.sha256+'\n'+info.warning+'\n'+info.pages.map(p=>'Trang '+p.page+' ('+p.width+' × '+p.height+' pt), '+p.line_count+' dòng'+(p.has_text?'':' — không có lớp chữ')+'\n'+p.lines.join('\n')).join('\n\n');
    say('Đã nhận diện '+info.page_count+' trang PDF để đối chiếu.');
   }else{
    $('officeReport').textContent='SHA-256: '+info.sha256+'\n'+info.fields.map(x=>x.id+' : '+x.locations.join(', ')).join('\n')+'\n\n'+info.blocks.slice(0,100).map(x=>x.location+' — '+x.text).join('\n');
    say('Đã quét '+info.fields.length+' từ khóa.');
   }
  }finally{$('officeScan').disabled=false}
 });
 $('officeFile').onchange=()=>{template=null;info=null;$('officeReport').textContent=''};
 $('officeImport').onclick=guarded(()=>{
  consent();if(info?.kind==='pdf')throw Error('PDF chỉ dùng đối chiếu; chưa nhập trường tự động');if(!info||!info.fields.length)throw Error('Quét mẫu đã đánh dấu từ khóa trước');
  const id=$('officeDocId').value.trim(),title=$('officeTitle').value.trim(),s=engine.compile(getSpec()).spec;
  if(s.documents.some(d=>d.id===id))throw Error('Mã đã tồn tại; chọn mã mới hoặc dùng mẫu với văn bản hiện có khi xuất');
  const fields=info.fields.map(f=>({id:f.id,label:f.id,type:'text'}));
  const body=fields.map(f=>f.label+': {{'+f.id+'}}').join('\n');
  setSpec(engine.compile({...s,documents:[...s.documents,{id,title,body,fields}]}).spec);refresh();
  say('Đã nhập danh mục trường; chọn lại kiểu và nối luồng. Bố cục Office giữ trong tệp gốc, không phải bản xem trước.');
 });
 $('officeRender').onclick=guarded(async()=>{
  consent();if(info?.kind==='pdf')throw Error('PDF chỉ dùng đối chiếu; không kết xuất');if(!info||!template||!info.fields.length)throw Error('Quét mẫu trước');
  const id=$('officeDocId').value.trim(),s=engine.compile(getSpec()).spec,doc=s.documents.find(x=>x.id===id);
  if(!doc)throw Error('Không tìm thấy mã văn bản trong luồng');
  const result=engine.run(s,getInput()),values={};
  for(const f of info.fields){
   if(!doc.fields.some(x=>x.id===f.id))throw Error('Thiếu trường '+id+'.'+f.id);
   const v=result.values[id+'.'+f.id];if(!['string','number','boolean'].includes(typeof v))throw Error('Chỉ trường đơn, chưa hỗ trợ bảng lặp');
   values[f.id]=v;
  }
  $('officeRender').disabled=true;
  try{
   const r=await request('/api/office/render',{synthetic:true,...template,sha256:info.sha256,values});
   const blob=await r.blob(),url=URL.createObjectURL(blob),a=document.createElement('a');
   a.href=url;a.download='TIEN_DO_'+id+'.'+template.kind;a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);
   say('Đã tạo bản sao Office từ dữ liệu đã tính. Tệp gốc không bị ghi đè.');
  }finally{$('officeRender').disabled=false}
 });
}
