// Independent synthetic research prototype; no runtime integration.
export function buildDraftPacket(input) {
  if (!input || input.synthetic !== true) throw Error("Synthetic research input required");
  const {month, revision, expectedRevision, tasks, closed, configuredRoles=[]}=input;
  if (!/^\d{4}-(0[1-9]|1[0-2])$/.test(month)) throw Error("Invalid month");
  if (!Number.isSafeInteger(revision)||revision<0||revision!==expectedRevision) throw Error("Stale revision");
  if (!Array.isArray(tasks)||!Array.isArray(closed)||!Array.isArray(configuredRoles)) throw Error("Invalid input");
  if (closed.includes(month)) throw Error("Closed month: use approved immutable snapshot");
  const normalize=x=>x.normalize("NFC").trim().replace(/\s+/g," ").toLocaleLowerCase("vi");
  const validText=x=>typeof x==="string"&&x.trim().length>0;
  const date=x=>typeof x==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&Number.isFinite(Date.parse(x))&&new Date(x).toISOString().slice(0,10)===x;
  const allowed=new Set(["draft","active","rework","submitted","accepted","canceled"]);
  const roles=new Set([...Array.from({length:12},(_,i)=>"bc"+String(i+1).padStart(2,"0")),...configuredRoles.filter(validText)]);
  const seen=new Set(), candidates=new Map(), warnings=[];
  const all=[], registration=[], followup=[], acceptance=[];
  function row(t,fields) {
    return {taskId:t.id,values:Object.fromEntries(fields.map(f=>[f,Array.isArray(t[f])?[...t[f]]:t[f]])), lineage:Object.fromEntries(fields.map(f=>[f,{entity:"task",id:t.id,field:f,month,revision}]))};
  }
  for (const item of tasks) {
    if (!item || typeof item!=="object") throw Error("Invalid task");
    if (item.month!==month) continue;
    const t={...item};
    if (!validText(t.id)||!validText(t.title)||!validText(t.owner)||!validText(t.output)||!date(t.due)||!allowed.has(t.stage)) throw Error("Invalid task fields");
    if (seen.has(t.id)) throw Error("Duplicate task ID: "+t.id);
    seen.add(t.id);
    if (!Array.isArray(t.sources)||!t.sources.length||!t.sources.every(validText)) throw Error("Missing source references");
    t.sources=[...new Set(t.sources.map(s=>s.trim()))];
    if (!roles.has(t.owner)) warnings.push({kind:"unresolved_role",taskIds:[t.id]});
    if (t.stage!=="canceled") {
      const key=JSON.stringify([t.owner,normalize(t.title),normalize(t.output),t.due]);
      if (candidates.has(key)) warnings.push({kind:"possible_duplicate",taskIds:[candidates.get(key),t.id]});
      else candidates.set(key,t.id);
    }
    const fields=["title","owner","sources","output","due","stage"];
    all.push(row(t,fields));
    if(t.stage!=="canceled") registration.push(row(t,fields));
    if(["active","rework","submitted"].includes(t.stage)) followup.push(row(t,fields));
    if(t.stage==="accepted") acceptance.push(row(t,fields));
  }
  const order=(a,b)=>a.values.due.localeCompare(b.values.due)||a.taskId.localeCompare(b.taskId);
  [all,registration,followup,acceptance].forEach(a=>a.sort(order));
  const workspaces=Object.fromEntries([...roles].map(r=>[r,all.filter(x=>x.values.owner===r).map(x=>x.taskId)]));
  const unresolved=all.filter(x=>!roles.has(x.values.owner)).map(x=>x.taskId);
  return {schema:1,synthetic:true,status:"draft_only",month,revision,counts:{agency:all.length,registration:registration.length,followup:followup.length,acceptance:acceptance.length,unresolved:unresolved.length},forms:{registration,followup,acceptance},workspaces,unresolved,warnings,officialRating:null};
}
