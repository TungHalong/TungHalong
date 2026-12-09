import {kpi} from './kpi.mjs';
export function mountKPI({getState,getMonth,getDay,mutate,download,show,selectTask}){
 const $=id=>document.getElementById(id);
 const el=(tag,value)=>{const n=document.createElement(tag);if(value!==undefined)n.textContent=String(value);return n};
 const fmt=v=>v==null?'—':v+'%';
 const row=(parent,values)=>{const tr=el('tr');for(const v of values)tr.append(el('td',v??'—'));parent.append(tr);return tr};
 let last=null;
 function render(){
  const s=getState(),m=getMonth(),day=getDay(),r=kpi.report(s,m,day);const comparison=kpi.compareMonths(s,m);
  last={...r,comparison};
  $('trendRows').replaceChildren();
  $('trendNote').textContent=comparison.previous+' → '+m+(comparison.rows.length?' · Số nhiệm vụ đạt / tổng số.':' · Cần hai bản chốt tháng liền nhau cùng phiên bản chỉ số.');
  const display=x=>x.total ? x.count+'/'+x.total+' · '+fmt(x.percent) : '0/0 · Không áp dụng';
  for(const item of comparison.rows){
   const tr=row($('trendRows'),[item.label,display(item.before),display(item.after),item.points===null?'—':String(item.points)]);
   for(const [column,tasks] of [[1,item.beforeTasks],[2,item.afterTasks]]){
    const cell=tr.children[column];
    if(!tasks){cell.append(el('small',' · Bản chốt thiếu chi tiết để đối chiếu'));continue}
    if(!tasks.length)continue;
    const details=el('details');
    details.append(el('summary','Xem '+tasks.length+' nhiệm vụ'));
    details.ontoggle=()=>{
     if(!details.open||details.children.length>1)return;
     const list=el('ul');
     for(const task of tasks){
      const dates=[task.deadline&&'hạn '+task.deadline,task.observed&&'ghi nhận '+task.observed].filter(Boolean);
      list.append(el('li',[task.id,task.title,task.met?'Đạt':'Chưa đạt',...dates].filter(Boolean).join(' · ')));
     }
     details.append(list);
    };
    cell.append(details);
   }
  }
  $('kpiCards').replaceChildren();$('kpiWeeks').replaceChildren();$('kpiQueue').replaceChildren();$('kpiKinds').replaceChildren();
  $('kpiBaseline').disabled=r.locked||r.baselineLocked||!r.baselineCount;
  $('kpiWeekSave').disabled=r.locked||!r.baselineLocked;
  $('kpiNote').textContent=r.legacy?'Tháng đã khóa trước nâng cấp. Sử dụng bản chốt cũ.':(r.locked?'Số liệu tháng đã khóa tại '+r.day:r.baselineLocked?'Kế hoạch gốc đã khóa':'Kế hoạch tạm tính, chưa khóa');
  $('kpiWeek').replaceChildren();
  if(r.legacy)return;
  const o=r.operational;
  for(const [name,value] of [['Nhiệm vụ kế hoạch gốc',r.baselineCount],['Nghiệm thu kế hoạch gốc theo trọng số',fmt(r.baselineAcceptedPct)],['Trọng số kế hoạch gốc',r.baselineWeight],['Hủy trong kế hoạch gốc',r.baselineCanceled],['Tiến độ đã xác nhận',fmt(o.verifiedPct)],['Nghiệm thu hiện hành',fmt(o.acceptedPct)],['Nộp đúng hạn theo trọng số (lần gần nhất)',fmt(o.onTimeSubmitPct)],['Nghiệm thu đúng hạn theo trọng số',fmt(o.onTimeAcceptPct)],['Quá hạn thực hiện',o.lateExecution],['Quá hạn chờ kiểm tra',o.lateReview],['Chờ kiểm tra',o.waiting],['Nháp chưa duyệt',r.drafts],...countCards(r.taskRates)]){
   const b=el('div');b.append(el('span',name),el('strong',value));$('kpiCards').append(b)
  }
  for(const [key,label] of [['planned','Đăng ký'],['extra','Phát sinh'],['carry','Chuyển tiếp']]){
   const x=r.byKind[key];row($('kpiKinds'),[label,x.tasks,x.weight,x.accepted,fmt(x.verifiedPct),fmt(x.acceptedPct)])
  }
  for(const w of r.weeks){
   const a=w.review;
   row($('kpiWeeks'),[w.id,w.start+' – '+w.end,fmt(w.planPct),a?fmt(a.data.operational.verifiedPct):'Chưa chốt',a?fmt(a.data.baselineAcceptedPct):'—',a?a.recordedDay:'—']);
   if(!a&&day>=w.end){const opt=el('option',w.id+' · '+w.start+' – '+w.end);opt.value=w.id;$('kpiWeek').append(opt)}
  }
  if(!$('kpiWeek').options.length)$('kpiWeekSave').disabled=true;
  for(const q of r.queue){
   const tr=row($('kpiQueue'),[q.id,q.title,q.due,q.reason,q.route,q.wait??'—',q.already?'Đã nhắc':'Chưa nhắc']);
   const td=el('td'),b=el('button','Mở');b.type='button';b.onclick=()=>selectTask(q.id);td.append(b);
   if(!r.locked&&!q.already){const n=el('button','Ghi nhắc');n.type='button';n.onclick=async()=>{const reason=prompt('Nội dung đôn đốc công việc',q.reason);if(reason?.trim())await mutate({type:'kpi_remind',id:q.id,month:m,reason})};td.append(n)}
   tr.append(td)
  }
 }
 $('kpiBaseline').onclick=async()=>{const evidence=$('kpiEvidence').value.trim();if(!evidence){show('Cần căn cứ xác nhận');return}if(confirm('Khóa danh sách và trọng số kế hoạch tháng? Nhiệm vụ bổ sung sẽ đăng ký phát sinh hoặc chuyển tiếp.'))await mutate({type:'kpi_lock_baseline',month:getMonth(),evidence})};
 $('kpiWeekSave').onclick=async()=>{const evidence=$('kpiEvidence').value.trim(),week=$('kpiWeek').value;if(!evidence||!week){show('Chọn tuần và nhập căn cứ');return}await mutate({type:'kpi_week',month:getMonth(),week,evidence})};
 $('kpiExport').onclick=()=>{if(last)download('KPI-TONG-HOP-'+last.month+'.json',JSON.stringify(last,null,2),'application/json')};
 return {render};
}


function countCards(rates){
 if(!rates)return [];
 const labels=[
  ['KPI-08 · Nghiệm thu kế hoạch gốc',rates.baseline],
  ['KPI-09 · Nghiệm thu phát sinh',rates.extra],
  ['KPI-12 · Nộp lần gần nhất đúng hạn gốc',rates.original.submitted],
  ['KPI-12 · Nộp lần gần nhất đúng hạn hiện hành',rates.current.submitted],
  ['KPI-13 · Nghiệm thu đúng hạn gốc',rates.original.accepted],
  ['KPI-13 · Nghiệm thu đúng hạn hiện hành',rates.current.accepted]
 ];
 return labels.map(([name,r])=>[name,r.total ? r.count+'/'+r.total+' nhiệm vụ · '+r.percent+'%' : '0/0 · Không áp dụng']);
}
