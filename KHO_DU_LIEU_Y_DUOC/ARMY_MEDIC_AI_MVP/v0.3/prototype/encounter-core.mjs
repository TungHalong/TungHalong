/* Synthetic prototype only; no clinical inference, export or real security boundary. */
export function validDay(d){
 if(typeof d!=="string"||! /^\d{4}-\d{2}-\d{2}$/.test(d))return false;
 const t=Date.parse(d+"T00:00:00Z");
 return Number.isFinite(t)&&new Date(t).toISOString().slice(0,10)===d;
}

export function dayOf(iso){
 if(typeof iso!=="string"||! /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,3})?(?:Z|[+-]\d{2}:\d{2})$/.test(iso)||!validDay(iso.slice(0,10)))return null;
 const t=Date.parse(iso);
 if(!Number.isFinite(t))return null;
 return new Date(t+7*3600000).toISOString().slice(0,10);
}

export function summarizeVisits(rows,filter,scope){
 const empty=(state)=>({state,visits:0,uniquePatients:0,newVisits:0,followUps:0,unknownVisitType:0,referrals:0,emergencyReferrals:0,unitCare:0,byDay:{},byGroup:{},drafts:0});
 if(!scope||scope.role!=="synthetic_dashboard_reviewer"||!Array.isArray(scope.unitIds)||!scope.unitIds.length)return empty("DENIED");
 if(!Array.isArray(rows)||!filter||!validDay(filter.from)||!validDay(filter.to)||filter.from>filter.to)return empty("INVALID_FILTER");
 if(filter.unitId&&!scope.unitIds.includes(filter.unitId))return empty("DENIED");
 const allowed=new Set(scope.unitIds),seen=new Map(),people=new Set(),out=empty("OK");
 const statuses=new Set(["approved","draft","void"]);
 const validText=x=>typeof x==="string"&&x.trim().length>0;
 for(const r of rows){
  if(!r||!validText(r.id)||!Number.isInteger(r.revision)||r.revision<1||!statuses.has(r.status))return empty("INVALID_ROW");
  const last=seen.get(r.id);
  if(last&&r.revision===last.revision)return empty("DUPLICATE_REVISION");
  if(!last||r.revision>last.revision)seen.set(r.id,r);
 }
 for(const r of seen.values()){
  if(r.status==="void")continue;
  if(!Array.isArray(r.unitPath)||!r.unitPath.length||r.unitPath.some(x=>!validText(x)))return empty("INVALID_UNIT");
  if(!r.unitPath.some(x=>allowed.has(x)))continue;
  if(filter.unitId&&!r.unitPath.includes(filter.unitId))continue;
  const d=dayOf(r.visitedAt);
  if(!d)return empty("INVALID_DATE");
  if(d<filter.from||d>filter.to)continue;
  if(r.status==="draft"){out.drafts++;continue}
  if(!validText(r.patientKey)||!validText(r.group)||!["new","follow_up","unknown"].includes(r.visitType)||!["unit_care","advice","referral","emergency_referral","other"].includes(r.disposition))return empty("INVALID_APPROVED_ROW");
  if(!/^[A-Z][A-Z0-9_]{0,39}$/.test(r.group))return empty("INVALID_GROUP");
  out.visits++;people.add(r.patientKey);
  out.byDay[d]=(out.byDay[d]||0)+1;
  out.byGroup[r.group]=(out.byGroup[r.group]||0)+1;
  if(r.visitType==="new")out.newVisits++;else if(r.visitType==="follow_up")out.followUps++;else out.unknownVisitType++;
  if(r.disposition==="referral"||r.disposition==="emergency_referral")out.referrals++;
  if(r.disposition==="emergency_referral")out.emergencyReferrals++;
  if(r.disposition==="unit_care")out.unitCare++;
 }
 out.uniquePatients=people.size;
 return out;
}

export function exportStatus(template,requestedMode){
 if(requestedMode==="official")return {state:"BLOCKED_OFFICIAL_EXPORT",reason:"Prototype has no authenticated approved template, renderer, signature or verification"};
 if(requestedMode==="preview"&&template&&typeof template.internal_id==="string")return {state:"DEMO_PREVIEW_ONLY",watermark:"MẪU THỬ NGHIỆM – KHÔNG CÓ GIÁ TRỊ SỬ DỤNG"};
 return {state:"DENIED"};
}

export function measurementStatus(m){
 if(!m||!["measured","not_measured"].includes(m.status))return "REVIEW";
 if(m.status==="not_measured")return m.value===null&&typeof m.reason==="string"&&m.reason.trim()?"NOT_MEASURED":"REVIEW";
 if(typeof m.value!=="number"||!Number.isFinite(m.value)||typeof m.unit!=="string"||!m.unit.trim()||!dayOf(m.measuredAt)||typeof m.method!=="string"||!m.method.trim())return "REVIEW";
 return "RECORDED_NOT_CLINICALLY_INTERPRETED";
}
