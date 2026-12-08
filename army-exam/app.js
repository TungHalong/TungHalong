(function boot(){
 let bank=window.DEMO_BANK;const E=window.ExamEngine;
 const root=document.getElementById("app");
 const answers=Object.create(null);const seenCheckpoints=new Set();let index=0,result=null,settings={},deadline=null,timer=null;
 const el=(tag,text,props={})=>{const x=document.createElement(tag);if(text!==null&&text!==undefined)x.textContent=text;Object.assign(x,props);return x};
 const button=(text,fn,cls="")=>{const b=el("button",text,{type:"button",className:cls});b.addEventListener("click",fn);return b};
 const write=(q,v)=>{if(result||expired())return;answers[q.id]=v;const p=document.getElementById("progress");if(p)p.textContent=E.gradeExam(bank,answers).answered+"/"+bank.length+" câu đã trả lời hợp lệ";};
 function stopTimer(){if(timer!==null){clearInterval(timer);timer=null}}
 function finish(reason){if(result)return;stopTimer();result={...E.gradeExam(bank,answers),submissionReason:reason,...(settings.formId?{formId:settings.formId,packageChecksum:settings.packageChecksum,durationMinutes:settings.durationMinutes}:{})};render()}
 function expired(){if(!result&&deadline!==null&&performance.now()>=deadline){finish("time_up");return true}return false}
 function tick(){if(expired())return;const node=document.getElementById("exam-countdown"),sec=window.ExamBuilder.clock(deadline,performance.now());if(node&&sec!==null)node.textContent="Thời gian còn lại: "+String(Math.floor(sec/60)).padStart(2,"0")+":"+String(sec%60).padStart(2,"0")}
 function restart(){stopTimer();for(const k of Object.keys(answers))delete answers[k];seenCheckpoints.clear();index=0;result=null;deadline=settings.durationMinutes?performance.now()+settings.durationMinutes*60000:null;render();if(deadline!==null){timer=setInterval(tick,250);tick()}}
 function select(options,value,fn,aria){const s=el("select",null);s.setAttribute("aria-label",aria);s.append(el("option","— Chọn —",{value:""}));for(const o of options)s.append(el("option",o.label,{value:o.id}));s.value=value||"";s.addEventListener("change",()=>fn(s.value));return s}
 function controls(q,section){
  const r=answers[q.id];
  if(window.ScenarioUI.render(q,r,section,v=>write(q,v)))return;
  if(window.VisualUI.render(q,r,section,v=>write(q,v),seenCheckpoints))return;
  if(["single","tf","multi","hotspot"].includes(q.type)){
    const multiple=["multi","hotspot"].includes(q.type);
    const group=el("div",null,{className:q.type==="hotspot"?"regions":"choices"});
    for(const o of q.options){
      const label=el("label",null,{className:"choice"});
      const input=el("input",null,{type:multiple?"checkbox":"radio",name:q.id,value:o.id,checked:multiple?Array.isArray(r)&&r.includes(o.id):r===o.id});
      input.addEventListener("change",()=>{if(multiple){write(q,[...group.querySelectorAll("input:checked")].map(x=>x.value))}else write(q,o.id)});
      label.append(input,el("span",o.label));group.append(label);
    } section.append(group);return;
  }
  if(q.type==="text"||q.type==="number"){
    const input=el("input",null,{type:"text",value:r??"",placeholder:q.type==="number"?"Nhập số, dùng dấu chấm thập phân":"Nhập câu trả lời",className:"answer"});
    input.setAttribute("aria-label","Câu trả lời");if(q.type==="number")input.inputMode="decimal";
    input.addEventListener("input",()=>write(q,input.value));section.append(input);return;
  }
  if(q.type==="order"){
    const cur=Array.isArray(r)?r:[...q.options.map(()=> "")];
    q.options.forEach((_,i)=>{const row=el("label",null,{className:"field"});row.append(el("span","Vị trí "+(i+1)),select(q.options,cur[i],v=>{cur[i]=v;write(q,[...cur]);},"Vị trí "+(i+1)));section.append(row)});
    section.append(el("p","Chọn mỗi nội dung đúng một lần.",{className:"muted"}));return;
  }
  if(q.type==="match"||q.type==="group"||q.type==="sjt"){
    const cur=r&&typeof r==="object"?{...r}:{};
    const items=q.type==="sjt"?[{id:"best",label:"Phù hợp nhất"},{id:"worst",label:"Ít phù hợp nhất"}]:q.items;
    for(const item of items){const row=el("label",null,{className:"field"});row.append(el("span",item.label),select(q.options,cur[item.id],v=>{cur[item.id]=v;write(q,{...cur})},item.label));section.append(row)}
    if(q.type==="sjt")section.append(el("p","Hai lựa chọn phải khác nhau.",{className:"muted"}));return;
  }
 }
 function render(){
  window.VisualUI.pauseAll();root.replaceChildren();
  if(result){
   root.append(el("h2","Kết quả luyện tập"),el("p",result.points+"/"+result.maxPoints+" điểm — "+result.percent+"%",{className:"score"}),el("p",result.answered+"/"+result.total+" câu trả lời hợp lệ"));
   result.items.forEach((item,i)=>{const box=el("article",null,{className:"review"});box.append(el("h3","Câu "+(i+1)+" · "+item.points+"/"+item.maxPoints),el("p",bank[i].prompt),el("p",bank[i].explanation,{className:"muted"}));if(item.details?.length){const list=el("ul");for(const d of item.details)list.append(el("li",d.label+" — "+d.feedback+" ("+d.earned+(d.max!==undefined?"/"+d.max:"")+" điểm trọng số)"));box.append(list)}root.append(box)});
   const nav=el("div",null,{className:"nav"});nav.append(button("Xuất kết quả JSON",()=>{const blob=new Blob([JSON.stringify({version:"0.6",mode:"demo",...result},null,2)],{type:"application/json"});const u=URL.createObjectURL(blob);const a=el("a",null,{href:u,download:"army-exam-demo-result.json"});a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}),button("Luyện tập lại",restart,"primary"));root.append(nav);return;
  }
  const q=bank[index];if(settings.formId){root.append(el("p","Mã đề "+settings.formId+" · "+settings.packageChecksum,{className:"scoreline"}),el("p","Thời gian còn lại",{id:"exam-countdown",className:"scoreline"}));const sec=window.ExamBuilder.clock(deadline,performance.now());document.getElementById("exam-countdown").textContent="Thời gian còn lại: "+String(Math.floor(sec/60)).padStart(2,"0")+":"+String(sec%60).padStart(2,"0")}root.append(el("p",E.gradeExam(bank,answers).answered+"/"+bank.length+" câu đã trả lời hợp lệ",{id:"progress",className:"muted"}));
  const jumps=el("nav",null,{className:"jumps"});bank.forEach((item,i)=>{const b=button(String(i+1),()=>{index=i;render()},i===index?"primary":E.grade(item,answers[item.id]).valid?"answered":"");b.setAttribute("aria-label","Câu "+(i+1));if(i===index)b.setAttribute("aria-current","step");jumps.append(b)});root.append(jumps);
  const section=el("section",null,{className:"question"});section.append(el("p","Câu "+(index+1)+"/"+bank.length+" · "+q.type+" · "+q.maxPoints+" điểm",{className:"muted"}),el("h2",q.type==="video_checkpoint"?"Video tương tác — phát đến mốc đặt câu hỏi":q.prompt));controls(q,section);root.append(section);
  const nav=el("div",null,{className:"nav"});const prev=button("Câu trước",()=>{index--;render()});prev.disabled=index===0;const next=button("Câu sau",()=>{index++;render()});next.disabled=index===bank.length-1;
  nav.append(prev,next,button("Nộp bài luyện tập",()=>{const r=E.gradeExam(bank,answers);if(expired())return;if(r.answered<r.total&&!window.confirm("Còn câu chưa hoàn thành hợp lệ. Vẫn nộp bài?"))return;if(!expired())finish("manual")},"primary"));root.append(nav);
 }
 window.startPractice=function(items,config={}){if(!Array.isArray(items)||!items.length||!items.every(E.validate)||new Set(items.map(q=>q.id)).size!==items.length)throw Error("Ngân hàng không hợp lệ.");if(config.durationMinutes!==undefined&&(!Number.isInteger(config.durationMinutes)||config.durationMinutes<1||config.durationMinutes>180))throw Error("Thời lượng không hợp lệ.");bank=JSON.parse(JSON.stringify(items));settings={...config};restart()};
 if(!bank.every(E.validate)){root.textContent="Dữ liệu mẫu không hợp lệ.";return}render();
})();
