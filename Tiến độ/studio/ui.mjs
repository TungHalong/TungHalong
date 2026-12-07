import {engine} from './engine.mjs';
import {demo} from './demo.mjs';
import {designer} from './designer.mjs';
import {packager} from './package.mjs';
import {mountVisual} from './visual-ui.mjs';
import {mountOffice} from './office-ui.mjs';
const $=id=>document.getElementById(id),json=x=>JSON.stringify(x,null,2);
const get=id=>JSON.parse($(id).value),say=s=>{$('status').textContent=s};
const node=(tag,value)=>{const n=document.createElement(tag);n.textContent=value;return n};
let suggestions=[];
let visual;
const download=(name,content,type)=>{const a=document.createElement('a'),url=URL.createObjectURL(new Blob([content],{type}));a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
function setSpec(spec){const c=engine.compile(spec);let current={};try{current=get('input')}catch{}$('spec').value=json(c.spec);$('input').value=json(designer.reconcile(c.spec,current));reset();$('preview').replaceChildren();inspect(false)}
function reset(){suggestions=[];$('preview').replaceChildren();$('suggestions').replaceChildren();$('approve').checked=false;$('testresult').textContent=''}
function demoLoad(draft=false){$('spec').value=json(draft?{...demo.spec,rules:[]}:demo.spec);$('input').value=json(demo.input);$('sample').value=json(demo.input);$('cases').value=json(demo.cases);reset();inspect()}
function inspect(refresh=true){const c=engine.compile(get('spec'));$('graph').textContent='Đầu vào:\n'+c.inputs.join('\n')+'\n\nLuồng:\n'+c.order.map(k=>c.rules.get(k).refs.join(' + ')+' → '+k).join('\n');say('Cấu hình hợp lệ: '+c.order.length+' quy tắc');if(refresh)visual?.refresh()}
function guarded(fn){return async()=>{try{await fn()}catch(e){say('Lỗi: '+e.message)}}}
$('demo').onclick=guarded(()=>demoLoad());$('draft').onclick=guarded(()=>demoLoad(true));$('check').onclick=guarded(inspect);
for(const id of ['spec','cases','input'])$(id).oninput=()=>{$('approve').checked=false;$('testresult').textContent='';$('preview').replaceChildren();if(id==='spec'){suggestions=[];$('suggestions').replaceChildren();$('graph').textContent=''}}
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
$('apply').onclick=guarded(()=>{const chosen=[...$('suggestions').querySelectorAll('input:checked')].map(x=>suggestions[Number(x.dataset.index)]);if(!chosen.length)throw Error('Chưa chọn liên kết');setSpec(engine.applySuggestions(get('spec'),chosen));visual.refresh()});
$('run').onclick=guarded(()=>{const r=engine.run(get('spec'),get('input'));$('preview').replaceChildren(...r.documents.map(d=>{const b=node('div','');b.append(node('h3',d.title),node('pre',d.text));return b}));say('Đã chạy '+r.documents.length+' văn bản không cần AI')});
$('test').onclick=guarded(()=>{const results=engine.test(get('spec'),get('cases'));$('testresult').textContent='Đạt '+results.length+' ca; '+results.reduce((n,r)=>n+r.checks,0)+' kỳ vọng. ';say('Kiểm thử đạt')});

$('freeze').onclick=guarded(async()=>{
 const spec=get('spec'),cases=get('cases'),approval=$('approve').checked?'XAC_NHAN_KHOA':'';
 if(!approval)throw Error('Cần xác nhận khóa');
 $('freeze').disabled=true;
 try{
  const r=await fetch('/engine.mjs');if(!r.ok)throw Error('Không tải được engine');
  const source=await r.text();
  if(!$('approve').checked||json(spec)!==json(get('spec'))||json(cases)!==json(get('cases')))throw Error('Cấu hình hoặc xác nhận đã thay đổi; chạy lại');
  const result=packager.make(spec,cases,approval,source);
  download('TIEN_DO_BO_HO_SO.html',result.html,'text/html;charset=utf-8');say('Đã xuất ứng dụng HTML độc lập, mã phiên bản '+result.pkg.fingerprint+'.')
 }finally{$('freeze').disabled=false}
});
$('newProject').onclick=guarded(()=>{
 if(!confirm('Tạo dự án trống? Hãy lưu dự án hiện tại trước.'))return;
 $('spec').value=json({schema:1,name:'Bộ hồ sơ mới',documents:[{id:'A',title:'Văn bản A',body:'{{NOI_DUNG}}',fields:[{id:'NOI_DUNG',label:'Nội dung',type:'text'}]}],rules:[]});
 $('input').value=json({'A.NOI_DUNG':''});$('sample').value='{}';$('cases').value='[]';reset();inspect()
});
$('saveProject').onclick=guarded(()=>{const p=designer.project(get('spec'),get('input'),get('cases'),get('sample'));download('TIEN_DO_DU_AN.json',json(p),'application/json');say('Đã xuất dự án thiết kế; chỉ dữ liệu giả lập.')});
$('openProject').onchange=guarded(async()=>{
 const f=$('openProject').files[0];if(!f)return;
 try{
  if(f.size>8000000)throw Error('Tệp dự án quá lớn');
  const p=designer.openProject(JSON.parse(await f.text()));
  if(!confirm('Mở dự án này thay cho dự án hiện tại?'))return;
  $('spec').value=json(p.spec);$('input').value=json(p.input);$('cases').value=json(p.cases);$('sample').value=json(p.sample);reset();inspect();say('Đã mở dự án.')
 }finally{$('openProject').value=''}
});
visual=mountVisual({getSpec:()=>get('spec'),setSpec,say});
mountOffice({getSpec:()=>get('spec'),getInput:()=>get('input'),setSpec,say,refresh:()=>visual.refresh()});
demoLoad();
