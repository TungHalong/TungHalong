import {core} from "./core.mjs";
import {sample,demo} from "./sample.mjs";
const $=id=>document.getElementById(id),cp=x=>JSON.parse(JSON.stringify(x));
let w=cp(sample),current="A",selected="",result=null;
const el=(tag,text,cls)=>{const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e};
const opt=(id,items,preferred)=>{const e=$(id),prev=preferred??e.value;e.replaceChildren(...items.map(([v,t])=>{const o=el("option",t);o.value=v;return o}));if(items.some(([v])=>v===prev))e.value=prev};
const show=(m,bad=false)=>{$("status").textContent=m;$("status").className=bad?"error":"ok"};
const act=(id,f)=>$(id).addEventListener("click",()=>{try{f()}catch(e){show(e.message,true)}});
const template=()=>w.templates.find(t=>t.id===current);
function clear(){result=null;$("summary").textContent="";$("doc").replaceChildren();$("preview").replaceChildren();$("trace").textContent=""}
function render(){const g=core.validate(w);$("projectTitle").textContent=w.name+" · "+w.id;opt("template",w.templates.map(t=>[t.id,t.name]),current);current=$("template").value;const t=template(),outline=core.outline(t);
 if(!outline.some(x=>x.id===selected))selected="";$("selected").value=selected;
 $("tree").replaceChildren();for(const x of outline){const line=el("div",undefined,"tree"+(x.id===selected?" selected":""));line.style.paddingLeft=Math.min(100,x.depth*12)+"px";const b=el("button",x.prefix+x.label+" ["+x.id+"]","alt");b.addEventListener("click",()=>{selected=x.id;render()});line.append(b);$("tree").append(line)}
 opt("parent",[["","Gốc văn bản"],...outline.filter(x=>["group","section"].includes(x.kind)).map(x=>[x.id,"　".repeat(Math.min(x.depth,8))+x.prefix+x.label])]);opt("field",t.fields.map(f=>[f.id,f.label+" ("+f.type+")"]));opt("root",g.order.filter(k=>g.inbound.get(k).length===0).map(k=>[k,g.templates.get(k).name]));$("json").value=JSON.stringify(w,null,2);
 const rules=$("rules");const old=Object.fromEntries([...rules.querySelectorAll("select[data-rule]")].map(e=>[e.dataset.rule,e.value]));rules.replaceChildren();for(const r of w.rules){const p=el("label",r.from+" → "+r.to+" · "+r.id);const s=el("select");s.dataset.rule=r.id;for(const pr of r.profiles){const o=el("option",pr.label);o.value=pr.id;s.append(o)}s.value=r.profiles.some(pr=>pr.id===old[r.id])?old[r.id]:r.defaultProfile;p.append(s);rules.append(p)}
}
function set(next){core.validate(next);w=next;clear();render();show("Cấu hình hợp lệ")}
$("template").addEventListener("change",()=>{current=$("template").value;selected="";render()});
act("add",()=>{const kind=$("kind").value,b={id:$("blockId").value.trim(),kind};if(["group","section"].includes(kind))Object.assign(b,{title:$("blockTitle").value,numbering:$("num").value,children:[]});else if(kind==="paragraph")b.text=$("blockTitle").value;else b.field=$("field").value;set(core.edit(w,current,{kind:"add",parent:$("parent").value||null,block:b}))});
act("rename",()=>set(core.edit(w,current,{kind:"rename",id:selected,title:$("renameText").value})));
act("move",()=>set(core.edit(w,current,{kind:"move",id:selected,parent:$("parent").value||null})));
act("remove",()=>set(core.edit(w,current,{kind:"remove",id:selected})));
act("apply",()=>set(JSON.parse($("json").value)));
function preview(){if(!result)return;const d=result.documents.find(x=>x.id===$("doc").value);if(!d)return;const p=$("preview");p.replaceChildren();for(const b of core.preview(w,d.template,d.data)){const row=el("div");row.style.marginLeft=Math.min(72,b.depth*9)+"px";if(b.kind==="table"){const table=el("table"),head=el("tr");for(const c of b.columns)head.append(el("th",c.label));table.append(head);for(const item of b.rows){const tr=el("tr");for(const c of b.columns)tr.append(el("td",String(item[c.id]??"")));table.append(tr)}row.append(table)}else{row.textContent=b.text;if(["group","section"].includes(b.kind))row.style.fontWeight="bold"}p.append(row)}$("trace").textContent=JSON.stringify(d.provenance,null,2)}
$("doc").addEventListener("change",()=>{try{preview()}catch(e){show(e.message,true)}});
act("run",()=>{clear();const data=JSON.parse($("input").value),choices=Object.fromEntries([...$("rules").querySelectorAll("select[data-rule]")].map(e=>[e.dataset.rule,e.value]));result=core.run(w,{root:$("root").value,data,choices});const counts={};for(const d of result.documents)counts[d.template]=(counts[d.template]??0)+1;$("summary").textContent="Số bản nháp theo mẫu: "+Object.entries(counts).map(([k,v])=>k+"="+v).join(" · ");opt("doc",result.documents.map(d=>[d.id,d.template+" · "+d.id]));preview();show("Đã mô phỏng; không phát hành văn bản")});
act("fork",()=>{set(core.fork(w,$("newId").value.trim(),$("newName").value));$("input").value="{}";show("Đã tạo bản sao cấu hình, phiên nhập dữ liệu đã xóa")});
act("save",()=>{const clean={version:w.version,id:w.id,name:w.name,templates:w.templates,rules:w.rules};const u=URL.createObjectURL(new Blob([JSON.stringify(clean,null,2)],{type:"application/json"})),a=el("a");a.href=u;a.download=w.id+".workflow.json";a.click();setTimeout(()=>URL.revokeObjectURL(u),500)});
act("reset",()=>{w=cp(sample);current="A";selected="";clear();render();$("input").value=JSON.stringify(demo,null,2);show("Đã nạp dữ liệu giả lập")});
render();$("input").value=JSON.stringify(demo,null,2);
