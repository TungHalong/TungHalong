// Administrative prototype. Read-only values from a single task record.
export const specificationFields=[
 ['sys_task_target','Chỉ tiêu cần đạt','textarea'],
 ['sys_task_measure','Biện pháp thực hiện','textarea'],
 ['sys_task_source_count','Số liên kết nguồn','number'],
 ['sys_task_source_refs','Mã nguồn và phiên bản','textarea'],
 ['sys_task_original_due','Hạn gốc đã duyệt','date'],
 ['sys_task_submitted_on','Ngày nộp gần nhất','date'],
 ['sys_task_accepted_on','Ngày nghiệm thu','date'],
 ['sys_task_acceptance_ref','Minh chứng nghiệm thu','textarea']
].map(([key,label,type])=>({key,label,type,required:false,section:'Thông tin hệ thống',subsection:'Nội dung và minh chứng',options:[]}));
export function taskProjection(t){
 const refs=t.sourceRegistration?.sourceRefs??[], refsText=refs.map(r=>r.id+' v'+r.revision+' · '+r.locator).join('\n');
 return {sys_task_target:t.taskSpec?.target??null,sys_task_measure:t.taskSpec?.measure??null,
 sys_task_source_count:refs.length,sys_task_source_refs:refsText&&refsText.length<=4000?refsText:null,
 sys_task_original_due:t.original?.due??null,sys_task_submitted_on:t.submission?.day??null,
 sys_task_accepted_on:t.stage==='accepted'?t.accepted?.day??null:null,sys_task_acceptance_ref:t.stage==='accepted'?t.accepted?.ref??null:null};
}
export const reportColumns=['id','title','owner','source','kind','output','due','originalDue','plan','actual','status','submitted','accepted','reworks',...specificationFields.map(f=>f.key),'source_refs_json'];
export function exportReport(state,month,day,core){
 const locked=state.closed.includes(month);
 const snap=locked?state.snapshots.find(x=>x.month===month&&x.label==='Tháng'):null;
 if(locked&&!snap)throw Error('Kỳ đã khóa nhưng thiếu bản chốt; không lấy dữ liệu trực tiếp thay thế.');
 const report=locked?snap.data:core.report(state,month,day);
 return {month,day:report.day,locked,legacy:locked&&report.rows.some(r=>!Object.prototype.hasOwnProperty.call(r,'sys_task_target')),rows:report.rows.map(r=>Object.fromEntries(reportColumns.map(k=>[k,r[k]??null])))};
}
export function reportCSV(report){
 const esc=v=>{let s=String(v??'');if(/^\s*[=+\-@\t\r]/.test(s))s="'"+s;return '"'+s.replaceAll('"','""')+'"'};
 return '\ufeff'+[reportColumns,...report.rows.map(r=>reportColumns.map(k=>r[k]))].map(row=>row.map(esc).join(',')).join('\r\n');
}
