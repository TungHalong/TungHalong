(function builderUI(){
 const B=window.ExamBuilder,S=window.ExamStudio,E=window.ExamEngine,root=document.getElementById("builder"),app=document.getElementById("app"),studio=document.getElementById("studio"),notice=document.getElementById("studio-notice");
 let source="studio",packet=null,draft={title:"Đề luyện tập nghiệp vụ giả lập",durationMinutes:30,formCount:2,reuse:"allow",shuffleOptions:false,rows:[{id:"R1",count:5,points:2,category:"*",topic:"*",difficulty:"*",competency:"*",type:"*"}]},seed=20261208,nextRow=2,sample=null;
 const el=(t,s,props={})=>{const n=document.createElement(t);if(s!==null&&s!==undefined)n.textContent=s;Object.assign(n,props);return n};
 const btn=(s,fn,cls="")=>{const n=el("button",s,{type:"button",className:cls});n.addEventListener("click",fn);return n};
 const report=(s,err=false)=>{notice.textContent=s;notice.className=err?"studio-error":"studio-ok"};
 const attempt=fn=>{try{fn()}catch(e){report(e.message,true)}};
 function state(){if(source==="studio")return window.ExamStudioUI.snapshot();if(!sample)sample=B.sampleState([...window.DEMO_BANK,...window.VISUAL_DEMOS,...window.SCENARIO_DEMOS],S);return sample}
 const label={category:"Chuyên ngành",topic:"Chủ đề",difficulty:"Độ khó",competency:"Năng lực",type:"Dạng câu"};
 const values={easy:"Dễ",medium:"Trung bình",hard:"Khó",recall:"Nhận biết",understand:"Thông hiểu",apply:"Vận dụng"};
 function field(parent,name,val,change,options=null,type="text"){const lab=el("label",null,{className:"studio-field"});lab.append(el("span",name));let control;
  if(options){control=el("select");for(const [v,t] of options)control.append(el("option",t,{value:v}));control.value=String(val);control.addEventListener("change",()=>change(control.value))}
  else{control=el("input",null,{type,value:String(val)});control.addEventListener("input",()=>change(type==="number"?control.valueAsNumber:control.value))}
  lab.append(control);parent.append(lab);return control;
 }
 function download(){const text=JSON.stringify(packet,null,2),u=URL.createObjectURL(new Blob([text],{type:"application/json"}));el("a",null,{href:u,download:"army-exam-locked-demo-"+packet.checksum+".json"}).click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
 function hide(){root.hidden=true}
 function open(){window.ExamShowUI.hide();window.VisualUI.pauseAll();app.hidden=true;studio.hidden=true;root.hidden=false;render()}
 function render(){
  root.replaceChildren();root.append(el("h2","EXAM BUILDER – Thiết kế ma trận và sinh đề"),el("p","Chỉ sử dụng câu đã duyệt thử từ Studio hoặc bộ mẫu giả lập riêng. Mã đối chiếu không phải chữ ký số.",{className:"muted"}));
  let pool=[];try{pool=B.eligible(state(),S,E)}catch(e){root.append(el("p",e.message,{className:"studio-error"}))}
  const panel=el("section",null,{className:"question"});field(panel,"Nguồn câu hỏi",source,v=>{source=v;render()},[["studio","Ngân hàng Studio đã duyệt thử"],["sample","20 câu mẫu (duyệt mô phỏng riêng)"]]);panel.append(el("p",pool.length+" câu đủ điều kiện",{className:"scoreline"}));
  field(panel,"Tên đề",draft.title,v=>draft.title=v);const settings=el("div",null,{className:"builder-grid"});
  field(settings,"Số mã đề",draft.formCount,v=>draft.formCount=v,null,"number");field(settings,"Thời gian (phút)",draft.durationMinutes,v=>draft.durationMinutes=v,null,"number");field(settings,"Seed tái lập",seed,v=>seed=v,null,"number");
  field(settings,"Trùng câu giữa mã đề",draft.reuse,v=>draft.reuse=v,[["allow","Cho phép (không trùng trong cùng mã)"],["disjoint","Không trùng giữa tất cả mã"]]);
  field(settings,"Đảo phương án",draft.shuffleOptions?"yes":"no",v=>draft.shuffleOptions=v==="yes",[["no","Không"],["yes","Có, chỉ dạng tương thích"]]);panel.append(settings);
  panel.append(el("h3","Ma trận đề"));
  for(const row of draft.rows){
   const box=el("div",null,{className:"builder-row"});box.append(el("strong","Ô "+row.id));const grid=el("div",null,{className:"builder-grid"});
   const countInfo=el("p",null,{className:"muted"});const update=()=>{countInfo.textContent="Có "+pool.filter(s=>B.matches(s,row)).length+" câu khớp bộ lọc (chưa xét chồng lấn)."};
   for(const k of B.keys){
    const all=k==="difficulty"?["easy","medium","hard"]:k==="competency"?["recall","understand","apply"]:k==="type"?E.types:pool.map(s=>s.entry[k]);
    const list=[...new Set(all.filter(v=>v!=="*"))].sort();if(row[k]!=="*"&&!list.includes(row[k]))list.push(row[k]);
    field(grid,label[k],row[k],v=>{row[k]=v;update()},[["*","Tất cả"],...list.map(v=>[v,values[v]??v])]);
   }
   field(grid,"Số câu",row.count,v=>row.count=v,null,"number");field(grid,"Điểm/câu",row.points,v=>row.points=v,null,"number");box.append(grid,countInfo);update();
   if(draft.rows.length>1)box.append(btn("Xóa ô",()=>{draft.rows=draft.rows.filter(r=>r.id!==row.id);render()}));panel.append(box);
  }
  const actions=el("div",null,{className:"nav"});
  actions.append(btn("Thêm ô ma trận",()=>{if(draft.rows.length>=25){report("Tối đa 25 ô.",true);return}draft.rows.push({id:"R"+nextRow++,count:1,points:2,category:"*",topic:"*",difficulty:"*",competency:"*",type:"*"});render()}),btn("Kiểm tra và khóa gói đề",()=>attempt(()=>{if(packet&&!window.confirm("Tạo gói đề mới? Hãy xuất gói hiện tại trước nếu cần."))return;packet=B.build(state(),draft,seed,S,E);render();report("Đã khóa "+packet.forms.length+" mã đề. Mã đối chiếu: "+packet.checksum)}),"primary"));panel.append(actions);
  root.append(panel);
  const imported=el("section",null,{className:"question"});imported.append(el("h3","Nạp lại gói đề đã xuất"));const file=el("input",null,{type:"file",accept:".json"});file.addEventListener("change",async()=>{try{const f=file.files[0];if(!f)return;if(f.size>24e6)throw Error("Tệp quá lớn.");const next=B.verify(JSON.parse(await f.text()),S,E);if(packet&&!window.confirm("Thay gói hiện tại bằng gói đã kiểm tra?"))return;packet=next;render();report("Đã kiểm tra và nạp gói. Chỉ dùng luyện tập giả lập.")}catch(e){report(e.message,true)}});imported.append(file);root.append(imported);
  if(!packet)return;
  const result=el("section",null,{className:"question"});result.append(el("h3","Gói đề đã khóa: "+packet.blueprint.title),el("p",packet.forms.length+" mã · "+packet.blueprint.count+" câu/mã · "+packet.blueprint.maxPoints+" điểm · "+packet.blueprint.durationMinutes+" phút · "+packet.bank.length+" câu duy nhất",{className:"scoreline"}),el("p","Seed "+packet.seed+" · Mã đối chiếu "+packet.checksum+" · Gói chứa đáp án, chỉ dành người biên soạn.",{className:"muted"}),btn("Xuất gói đề JSON",download,"primary"));
  const table=el("table",null,{className:"builder-table"}),head=el("tr");for(const c of ["Ô","Số câu/mã","Điểm/mã"])head.append(el("th",c));table.append(head);for(const r of packet.blueprint.rows){const tr=el("tr");for(const c of [r.id,r.count,r.count*r.points])tr.append(el("td",String(c)));table.append(tr)}result.append(table);
  const overlap=B.overlaps(packet);if(overlap.length)result.append(el("p","Trùng câu giữa các mã: "+overlap.map(o=>o.a+"/"+o.b+" = "+o.shared+"/"+o.total).join(" · "),{className:"muted"}));
  result.append(el("p","Độ khó thực tế: "+B.distribution(packet).map(d=>d.id+" (dễ "+d.difficulty.easy+", TB "+d.difficulty.medium+", khó "+d.difficulty.hard+")").join(" · "),{className:"muted"}));
  const buttons=el("div",null,{className:"nav"});
  for(const f of packet.forms)buttons.append(btn("Luyện tập "+f.id,()=>attempt(()=>{const m=B.materialize(packet,f.id,S,E);window.ExamShowUI.hide();studio.hidden=true;hide();app.hidden=false;window.startPractice(m.questions,{durationMinutes:m.durationMinutes,formId:m.formId,packageChecksum:m.packageChecksum});report("Đã mở "+f.id+" — bài thi thử có đồng hồ cục bộ.")})));
  result.append(buttons);root.append(result);
 }
 document.getElementById("nav-builder").onclick=open;window.ExamBuilderUI={hide};
})();
