import {validDay,dayOf,summarizeVisits,exportStatus,measurementStatus} from "./encounter-core.mjs";
const fixtures=[
  {
    "id": "V1",
    "revision": 1,
    "status": "approved",
    "patientKey": "DEMO-A",
    "unitPath": [
      "D1",
      "C1",
      "B1"
    ],
    "visitedAt": "2026-12-04T18:00:00Z",
    "group": "DERM",
    "visitType": "new",
    "disposition": "unit_care"
  },
  {
    "id": "V2",
    "revision": 1,
    "status": "approved",
    "patientKey": "DEMO-A",
    "unitPath": [
      "D1",
      "C1",
      "B1"
    ],
    "visitedAt": "2026-12-05T09:00:00+07:00",
    "group": "DERM",
    "visitType": "follow_up",
    "disposition": "advice"
  },
  {
    "id": "V3",
    "revision": 1,
    "status": "approved",
    "patientKey": "DEMO-B",
    "unitPath": [
      "D1",
      "C2",
      "B2"
    ],
    "visitedAt": "2026-12-05T11:00:00+07:00",
    "group": "RESP",
    "visitType": "new",
    "disposition": "referral"
  },
  {
    "id": "V4",
    "revision": 1,
    "status": "draft",
    "unitPath": [
      "D1",
      "C2",
      "B2"
    ],
    "visitedAt": "2026-12-05T11:00:00+07:00"
  },
  {
    "id": "V5",
    "revision": 1,
    "status": "approved",
    "patientKey": "DEMO-C",
    "unitPath": [
      "D1",
      "C1",
      "B1"
    ],
    "visitedAt": "2026-12-05T12:00:00+07:00",
    "group": "GI",
    "visitType": "new",
    "disposition": "unit_care"
  },
  {
    "id": "V5",
    "revision": 2,
    "status": "void"
  },
  {
    "id": "V6",
    "revision": 1,
    "status": "approved",
    "patientKey": "DEMO-D",
    "unitPath": [
      "D2",
      "C3"
    ],
    "visitedAt": "2026-12-05T12:00:00+07:00",
    "group": "GI",
    "visitType": "new",
    "disposition": "emergency_referral"
  },
  {
    "id": "V7",
    "revision": 1,
    "status": "approved",
    "patientKey": "DEMO-E",
    "unitPath": [
      "D1",
      "C2",
      "B2"
    ],
    "visitedAt": "2026-12-06T00:00:00+07:00",
    "group": "GI",
    "visitType": "new",
    "disposition": "unit_care"
  }
]
;
function runTests(){
 const scope={role:"synthetic_dashboard_reviewer",unitIds:["D1","C1","C2","B1","B2"]},f={from:"2026-12-05",to:"2026-12-05"},s=(rows=fixtures,filter=f,a=scope)=>summarizeVisits(rows,filter,a),out=s(),m={status:"measured",value:37,unit:"C",method:"demo",measuredAt:"2026-12-05T09:00:00+07:00"};
 const checks=[
 ["timezone_day",()=>dayOf(fixtures[0].visitedAt)==="2026-12-05"],["invalid_calendar",()=>dayOf("2026-02-30T01:00:00Z")===null],["missing_offset",()=>dayOf("2026-12-05T01:00:00")===null],
 ["visit_count",()=>out.visits===3],["unique_patient_count",()=>out.uniquePatients===2],["new_followup",()=>out.newVisits===2&&out.followUps===1],["draft_excluded",()=>out.drafts===1],["void_excluded",()=>!out.byGroup.GI],["referral",()=>out.referrals===1&&out.emergencyReferrals===0],["unit_care",()=>out.unitCare===1],["group_counts",()=>out.byGroup.DERM===2&&out.byGroup.RESP===1],["day_count",()=>out.byDay["2026-12-05"]===3],
 ["scope_exclusion",()=>s(fixtures,{...f,unitId:"D2"}).state==="DENIED"],["no_scope",()=>s(fixtures,f,null).state==="DENIED"],["company_filter",()=>s(fixtures,{...f,unitId:"C1"}).visits===2],["platoon_filter",()=>s(fixtures,{...f,unitId:"B2"}).visits===1],["period_filter",()=>s(fixtures,{from:"2026-12-06",to:"2026-12-06"}).visits===1],
 ["reverse_dates",()=>s(fixtures,{from:"2026-12-06",to:"2026-12-05"}).state==="INVALID_FILTER"],["invalid_date_range",()=>s(fixtures,{from:"2026-02-30",to:"2026-12-05"}).state==="INVALID_FILTER"],["duplicate_revision",()=>s([...fixtures,fixtures[0]]).state==="DUPLICATE_REVISION"],
 ["revision_replaces",()=>s([...fixtures,{...fixtures[0],revision:2,group:"RESP"}]).byGroup.RESP===2],["invalid_group",()=>s([{...fixtures[0],group:"__proto__"}]).state==="INVALID_GROUP"],["missing_patient",()=>s([{...fixtures[0],patientKey:""}]).state==="INVALID_APPROVED_ROW"],["no_identity_in_output",()=>!JSON.stringify(out).includes("DEMO-A")],
 ["official_export_blocked",()=>exportStatus({internal_id:"F01",status:"pending"},"official").state==="BLOCKED_OFFICIAL_EXPORT"],["fake_approved_still_blocked",()=>exportStatus({internal_id:"F01",status:"approved",hash:"fake"},"official").state==="BLOCKED_OFFICIAL_EXPORT"],["preview_watermarked",()=>exportStatus({internal_id:"F01"},"preview").watermark.includes("KHÔNG CÓ GIÁ TRỊ")],
 ["measured",()=>measurementStatus(m)==="RECORDED_NOT_CLINICALLY_INTERPRETED"],["not_measured",()=>measurementStatus({status:"not_measured",value:null,reason:"no device"})==="NOT_MEASURED"],["no_fake_zero",()=>measurementStatus({status:"not_measured",value:0,reason:"no device"})==="REVIEW"],["missing_measurement_unit",()=>measurementStatus({...m,unit:""})==="REVIEW"],["missing_method",()=>measurementStatus({...m,method:""})==="REVIEW"]
 ];
 return checks.map(([name,fn])=>{try{return {name,pass:fn()===true}}catch(e){return {name,pass:false,error:String(e)}}});
}
const results=runTests(); console.log(JSON.stringify(results,null,2)); if(results.some(r=>!r.pass))process.exitCode=1;
