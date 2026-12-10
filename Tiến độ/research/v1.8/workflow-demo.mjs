/* Synthetic administrative workflow only; no authentication or real data. */
export function makeDemo(){
 const cp=v=>JSON.parse(JSON.stringify(v));
 const text=v=>typeof v==="string"&&v.trim().length>0&&v.length<=500;
 const code=v=>typeof v==="string"&&/^DEMO-[A-Z0-9-]{1,80}$/.test(v);
 const date=v=>typeof v==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(v)&&Number.isFinite(Date.parse(v))&&new Date(v).toISOString().slice(0,10)===v;
 const kinds=["baseline","ad_hoc","additional","carryover"];
 const sources=[
  {id:"DEMO-DUTY",kind:"duty",label:"Danh mục công việc hành chính"},
  {id:"DEMO-RES",kind:"resolution",label:"Mục tiêu công tác mẫu"},
  {id:"DEMO-YEAR",kind:"annual_plan",label:"Kế hoạch năm mẫu"},
  {id:"DEMO-MONTH",kind:"monthly_plan",label:"Kế hoạch tháng mẫu"},
  {id:"DEMO-WEEK",kind:"weekly_plan",label:"Lịch tuần mẫu"},
  {id:"DEMO-ORDER",kind:"assignment",label:"Phiếu giao việc mẫu"}
 ];
 const catalog=[
  {id:"DEMO-CAT-1",title:"Rà soát danh mục hồ sơ",output:"Bảng đối chiếu hồ sơ",sourceIds:["DEMO-DUTY","DEMO-MONTH","DEMO-WEEK"]},
  {id:"DEMO-CAT-2",title:"Tổng hợp báo cáo tháng",output:"Báo cáo tổng hợp",sourceIds:["DEMO-RES","DEMO-YEAR","DEMO-MONTH"]},
  {id:"DEMO-CAT-3",title:"Rà soát hồ sơ thường niên",output:"Danh mục hồ sơ năm",sourceIds:["DEMO-DUTY","DEMO-YEAR"],recurrence:{templateId:"DEMO-ANNUAL-1",occurrence:"2027"}},
  {id:"DEMO-CAT-4",title:"Bổ sung tài liệu hành chính",output:"Danh mục tài liệu bổ sung",sourceIds:["DEMO-ORDER"],kind:"ad_hoc"}
 ];
 const actors=["DEMO-CLERK","DEMO-REVIEWER","DEMO-OWNER"];
 function initial(){return {schema:1,synthetic:true,scope:"administrative_demo",period:"2027-01",revision:0,closed:false,catalogVersion:"DEMO-V1",tasks:[],events:[],receipts:[]}}
 const fold=s=>s.normalize("NFD").replace(/\p{M}/gu,"").toLowerCase().replaceAll("đ","d");
 function suggest(query){
  if(!text(query))return [];
  const terms=[...new Set(fold(query).match(/[a-z0-9]+/g)||[])];
  return catalog.map(c=>({c,score:terms.filter(t=>fold(c.title+" "+c.output).split(/\s+/).includes(t)).length})).filter(x=>x.score>0).sort((a,b)=>b.score-a.score||a.c.id.localeCompare(b.c.id)).map(({c,score})=>({...cp(c),score,origin:"catalog_match_only",kind:c.kind||"baseline",due:null,owner:"DEMO-OWNER",status:"draft_only",catalogVersion:"DEMO-V1"}));
 }
 function draft(id){const c=catalog.find(x=>x.id===id);if(!c)throw Error("Không có mẫu trong danh mục");return {...cp(c),definitionId:c.id,kind:c.kind||"baseline",due:null,owner:"DEMO-OWNER",status:"draft_only",catalogVersion:"DEMO-V1"}}
 function apply(state,c,actor){
  if(!state||state.synthetic!==true||state.scope!=="administrative_demo"||state.schema!==1)throw Error("Chỉ dữ liệu giả lập");
  if(!actors.includes(actor)||!c||!code(c.commandId)||!text(c.action)||!Number.isSafeInteger(c.expectedRevision))throw Error("Lệnh hoặc vai trò thử nghiệm không hợp lệ");
  const ordered=v=>Array.isArray(v)?v.map(ordered):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,ordered(v[k])])):v;
  const fingerprint=JSON.stringify(ordered({actor,command:c}));
  const previous=state.receipts.find(x=>x.id===c.commandId);
  if(previous){if(previous.fingerprint!==fingerprint)throw Error("Mã lệnh đã được dùng với nội dung khác");return {state:cp(state),replayed:true}}
  if(c.expectedRevision!==state.revision)throw Error("Phiên bản đã đổi; tải lại");
  if(state.closed)throw Error("Kỳ đã khóa");
  if(!date(c.day)||c.day.slice(0,7)!==state.period)throw Error("Ngày thao tác ngoài kỳ thử nghiệm");
  if(state.events.length&&c.day<state.events.at(-1).day)throw Error("Ngày thao tác trước sự kiện gần nhất");
  const s=cp(state),requireActor=a=>{if(actor!==a)throw Error("Vai trò mô phỏng không được phép")};
  let task=null,detail={};
  const needReason=()=>{if(!text(c.reason))throw Error("Cần lý do");return c.reason.trim()};
  const needRef=()=>{if(!code(c.ref))throw Error("Cần mã minh chứng giả lập");return c.ref};
  function needStage(...stages){if(!stages.includes(task.stage))throw Error("Trạng thái không cho phép thao tác")}
  if(c.action==="create"){
   requireActor("DEMO-CLERK");
   const d=c.draft;
   if(!d||!code(c.taskId)||s.tasks.some(t=>t.id===c.taskId))throw Error("Mã nhiệm vụ trùng hoặc sai");
   if(!text(d.title)||!text(d.output)||d.owner!=="DEMO-OWNER"||!date(d.due)||d.due.slice(0,7)!==s.period||!kinds.includes(d.kind))throw Error("Thiếu tên, sản phẩm, đầu mối, hạn hoặc loại nhiệm vụ");
   if(d.catalogVersion!==s.catalogVersion)throw Error("Phiên bản danh mục không khớp");
   if(!Array.isArray(d.sourceIds)||!d.sourceIds.length||!d.sourceIds.every(id=>sources.some(x=>x.id===id)))throw Error("Thiếu căn cứ hợp lệ");
   if(!["agency","individual"].includes(d.taskScope))throw Error("Thiếu phạm vi");
   if(d.parentId!==null&&d.parentId!==undefined){const p=s.tasks.find(t=>t.id===d.parentId);if(!p||p.taskScope!=="agency"||d.taskScope!=="individual")throw Error("Liên kết nhiệm vụ cơ quan không hợp lệ");if(fold(p.output)===fold(d.output))throw Error("Không dùng lại sản phẩm của nhiệm vụ cha")}
   if(d.definitionId&&!catalog.some(x=>x.id===d.definitionId))throw Error("Mã mẫu không tồn tại");
   if(d.recurrence){
    const r=d.recurrence;
    if(!code(r.templateId)||r.occurrence!==s.period.slice(0,4))throw Error("Kỳ thường niên không hợp lệ");
    if(s.tasks.some(t=>t.recurrence?.templateId===r.templateId&&t.recurrence?.occurrence===r.occurrence))throw Error("Nhiệm vụ thường niên đã tồn tại");
   }
   const norm=x=>fold(x.trim().replace(/\s+/g," "));
   const duplicate=s.tasks.find(t=>t.stage!=="canceled"&&norm(t.title)===norm(d.title)&&norm(t.output)===norm(d.output)&&t.due===d.due&&t.owner===d.owner);
   if(duplicate)throw Error("Có nhiệm vụ tương tự "+duplicate.id+"; rà soát và liên kết thay vì tạo lại");
   task={id:c.taskId,title:d.title.trim(),output:d.output.trim(),owner:d.owner,due:d.due,originalDue:d.due,kind:d.kind,taskScope:d.taskScope,parentId:d.parentId??null,sourceIds:[...new Set(d.sourceIds)],catalogVersion:s.catalogVersion,definitionId:d.definitionId??null,recurrence:d.recurrence?cp(d.recurrence):null,stage:"draft",submissions:[],acceptance:null,clarifications:[]};
   s.tasks.push(task);
  }else if(c.action==="close"){
   requireActor("DEMO-REVIEWER");
   if(s.tasks.some(t=>!["accepted","canceled"].includes(t.stage)))throw Error("Còn nhiệm vụ chưa kết thúc; nguyên mẫu chưa hỗ trợ chuyển tiếp khi khóa");
   detail={reference:needRef()};s.closed=true;
  }else{
   task=s.tasks.find(t=>t.id===c.taskId);if(!task)throw Error("Không tìm thấy nhiệm vụ");
   switch(c.action){
    case "register":requireActor("DEMO-CLERK");needStage("draft","returned");task.stage="registered";break;
    case "return_registration":requireActor("DEMO-REVIEWER");needStage("registered");detail={reason:needReason()};task.stage="returned";break;
    case "approve":requireActor("DEMO-REVIEWER");needStage("registered");detail={reference:needRef()};task.stage="approved";break;
    case "issue":requireActor("DEMO-REVIEWER");needStage("draft","approved");detail={reference:needRef()};task.stage="issued";break;
    case "clarify":requireActor("DEMO-OWNER");needStage("issued");detail={reason:needReason()};task.clarifications.push(detail.reason);task.stage="clarification_requested";break;
    case "reissue":requireActor("DEMO-REVIEWER");needStage("clarification_requested");detail={reason:needReason(),reference:needRef()};task.stage="issued";break;
    case "acknowledge":requireActor("DEMO-OWNER");needStage("issued");task.stage="acknowledged";break;
    case "start":requireActor("DEMO-OWNER");needStage("approved","acknowledged");task.stage="active";break;
    case "submit":requireActor("DEMO-OWNER");needStage("active","rework");detail={reference:needRef()};if(task.submissions.some(x=>x.reference===detail.reference)||s.tasks.some(t=>t.id!==task.id&&t.submissions.some(x=>x.reference===detail.reference)))throw Error("Minh chứng đã dùng");task.submissions.push({reference:detail.reference,day:c.day});task.stage="submitted";break;
    case "rework":requireActor("DEMO-REVIEWER");needStage("submitted");detail={reason:needReason()};task.stage="rework";break;
    case "accept":requireActor("DEMO-REVIEWER");needStage("submitted");detail={reference:needRef()};if(s.tasks.some(t=>t.acceptance?.reference===detail.reference))throw Error("Mã nghiệm thu đã dùng");task.acceptance={reference:detail.reference,submissionRef:task.submissions.at(-1).reference,day:c.day};task.stage="accepted";break;
    case "extend":requireActor("DEMO-REVIEWER");needStage("approved","issued","clarification_requested","acknowledged","active","rework");if(!date(c.due)||c.due.slice(0,7)!==s.period||c.due<task.due)throw Error("Hạn mới không hợp lệ");detail={reason:needReason(),reference:needRef(),before:task.due,after:c.due};task.due=c.due;break;
    case "cancel":requireActor("DEMO-REVIEWER");needStage("draft","registered","returned","approved","issued","clarification_requested","acknowledged","active","rework");detail={reason:needReason(),reference:needRef()};task.stage="canceled";break;
    default:throw Error("Không hỗ trợ lệnh");
   }
  }
  s.revision++;
  s.events.push({revision:s.revision,commandId:c.commandId,taskId:task?.id??null,actor,action:c.action,day:c.day,stage:task?.stage??null,detail});
  s.receipts.push({id:c.commandId,fingerprint,revision:s.revision});
  return {state:s,replayed:false};
 }
 function summary(s){
  const byScope=Object.fromEntries(["agency","individual"].map(scope=>[scope,Object.fromEntries(kinds.map(k=>{const a=s.tasks.filter(t=>t.taskScope===scope&&t.kind===k);return [k,{total:a.length,accepted:a.filter(t=>t.stage==="accepted").length,canceled:a.filter(t=>t.stage==="canceled").length}]}))]));
  return {revision:s.revision,closed:s.closed,byScope,officialRating:null};
 }
 return {initial,suggest,draft,apply,summary,sources:cp(sources),catalog:cp(catalog),actors:[...actors]};
}
export const demo=makeDemo();
