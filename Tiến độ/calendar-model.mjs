// Calendar projection on the existing synthetic task registry. No write or personnel rating.
function createCalendarModel(){
 const DAY=86400000,iso=n=>new Date(n).toISOString().slice(0,10),ms=s=>Date.parse(s+"T00:00:00Z");
 const valid=s=>typeof s==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&Number.isFinite(ms(s))&&iso(ms(s))===s;
 const add=(s,n)=>iso(ms(s)+n*DAY),days=(a,b)=>Math.round((ms(b)-ms(a))/DAY)+1;
 const monthStart=s=>s.slice(0,7)+"-01",nextMonth=s=>{const d=new Date(ms(monthStart(s)));d.setUTCMonth(d.getUTCMonth()+1);return iso(+d)},fmt=s=>s?s.split("-").reverse().join("/"):"—";
 const max=(a,b)=>a>b?a:b,min=(a,b)=>a<b?a:b;
 function period(anchor,mode){
  if(!valid(anchor)||!["day","week","month","year"].includes(mode))throw Error("Kỳ xem không hợp lệ");
  let start=anchor,end=anchor;
  if(mode==="week"){start=add(anchor,-((new Date(ms(anchor)).getUTCDay()+6)%7));end=add(start,6)}
  if(mode==="month"){start=monthStart(anchor);end=add(nextMonth(start),-1)}
  if(mode==="year"){start=anchor.slice(0,4)+"-01-01";end=anchor.slice(0,4)+"-12-31"}
  const columns=[];
  for(let p=start;p<=end;){let q=mode==="year"?add(nextMonth(p),-1):p;columns.push({start:p,end:q,label:mode==="year"?"T"+Number(p.slice(5,7)):mode==="day"?fmt(p):p.slice(8,10)+(mode==="week"?"/"+p.slice(5,7):""),len:days(p,q),weekend:mode!=="year"&&[0,6].includes(new Date(ms(p)).getUTCDay())});p=add(q,1)}
  return {mode,start,end,len:days(start,end),columns};
 }
 function shift(anchor,mode,n){
  if(!valid(anchor)||![-1,1].includes(n)||!["day","week","month","year"].includes(mode))throw Error("Ngày chuyển kỳ sai");
  if(mode==="day"||mode==="week")return add(anchor,n*(mode==="week"?7:1));
  const d=new Date(ms(monthStart(anchor)));d.setUTCMonth(d.getUTCMonth()+n*(mode==="year"?12:1));const target=iso(+d);
  return add(target,Math.min(Number(anchor.slice(8,10)),days(target,add(nextMonth(target),-1)))-1);
 }
 function clip(a,b,p){if(!valid(a)||!valid(b)||a>b)return null;const x=max(a,p.start),y=min(b,p.end);return x>y?null:{left:(days(p.start,x)-1)/p.len,width:days(x,y)/p.len};}
 function point(d,p){return valid(d)&&d>=p.start&&d<=p.end?(days(p.start,d)-.5)/p.len:null}
 const inRange=(d,p)=>valid(d)&&d>=p.start&&d<=p.end;
 function classify(t,closed,asOf){
  if(t.stage==="canceled")return "canceled";
  if(t.stage==="accepted")return "accepted";
  if(closed)return "locked";
  if(t.stage==="draft")return "draft";
  if(t.due<asOf)return "late";
  if(t.stage==="submitted")return "pending";
  return "active";
 }
 function project(state,p,asOf,resolve=()=>null){
  if(!valid(asOf)||!Array.isArray(state.tasks)||!Array.isArray(state.closed))throw Error("Dữ liệu lịch không hợp lệ");
  const byId=new Map();
  for(const t of state.tasks){if(typeof t.id!=="string"||byId.has(t.id))throw Error("Trùng mã nhiệm vụ");byId.set(t.id,t)}
  function root(t){const seen=new Set();while(t.prior){if(seen.has(t.id)||!byId.has(t.prior))throw Error("Liên kết chuyển tiếp không hợp lệ");seen.add(t.id);t=byId.get(t.prior)}return t.id}
  const rows=[];
  for(const t of state.tasks){
   if(!valid(t.created)||!valid(t.due)||!/^\d{4}-(0[1-9]|1[0-2])$/.test(t.month)||!Array.isArray(t.milestones)||!["draft","active","rework","submitted","accepted","canceled"].includes(t.stage))throw Error("Bản ghi nhiệm vụ không hợp lệ");
   if(t.created>asOf)continue;
   const approved=valid(t.original?.day)&&t.original.day<=asOf?t.original.day:null;
   const accepted=valid(t.accepted?.day)&&t.accepted.day<=asOf?t.accepted.day:null;
   const submitted=valid(t.submission?.day)&&t.submission.day<=asOf?t.submission.day:null;
   const assigned=t.month+"-01",closed=state.closed.includes(t.month);
   // Approval is not an actual start date; a draft has a due marker only.
   const start=approved?max(approved,assigned):null;
   const plan=start&&start<=t.due?{start,end:t.due}:null;
   const originalDue=valid(t.original?.due)?t.original.due:null;
   const overdue=!closed&&["active","rework","submitted"].includes(t.stage)&&t.due<asOf?{start:add(t.due,1),end:asOf}:null;
   const milestones=t.milestones.map(m=>({id:m.id,title:m.title,due:m.due,weight:m.weight,verified:valid(m.verified?.day)&&m.verified.day<=asOf?m.verified.day:null}));
   const relevant=(["month","year"].includes(p.mode)&&!!clip(assigned,add(nextMonth(assigned),-1),p))||
     (plan&&!!clip(plan.start,plan.end,p))||(overdue&&!!clip(overdue.start,overdue.end,p))||
     [t.created,approved,t.due,originalDue,submitted,accepted,...milestones.flatMap(m=>[m.due,m.verified])].some(d=>inRange(d,p));
   if(!relevant)continue;
   const verifiedPct=milestones.reduce((n,m)=>n+(m.verified?m.weight:0),0);
   rows.push({id:t.id,rootId:root(t),prior:t.prior??null,month:t.month,title:t.title,output:t.output,owner:t.owner,role:resolve(t.owner,t.month)??"__unresolved",source:t.source,kind:t.kind,stage:t.stage,status:classify(t,closed,asOf),closed,created:t.created,approved,due:t.due,originalDue,accepted,submitted,plan,overdue,milestones,verifiedPct,approvedPlanPct:approved?milestones.reduce((n,m)=>n+(m.due<=asOf?m.weight:0),0):null});
  }
  return rows.sort((a,b)=>a.role.localeCompare(b.role)||a.due.localeCompare(b.due)||a.id.localeCompare(b.id));
 }
 function summarize(rows){const counts={draft:0,active:0,pending:0,accepted:0,late:0,locked:0,canceled:0};for(const r of rows)counts[r.status]++;return {total:rows.length,chains:new Set(rows.map(r=>r.rootId)).size,counts,acceptedRate:(rows.length-counts.draft-counts.canceled)?counts.accepted/(rows.length-counts.draft-counts.canceled)*100:null}}
 return {valid,add,days,fmt,period,shift,clip,point,project,summarize};
}
export const calendar=createCalendarModel();
