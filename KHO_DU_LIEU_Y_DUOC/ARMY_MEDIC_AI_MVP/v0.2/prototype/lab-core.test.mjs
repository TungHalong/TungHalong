import {parseDecimal,assessObservation,compareTrend} from "./lab-core.mjs";
const lab={
  "id": "DEMO-1",
  "patientKey": "SYNTHETIC-A",
  "analyteId": "DEMO_X",
  "specimen": "synthetic",
  "labId": "DEMO-LAB",
  "method": "DEMO-METHOD",
  "unit": "demo-unit",
  "value": "5,0",
  "type": "numeric",
  "sourceVerified": true,
  "rowVerified": true,
  "patientMatched": true,
  "status": "final",
  "reference": {
    "source": "report",
    "applicabilityVerified": true,
    "low": "3",
    "high": "7",
    "unit": "demo-unit"
  },
  "reportFlag": "N",
  "reportFlagVerified": true,
  "collectedAt": "2026-12-01T00:00:00Z"
}
;
const qualitative={
  "id": "DEMO-1",
  "patientKey": "SYNTHETIC-A",
  "analyteId": "DEMO_X",
  "specimen": "synthetic",
  "labId": "DEMO-LAB",
  "method": "DEMO-METHOD",
  "unit": "demo-unit",
  "value": "negative",
  "type": "qualitative",
  "sourceVerified": true,
  "rowVerified": true,
  "patientMatched": true,
  "status": "final",
  "reference": {
    "source": "report",
    "applicabilityVerified": true,
    "expected": [
      "negative"
    ],
    "allowed": [
      "negative",
      "positive",
      "trace"
    ]
  },
  "reportFlag": "N",
  "reportFlagVerified": true,
  "collectedAt": "2026-12-01T00:00:00Z"
}
;
function runTests(){
 const normal=lab, qual=qualitative, c=(x)=>assessObservation(x).classification;
 const checks=[
 ["decimal_comma",()=>parseDecimal("5,2")===5.2],["decimal_dot",()=>parseDecimal("5.2")===5.2],["ambiguous_thousands",()=>parseDecimal("1.234,5")===null],["inequality_unsupported",()=>parseDecimal("<0.5")===null],["blank",()=>parseDecimal("")===null],["ocr_letter",()=>parseDecimal("O.5")===null],["nan",()=>parseDecimal(NaN)===null],
 ["within",()=>c(normal)==="WITHIN_REPORTED_INTERVAL"],["high",()=>c({...normal,value:"8",reportFlag:"H"})==="ABOVE_REPORTED_INTERVAL"],["low",()=>c({...normal,value:"2",reportFlag:"L"})==="BELOW_REPORTED_INTERVAL"],["equal_bound",()=>c({...normal,value:"7"})==="WITHIN_REPORTED_INTERVAL"],
 ["missing_unit",()=>c({...normal,unit:""})==="NEEDS_REVIEW"],["wrong_unit",()=>c({...normal,unit:"other"})==="NEEDS_REVIEW"],["missing_reference",()=>c({...normal,reference:null})==="NEEDS_REVIEW"],["foreign_reference",()=>c({...normal,reference:{...normal.reference,source:"internet"}})==="NEEDS_REVIEW"],["inapplicable_reference",()=>c({...normal,reference:{...normal.reference,applicabilityVerified:false}})==="NEEDS_REVIEW"],["reversed_range",()=>c({...normal,reference:{...normal.reference,low:"8"}})==="NEEDS_REVIEW"],
 ["ocr_unconfirmed",()=>c({...normal,rowVerified:false})==="NEEDS_REVIEW"],["patient_mismatch",()=>c({...normal,patientMatched:false})==="NEEDS_REVIEW"],["preliminary",()=>c({...normal,status:"preliminary"})==="NEEDS_REVIEW"],["report_disagreement",()=>c({...normal,reportFlag:"H"})==="NEEDS_REVIEW"],
 ["critical_verified",()=>assessObservation({...normal,reportFlag:"critical"}).urgency==="URGENT_LAB_CONTACT"],["critical_persists_without_reference",()=>assessObservation({...normal,reportFlag:"critical",reference:null}).urgency==="URGENT_LAB_CONTACT"],["critical_unverified",()=>assessObservation({...normal,reportFlag:"critical",reportFlagVerified:false,rowVerified:false}).urgency==="URGENT_VERIFY_ORIGINAL"],
 ["qual_expected",()=>c(qual)==="MATCHES_REPORTED_REFERENCE"],["qual_abnormal",()=>c({...qual,value:"positive",reportFlag:"A"})==="DIFFERS_FROM_REPORTED_REFERENCE"],["qual_unknown",()=>c({...qual,value:"+++unknown"})==="NEEDS_REVIEW"],["qual_missing_allowed",()=>c({...qual,reference:{...qual.reference,allowed:null}})==="NEEDS_REVIEW"],
 ["trend_same_context",()=>compareTrend(normal,{...normal,value:"6",collectedAt:"2026-12-02T00:00:00Z"}).delta===1],["trend_different_lab",()=>compareTrend(normal,{...normal,labId:"other",collectedAt:"2026-12-02T00:00:00Z"}).status==="NOT_COMPARABLE"],["trend_different_person",()=>compareTrend(normal,{...normal,patientKey:"other",collectedAt:"2026-12-02T00:00:00Z"}).status==="NOT_COMPARABLE"],["trend_method",()=>compareTrend(normal,{...normal,method:"other",collectedAt:"2026-12-02T00:00:00Z"}).status==="NOT_COMPARABLE"],["trend_no_time_order",()=>compareTrend(normal,normal).status==="NOT_COMPARABLE"],["trend_unreviewed",()=>compareTrend(normal,{...normal,rowVerified:false,collectedAt:"2026-12-02T00:00:00Z"}).status==="NOT_COMPARABLE"]
 ];
 return checks.map(([name,f])=>{try{return {name,pass:f()===true}}catch(e){return {name,pass:false,error:String(e)}}});
}
const results=runTests(); console.log(JSON.stringify(results,null,2)); if(results.some(r=>!r.pass))process.exitCode=1;
