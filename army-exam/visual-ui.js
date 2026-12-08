(function visualUI(){
 const V=window.ExamVisual;
 const el=(t,text,attrs={})=>{const n=document.createElement(t);if(text!==null&&text!==undefined)n.textContent=text;Object.assign(n,attrs);return n};
 const btn=(text,fn,attrs={})=>{const b=el("button",text,{type:"button",...attrs});b.addEventListener("click",fn);return b};
 const notes=(section,t)=>section.append(el("p",t,{className:"muted"}));
 const pauseAll=()=>document.querySelectorAll("#app audio,#app video").forEach(m=>m.pause());
 function order(q,r,section,write){
  let cur=Array.isArray(r)&&r.length===q.options.length&&new Set(r).size===r.length&&r.every(v=>q.options.some(o=>o.id===v))?[...r]:q.options.map(o=>o.id);
  let drag=null;
  notes(section,"Kéo thả để đổi thứ tự, hoặc dùng nút lên/xuống. Bấm Xác nhận để ghi nhận thứ tự đang hiển thị.");
  const list=el("div",null,{className:"drag-list"}),confirm=btn("Xác nhận thứ tự",()=>write([...cur]),{className:"primary"});
  const labelMap=new Map(q.options.map(o=>[o.id,o.label]));
  function draw(){
   list.replaceChildren();cur.forEach((id,i)=>{
    const row=el("div",null,{className:"drag-row",draggable:true});
    const caption=el("span",(i+1)+". "+labelMap.get(id),{className:"drag-label"});
    row.append(caption);
    const move=(from,to)=>{cur=V.move(cur,from,to);write([...cur]);draw()};
    const up=btn("↑",()=>move(i,i-1),{disabled:i===0}),down=btn("↓",()=>move(i,i+1),{disabled:i===cur.length-1});up.setAttribute("aria-label","Di chuyển "+labelMap.get(id)+" lên");down.setAttribute("aria-label","Di chuyển "+labelMap.get(id)+" xuống");row.append(up,down);
    row.addEventListener("dragstart",e=>{drag=i;e.dataTransfer.effectAllowed="move";e.dataTransfer.setData("text/plain",String(i))});
    row.addEventListener("dragend",()=>{drag=null});
    row.addEventListener("dragover",e=>{if(drag!==null)e.preventDefault()});
    row.addEventListener("drop",e=>{e.preventDefault();if(drag===null)return;const from=drag;drag=null;move(from,i)});
    list.append(row);
   });
  }
  draw();section.append(list,confirm);
 }
 function matching(q,r,section,write){
  const cur=r&&typeof r==="object"&&!Array.isArray(r)?{...r}:{};let dragging=null;
  notes(section,"Kéo một thẻ đáp án vào hàng tương ứng hoặc chọn từ danh sách. Một thẻ có thể được dùng nhiều lần.");
  const palette=el("div",null,{className:"drag-palette"});
  for(const o of q.options){
   const chip=el("span",o.label,{className:"drag-chip",draggable:true});
   chip.addEventListener("dragstart",e=>{dragging=o.id;e.dataTransfer.effectAllowed="copy";e.dataTransfer.setData("text/plain",o.id)});
   chip.addEventListener("dragend",()=>{dragging=null});palette.append(chip);
  }
  section.append(palette);
  for(const item of q.items){
   const row=el("label",null,{className:"field drag-target"}),sel=el("select");sel.setAttribute("aria-label",item.label);
   sel.append(el("option","— Chọn —",{value:""}));for(const o of q.options)sel.append(el("option",o.label,{value:o.id}));
   sel.value=cur[item.id]||"";
   const set=v=>{if(v)cur[item.id]=v;else delete cur[item.id];sel.value=v;write({...cur})};
   sel.addEventListener("change",()=>set(sel.value));
   row.addEventListener("dragover",e=>{if(dragging!==null)e.preventDefault()});
   row.addEventListener("drop",e=>{e.preventDefault();if(dragging!==null&&q.options.some(o=>o.id===dragging)){set(dragging);dragging=null}});
   row.append(el("span",item.label),sel);section.append(row);
  }
 }
 function image(q,r,section,write){
  notes(section,"Bấm một điểm trên ảnh; có thể dùng phím mũi tên để di chuyển con trỏ và Enter để chọn.");
  const wrap=el("div",null,{className:"image-point"}),img=el("img",null,{src:q.media.data,alt:q.media.alt,draggable:false}),marker=el("span","+",{className:"image-marker",hidden:true}),msg=el("p","Chưa chọn điểm.",{className:"muted"});wrap.tabIndex=0;wrap.setAttribute("aria-label",q.media.alt+"; sử dụng phím mũi tên và Enter");
  let cursor=r&&typeof r.x==="number"?{x:r.x,y:r.y}:{x:.5,y:.5};
  function show(p,selected){marker.hidden=false;marker.style.left=(100*p.x)+"%";marker.style.top=(100*p.y)+"%";msg.textContent=(selected?"Đã chọn":"Con trỏ")+": "+(p.x*100).toFixed(1)+"%, "+(p.y*100).toFixed(1)+"%"}
  const choose=p=>{cursor=p;show(p,true);write({...p})};
  img.addEventListener("click",e=>{const p=V.pointFromRect(e.clientX,e.clientY,img.getBoundingClientRect());if(p)choose(p)});
  img.addEventListener("error",()=>{msg.textContent="Không đọc được ảnh. Kiểm tra tệp nguồn.";marker.hidden=true});
  wrap.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();choose(cursor);return}const d={ArrowLeft:[-.025,0],ArrowRight:[.025,0],ArrowUp:[0,-.025],ArrowDown:[0,.025]}[e.key];if(d){e.preventDefault();cursor={x:Math.max(0,Math.min(1,cursor.x+d[0])),y:Math.max(0,Math.min(1,cursor.y+d[1]))};show(cursor,false)}});
  wrap.append(img,marker);section.append(wrap,msg);if(r&&typeof r.x==="number")show(cursor,true);
 }
 function media(q,r,section,write,seen){
  const isVideo=q.media.kind==="video",gated=q.type==="video_checkpoint";
  const node=el(isVideo?"video":"audio",null,{controls:true,preload:"metadata",src:q.media.data,className:"exam-media"});
  node.setAttribute("aria-label",q.media.alt);
  section.append(node,el("p",q.media.alt,{className:"muted"}));
  const msg=el("p",gated?"Phát video đến mốc "+q.checkpoint+" giây. Bài luyện tập sẽ dừng và hiện câu hỏi.":"Phát tư liệu trước khi trả lời.",{className:"muted"}),choices=el("div",null,{className:"choices"});
  let unlocked=!gated||seen.has(q.id);
  choices.hidden=!unlocked;
  if(gated)choices.append(el("h3",q.prompt));
  function unlock(){if(unlocked)return;unlocked=true;seen.add(q.id);node.pause();choices.hidden=false;msg.textContent="Đã tới mốc dừng. Hãy trả lời câu hỏi."}
  if(gated){
   const check=()=>{const verdict=V.checkpoint(node.currentTime,q.checkpoint,node.duration,unlocked);if(verdict==="pause_unlock")unlock();else if(verdict==="invalid"&&Number.isFinite(node.duration)&&q.checkpoint>=node.duration){choices.hidden=true;msg.textContent="Mốc dừng nằm ngoài thời lượng video; không thể mở câu hỏi."}};
   node.addEventListener("timeupdate",check);node.addEventListener("loadedmetadata",check);node.addEventListener("seeked",check);
   if(unlocked)msg.textContent="Đã mở câu hỏi trong lượt luyện tập.";
  }
  node.addEventListener("error",()=>{msg.textContent="Không phát được tư liệu; kiểm tra định dạng và codec."});
  for(const o of q.options){const label=el("label",null,{className:"choice"}),input=el("input",null,{type:"radio",name:q.id,value:o.id,checked:gated?r?.choice===o.id:r===o.id});input.addEventListener("change",()=>{if(!unlocked)return;write(gated?{choice:o.id,checkpointReached:true}:o.id)});label.append(input,el("span",o.label));choices.append(label)}
  section.append(msg,choices);
 }
 function render(q,r,section,write,seen){
  if(q.type==="order"){order(q,r,section,write);return true}
  if(["match","group"].includes(q.type)){matching(q,r,section,write);return true}
  if(q.type==="image_point"){image(q,r,section,write);return true}
  if(["audio_choice","video_choice","video_checkpoint"].includes(q.type)){media(q,r,section,write,seen);return true}
  return false;
 }
 window.VisualUI={render,pauseAll};
})();
