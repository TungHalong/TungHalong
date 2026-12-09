import {core} from './core.mjs';
import {forms} from './forms.mjs';
export const kpi = (function makeKPI(core,forms){
 const cp=x=>JSON.parse(JSON.stringify(x)),req=(v,m)=>{if(!v)throw Error(m)};
 const date=d=>{req(typeof d==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(d),"Ngày sai");const x=new Date(d+"T00:00:00Z");req(Number.isFinite(x.getTime())&&x.toISOString().slice(0,10)===d,"Ngày sai");return d};
 const month=m=>{req(typeof m==="string"&&/^\d{4}-(0[1-9]|1[0-2])$/.test(m),"Tháng sai");return m};
 const num=d=>new Date(date(d)+"T00:00:00Z").getTime()/86400000;
 const add=(d,n)=>new Date((num(d)+n)*86400000).toISOString().slice(0,10);
 const diff=(a,b)=>num(b)-num(a);
 const sum=(xs,f)=>xs.reduce((n,x)=>n+f(x),0);
 const pct=(a,b)=>b>0?Math.round(a/b*10000)/100:null;
 const weight=t=>Math.round(t.quantity*t.coefficient*100);
 const verified=(ms,d)=>sum(ms.filter(x=>x.verified&&x.verified.day<=d),x=>x.weight);
 const planned=(ms,d)=>sum(ms.filter(x=>x.due<=d),x=>x.weight);
 const active=t=>!!t.original&&!["draft","canceled"].includes(t.stage);
 const done=(t,d)=>t?.stage==="accepted"&&t.accepted?.day<=d;
 const init=s=>{if(!s.kpi)s.kpi={schema:1,baselines:[],weeks:[],months:[]};req(s.kpi.schema===1,"Phiên bản KPI không hỗ trợ");return s};
 function weeks(m){
  const last=core.end(month(m)),out=[];
  for(let start=m+"-01";start<=last;){
   const sun=add(start,(7-new Date(start+"T00:00:00Z").getUTCDay())%7),end=sun>last?last:sun;
   out.push({id:"W"+(out.length+1),start,end});start=add(end,1);
  }return out;
 }
 function queue(s,m,d){
  date(d);month(m);if(s.closed.includes(m))return [];
  return s.tasks.filter(t=>t.month===m&&active(t)&&t.original.day<=d&&!done(t,d)).map(t=>{
   const remaining=diff(d,t.due),pending=t.stage==="submitted",submission=pending?t.submission?.day:null;
   const wait=submission?diff(submission,d):null;
   const late=t.milestones.filter(x=>x.due<d&&(!x.verified||x.verified.day>d)).map(x=>x.id);
   const reason=pending?(remaining<0?"Chờ nghiệm thu - quá hạn chung":wait>=2?"Chờ nghiệm thu - tới ngưỡng kiểm tra":remaining<=2?"Chờ nghiệm thu - sắp đến hạn":null):remaining<0?"Quá hạn thực hiện":t.stage==="rework"?"Cần bổ sung sản phẩm":late.length?"Chậm mốc kiểm tra":remaining<=2?"Sắp đến hạn":null;
   return {id:t.id,title:t.title,due:t.due,remaining,reason,route:pending?"Khâu kiểm tra":"Khâu thực hiện",late,wait,already:s.events.some(e=>e.task===t.id&&e.day===d&&["remind","kpi_remind"].includes(e.type))};
  }).filter(x=>x.reason).sort((a,b)=>a.remaining-b.remaining||a.id.localeCompare(b.id));
 }
 function summary(ts,d){
  const w=sum(ts,weight),accepted=ts.filter(t=>done(t,d)),due=ts.filter(t=>t.due<=d),dw=sum(due,weight),p=sum(ts,t=>weight(t)*planned(t.milestones,d)/100),v=sum(ts,t=>weight(t)*verified(t.milestones,d)/100);
  return {tasks:ts.length,accepted:accepted.length,weight:w/100,acceptedWeight:sum(accepted,weight)/100,planPct:pct(p,w),verifiedPct:pct(v,w),acceptedPct:pct(sum(accepted,weight),w),dueCount:due.length,dueAcceptedPct:pct(sum(due.filter(t=>done(t,d)),weight),dw),onTimeSubmitPct:pct(sum(due.filter(t=>t.submission&&t.submission.day<=t.due),weight),dw),onTimeAcceptPct:pct(sum(due.filter(t=>done(t,d)&&t.accepted.day<=t.due),weight),dw),waiting:ts.filter(t=>t.stage==="submitted").length,lateExecution:ts.filter(t=>t.due<d&&["active","rework"].includes(t.stage)).length,lateReview:ts.filter(t=>t.due<d&&t.stage==="submitted").length,firstPassPct:pct(sum(accepted.filter(t=>t.reworks===0),weight),sum(accepted,weight))};
 }
 function countRate(count,total){
  return {count,total,percent:pct(count,total)};
 }
 function deadlineCounts(tasks,day,deadline){
  const due=tasks.filter(t=>deadline(t)<=day);
  return {
   submitted:countRate(due.filter(t=>t.submission?.day && t.submission.day<=deadline(t)).length,due.length),
   accepted:countRate(due.filter(t=>done(t,day) && t.accepted.day<=deadline(t)).length,due.length)
  };
 }
 function current(s,m,d){
  init(s);month(m);date(d);
  const all=s.tasks.filter(t=>t.month===m&&t.created<=d),approved=all.filter(t=>t.original&&t.original.day<=d),ts=approved.filter(active);
  const base=s.kpi.baselines.find(x=>x.month===m),items=base?.items??approved.filter(t=>t.kind==="planned"&&active(t)).map(t=>({id:t.id,title:t.title,weight:weight(t),due:t.original.due,milestones:cp(t.original.milestones)}));
  const w=sum(items,t=>t.weight),get=x=>all.find(t=>t.id===x.id);
  const baseDone=items.filter(x=>done(get(x),d)),canceled=items.filter(x=>get(x)?.stage==="canceled");
  const byKind=Object.fromEntries(["planned","extra","carry"].map(k=>[k,summary(ts.filter(t=>t.kind===k),d)]));
  const extra=approved.filter(t=>t.kind==="extra");
  const taskRates={version:1,asOf:d,baseline:countRate(baseDone.length,items.length),
   extra:countRate(extra.filter(t=>done(t,d)).length,extra.length),
   original:deadlineCounts(ts,d,t=>t.original.due),current:deadlineCounts(ts,d,t=>t.due)};
  return {month:m,day:d,baselineIds:items.map(x=>x.id),canceledRows:approved.filter(t=>t.stage==="canceled").map(t=>({id:t.id,title:t.title,kind:t.kind,accepted:null})),taskRates,baselineLocked:!!base,baselineRef:base?.ref??null,baselineCount:items.length,baselineWeight:w/100,baselineAcceptedPct:pct(sum(baseDone,x=>x.weight),w),baselineVerifiedPct:pct(sum(items,x=>{const t=get(x);return t&&t.stage!=="canceled"?x.weight*verified(t.milestones,d)/100:0}),w),baselineCanceled:canceled.length,baselineCanceledWeight:sum(canceled,x=>x.weight)/100,drafts:all.filter(t=>t.stage==="draft").length,operational:summary(ts,d),byKind,weeks:weeks(m).map(x=>{
   const review=s.kpi.weeks.find(y=>y.month===m&&y.week===x.id);
   return {...x,planPct:pct(sum(items,t=>t.weight*planned(t.milestones,x.end)/100),w),review:review?cp(review):null};
  }),queue:queue(s,m,d),rows:ts.map(t=>({id:t.id,title:t.title,kind:t.kind,due:t.due,originalDue:t.original.due,weight:weight(t)/100,planned:planned(t.milestones,d),verified:verified(t.milestones,d),status:core.status(t,d),submitted:t.submission?.day??null,accepted:t.accepted?.day??null}))};
 }
 function taskDetail(snapshot,key,rate){
  if(!Array.isArray(snapshot.rows))return null;
  const [group,event]=key.split(".");
  const detail=[];
  const candidates=event?snapshot.rows:snapshot.rows.concat(snapshot.canceledRows??[]);
  const baseline=new Set(snapshot.baselineIds??[]);
  for(const task of candidates){
   let deadline=null,observed;
   if(event){
    deadline=group==="original"?task.originalDue:task.due;
    if(!deadline||deadline>snapshot.day)continue;
    observed=task[event];
   }else{
    if(group==="baseline" ? !baseline.has(task.id) : task.kind!=="extra")continue;
    observed=task.accepted;
   }
   detail.push({id:task.id,title:task.title,deadline,observed:observed??null,
    met:Boolean(observed && observed<=(deadline??snapshot.day))});
  }
  if(detail.length!==rate.total || detail.filter(x=>x.met).length!==rate.count)return null;
  return detail;
 }
 function compareMonths(state, selected){
  month(selected);
  const [year,number]=selected.split("-").map(Number);
  const previous=number===1 ? (year-1)+"-12" : year+"-"+String(number-1).padStart(2,"0");
  const snapshotFor=period=>state.kpi?.months.find(item=>item.month===period)?.data;
  const ratesFor=period=>snapshotFor(period)?.taskRates;
  const currentRates=ratesFor(selected), previousRates=ratesFor(previous);
  const rows=[];
  if(currentRates?.version===1 && previousRates?.version===1){
   const measures=[
    ["KPI-08 · Nghiệm thu kế hoạch gốc","baseline",r=>r.baseline],
    ["KPI-09 · Nghiệm thu phát sinh","extra",r=>r.extra],
    ["KPI-12 · Nộp đúng hạn gốc","original.submitted",r=>r.original.submitted],
    ["KPI-12 · Nộp đúng hạn hiện hành","current.submitted",r=>r.current.submitted],
    ["KPI-13 · Nghiệm thu đúng hạn gốc","original.accepted",r=>r.original.accepted],
    ["KPI-13 · Nghiệm thu đúng hạn hiện hành","current.accepted",r=>r.current.accepted]
   ];
   for(const [label,key,read] of measures){
    const before=read(previousRates),after=read(currentRates);
    const points=before.total && after.total ? Math.round((after.percent-before.percent)*100)/100 : null;
    rows.push({label,before:cp(before),after:cp(after),beforeTasks:taskDetail(snapshotFor(previous),key,before),afterTasks:taskDetail(snapshotFor(selected),key,after),points});
   }
  }
  return {previous,selected,rows};
 }
 function report(s,m,d){
  init(s);month(m);date(d);const closed=s.kpi.months.find(x=>x.month===m);
  if(closed)return {...cp(closed.data),locked:true};
  if(s.closed.includes(m)){const old=s.snapshots.find(x=>x.month===m&&x.label==="Tháng");return {month:m,day:old?.day??d,locked:true,legacy:true,snapshot:old?cp(old.data):null,queue:[]}}
  return {...current(s,m,d),locked:false};
 }
 function apply(state,c,d){
  date(d);const s=init(cp(state)),m=c.month??s.tasks.find(t=>t.id===c.id)?.month;
  const evidence=()=>{req(typeof c.evidence==="string"&&c.evidence.trim()&&c.evidence.length<=4000,"Cần căn cứ xác nhận");return c.evidence.trim()};
  if(c.type.startsWith("kpi_")){
   month(m);req(!s.closed.includes(m),"Tháng đã khóa");
   if(c.type==="kpi_lock_baseline"){
    req(d<=core.end(m),"Không khóa kế hoạch sau khi hết tháng");
    req(!s.kpi.baselines.some(x=>x.month===m),"Đã khóa kế hoạch");
    req(!s.tasks.some(t=>t.month===m&&t.kind==="planned"&&t.stage==="draft"),"Còn đăng ký chưa duyệt");
    const tasks=s.tasks.filter(t=>t.month===m&&t.kind==="planned"&&active(t)&&t.original.day<=d);req(tasks.length,"Chưa có nhiệm vụ đăng ký đã duyệt");
    s.kpi.baselines.push({month:m,day:d,ref:evidence(),items:tasks.map(t=>({id:t.id,title:t.title,weight:weight(t),due:t.original.due,milestones:cp(t.original.milestones)}))});
   }else if(c.type==="kpi_week"){
    const w=weeks(m).find(x=>x.id===c.week);req(w,"Tuần sai");
    req(d>=w.end&&d<=core.end(m),"Chỉ chốt khi hết tuần trong tháng; không hồi tố");
    req(s.kpi.baselines.some(x=>x.month===m),"Khóa kế hoạch trước");
    req(!s.kpi.weeks.some(x=>x.month===m&&x.week===w.id),"Tuần đã chốt");
    const r=current(s,m,d);s.kpi.weeks.push({month:m,week:w.id,start:w.start,end:w.end,recordedDay:d,ref:evidence(),data:{planAtWeekEnd:r.weeks.find(x=>x.id===w.id).planPct,baselineAcceptedPct:r.baselineAcceptedPct,baselineVerifiedPct:r.baselineVerifiedPct,operational:cp(r.operational),byKind:cp(r.byKind),queue:cp(r.queue),rows:cp(r.rows)}});
   }else if(c.type==="kpi_remind"){
    const q=queue(s,m,d).find(x=>x.id===c.id);req(q&&!q.already,"Không cần nhắc hoặc đã ghi hôm nay");
    req(typeof c.reason==="string"&&c.reason.trim()&&c.reason.length<=4000,"Cần nội dung nhắc");
    s.events.push({seq:++s.sequence,day:d,type:"kpi_remind",task:q.id,details:{note:c.reason.trim(),route:q.route,reason:q.reason}});
   }else throw Error("Lệnh KPI không hỗ trợ");
   return {state:s,result:{created:0,updated:0,skipped:0}};
  }
  if(c.type==="register"&&c.kind==="planned")req(!s.kpi.baselines.some(x=>x.month===m),"Kế hoạch đã khóa; dùng phát sinh hoặc chuyển tiếp");
  if(c.type==="close"){
   const r=current(s,m,d);req(r.baselineLocked||r.baselineCount===0,"Cần khóa kế hoạch gốc trước");
   const out=forms.integrate(s,c,d,core);
   out.state.kpi.months.push({month:m,day:d,ref:c.evidence,data:cp(r)});return out;
  }
  return forms.integrate(s,c,d,core);
 }
 return {init,weeks,queue,report,apply,compareMonths};
})(core,forms);
