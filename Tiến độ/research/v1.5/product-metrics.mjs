// Synthetic collective administrative research only.
export function summarizeProducts(input) {
  if (!input || input.synthetic !== true || input.scope !== "collective_administrative_demo") throw Error("Research scope only");
  const {period,asOf,config,rows}=input;
  const validDate=x=>typeof x==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&Number.isFinite(Date.parse(x))&&new Date(x).toISOString().slice(0,10)===x;
  const text=x=>typeof x==="string"&&x.trim().length>0;
  const count=x=>Number.isSafeInteger(x)&&x>=0&&x<=1000000;
  if (!/^\d{4}-(0[1-9]|1[0-2])$/.test(period)||!validDate(asOf)||asOf.slice(0,7)!==period) throw Error("Invalid reporting period");
  if (!config||!text(config.version)||config.status!=="synthetic_reviewed"||!Array.isArray(config.products)) throw Error("Unreviewed demo catalog");
  const catalog=new Map();
  for(const p of config.products) {
    if(!p||!text(p.id)||!count(p.unitsMilli)||p.unitsMilli===0||catalog.has(p.id)) throw Error("Invalid product catalog");
    catalog.set(p.id,p.unitsMilli);
  }
  if(!Array.isArray(rows)||rows.length>10000)throw Error("Invalid rows");
  const ids=new Set(),evidenceIds=new Set(),excluded=[],metrics={baseline:{planned:0,due:0,verified:0,verifiedDue:0,onTimeOriginal:0,onTimeCurrent:0},additional:{planned:0,due:0,verified:0,verifiedDue:0,onTimeOriginal:0,onTimeCurrent:0}};
  for(const r of rows) {
    if(!r||!text(r.id)||ids.has(r.id)) throw Error("Duplicate or invalid task ID");
    ids.add(r.id);
    if(r.period!==period){excluded.push({id:r.id,reason:"other_period"});continue}
    if(r.configVersion!==config.version)throw Error("Catalog version mismatch");
    if(!catalog.has(r.productId)||!count(r.quantity)||r.quantity===0||!["baseline","additional"].includes(r.kind)||!validDate(r.originalDue)||!validDate(r.currentDue)||!Array.isArray(r.acceptances))throw Error("Invalid task row");
    const factor=catalog.get(r.productId),m=metrics[r.kind];
    if(!["approved","draft","canceled"].includes(r.planStatus))throw Error("Invalid plan status");
    if(r.planStatus!=="approved"){excluded.push({id:r.id,reason:r.planStatus});continue}
    if(r.currentDue!==r.originalDue&&r.deadlineChangeReviewed!==true)throw Error("Unreviewed deadline adjustment");
    m.planned+=r.quantity*factor;
    const due=r.currentDue<=asOf;
    if(due)m.due+=r.quantity*factor;
    let totalAccepted=0;
    for(const a of r.acceptances) {
      if(!a||!text(a.id)||evidenceIds.has(a.id))throw Error("Duplicate or invalid acceptance ID");
      evidenceIds.add(a.id);
      if(!count(a.quantity)||a.quantity===0||!validDate(a.date)||!["pending","verified","rejected"].includes(a.status))throw Error("Invalid acceptance");
      if(a.status!=="verified")continue;
      if(!text(a.evidenceRef)||!text(a.reviewRef))throw Error("Verified acceptance needs evidence and review reference");
      totalAccepted+=a.quantity;
      if(totalAccepted>r.quantity)throw Error("Verified quantity exceeds approved quantity");
      if(a.date>asOf)continue;
      const value=a.quantity*factor;
      m.verified+=value;
      if(due)m.verifiedDue+=value;
      if(a.date<=r.originalDue)m.onTimeOriginal+=value;
      if(a.date<=r.currentDue)m.onTimeCurrent+=value;
    }
  }
  const ratio=(a,b)=>b===0?null:a/b*100;
  return {schema:1,synthetic:true,scope:input.scope,period,asOf,configVersion:config.version,
    metrics:Object.fromEntries(Object.entries(metrics).map(([k,m])=>[k,{...m,unit:"milli_standard_product",completionPct:ratio(m.verified,m.planned),dueCompletionPct:ratio(m.verifiedDue,m.due),onTimeOriginalPctOfVerified:ratio(m.onTimeOriginal,m.verified),onTimeCurrentPctOfVerified:ratio(m.onTimeCurrent,m.verified)}])),
    excluded,officialRating:null,decision:"human_review_required"};
}
