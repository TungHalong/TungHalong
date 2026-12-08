(function scenarioUI(){
 const C=window.ExamScenario;
 const el=(t,text,attrs={})=>{const n=document.createElement(t);if(text!==null&&text!==undefined)n.textContent=text;Object.assign(n,attrs);return n};
 const btn=(text,fn,cls="")=>{const b=el("button",text,{type:"button",className:cls});b.addEventListener("click",fn);return b};
 function branch(q,r,section,write){
  let path=Array.isArray(r)&&C.trace(q,r).valid?[...r]:[];
  const box=el("div",null,{className:"scenario-panel"});section.append(box);
  function draw(){
   const t=C.trace(q,path);box.replaceChildren();
   box.append(el("p",t.complete?"Đã kết thúc tình huống":"Bước "+(path.length+1),{className:"muted"}),el("h3",t.node.prompt));
   if(t.complete)box.append(el("p","Đã ghi nhận đường đi; xem điểm và giải thích sau khi nộp bài."));
   else for(const c of t.node.choices)box.append(btn(c.label,()=>{path.push(c.id);write([...path]);draw()},"scenario-choice"));
   if(path.length){box.append(btn("Quay lại một bước",()=>{path.pop();write([...path]);draw()}),btn("Làm lại tình huống",()=>{path=[];write([]);draw()}))}
  }
  draw();
 }
 function formOrAudit(q,r,section,write){
  const cur=r&&typeof r==="object"&&!Array.isArray(r)?{...r}:{};
  const isForm=q.type==="form_fill";
  section.append(el("div",q.definition.context,{className:"scenario-context"}));
  section.append(el("p",isForm?"Hoàn thành tất cả các trường; điểm từng trường được tính theo trọng số.":"Phân loại từng dòng theo dữ liệu và quy tắc bài thi.",{className:"muted"}));
  const list=isForm?q.definition.fields:q.definition.rows;
  for(const f of list){
   const label=el("label",null,{className:"scenario-field"});label.append(el("span",f.label+" · trọng số "+f.weight));let control;
   if(!isForm||f.kind==="choice"){
    control=el("select");
    control.append(el("option","— Chọn —",{value:""}));
    for(const o of isForm?f.options:C.auditOptions)control.append(el("option",o.label,{value:o.id}));
    control.value=cur[f.id]??"";
   }else{
    control=el("input",null,{type:"text",value:cur[f.id]??"",maxLength:500,placeholder:f.kind==="number"?"Nhập số":"Nhập nội dung"});
    if(f.kind==="number")control.inputMode="decimal";
   }
   control.setAttribute("aria-label",f.label);
   control.addEventListener(control.tagName==="SELECT"?"change":"input",()=>{if(control.value.trim())cur[f.id]=control.value;else delete cur[f.id];write({...cur})});
   label.append(control);section.append(label);
  }
 }
 function render(q,r,section,write){
  if(q.type==="scenario_branch"){branch(q,r,section,write);return true}
  if(q.type==="form_fill"||q.type==="dossier_audit"){formOrAudit(q,r,section,write);return true}
  return false;
 }
 window.ScenarioUI={render};
})();
