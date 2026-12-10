import {taskWording} from './wording-review.mjs';
import {taskProjection} from './task-projection.mjs';
// Tien do prototype - original implementation, no upstream code copied.
export const core = (function createCore(){
  const copy=x=>JSON.parse(JSON.stringify(x));
  const req=(ok,msg)=>{if(!ok)throw Error(msg)};
  const str=(x,field)=>{req(typeof x==="string"&&x.trim().length>0&&x.length<=4000,`Thiếu hoặc sai ${field}`);return x.trim()};
  const date=x=>{req(typeof x==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(x),"Ngày không hợp lệ");const d=new Date(x+"T00:00:00Z");req(Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===x,"Ngày không hợp lệ");return x};
  const month=x=>{req(typeof x==="string"&&/^\d{4}-(0[1-9]|1[0-2])$/.test(x),"Tháng không hợp lệ");return x};
  const end=m=>{const [y,n]=month(m).split("-").map(Number);return new Date(Date.UTC(y,n,0)).toISOString().slice(0,10)};
  const days=(a,b)=>Math.round((new Date(date(b)+"T00:00:00Z")-new Date(date(a)+"T00:00:00Z"))/86400000);
  const validMilestones=(ms,m,due)=>{req(Array.isArray(ms)&&ms.length>0&&ms.length<=30,"Cần 1–30 mốc");const out=ms.map((x,i)=>{const d=date(x.due);req(d.startsWith(m+"-")&&d<=due,"Mốc phải nằm trong tháng và không sau hạn");req(Number.isInteger(x.weight)&&x.weight>0&&x.weight<=100,"Trọng số mốc phải là số nguyên 1–100");return {id:"M"+(i+1),title:str(x.title,"tên mốc"),due:d,weight:x.weight,verified:null}});req(out.reduce((a,x)=>a+x.weight,0)===100,"Tổng trọng số mốc phải bằng 100");return out};
  function blank(){return {schema:1,sequence:0,tasks:[],events:[],snapshots:[],closed:[]}}
  function progress(t){return t.milestones.reduce((a,m)=>a+(m.verified?m.weight:0),0)}
  function planned(t,day){return t.milestones.reduce((a,m)=>a+(m.due<=day?m.weight:0),0)}
  function dueProgress(t,day){return t.milestones.reduce((a,m)=>a+(m.due<=day&&m.verified?m.weight:0),0)}
  function status(t,day){
    date(day);
    if(t.stage==="draft")return "Chờ duyệt đăng ký";
    if(t.stage==="canceled")return "Đã hủy";
    if(t.stage==="accepted")return t.accepted.day>t.due?"Hoàn thành muộn":"Hoàn thành";
    if(t.stage==="submitted")return day>t.due?"Chờ kiểm tra · quá hạn chung":"Chờ kiểm tra";
    if(day>t.due)return "Quá hạn";
    if(dueProgress(t,day)<planned(t,day))return "Chậm mốc tuần";
    if(days(day,t.due)<=2)return "Sắp đến hạn";
    if(t.stage==="rework")return "Yêu cầu bổ sung";
    return "Trong hạn";
  }
  function report(s,m,day){
    month(m);date(day);
    const all=s.tasks.filter(t=>t.month===m);
    const ts=all.filter(t=>!["draft","canceled"].includes(t.stage));
    const rows=ts.map(t=>({id:t.id,title:t.title,owner:t.owner,source:t.source,kind:t.kind,output:t.output,due:t.due,originalDue:t.original.due,plan:planned(t,day),actual:progress(t),dueActual:dueProgress(t,day),status:status(t,day),submitted:t.submission?.day??null,accepted:t.accepted?.day??null,reworks:t.reworks,coefficient:t.coefficient,quantity:t.quantity,...taskProjection(t),source_refs_json:t.sourceRegistration?JSON.stringify(t.sourceRegistration.sourceRefs):null}));
    const weight=t=>t.coefficient*t.quantity;
    const sum=(xs,f)=>xs.reduce((a,t)=>a+f(t),0);
    const total=sum(ts,weight);
    const due=ts.filter(t=>t.due<=day);
    const accepted=ts.filter(t=>t.stage==="accepted");
    const percent=(a,b)=>b?Math.round(a/b*10000)/100:null;
    const p=sum(ts,t=>weight(t)*planned(t,day)/100);
    const a=sum(ts,t=>weight(t)*progress(t)/100);
    const verifiedDue=sum(ts,t=>weight(t)*dueProgress(t,day)/100);
    const dueWeight=sum(due,weight);
    return {month:m,day,drafts:all.filter(t=>t.stage==="draft").length,canceled:all.filter(t=>t.stage==="canceled").length,totalTasks:ts.length,acceptedTasks:accepted.length,plannedTasks:ts.filter(t=>t.kind==="planned").length,extraTasks:ts.filter(t=>t.kind==="extra").length,carryTasks:ts.filter(t=>t.kind==="carry").length,overdue:ts.filter(t=>t.due<day&&t.stage!=="accepted").length,pendingReview:ts.filter(t=>t.stage==="submitted").length,totalWeight:total,planWeight:p,actualWeight:a,planPct:percent(p,total),actualPct:percent(a,total),dueMilestonePct:percent(verifiedDue,p),acceptedPct:percent(sum(accepted,weight),total),dueAcceptedPct:percent(sum(due.filter(t=>t.stage==="accepted"),weight),dueWeight),onTimePct:percent(sum(due.filter(t=>t.accepted&&t.accepted.day<=t.due),weight),dueWeight),originalOnTimePct:percent(sum(ts.filter(t=>t.original.due<=day&&t.accepted&&t.accepted.day<=t.original.due),weight),sum(ts.filter(t=>t.original.due<=day),weight)),firstPassPct:percent(sum(accepted.filter(t=>t.reworks===0),weight),sum(accepted,weight)),rows};
  }
  function apply(state,command,day){
    date(day);req(state.schema===1,"Phiên bản dữ liệu không hỗ trợ");
    const s=copy(state), c=copy(command), type=c.type;
    const event=(t,details)=>s.events.push({seq:++s.sequence,day,type,task:t?.id??null,details:copy(details)});
    const ensureOpen=m=>req(!s.closed.includes(m),"Tháng đã khóa");
    const evidence=()=>str(c.evidence,"căn cứ/minh chứng");
    if(type==="register"){
      const m=month(c.month);ensureOpen(m);const due=date(c.due);
      req(due.startsWith(m+"-"),"Hạn phải nằm trong tháng đăng ký");
      req(Number.isInteger(c.quantity)&&c.quantity>0&&c.quantity<=10000,"Số lượng không hợp lệ");
      req(Number.isFinite(c.coefficient)&&c.coefficient>=0.1&&c.coefficient<=100&&Math.abs(c.coefficient*100-Math.round(c.coefficient*100))<1e-8,"Hệ số 0,1–100, tối đa hai số lẻ");
      req(["planned","extra","carry"].includes(c.kind),"Loại nhiệm vụ không hợp lệ");
      const source=str(c.source,"căn cứ giao việc"),title=str(c.title,"nhiệm vụ"),owner=str(c.owner,"đầu mối"),output=str(c.output,"sản phẩm");
      req(!s.tasks.some(t=>t.month===m&&t.source.toLowerCase()===source.toLowerCase()&&t.title.toLowerCase()===title.toLowerCase()&&t.stage!=="canceled"),"Nhiệm vụ trùng");
      let prior=null;
      if(c.kind==="carry"){prior=s.tasks.find(t=>t.id===c.prior);req(prior&&prior.month<m&&s.closed.includes(prior.month)&&!["accepted","draft","canceled"].includes(prior.stage),"Nguồn chuyển tiếp không hợp lệ");req(!s.tasks.some(t=>t.prior===prior.id&&t.stage!=="canceled"),"Nhiệm vụ đã được chuyển tiếp")}
      let taskSpec=null;
      if(c.taskSpec!=null){
       req(typeof c.taskSpec==="object"&&!Array.isArray(c.taskSpec)&&Object.keys(c.taskSpec).every(k=>["target","measure","confirmed"].includes(k)),"Cấu trúc chỉ tiêu/biện pháp sai");
       req(c.taskSpec.confirmed===true,"Cần xác nhận nội dung chỉ tiêu, biện pháp");
       const optional=(x,label)=>{if(x==null||x==="")return null;req(typeof x==="string"&&x.trim()&&x.length<=2000,"Nội dung "+label+" không hợp lệ");return x.trim()};
       taskSpec={target:optional(c.taskSpec.target,"chỉ tiêu"),measure:optional(c.taskSpec.measure,"biện pháp"),reviewedOn:day,synthetic:true};
      }
      const milestones=validMilestones(c.milestones,m,due);
      const t={id:"NV-"+(s.sequence+1),month:m,title,owner,source,output,quantity:c.quantity,coefficient:c.coefficient,kind:c.kind,prior:prior?.id??null,due,milestones,stage:"draft",original:null,reworks:0,submission:null,accepted:null,created:day,...(taskSpec?{taskSpec}:{} )};
      t.wordingReview={...taskWording(t),checkedOn:day,synthetic:true};
      s.tasks.push(t);event(t,{title,owner,source,due,kind:c.kind,...(taskSpec?{taskSpec}:{} )});return s;
    }
    if(type==="snapshot"||type==="close"){
      const m=month(c.month);ensureOpen(m);
      req(day.startsWith(m+"-")||day>end(m),"Không chốt tháng trong tương lai");
      const label=type==="close"?"Tháng":str(c.label,"kỳ kiểm tra");
      req(!s.snapshots.some(x=>x.month===m&&x.label===label),"Kỳ đã có bản chốt");
      if(type==="close"){
        req(day>=end(m),"Chưa đến ngày cuối tháng");
        req(!s.tasks.some(t=>t.month===m&&["draft","submitted"].includes(t.stage)),"Còn bản nháp hoặc sản phẩm chờ kiểm tra");
      }
      const ref=evidence(); const data=report(s,m,day);
      s.snapshots.push({month:m,label,day,ref,data});if(type==="close")s.closed.push(m);
      event(null,{month:m,label,ref});return s;
    }
    const t=s.tasks.find(x=>x.id===c.id);req(t,"Không tìm thấy nhiệm vụ");ensureOpen(t.month);
    const active=()=>req(["active","rework"].includes(t.stage),"Nhiệm vụ không ở bước thực hiện");
    switch(type){
      case "approve": {
        req(t.stage==="draft","Chỉ duyệt bản nháp");const ref=evidence();
        t.original={owner:t.owner,due:t.due,quantity:t.quantity,coefficient:t.coefficient,milestones:copy(t.milestones),ref,day};t.stage="active";event(t,{ref});break;
      }
      case "verify": {
        active();const m=t.milestones.find(x=>x.id===c.milestone);req(m&&!m.verified,"Mốc không tồn tại hoặc đã xác nhận");const ref=evidence();m.verified={day,ref};event(t,{milestone:m.id,ref});break;
      }
      case "submit": {
        active();req(progress(t)===100,"Còn mốc chưa kiểm tra");const ref=evidence();t.submission={day,ref};t.stage="submitted";event(t,{ref});break;
      }
      case "accept": {
        req(t.stage==="submitted","Chưa nộp sản phẩm");const ref=evidence();req(day>=t.submission.day,"Ngày nghiệm thu trước ngày nộp");t.accepted={day,ref};t.stage="accepted";event(t,{ref});break;
      }
      case "rework": {
        req(t.stage==="submitted","Chưa có sản phẩm chờ kiểm tra");const reason=str(c.reason,"nội dung bổ sung");const ref=evidence();t.reworks++;t.stage="rework";event(t,{reason,ref,previousSubmission:t.submission});break;
      }
      case "transfer": {
        active();const next=str(c.owner,"người nhận");req(next!==t.owner,"Không thay đổi đầu mối");const reason=str(c.reason,"lý do"),ref=evidence();const from=t.owner;t.owner=next;event(t,{from,to:next,reason,ref});break;
      }
      case "extend": {
        active();const next=date(c.due);req(next.startsWith(t.month+"-")&&next>t.due,"Hạn mới phải muộn hơn và cùng tháng");const reason=str(c.reason,"lý do"),ref=evidence();const from=t.due;
        if(c.moveLast===true){const last=t.milestones.at(-1);req(!last.verified&&last.due===from,"Chỉ dời mốc cuối chưa xác nhận");last.due=next}
        t.due=next;event(t,{from,to:next,reason,ref,moveLast:c.moveLast===true});break;
      }
      case "cancel": {
        req(["draft","active","rework"].includes(t.stage),"Không hủy nhiệm vụ đang duyệt hoặc đã hoàn thành");const reason=str(c.reason,"lý do"),ref=evidence();t.stage="canceled";event(t,{reason,ref});break;
      }
      case "remind": {
        req(t.stage==="submitted"||["Quá hạn","Sắp đến hạn","Chậm mốc tuần","Yêu cầu bổ sung"].includes(status(t,day)),"Không cần đôn đốc");req(!s.events.some(e=>e.type==="remind"&&e.task===t.id&&e.day===day),"Đã ghi nhắc việc hôm nay");const note=str(c.reason,"nội dung nhắc");event(t,{note,stage:t.stage});break;
      }
      case "review": {
        req(t.stage!=="draft","Nhiệm vụ chưa được duyệt");const stage=str(c.stage,"công đoạn cần xác minh"),reason=str(c.reason,"giải trình"),ref=evidence();event(t,{stage,reason,ref,note:"Ghi nhận xem xét thủ công; không kết luận lỗi tự động"});break;
      }
      default:throw Error("Thao tác không được hỗ trợ");
    }
    return s;
  }
  return {blank,apply,report,status,progress,planned,dueProgress,end};
})();
