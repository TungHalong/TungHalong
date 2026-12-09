// TIEN DO V0.9 - versioned declarative configuration, synthetic-only prototype.
export const policy = (() => {
 const clone=x=>JSON.parse(JSON.stringify(x));
 const assert=(v,m)=>{if(!v)throw Error(m)};
 const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
 const text=(x,n=300)=>{assert(typeof x==="string"&&x.trim()&&x.length<=n,"Missing or oversized text");return x.trim()};
 const id=x=>{assert(typeof x==="string"&&/^[a-z][a-z0-9_]{0,39}$/.test(x)&&!["constructor","prototype","__proto__"].includes(x),"Invalid ID");return x};
 const month=x=>{assert(typeof x==="string"&&/^\d{4}-(0[1-9]|1[0-2])$/.test(x),"Invalid month");return x};
 const date=x=>{assert(typeof x==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(x),"Invalid date");const d=new Date(x+"T00:00:00Z");assert(Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===x,"Invalid date");return x};
 const object=(x,keys)=>{assert(x&&typeof x==="object"&&!Array.isArray(x)&&Object.keys(x).every(k=>keys.includes(k)),"Unknown property");return x};
 const list=(x,n)=>{assert(Array.isArray(x)&&x.length<=n,"Invalid or oversized list");return x};
 const unique=x=>{assert(new Set(x).size===x.length,"Duplicate ID or value");return x};
 const rows=(xs,n,f)=>{const r=list(xs,n).map(f);unique(r.map(x=>x.id));return r};
 const ref=(xs,k)=>{id(k);assert(xs.some(x=>x.id===k),"Unknown reference: "+k);return k};
 const scope=x=>{assert(["collective","individual"].includes(x),"Invalid scope");return x};
 const demo=x=>{assert(typeof x==="string"&&/^DEMO-[A-Z0-9_-]{1,40}$/.test(x),"Synthetic identifiers only");return x};
 const keys=["sources","roles","domains","duties","products","criteria","templates","rules","flows"];
 function orderedFlows(flows){
  const pending=[...flows],out=[];
  while(pending.length){const i=pending.findIndex(f=>!pending.some(g=>g.to===f.from));assert(i>=0,"Flow cycle");out.push(pending.splice(i,1)[0])}
  return out;
 }
 function validate(raw){
  object(raw,["schema","name",...keys]);assert(raw.schema===1&&JSON.stringify(raw).length<=500000,"Invalid schema or package too large");
  const sources=rows(raw.sources,100,x=>{object(x,["id","number","issuer","clause"]);return {id:id(x.id),number:text(x.number),issuer:text(x.issuer),clause:text(x.clause,500)}});
  assert(sources.length,"Source required");
  const common=x=>({id:id(x.id),name:text(x.name),source:ref(sources,x.source)});
  const roles=rows(raw.roles,100,x=>{object(x,["id","name","source"]);return common(x)});
  const domains=rows(raw.domains,200,x=>{object(x,["id","name","source","parent"]);return {...common(x),parent:x.parent==null?null:id(x.parent)}});
  const dm=new Map(domains.map(x=>[x.id,x]));
  for(const x of domains){const seen=new Set([x.id]);let p=x.parent;while(p!==null){assert(dm.has(p)&&!seen.has(p),"Domain cycle or missing parent");seen.add(p);p=dm.get(p).parent}}
  const duties=rows(raw.duties,1000,x=>{object(x,["id","name","source","domain","roles"]);return {...common(x),domain:ref(domains,x.domain),roles:unique(list(x.roles,100).map(k=>ref(roles,k)))}});
  const products=rows(raw.products,3000,x=>{object(x,["id","name","source","duty","unit","acceptance"]);return {...common(x),duty:ref(duties,x.duty),unit:text(x.unit,80),acceptance:text(x.acceptance,600)}});
  const criteria=rows(raw.criteria,300,x=>{object(x,["id","name","source","scope","domain","mode"]);const sc=scope(x.scope);assert(x.mode==="manual_evidence"||(sc==="collective"&&x.mode==="work_summary"),"Only collective work summaries or manual evidence");return {...common(x),scope:sc,domain:ref(domains,x.domain),mode:x.mode}});
  const templates=rows(raw.templates,100,x=>{
   object(x,["id","name","source","scope","domain","criteria","fields","importInfo"]);const sc=scope(x.scope),dom=ref(domains,x.domain);
   let importInfo;
   if(own(x,"importInfo")){
    const i=object(x.importInfo,["kind","sha256","status"]);
    assert(["docx","xlsx","pdf"].includes(i.kind)&&typeof i.sha256==="string"&&/^[0-9a-f]{64}$/.test(i.sha256)&&i.status==="draft_unverified","Invalid template provenance");
    importInfo={kind:i.kind,sha256:i.sha256,status:i.status};
   }
   const fields=list(x.fields,100).map(f=>{object(f,["key","label","section","subsection","type","required","options","sourceField"]);assert(["text","textarea","number","integer","percent","date","boolean","select","multiselect"].includes(f.type)&&typeof f.required==="boolean","Invalid field");const choice=["select","multiselect"].includes(f.type);const options=choice?unique(list(f.options,50).map(v=>text(v,100))):[];assert(!choice||options.length,"Options required");let sourceField;
    if(own(f,"sourceField")){
     assert(importInfo,"Field provenance needs template provenance");
     const o=object(f.sourceField,["candidateKey","kind","marker","locations"]);
     assert(["explicit_marker","blank_label_hint"].includes(o.kind),"Invalid detection kind");
     const candidateKey=id(o.candidateKey),locations=unique(list(o.locations,2000).map(l=>text(l,300)));
     assert(locations.length,"Source location required");
     if(o.kind==="explicit_marker"){assert(typeof o.marker==="string"&&/^[A-Z][A-Z0-9_]{0,39}$/.test(o.marker)&&o.marker.toLowerCase()===candidateKey,"Invalid source marker")}
     else assert(o.marker===null,"Hints have no confirmed marker");
     sourceField={candidateKey,kind:o.kind,marker:o.marker,locations};
    }
    return {key:id(f.key),label:text(f.label,120),section:text(f.section,120),subsection:text(f.subsection,120),type:f.type,required:f.required,options,...(sourceField?{sourceField}:{})}
   });
   unique(fields.map(f=>f.key));unique(fields.filter(f=>f.sourceField).map(f=>f.sourceField.candidateKey));assert(fields.length,"Empty form");
   const cs=unique(list(x.criteria,300).map(k=>{ref(criteria,k);const c=criteria.find(y=>y.id===k);assert(c.scope===sc&&c.domain===dom,"Criterion scope/domain mismatch");return k}));
   return {...common(x),scope:sc,domain:dom,criteria:cs,fields,...(importInfo?{importInfo}:{})};
  });
  const rules=rows(raw.rules,300,x=>{
   object(x,["id","name","source","criterion","products","metric"]);ref(criteria,x.criterion);const c=criteria.find(y=>y.id===x.criterion);assert(c.scope==="collective"&&c.mode==="work_summary","No automatic individual evaluation");assert(["accepted_count","accepted_pct","ontime_pct"].includes(x.metric),"Unsupported metric");
   const ps=unique(list(x.products,3000).map(k=>{ref(products,k);assert(duties.find(d=>d.id===products.find(p=>p.id===k).duty).domain===c.domain,"Product domain mismatch");return k}));assert(ps.length,"Products required");return {...common(x),criterion:c.id,products:ps,metric:x.metric};
  });
  const flows=rows(raw.flows??[],200,x=>{
   object(x,["id","name","source","from","to","map"]);const from=ref(templates,x.from),to=ref(templates,x.to);
   const a=templates.find(t=>t.id===from),b=templates.find(t=>t.id===to);
   assert(from!==to&&a.scope===b.scope,"Flow must keep same scope and distinct forms");
   const map=list(x.map,100).map(m=>{
    object(m,["from","to"]);const src=a.fields.find(y=>y.key===m.from),dst=b.fields.find(y=>y.key===m.to);
    assert(src&&dst&&src.type===dst.type&&(!dst.required||src.required),"Incompatible flow fields");
    if(["select","multiselect"].includes(src.type))assert(src.options.every(o=>dst.options.includes(o)),"Incompatible flow choices");
    return {from:src.key,to:dst.key};
   });
   assert(map.length,"Empty mapping");unique(map.map(m=>m.to));
   assert(b.fields.filter(y=>y.required).every(y=>map.some(m=>m.to===y.key)),"Map all required target fields");
   return {...common(x),from,to,map};
  });
  unique(flows.map(x=>x.to));orderedFlows(flows);
  return {schema:1,name:text(raw.name),sources,roles,domains,duties,products,criteria,templates,rules,flows};
 }
 function diff(old,next){const n=validate(next),o=old?validate(old):null;return Object.fromEntries(keys.map(k=>{const a=o?.[k]??[],b=n[k],m=new Map(a.map(x=>[x.id,x]));return [k,{added:b.filter(x=>!m.has(x.id)).map(x=>x.id),removed:a.filter(x=>!b.some(y=>y.id===x.id)).map(x=>x.id),changed:b.filter(x=>m.has(x.id)&&JSON.stringify(m.get(x.id))!==JSON.stringify(x)).map(x=>x.id)}]}))}
 function init(s){if(!s.policy)s.policy={schema:1,next:1,versions:[],bindings:[],links:[],records:[],snapshots:[],audit:[]};assert(s.policy.schema===1,"Unsupported policy state");return s}
 const active=(s,m)=>s.policy.versions.filter(v=>v.status==="confirmed_demo"&&v.effective<=m).sort((a,b)=>b.effective.localeCompare(a.effective))[0]??null;
 const bound=(s,m)=>{const b=s.policy.bindings.find(x=>x.month===m);return b?s.policy.versions.find(v=>v.id===b.version):null};
 const locked=(s,m)=>s.closed.includes(m)||s.policy.snapshots.some(x=>x.month===m)||!!s.review?.snapshots?.some(x=>x.month===m);
 const audit=(s,d,type,details)=>s.policy.audit.push({seq:s.policy.audit.length+1,day:d,type,details:clone(details)});
 function values(t,raw){object(raw,t.fields.map(f=>f.key));return Object.fromEntries(t.fields.map(f=>{let v=own(raw,f.key)?raw[f.key]:null;if(v===null||v===undefined||v===""||(f.type==="multiselect"&&Array.isArray(v)&&v.length===0)){assert(!f.required,"Required: "+f.label);return [f.key,null]}if(f.type==="number")assert(typeof v==="number"&&Number.isFinite(v),"Invalid number");else if(f.type==="integer")assert(Number.isSafeInteger(v),"Invalid integer");else if(f.type==="percent")assert(typeof v==="number"&&Number.isFinite(v)&&v>=0&&v<=100,"Percent must be 0–100");else if(f.type==="multiselect"){v=unique(list(v,50));assert(v.every(x=>f.options.includes(x)),"Invalid multiple choice");v=f.options.filter(x=>v.includes(x))}else if(f.type==="boolean")assert(typeof v==="boolean","Invalid boolean");else if(f.type==="date")date(v);else if(f.type==="select")assert(f.options.includes(v),"Invalid choice");else v=text(v,4000);return [f.key,v]}))}
 // The synchronization is transactional: only a fully validated copy is returned.
 function project(s,m,d){
  const v=bound(s,m);assert(v&&!locked(s,m),"Period missing or locked");
  const p=s.policy;const flows=orderedFlows(v.pack.flows??[]),result={created:0,updated:0,skipped:0};
  for(const f of flows){
   const t=v.pack.templates.find(x=>x.id===f.to);
   const sources=p.records.filter(r=>r.month===m&&r.version===v.id&&r.template===f.from);
   for(const a of sources){
    const subject=demo(a.subject),role=t.scope==="individual"?ref(v.pack.roles,a.role):null;
    assert(a.scope===t.scope&&a.role===role,"Source scope mismatch");
    const vals=values(t,Object.fromEntries(f.map.map(x=>[x.to,clone(a.values[x.from]??null)])));
    const origin={flow:f.id,sourceRecord:a.id,sourceRevision:a.revision,sourceTemplate:a.template,sourceRef:a.ref};
    const prev=p.records.find(r=>r.month===m&&r.template===t.id&&r.subject===subject&&r.role===role);
    if(prev){
     assert(prev.version===v.id&&prev.origin?.flow===f.id&&prev.origin.sourceRecord===a.id,"Existing target conflict; no overwrite");
     if(JSON.stringify(prev.values)===JSON.stringify(vals)&&JSON.stringify(prev.origin)===JSON.stringify(origin)){result.skipped++;continue}
     prev.values=vals;prev.origin=origin;prev.ref=a.ref;prev.revision++;prev.updated=d;result.updated++;
    }else{
     assert(p.records.length<10000,"Record limit");
     p.records.push({id:"R"+p.next++,month:m,version:v.id,template:t.id,scope:t.scope,subject,role,values:vals,ref:a.ref,origin,revision:1,updated:d});result.created++;
    }
   }
  }
  return result;
 }
 function previewSync(state,m,d){month(m);date(d);const s=init(clone(state));return project(s,m,d)}
 function current(s,m,d){
  const v=bound(s,m);if(!v)return {month:m,day:d,version:null,metrics:[],records:[],officialRating:null};
  const ts=s.tasks.filter(t=>t.month===m),ls=s.policy.links.filter(x=>x.month===m),by=new Map(ts.map(t=>[t.id,t]));
  const metrics=v.pack.rules.map(r=>{
   const linked=ls.filter(l=>r.products.includes(l.product)).map(l=>by.get(l.task)).filter(Boolean);
   const approved=linked.filter(t=>!["draft","canceled"].includes(t.stage)&&t.original?.day<=d);
   const accepted=approved.filter(t=>t.stage==="accepted"&&t.accepted?.day<=d);
   const due=approved.filter(t=>t.original.due<=d);
   const numerator=r.metric==="ontime_pct"?due.filter(t=>t.stage==="accepted"&&t.accepted?.day<=t.original.due&&t.accepted.day<=d).length:accepted.length;
   const denominator=r.metric==="accepted_count"?null:r.metric==="ontime_pct"?due.length:approved.length;
   return {id:r.id,name:r.name,metric:r.metric,numerator,denominator,value:r.metric==="accepted_count"?numerator:denominator?Math.round(10000*numerator/denominator)/100:null,canceled:linked.filter(t=>t.stage==="canceled").length,drafts:linked.filter(t=>t.stage==="draft").length};
  });
  return {month:m,day:d,version:v.id,metrics,linked:ls.length,unlinked:ts.filter(t=>!ls.some(l=>l.task===t.id)).length,records:clone(s.policy.records.filter(r=>r.month===m)),officialRating:null};
 }
 function report(state,m,d){const s=init(clone(state));month(m);date(d);const snap=s.policy.snapshots.find(x=>x.month===m);return snap?{...clone(snap.data),locked:true}:{...current(s,m,d),locked:locked(s,m)}}
 function freeze(state,m,d){const s=init(clone(state));month(m);date(d);assert(locked(s,m),"Underlying period must be closed");if(bound(s,m)&&!s.policy.snapshots.some(x=>x.month===m)){s.policy.snapshots.push({month:m,day:d,data:current(s,m,d)});audit(s,d,"policy_freeze",{month:m})}return s}
 function apply(state,c,d){
  date(d);const s=init(clone(state)),p=s.policy;assert(c.synthetic===true,"Synthetic configuration only");
  if(c.type==="policy_import"){
   assert(!p.versions.some(v=>v.status==="draft"),"Discard or confirm existing draft");assert(p.versions.length<30,"Version limit; archive required");const pack=validate(c.pack);p.versions.push({id:"P"+p.next++,status:"draft",revision:1,created:d,pack});
  }else if(c.type==="policy_replace_draft"){
   const v=p.versions.find(x=>x.id===c.id&&x.status==="draft");assert(v,"Draft missing");
   assert(c.expectedRevision===(v.revision??1),"Draft changed; reload");
   v.pack=validate(c.pack);v.revision=(v.revision??1)+1;v.updated=d;
  }else if(c.type==="policy_discard"){
   const v=p.versions.find(x=>x.id===c.id&&x.status==="draft");assert(v,"Draft missing");v.status="discarded";v.ref=text(c.ref);
  }else if(c.type==="policy_confirm"){
   const v=p.versions.find(x=>x.id===c.id&&x.status==="draft"),m=month(c.effective);assert(v,"Draft missing");assert(c.expectedRevision===undefined||c.expectedRevision===(v.revision??1),"Draft changed; reload");assert(m>=d.slice(0,7)&&!p.versions.some(x=>x.status==="confirmed_demo"&&x.effective>=m)&&!p.bindings.some(x=>x.month>=m)&&!s.closed.some(x=>x>=m)&&!s.review?.snapshots?.some(x=>x.month>=m),"Retroactive/locked version");v.pack=validate(v.pack);v.status="confirmed_demo";v.effective=m;v.ref=text(c.ref);v.confirmedDay=d;
  }else if(c.type==="policy_bind"){
   const m=month(c.month),v=active(s,m);assert(m>=d.slice(0,7)&&v&&!bound(s,m)&&!locked(s,m),"Period cannot be bound");assert(!s.kpi?.baselines?.some(x=>x.month===m)&&!s.kpi?.weeks?.some(x=>x.month===m)&&!s.snapshots.some(x=>x.month===m),"Plan already locked");p.bindings.push({month:m,version:v.id,ref:text(c.ref),day:d});
  }else if(c.type==="policy_link"){
   const t=s.tasks.find(x=>x.id===c.task);assert(t&&t.stage!=="canceled"&&!locked(s,t.month),"Task missing or locked");const v=bound(s,t.month);assert(v&&!p.links.some(x=>x.task===t.id),"No binding or task already linked");ref(v.pack.products,c.product);p.links.push({task:t.id,month:t.month,version:v.id,product:c.product,ref:text(c.ref),day:d});
  }else if(c.type==="policy_sync"){
   const m=month(c.month),evidence=text(c.ref);const result=project(s,m,d);
   audit(s,d,c.type,{month:m,ref:evidence,...result});return {state:s,result};
  }else if(c.type==="policy_record"){
   const m=month(c.month),v=bound(s,m);assert(v&&!locked(s,m),"Period missing or locked");const t=v.pack.templates.find(x=>x.id===c.template);assert(t,"Form missing");assert(!(v.pack.flows??[]).some(f=>f.to===t.id),"Derived form is read-only; edit source then synchronize");const subject=demo(c.subject),role=t.scope==="individual"?ref(v.pack.roles,c.role):null;const vals=values(t,c.values),evidence=text(c.ref);const prev=p.records.find(r=>r.month===m&&r.template===t.id&&r.subject===subject&&r.role===role);
   if(prev){assert(c.expectedRevision===prev.revision,"Stale record");prev.values=vals;prev.ref=evidence;prev.revision++;prev.updated=d}
   else{assert(c.expectedRevision===0&&p.records.length<10000,"Invalid revision or record limit");p.records.push({id:"R"+p.next++,month:m,version:v.id,template:t.id,scope:t.scope,subject,role,values:vals,ref:evidence,revision:1,updated:d})}
  }else throw Error("Unsupported policy command");
  audit(s,d,c.type,{id:c.id??null,month:c.month??null,task:c.task??null,template:c.template??null});
  return {state:s,result:{created:0,updated:0,skipped:0}};
 }
 return {init,validate,diff,active,bound,report,freeze,previewSync,apply};
})();
