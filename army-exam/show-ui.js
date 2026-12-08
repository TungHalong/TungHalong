(function showUI(stageCSS){
 const H=window.ExamShow,presets=window.SHOW_PRESETS,root=document.getElementById("show"),app=document.getElementById("app"),studio=document.getElementById("studio"),notice=document.getElementById("studio-notice");
 let state=null,startAt=0,audience=null,showing=false,timer=null,boardTeam=null,preset=0,configText=JSON.stringify(presets[0],null,2);
 const now=()=>Math.floor(performance.now()),el=(tag,t,props={})=>{const x=document.createElement(tag);if(t!==null&&t!==undefined)x.textContent=t;Object.assign(x,props);return x};
 const btn=(label,fn,disabled=false,cls="")=>{const b=el("button",label,{type:"button",disabled,className:cls});b.addEventListener("click",fn);return b};
 const phases={ready:"Sẵn sàng",live:"Đang thi",paused:"Tạm dừng",time_up:"Hết giờ – chờ chấm",revealed:"Đã công bố đáp án",round_end:"Kết thúc vòng",finished:"Kết thúc hội thi"},modes={all:"Đồng loạt",buzzer:"Giành quyền",elimination:"Loại trực tiếp",board:"Chọn chủ đề"};
 function report(t,err=false){notice.textContent=t;notice.className=err?"studio-error":"studio-ok"}
 function attempt(fn){try{fn()}catch(e){report(e.message,true)}}
 function event(type,extra={}){attempt(()=>{state=H.apply(state,{type,...extra},now());render();report("Đã ghi nhận thao tác.")})}
 function exportJSON(){if(!state)return;const p={schemaVersion:1,kind:"army-exam-show-demo-result",config:state.config,startedAt:startAt,events:state.events,rank:H.rank(state),phase:state.phase};const u=URL.createObjectURL(new Blob([JSON.stringify(p,null,2)],{type:"application/json"}));el("a",null,{href:u,download:"army-exam-show-demo.json"}).click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
 function audienceRender(target,doc,v){
  target.replaceChildren();const make=(t,text,cls)=>{const e=doc.createElement(t);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e},add=(t,text,cls)=>target.append(make(t,text,cls));
  add("p","ARMY EXAM SHOW • GIẢ LẬP","show-kicker");add("h1",v.title);add("h2","Vòng "+v.roundNumber+"/"+v.totalRounds+" · "+v.round);add("p",phases[v.phase]);
  const scores=make("div",undefined,"show-scores");
  for(const t of v.teams){const item=make("div",undefined,"show-score"+(t.active?"":" eliminated"));item.append(make("span",t.name),make("strong",String(t.score)),make("small",t.active?"Hạng "+t.rank:"Đã loại · hạng "+t.rank));scores.append(item)}target.append(scores);
  if(["live","paused","time_up"].includes(v.phase))add("div",String(Math.floor(v.seconds/60)).padStart(2,"0")+":"+String(v.seconds%60).padStart(2,"0"),"show-clock");
  if(v.lockedTeam)add("p","QUYỀN TRẢ LỜI: "+v.teams.find(t=>t.id===v.lockedTeam)?.name,"show-lock");
  if(v.selection)add("p","Đội chọn: "+v.teams.find(t=>t.id===v.selection)?.name,"show-lock");
  if(v.question){add("p",v.question.category+" · "+v.question.points+" điểm","show-kicker");add("div",v.question.prompt,"show-prompt");if(v.question.answer!==undefined)add("div","Đáp án: "+v.question.answer,"show-answer")}
  if(v.board.length){const grid=make("div",undefined,"show-board");for(const q of v.board)grid.append(make("div",q.used?"Đã mở":q.category+" • "+q.points+" điểm",q.used?"used":""));target.append(grid)}
  if(v.phase==="finished"){const top=v.teams.filter(t=>t.rank===1);add("h2",v.mode==="elimination"&&!v.teams.some(t=>t.active)?"Không còn đội trụ lại – cần xử lý theo thể lệ":top.length>1?"Đồng hạng nhất: "+top.map(t=>t.name).join(", "):"Hạng nhất: "+top[0].name,"show-answer")}
 }
 function refresh(){if(!state)return;const v=H.publicView(state,now()),preview=document.getElementById("show-preview");if(preview)audienceRender(preview,document,v);if(audience&&!audience.closed)try{const p=audience.document.getElementById("public-stage");if(p)audienceRender(p,audience.document,v)}catch{audience=null}}
 function openAudience(){if(audience&&!audience.closed){audience.focus();return}audience=window.open("","armyExamAudience","width=1100,height=700");if(!audience){report("Cửa sổ bị chặn; sử dụng bản xem trước.",true);return}const d=audience.document;d.title="ARMY EXAM – Trình chiếu";d.head.replaceChildren();const style=d.createElement("style");style.textContent="body{margin:0;background:#172e28}"+stageCSS;d.head.append(style);d.body.replaceChildren();const stage=d.createElement("main");stage.className="show-stage";stage.id="public-stage";d.body.append(stage);refresh();audience.focus()}
 function tick(){if(!state||!showing)return;if(state.phase==="live"&&now()>=state.deadline){event("expire");return}refresh()}
 function hide(){showing=false;root.hidden=true;if(state?.phase==="live"){const t=now();state=H.apply(state,{type:t>=state.deadline?"expire":"pause"},t)}if(audience&&!audience.closed)audience.close();audience=null;if(timer){clearInterval(timer);timer=null}}
 function render(){
  root.replaceChildren();root.append(el("h2","EXAM SHOW – Điều hành hội thi"));
  if(!state){
   root.append(el("p","Chọn kịch bản hoặc sửa cấu hình JSON. Chỉ dữ liệu giả lập; chấm điểm thủ công trên một máy.",{className:"muted"}));
   const sel=el("select");presets.forEach((p,i)=>sel.append(el("option",p.title,{value:String(i)})));sel.value=String(preset);sel.addEventListener("change",()=>{preset=Number(sel.value);configText=JSON.stringify(presets[preset],null,2);render()});root.append(sel);
   const area=el("textarea",null,{value:configText,rows:12,className:"show-config"});area.setAttribute("aria-label","Cấu hình hội thi JSON");area.addEventListener("input",()=>configText=area.value);root.append(area);
   root.append(btn("Bắt đầu hội thi giả lập",()=>attempt(()=>{const config=H.normalize(JSON.parse(configText));startAt=now();state=H.init(config,startAt);boardTeam=config.teams[0].id;render();report("Đã tạo phiên hội thi.")}),false,"primary"));return;
  }
  const r=H.round(state),q=H.question(state);
  const top=el("div",null,{className:"nav"});top.append(btn("Mở cửa sổ trình chiếu",()=>attempt(openAudience)),btn("Xuất kết quả và nhật ký JSON",exportJSON),btn("Tạo hội thi mới",()=>{if(!window.confirm("Hội thi hiện tại sẽ mất nếu chưa xuất. Tiếp tục?"))return;state=null;if(audience&&!audience.closed)audience.close();audience=null;render()}));root.append(top);
  const panel=el("section",null,{className:"question"});panel.append(el("h3",r.name+" · "+modes[r.mode]),el("p",phases[state.phase],{className:"scoreline"}));const actions=el("div",null,{className:"nav"});
  if(state.phase==="ready"){
   if(r.mode==="board"){const sel=el("select");for(const t of H.active(state))sel.append(el("option",t.name,{value:t.id}));sel.value=boardTeam;if(!sel.value)sel.value=H.active(state)[0].id;boardTeam=sel.value;sel.addEventListener("change",()=>boardTeam=sel.value);panel.append(el("p","Chọn đội rồi chọn ô câu hỏi."),sel);for(const item of H.remaining(state))actions.append(btn(item.category+" · "+item.points+" điểm",()=>event("open",{questionId:item.id,teamId:boardTeam})))}
   else actions.append(btn("Mở câu tiếp theo",()=>event("open"),false,"primary"));
  }
  if(state.phase==="live")actions.append(btn("Tạm dừng",()=>event("pause")));
  if(state.phase==="paused")actions.append(btn("Tiếp tục đồng hồ",()=>event("resume")));
  if(["live","paused","time_up"].includes(state.phase)){
   panel.append(el("p","Đáp án riêng người điều hành: "+q.answer,{className:"show-host-answer"}));
   if(r.mode==="buzzer"&&state.phase==="live"&&!state.lockedTeam){
    panel.append(el("p","Bấm nút hoặc phím 1–9 để ghi nhận đội giành quyền (trên máy điều hành).",{className:"muted"}));
    const buzz=el("div",null,{className:"nav"});state.teams.forEach((t,i)=>buzz.append(btn((i<9?(i+1)+". ":"")+t.name,()=>event("buzz",{teamId:t.id}),!t.active||state.attempted.includes(t.id))));panel.append(buzz);
   }
   const eligible=r.mode==="buzzer"?H.active(state).filter(t=>t.id===state.lockedTeam):r.mode==="board"?H.active(state).filter(t=>t.id===state.selection):H.active(state);
   for(const t of eligible){const row=el("div",null,{className:"show-judge"}),done=Object.prototype.hasOwnProperty.call(state.verdicts,t.id);row.append(el("strong",t.name+(done?" · "+state.verdicts[t.id]:"")));for(const [v,l] of [["correct","Đúng"],["wrong","Sai"],["pass","Bỏ qua"]])row.append(btn(l,()=>event("judge",{teamId:t.id,verdict:v}),done));panel.append(row)}
   actions.append(btn("Chốt câu và công bố đáp án",()=>{if(window.confirm("Chốt câu? Đội chưa được chấm sẽ tính bỏ qua theo thể lệ."))event("reveal")},false,"primary"));
  }
  if(state.phase==="revealed")actions.append(btn("Tiếp tục",()=>event("advance"),false,"primary"));
  if(state.phase==="round_end")actions.append(btn("Sang vòng tiếp theo",()=>event("next_round"),false,"primary"));
  if(state.phase==="finished")panel.append(el("p","Đã kết thúc; đồng hạng được giữ nguyên. Chưa tự động xử lý câu hỏi phụ."));
  panel.append(actions);root.append(panel,el("section",null,{id:"show-preview",className:"show-stage"}));const log=el("details");log.append(el("summary","Nhật ký "+state.events.length+" sự kiện"),el("pre",JSON.stringify(state.events.slice(-100),null,2)));root.append(log);refresh();
 }
 function open(){window.ExamBuilderUI.hide();window.VisualUI.pauseAll();app.hidden=true;studio.hidden=true;root.hidden=false;showing=true;render();if(!timer)timer=setInterval(tick,250)}
 document.getElementById("nav-show").onclick=open;
 document.addEventListener("keydown",e=>{if(!showing||!state||state.phase!=="live"||H.round(state).mode!=="buzzer"||state.lockedTeam||e.repeat||e.ctrlKey||e.altKey||e.metaKey||e.shiftKey||["INPUT","TEXTAREA","SELECT","BUTTON"].includes(e.target?.tagName)||! /^[1-9]$/.test(e.key))return;const t=state.teams[Number(e.key)-1];if(t?.active&&!state.attempted.includes(t.id)){e.preventDefault();event("buzz",{teamId:t.id})}});
 window.ExamShowUI={hide};
})(".show-stage{background:#172e28;color:#f7f3e5;border-radius:12px;padding:clamp(14px,3vw,40px);text-align:center;font-family:system-ui,sans-serif;min-height:280px}.show-stage h1{font-size:clamp(24px,4vw,52px)}.show-stage h2{font-size:clamp(18px,2.5vw,32px)}.show-kicker{color:#e4cd8f;letter-spacing:.06em}.show-scores,.show-board{display:grid;grid-template-columns:repeat(auto-fit,minmax(100px,1fr));gap:10px}.show-score,.show-board div{display:grid;gap:5px;background:#28473b;border:1px solid #708372;border-radius:8px;padding:12px}.show-score strong{color:#f0d487;font-size:clamp(24px,4vw,48px)}.show-score.eliminated,.show-board .used{opacity:.45}.show-clock{font-size:clamp(32px,6vw,72px);color:#f0d487;font-weight:800;font-variant-numeric:tabular-nums}.show-prompt{font-size:clamp(20px,3vw,40px);font-weight:650;margin:20px 0;white-space:pre-wrap}.show-answer{background:#416b48;color:white;padding:14px;border-radius:8px;font-size:clamp(18px,2.4vw,32px)}.show-lock{color:#f0d487;font-weight:700}");
