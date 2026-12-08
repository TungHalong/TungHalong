(function studioUI(){
 const S=window.ExamStudio,E=window.ExamEngine,root=document.getElementById("studio"),app=document.getElementById("app"),notice=document.getElementById("studio-notice");
 let state=S.blank(),editing=null,preview=null,storageError="",saveLabel="";
 const key="army-exam-demo-studio-v1";
 const now=()=>new Date().toISOString();
 try{const raw=localStorage.getItem(key);if(raw)state=S.restore(JSON.parse(raw));saveLabel="Kho cục bộ đã nạp."}catch(e){storageError="Không đọc được kho cục bộ; dùng kho tạm. Hãy xuất gói JSON để sao lưu."}
 const el=(tag,t,attrs={})=>{const x=document.createElement(tag);if(t!==null&&t!==undefined)x.textContent=t;Object.assign(x,attrs);return x};
 const btn=(t,f,cls="")=>{const x=el("button",t,{type:"button",className:cls});x.addEventListener("click",f);return x};
 const message=(t,err=false)=>{notice.textContent=t;notice.className=err?"studio-error":"studio-ok"};
 function save(next){
   state=next;
   try{localStorage.setItem(key,JSON.stringify(state));saveLabel="Đã lưu cục bộ.";storageError=""}catch(e){storageError="Trình duyệt không cho lưu hoặc đã đầy; xuất gói JSON trước khi đóng.";saveLabel="Chỉ lưu trong phiên."}
 }
 function exec(fn){try{fn()}catch(e){message(e.message,true)}}
 function download(name,content,type="application/json"){const blob=new Blob([content],{type});const u=URL.createObjectURL(blob);const a=el("a",null,{href:u,download:name});a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
 const asJSON=v=>JSON.stringify(v,null,2);
 const phases={draft:"Nháp",review:"Chờ duyệt",approved_demo:"Đã duyệt thử",retired:"Ngừng sử dụng"};
 const labels={single:"Một đáp án",multi:"Nhiều đáp án",tf:"Đúng/sai",text:"Trả lời ngắn",match:"Ghép nối",order:"Sắp xếp",number:"Tính toán",group:"Phân nhóm",sjt:"Phán đoán",hotspot:"Vùng văn bản",image_point:"Bấm tọa độ ảnh",audio_choice:"Nghe âm thanh",video_choice:"Xem video",video_checkpoint:"Video dừng hỏi",scenario_branch:"Tình huống phân nhánh",form_fill:"Hoàn thiện biểu mẫu",dossier_audit:"Rà soát hồ sơ"};
 const difficulties={easy:"Dễ",medium:"Trung bình",hard:"Khó"},competencies={recall:"Nhận biết",understand:"Thông hiểu",apply:"Vận dụng"};
 window.ExamStudioUI={snapshot:()=>JSON.parse(JSON.stringify(state))};
 function practice(bank){if(!bank.length)throw Error("Chưa có câu hỏi được duyệt thử.");if(!bank.every(E.validate))throw Error("Có câu hỏi không tương thích bộ máy thi.");window.ExamBuilderUI.hide();window.ExamShowUI.hide();window.startPractice(bank);root.hidden=true;app.hidden=false;notice.textContent="";}
 function openStudio(){window.ExamBuilderUI.hide();window.ExamShowUI.hide();window.VisualUI.pauseAll();app.hidden=true;root.hidden=false;render()}
 document.getElementById("nav-studio").onclick=openStudio;
 document.getElementById("nav-demo").onclick=()=>exec(()=>practice(window.DEMO_BANK));
 document.getElementById("nav-visual").onclick=()=>exec(()=>practice([...window.DEMO_BANK,...window.VISUAL_DEMOS]));
 document.getElementById("nav-scenario").onclick=()=>exec(()=>practice([...window.DEMO_BANK,...window.VISUAL_DEMOS,...window.SCENARIO_DEMOS]));
 function field(parent,name,value,{area=false,options=null,disabled=false}={}){
   const wrap=el("label",null,{className:"studio-field"});wrap.append(el("span",name));let input;
   if(options){input=el("select");for(const [v,label] of Object.entries(options))input.append(el("option",label,{value:v}));input.value=value??Object.keys(options)[0]}
   else {input=el(area?"textarea":"input",null,{value:value??""});if(area)input.rows=4;else input.type="text"}
   input.disabled=disabled;wrap.append(input);parent.append(wrap);return input;
 }
 function form(container){
   const rec=editing&&S.find(state,editing.id);const old=rec?S.last(rec).entry:null;
   const q=old?.question??{id:"",type:"single",prompt:"",maxPoints:10,explanation:"",options:[{id:"a",label:"Phương án A"},{id:"b",label:"Phương án B"}],answer:"a"};
   const box=el("section",null,{className:"question"});box.append(el("h2",rec?"Sửa phiên bản "+rec.id:"Biên soạn câu hỏi"),el("p","Chỉ nhập dữ liệu giả lập hoặc thông tin nguồn công khai. Không nhập dữ liệu cá nhân, tài liệu nội bộ.",{className:"muted"}));
   const id=field(box,"Mã câu hỏi",q.id,{disabled:!!rec}),type=field(box,"Dạng câu",q.type,{options:labels}),prompt=field(box,"Nội dung",q.prompt,{area:true}),points=field(box,"Điểm tối đa",String(q.maxPoints)),explanation=field(box,"Giải thích đáp án",q.explanation,{area:true});
   const category=field(box,"Chuyên ngành",old?.category??"Văn thư – hành chính"),topic=field(box,"Chủ đề",old?.topic??"Kiến thức giả lập"),difficulty=field(box,"Độ khó",old?.difficulty??"easy",{options:difficulties}),competency=field(box,"Năng lực",old?.competency??"understand",{options:competencies});
   const kind=field(box,"Loại nguồn",old?.source.kind??"synthetic",{options:{synthetic:"Tự biên soạn – giả lập",public_reference:"Nguồn công khai chưa xác minh (khóa duyệt)"}}),title=field(box,"Tên nguồn",old?.source.title??"Ví dụ tự biên soạn"),locator=field(box,"Vị trí nguồn / HTTPS",old?.source.locator??"");
   const optionArea=field(box,"Danh sách phương án (JSON)",asJSON(q.options??[]),{area:true}),itemArea=field(box,"Danh sách mục ghép/phân nhóm (JSON)",asJSON(q.items??[]),{area:true}),answerArea=field(box,"Đáp án (JSON)",asJSON(q.answer),{area:true}),tolerance=field(box,"Sai số cho phép (dạng số)",String(q.tolerance??0)),scoring=field(box,"Cách chấm nhiều đáp án",q.scoring??"all",{options:{all:"Đúng toàn bộ",partial:"Điểm từng phần, có trừ sai"}});
   const mediaData=field(box,"Tư liệu nhúng data URL (chỉ ảnh/âm thanh/video cục bộ)",q.media?.data??"",{area:true}),mediaAlt=field(box,"Mô tả tư liệu",q.media?.alt??""),checkpoint=field(box,"Mốc dừng video (giây)",String(q.checkpoint??1));
   const mediaFile=el("input",null,{type:"file",accept:"image/png,image/jpeg,image/webp,audio/wav,audio/mpeg,audio/ogg,video/webm,video/mp4"});
   mediaFile.addEventListener("change",()=>{const f=mediaFile.files[0];if(!f)return;const kind=window.ExamVisual.kinds[type.value];if(!kind||!window.ExamVisual.mimes[kind].includes(f.type)||f.size>440000){message("Chọn đúng dạng câu và tệp tương thích dưới 440 KB.",true);return}const reader=new FileReader();reader.onerror=()=>message("Không đọc được tệp.",true);reader.onload=()=>exec(()=>{const normalized=window.ExamVisual.media({kind,alt:mediaAlt.value.trim()||"Tư liệu giả lập",data:reader.result},kind);mediaData.value=normalized.data;if(!mediaAlt.value.trim())mediaAlt.value=normalized.alt;message("Đã nhúng tư liệu vào bản nháp. Chưa lưu.")});reader.readAsDataURL(f)});box.append(mediaFile,el("p","Dạng bấm ảnh: đáp án JSON là danh sách {x,y,w,h}, tọa độ tỷ lệ 0–1. Video dừng: mốc phải nằm trong thời lượng. Câu đa phương tiện chỉ nhập qua JSON.",{className:"muted"}));
   const definitionArea=field(box,"Cấu trúc tình huống / biểu mẫu / bảng rà soát (JSON)",asJSON(q.definition??{}),{area:true});
   box.append(el("p","Câu thực hành V0.4: nạp cấu trúc mẫu theo dạng, sửa nội dung và trọng số trong JSON. answer phải null; chỉ dùng dữ liệu giả lập.",{className:"muted"}));
   const samples={single:{options:[{id:"a",label:"A"},{id:"b",label:"B"}],answer:"a"},multi:{options:[{id:"a",label:"A"},{id:"b",label:"B"},{id:"c",label:"C"}],answer:["a","b"]},tf:{options:[{id:"true",label:"Đúng"},{id:"false",label:"Sai"}],answer:"true"},text:{answer:["đáp án"]},number:{answer:10,tolerance:0},order:{options:[{id:"a",label:"Bước A"},{id:"b",label:"Bước B"}],answer:["a","b"]},match:{options:[{id:"a",label:"Nhóm A"},{id:"b",label:"Nhóm B"}],items:[{id:"i1",label:"Mục 1"},{id:"i2",label:"Mục 2"}],answer:{i1:"a",i2:"b"}},group:{options:[{id:"a",label:"Nhóm A"},{id:"b",label:"Nhóm B"}],items:[{id:"i1",label:"Mục 1"}],answer:{i1:"a"}},sjt:{options:[{id:"a",label:"Phương án A"},{id:"b",label:"Phương án B"}],answer:{best:"a",worst:"b"}},hotspot:{options:[{id:"a",label:"Vùng A"},{id:"b",label:"Vùng B"}],answer:["a"]}};
   box.append(btn("Nạp cấu trúc mẫu cho dạng đã chọn",()=>{const sample=samples[type.value]??window.VISUAL_DEMOS.find(v=>v.type===type.value)??window.SCENARIO_DEMOS.find(v=>v.type===type.value);definitionArea.value=asJSON(sample.definition??{});optionArea.value=asJSON(sample.options??[]);itemArea.value=asJSON(sample.items??[]);answerArea.value=asJSON(sample.answer);tolerance.value=String(sample.tolerance??0);mediaData.value=sample.media?.data??"";mediaAlt.value=sample.media?.alt??"";checkpoint.value=String(sample.checkpoint??1)}));
   const actions=el("div",null,{className:"nav"});
   actions.append(btn(rec?"Lưu phiên bản mới":"Tạo bản nháp",()=>exec(()=>{
     const t=type.value,newQ={id:id.value.trim(),type:t,prompt:prompt.value,maxPoints:points.value.trim()?Number(points.value):NaN,explanation:explanation.value,answer:JSON.parse(answerArea.value)};
     if(!["text","number","image_point",...window.ExamScenario.types].includes(t))newQ.options=JSON.parse(optionArea.value);
     if(window.ExamScenario.types.includes(t)){newQ.answer=null;newQ.definition=JSON.parse(definitionArea.value);}
     if(window.ExamVisual.types.includes(t)){newQ.media={kind:window.ExamVisual.kinds[t],alt:mediaAlt.value,data:mediaData.value};if(t==="video_checkpoint")newQ.checkpoint=checkpoint.value.trim()?Number(checkpoint.value):NaN;}
     if(["match","group"].includes(t))newQ.items=JSON.parse(itemArea.value);
     if(t==="number")newQ.tolerance=tolerance.value.trim()?Number(tolerance.value):NaN;
     if(["multi","hotspot"].includes(t))newQ.scoring=scoring.value;
     const e={question:newQ,category:category.value,topic:topic.value,difficulty:difficulty.value,competency:competency.value,source:{kind:kind.value,title:title.value,locator:locator.value}};
     const normalized=S.entry(e);if(!E.validate(normalized.question))throw Error("Không tương thích bộ máy thi.");
     save(S.apply(state,newQ.id,rec?editing.event:"create",e,now()));editing=null;render();message("Đã lưu bản nháp. Cần chuyển chờ duyệt rồi duyệt thử.");
   }),"primary"),btn("Đóng trình biên soạn",()=>{editing=null;render()}));box.append(actions);container.append(box);
 }
 function importPanel(container){
   const box=el("section",null,{className:"question"});box.append(el("h2","Nhập ngân hàng câu hỏi"));
   const type=field(box,"Định dạng",preview?.format??"json",{options:{json:"Gói JSON",tsv:"Bảng TSV (phân tách tab)"}});const content=field(box,"Dán nội dung hoặc chọn tệp",preview?.text??"",{area:true});
   const input=el("input",null,{type:"file",accept:".json,.tsv,.txt"});input.addEventListener("change",async()=>{try{const f=input.files[0];if(!f)return;if(f.size>2e6)throw Error("Tệp quá lớn.");content.value=await f.text();type.value=f.name.toLowerCase().endsWith(".tsv")?"tsv":"json";preview=null;message("Đã đọc tệp, hãy kiểm tra trước khi nhập.")}catch(e){message(e.message,true)}});box.append(input);
   const actions=el("div",null,{className:"nav"});
   actions.append(btn("Kiểm tra trước khi nhập",()=>exec(()=>{const entries=type.value==="json"?S.importJSON(content.value):S.importTSV(content.value);if(!entries.every(e=>E.validate(e.question)))throw Error("Câu hỏi không tương thích.");S.importEntries(state,entries,now());preview={format:type.value,text:content.value,entries};render();message("Kiểm tra hợp lệ: "+entries.length+" câu, chưa ghi vào kho.")})),btn("Xác nhận nhập bản nháp",()=>exec(()=>{if(!preview||preview.format!==type.value||preview.text!==content.value)throw Error("Cần kiểm tra lại nội dung trước khi nhập.");save(S.importEntries(state,preview.entries,now()));const n=preview.entries.length;preview=null;render();message("Đã nhập "+n+" câu vào trạng thái nháp.")}),"primary"),btn("Tải mẫu JSON",()=>{const e=seedEntries()[0];download("army-exam-template.json",asJSON({schemaVersion:1,kind:"army-exam-demo-bank",entries:[e]}))}),btn("Tải mẫu TSV",()=>{const e=seedEntries()[0],q=e.question,r={id:q.id,type:q.type,prompt:q.prompt,options:JSON.stringify(q.options),answer:JSON.stringify(q.answer),explanation:q.explanation,category:e.category,topic:e.topic,difficulty:e.difficulty,competency:e.competency,source_kind:e.source.kind,source_title:e.source.title,source_locator:e.source.locator,maxPoints:String(q.maxPoints),items:"",tolerance:"",scoring:""};download("army-exam-template.tsv",S.headers.join("\t")+"\n"+S.headers.map(k=>r[k]).join("\t"),"text/tab-separated-values")}));
   box.append(actions);
   if(preview)box.append(el("p",preview.entries.length+" câu hợp lệ; tất cả sẽ nhập ở trạng thái nháp.",{className:"studio-ok"}));
   container.append(box);
 }
 function seedEntries(){return window.DEMO_BANK.map(q=>({question:q,category:"Hành chính – chuyển đổi số",topic:"Bài luyện tập giả lập",difficulty:"easy",competency:"understand",source:{kind:"synthetic",title:"Ví dụ ARMY EXAM V0.1",locator:"DEMO"}}))}
 function render(){
   root.replaceChildren();
   const counts=Object.fromEntries(S.states.map(s=>[s,state.records.filter(r=>S.last(r).phase===s).length]));
   root.append(el("h2","EXAM STUDIO – Ngân hàng câu hỏi"),el("p",`${state.records.length} câu · Nháp ${counts.draft} · Chờ duyệt ${counts.review} · Duyệt thử ${counts.approved_demo} · Ngừng ${counts.retired}`,{className:"scoreline"}),el("p",storageError||saveLabel,{className:storageError?"studio-error":"muted"}));
   const controls=el("div",null,{className:"nav"});
   controls.append(btn("Tạo câu mới",()=>{editing={event:"create"};render()},"primary"),btn("Nạp 10 câu mẫu V0.1",()=>exec(()=>{save(S.importEntries(state,seedEntries(),now()));render();message("Đã nạp 10 câu mẫu dưới dạng nháp.")})),btn("Nạp 4 câu đa phương tiện V0.3",()=>exec(()=>{const entries=window.VISUAL_DEMOS.map(q=>({question:q,category:"Hành chính – chuyển đổi số",topic:"Tư liệu giả lập",difficulty:"easy",competency:"understand",source:{kind:"synthetic",title:"Tư liệu ARMY EXAM V0.3 tự tạo",locator:"DEMO-V03"}}));save(S.importEntries(state,entries,now()));render();message("Đã nhập 4 câu đa phương tiện dưới dạng nháp.")})),btn("Nạp 6 câu nghiệp vụ V0.4",()=>exec(()=>{const entries=window.SCENARIO_DEMOS.map(q=>({question:q,category:"Hành chính quốc phòng – dữ liệu giả lập",topic:"Thực hành nghiệp vụ",difficulty:"medium",competency:"apply",source:{kind:"synthetic",title:"Tình huống ARMY EXAM V0.4 tự biên soạn",locator:"DEMO-V04"}}));save(S.importEntries(state,entries,now()));render();message("Đã nhập 6 câu thực hành dưới dạng nháp.")})),btn("Luyện tập câu đã duyệt",()=>exec(()=>practice(S.approved(state)))),btn("Xuất gói JSON (không gồm lịch sử)",()=>download("army-exam-demo-bank.json",asJSON(S.packet(state)))),btn("Xuất lịch sử kho (JSON)",()=>download("army-exam-demo-history.json",asJSON(state))));root.append(controls);
   if(editing)form(root);
   const filters=el("div",null,{className:"studio-filters"});const search=el("input",null,{placeholder:"Tìm mã, nội dung, chuyên ngành"}),filter=el("select");
   filter.append(el("option","Tất cả trạng thái",{value:"all"}));for(const [k,v] of Object.entries(phases))filter.append(el("option",v,{value:k}));filters.append(search,filter);root.append(filters);
   const list=el("div");root.append(list);
   function rows(){
    list.replaceChildren();const term=search.value.normalize("NFC").toLocaleLowerCase("vi");
    for(const r of state.records){const h=S.last(r),e=h.entry,q=e.question;
      if(filter.value!=="all"&&filter.value!==h.phase)continue;if(![q.id,q.prompt,e.category,e.topic].join(" ").normalize("NFC").toLocaleLowerCase("vi").includes(term))continue;
      const card=el("article",null,{className:"review"});card.append(el("h3",q.id+" · "+labels[q.type]+" · v"+h.version+" · "+phases[h.phase]),el("p",q.prompt),el("p",e.category+" / "+e.topic+" · "+e.source.title+" · "+e.source.verification,{className:"muted"}));
      const actions=el("div",null,{className:"nav"});const trans=(name,event)=>btn(name,()=>exec(()=>{save(S.apply(state,r.id,event,null,now()));render();message("Đã cập nhật "+r.id+".")}));
      if(h.phase==="draft")actions.append(btn("Sửa",()=>{editing={id:r.id,event:"edit"};render()}),trans("Chuyển chờ duyệt","submit"));
      if(h.phase==="review"){const approve=trans("Duyệt thử","approve");approve.disabled=e.source.kind!=="synthetic";actions.append(trans("Trả lại","return"),approve)}
      if(h.phase==="approved_demo")actions.append(btn("Tạo bản sửa",()=>{editing={id:r.id,event:"revise"};render()}),trans("Ngừng sử dụng","retire"));
      const details=el("details");details.append(el("summary","Lịch sử "+r.history.length+" phiên bản/sự kiện"),el("pre",asJSON(r.history.map(v=>({version:v.version,event:v.event,phase:v.phase,at:v.at,entry:v.entry})))));card.append(actions,details);list.append(card);
    }
    if(!list.children.length)list.append(el("p","Không có câu hỏi phù hợp.",{className:"muted"}));
   }
   search.addEventListener("input",rows);filter.addEventListener("change",rows);rows();importPanel(root);
 }
 if(!E||!S)throw Error("Thiếu bộ máy.");
})();
