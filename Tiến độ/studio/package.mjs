import {engine} from './engine.mjs';
const runtimeMain = function runtimeMain(make){
 const e=make();
 const pkg=JSON.parse(document.getElementById("package").textContent);
 const $=id=>document.getElementById(id);
 const c=e.compile(pkg.workflow);
 const el=(tag,text)=>{const x=document.createElement(tag);if(text!==undefined)x.textContent=text;return x};
 const btn=(title,fn)=>{const b=el("button",title);b.type="button";b.onclick=fn;return b};
 const input=(type,value)=>{const x=el(type==="text"?"textarea":"input");if(type!=="text")x.type=type==="boolean"?"checkbox":type==="date"?"date":"number";if(type==="number")x.step="any";if(type==="boolean")x.checked=value===true;else x.value=value??"";return x};
 const read=(f,x)=>f.type==="boolean"?x.checked:f.type==="number"?x.value===""?null:Number(x.value):x.value;
 function table(f,initial){
  const root=el("div"),t=el("table"),head=el("thead"),h=el("tr"),body=el("tbody");
  for(const col of f.columns)h.append(el("th",col.label));h.append(el("th","Thao tác"));head.append(h);t.append(head,body);root.append(t);
  const rows=[];
  function add(data={}){
   if(rows.length>=1000)throw Error("Tối đa 1000 dòng");
   const tr=el("tr"),cells=f.columns.map(col=>{const x=input(col.type,data[col.id]);const td=el("td");td.append(x);tr.append(td);return [col,x]});
   const td=el("td");td.append(btn("Xóa",()=>{const i=rows.findIndex(r=>r.tr===tr);if(i>=0)rows.splice(i,1);tr.remove();render()}));tr.append(td);body.append(tr);rows.push({tr,cells});
  }
  for(const r of Array.isArray(initial)?initial:[])add(r);
  root.append(btn("+ Dòng",()=>{try{add();render()}catch(err){$("msg").textContent=err.message}}));
  return {root,get:()=>rows.map(r=>Object.fromEntries(r.cells.map(([f,x])=>[f.id,read(f,x)])))};
 }
 let controls=[];
 function build(data={}){
  $("fields").replaceChildren();controls=[];
  for(const k of c.inputs){
   const f=c.fields.get(k),group=el("section"),label=el("label",k+" — "+f.label);
   group.append(label);
   if(f.type==="table"){const x=table(f,data[k]);group.append(x.root);controls.push([k,x.get])}
   else{const x=input(f.type,data[k]);label.append(x);controls.push([k,()=>read(f,x)])}
   $("fields").append(group);
  }
 }
 const get=()=>Object.fromEntries(controls.map(([k,fn])=>[k,fn()]));
 let valid=false;
 function render(){
  valid=false;$("output").replaceChildren();$("print").disabled=true;$("save").disabled=true;
  try{
   const r=e.run(pkg.workflow,get());
   for(const d of r.documents){const h=el("h2",d.title),p=el("pre",d.text);$("output").append(h,p)}
   $("msg").textContent="Đã cập nhật "+r.documents.length+" văn bản";valid=true;$("print").disabled=false;$("save").disabled=false;
  }catch(err){$("msg").textContent=err.message}
 }
 function download(name,obj){const u=URL.createObjectURL(new Blob([JSON.stringify(obj,null,2)],{type:"application/json"})),a=el("a");a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
 $("title").textContent=pkg.workflow.name;
 $("run").onclick=render;$("fields").addEventListener("input",render);
 $("print").onclick=()=>{if(valid)window.print()};
 $("save").onclick=()=>{if(valid)download("TIEN_DO_DU_LIEU.json",{kind:"TIEN_DO_INPUT",schema:1,packageFingerprint:pkg.fingerprint,input:get()})};
 $("open").onchange=async ev=>{try{
  const file=ev.target.files[0];if(!file)return;if(file.size>2000000)throw Error("Tệp quá lớn");
  const data=JSON.parse(await file.text());
  if(data.kind!=="TIEN_DO_INPUT"||data.schema!==1||data.packageFingerprint!==pkg.fingerprint)throw Error("Tệp dữ liệu không thuộc phiên bản bộ hồ sơ này");
  e.run(pkg.workflow,data.input);build(data.input);render();
 }catch(err){$("msg").textContent="Không mở: "+err.message}finally{ev.target.value=""}};
 build();render();
};
export const packager = (function makePackager(engine,runtime){
 const esc=s=>s.replace(/</g,"\\u003c").replace(/\u2028/g,"\\u2028").replace(/\u2029/g,"\\u2029");
 // Non-cryptographic version fingerprint for pairing data files, not a signature.
 function fingerprint(s){
   let h=2166136261;for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);return "TD-"+(h>>>0).toString(16).padStart(8,"0");
 }
 function make(spec,cases,approval,source){
   const p=engine.freeze(spec,cases,approval);
   const marker="export const engine = ";
   if(typeof source!=="string"||source.length>250000||!source.includes(marker))throw Error("Nguồn engine không hợp lệ");
   const expr=source.slice(source.indexOf(marker)+marker.length).trim().replace(/;$/,"");
   if(!expr.startsWith("(function makeEngine(")||!expr.endsWith(")()"))throw Error("Sai định dạng engine");
   // No user content is interpolated into executable JS. All data remains escaped JSON.
   const pkg={...p,fingerprint:fingerprint(JSON.stringify(p.workflow))};
   const script="("+runtime.toString()+")(function(){return "+expr+";});";
   if(/<\/script/i.test(script))throw Error("Nguồn runtime chứa thẻ đóng script");
   const html='<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\'; style-src \'unsafe-inline\'; connect-src \'none\'; base-uri \'none\'; form-action \'none\'"><title>TIẾN ĐỘ — Bộ hồ sơ</title><style>body{max-width:1000px;margin:20px auto;padding:16px;font:15px/1.5 system-ui;color:#25374a}section{border:1px solid #c8d2dc;border-radius:6px;padding:12px;margin:8px 0}label,textarea,input{display:block}textarea{width:100%;min-height:60px}button{padding:8px;margin:4px}table{width:100%;border-collapse:collapse}th,td{border:1px solid #ddd;padding:4px}td textarea{min-width:90px}pre{white-space:pre-wrap;overflow-wrap:anywhere}@media print{#controls{display:none}}</style><h1 id="title"></h1><div id="controls"><p>Ứng dụng thử nghiệm offline; chỉ dữ liệu giả lập. Không chứa AI.</p><div id="fields"></div><button id="run">Cập nhật hồ sơ</button><button id="print">In / Lưu PDF</button><button id="save">Lưu dữ liệu JSON</button><label>Mở dữ liệu<input id="open" type="file" accept=".json,application/json"></label><p id="msg" role="status"></p></div><main id="output"></main><script type="application/json" id="package">'+esc(JSON.stringify(pkg))+'</script><script>'+script+'</script></html>';
   return {html,pkg};
 }
 return {make,fingerprint};
})(engine,runtimeMain);
