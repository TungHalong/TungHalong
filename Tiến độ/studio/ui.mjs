import {engine} from './engine.mjs';
import {demo} from './demo.mjs';
const $=id=>document.getElementById(id),json=x=>JSON.stringify(x,null,2);
const get=id=>JSON.parse($(id).value),say=s=>{$('status').textContent=s};
const node=(tag,value)=>{const n=document.createElement(tag);n.textContent=value;return n};
let suggestions=[];
function reset(){suggestions=[];$('suggestions').replaceChildren();$('approve').checked=false;$('testresult').textContent=''}
function demoLoad(draft=false){$('spec').value=json(draft?{...demo.spec,rules:[]}:demo.spec);$('input').value=json(demo.input);$('sample').value=json(demo.input);$('cases').value=json(demo.cases);reset();inspect()}
function inspect(){const c=engine.compile(get('spec'));$('graph').textContent='Đầu vào:\n'+c.inputs.join('\n')+'\n\nLuồng:\n'+c.order.map(k=>c.rules.get(k).refs.join(' + ')+' → '+k).join('\n');say('Cấu hình hợp lệ: '+c.order.length+' quy tắc')}
function guarded(fn){return async()=>{try{await fn()}catch(e){say('Lỗi: '+e.message)}}}
$('demo').onclick=guarded(()=>demoLoad());$('draft').onclick=guarded(()=>demoLoad(true));$('check').onclick=guarded(inspect);
for(const id of ['spec','cases'])$(id).oninput=()=>{$('approve').checked=false;$('testresult').textContent='';if(id==='spec'){suggestions=[];$('suggestions').replaceChildren();$('graph').textContent=''}}
$('models').onclick=guarded(async()=>{const r=await fetch('/api/models');const j=await r.json();if(!r.ok)throw Error(j.error);say('Mô hình cho phép đã cài: '+(j.models.join(', ')||'chưa có'))});
$('suggest').onclick=guarded(async()=>{
 if(!$('synthetic').checked)throw Error('Xác nhận dữ liệu giả lập');
 const spec=engine.compile(get('spec')).spec;
 $('suggest').disabled=true;reset();say('Đang gọi AI cục bộ...');
 try{const r=await fetch('/api/suggest',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({synthetic:true,model:$('model').value,spec,sample:get('sample')})});const j=await r.json();if(!r.ok)throw Error(j.error);
 if(json(engine.compile(get('spec')).spec)!==json(spec))throw Error('Cấu hình đã đổi trong lúc AI chạy');
 suggestions=engine.inspectSuggestions(spec,j.suggestions);
 $('suggestions').replaceChildren();
 suggestions.forEach((s,i)=>{const b=node('div','');b.className='item';if(s.valid){const l=node('label','');const c=document.createElement('input');c.type='checkbox';c.dataset.index=String(i);l.append(c,document.createTextNode(' '+s.target+' = '+s.expression));b.append(l,node('p',s.reason),node('small','Nguồn: '+s.sources.join(', ')))}else b.append(node('p','Loại '+s.target+': '+s.error));$('suggestions').append(b)});
 say('AI đề xuất '+suggestions.length+' liên kết; cần người dùng chọn và xác nhận.')
 }finally{$('suggest').disabled=false}
});
$('apply').onclick=guarded(()=>{const chosen=[...$('suggestions').querySelectorAll('input:checked')].map(x=>suggestions[Number(x.dataset.index)]);if(!chosen.length)throw Error('Chưa chọn liên kết');$('spec').value=json(engine.applySuggestions(get('spec'),chosen));reset();inspect()});
$('run').onclick=guarded(()=>{const r=engine.run(get('spec'),get('input'));$('preview').replaceChildren(...r.documents.map(d=>{const b=node('div','');b.append(node('h3',d.title),node('pre',d.text));return b}));say('Đã chạy '+r.documents.length+' văn bản không cần AI')});
$('test').onclick=guarded(()=>{const results=engine.test(get('spec'),get('cases'));$('testresult').textContent='Đạt '+results.length+' ca; '+results.reduce((n,r)=>n+r.checks,0)+' kỳ vọng. ';say('Kiểm thử đạt')});
function runtime(spec){
 const e=__ENGINE_SOURCE__;
 const pkg=JSON.parse(document.getElementById('package').textContent);
 const $=id=>document.getElementById(id);
 const c=e.compile(pkg.workflow);
 $('title').textContent=pkg.workflow.name;
 const fields=c.inputs.map(k=>{
  const f=c.fields.get(k),l=document.createElement('label');l.textContent=k+' — '+f.label+' ('+f.type+')';
  const x=document.createElement(f.type==='table'||f.type==='text'?'textarea':'input');x.dataset.key=k;
  if(f.type==='number')x.type='number';else if(f.type==='date')x.type='date';else if(f.type==='boolean')x.type='checkbox';else if(f.type==='table')x.placeholder='[{"'+f.columns[0].id+'":"..."}]';
  l.append(x);$('fields').append(l);return [k,f,x];
 });
 const render=()=>{try{
   const input=Object.fromEntries(fields.map(([k,f,x])=>{if(f.type==='number'&&x.value==='')throw Error('Thiếu '+k);return [k,f.type==='table'?JSON.parse(x.value):f.type==='number'?Number(x.value):f.type==='boolean'?x.checked:x.value]}));
   const r=e.run(pkg.workflow,input);$('output').replaceChildren();
   for(const d of r.documents){const h=document.createElement('h2');h.textContent=d.title;const p=document.createElement('pre');p.textContent=d.text;$('output').append(h,p)}
   $('msg').textContent='Đã cập nhật '+r.documents.length+' văn bản';
 }catch(err){$('output').replaceChildren();$('msg').textContent=err.message}};
 $('run').onclick=render;$('fields').addEventListener('input',render);$('print').onclick=()=>window.print();
}
$('freeze').onclick=guarded(async()=>{
 const pkg=engine.freeze(get('spec'),get('cases'),$('approve').checked?'XAC_NHAN_KHOA':'');
 const src=await (await fetch('/engine.mjs')).text();
 if(!src.includes('export const engine = '))throw Error('Không tìm thấy engine');
 const engineSource=src.slice(src.indexOf('export const engine = ')+22).trim().replace(/;$/,'');
 const script=runtime.toString().replace('__ENGINE_SOURCE__',()=>engineSource);
 const serialized=JSON.stringify(pkg).replace(/</g,'\\u003c');
 const page='<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\'; style-src \'unsafe-inline\'; connect-src \'none\'; base-uri \'none\'"><title>TIẾN ĐỘ – Bộ hồ sơ</title><style>body{max-width:900px;margin:20px auto;padding:16px;font:16px system-ui}label,input,textarea{display:block;margin:8px 0}textarea{width:100%;min-height:60px}pre{white-space:pre-wrap;overflow-wrap:anywhere}@media print{#controls{display:none}}</style><h1 id="title"></h1><div id="controls"><p>Ứng dụng thử nghiệm offline. Chỉ dữ liệu giả lập.</p><div id="fields"></div><button id="run">Cập nhật hồ sơ</button><button id="print">In / Lưu PDF</button><p id="msg"></p></div><main id="output"></main><script type="application/json" id="package">'+serialized+'</script><script>('+script.replace(/<\/script/gi,'<\\/script')+')();</script></html>';
 const a=document.createElement('a'),url=URL.createObjectURL(new Blob([page],{type:'text/html;charset=utf-8'}));a.href=url;a.download='TIEN_DO_BO_HO_SO.html';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);say('Đã tạo tệp HTML độc lập; hãy mở offline để kiểm thử.')
});
demoLoad();
