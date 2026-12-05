/* Nonclinical prototype: report-relative comparisons only; no diagnosis or prescription. */
export function parseDecimal(value){
 if(typeof value==="number")return Number.isFinite(value)?value:null;
 if(typeof value!=="string")return null;
 const s=value.trim();
 if(!/^[+-]?(?:\d+)(?:[.,]\d+)?$/.test(s))return null;
 const n=Number(s.replace(",","."));
 return Number.isFinite(n)?n:null;
}

export function assessObservation(o){
 const out={id:o?.id??null,classification:"NEEDS_REVIEW",urgency:"NOT_ESTABLISHED",reasons:[]};
 if(!o||typeof o!=="object"){out.reasons.push("INVALID_OBSERVATION");return out}
 if(o.reportFlag==="critical"&&o.reportFlagVerified===true)out.urgency="URGENT_LAB_CONTACT";
 if(o.reportFlag==="critical"&&o.reportFlagVerified!==true){out.urgency="URGENT_VERIFY_ORIGINAL";out.reasons.push("UNVERIFIED_CRITICAL_FLAG")}
 if(o.sourceVerified!==true||o.rowVerified!==true||o.patientMatched!==true||o.status!=="final"){out.reasons.push("VERIFY_SOURCE_ROW_PATIENT_STATUS");return out}
 if(!o.reference||o.reference.source!=="report"||o.reference.applicabilityVerified!==true){out.reasons.push("VERIFY_REPORT_REFERENCE");return out}
 if(o.type==="numeric"){
  const n=parseDecimal(o.value), lo=parseDecimal(o.reference.low), hi=parseDecimal(o.reference.high);
  if(n===null||lo===null||hi===null||lo>hi){out.reasons.push("INVALID_OR_UNSUPPORTED_NUMERIC_RANGE");return out}
  if(!o.unit||o.unit!==o.reference.unit){out.reasons.push("UNIT_MISMATCH");return out}
  out.classification=n<lo?"BELOW_REPORTED_INTERVAL":n>hi?"ABOVE_REPORTED_INTERVAL":"WITHIN_REPORTED_INTERVAL";
 }else if(o.type==="qualitative"){
  if(typeof o.value!=="string"||!o.value.trim()||!Array.isArray(o.reference.expected)||!o.reference.expected.length||!Array.isArray(o.reference.allowed)||!o.reference.allowed.includes(o.value)||!o.reference.expected.every(v=>o.reference.allowed.includes(v))){out.reasons.push("UNMAPPED_QUALITATIVE_RESULT");return out}
  out.classification=o.reference.expected.includes(o.value)?"MATCHES_REPORTED_REFERENCE":"DIFFERS_FROM_REPORTED_REFERENCE";
 }else{out.reasons.push("UNSUPPORTED_RESULT_TYPE");return out}
 const conflict=(o.reportFlag==="H"&&out.classification!=="ABOVE_REPORTED_INTERVAL")||(o.reportFlag==="L"&&out.classification!=="BELOW_REPORTED_INTERVAL")||(o.reportFlag==="N"&&!["WITHIN_REPORTED_INTERVAL","MATCHES_REPORTED_REFERENCE"].includes(out.classification))||(o.reportFlag==="A"&&!["BELOW_REPORTED_INTERVAL","ABOVE_REPORTED_INTERVAL","DIFFERS_FROM_REPORTED_REFERENCE"].includes(out.classification));
 if(conflict){out.reasons.push("REPORT_FLAG_CONFLICT");out.classification="NEEDS_REVIEW"}
 return out;
}

export function compareTrend(a,b){
 if(!a||!b||a.type!=="numeric"||b.type!=="numeric")return {status:"NOT_COMPARABLE"};
 const keys=["patientKey","analyteId","specimen","labId","method","unit"];
 if(keys.some(k=>typeof a[k]!=="string"||!a[k]||a[k]!==b[k]))return {status:"NOT_COMPARABLE"};
 if([a,b].some(x=>assessObservation(x).classification==="NEEDS_REVIEW"))return {status:"NOT_COMPARABLE"};
 const at=Date.parse(a.collectedAt),bt=Date.parse(b.collectedAt);
 if(!Number.isFinite(at)||!Number.isFinite(bt)||bt<=at)return {status:"NOT_COMPARABLE"};
 const delta=parseDecimal(b.value)-parseDecimal(a.value);
 return {status:"NUMERIC_CHANGE_ONLY",delta,direction:delta>0?"UP":delta<0?"DOWN":"UNCHANGED"};
}
