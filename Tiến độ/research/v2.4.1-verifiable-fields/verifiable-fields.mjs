// Standalone office-demo research. No network, model, signatures, workflow or KPI writes.
// The caller must provide the CURRENT trusted fixture registry; this is not an auth boundary.
import * as A from '../v2.4.0-ai-fields/field-assistant-demo.mjs';
const cp=x=>JSON.parse(JSON.stringify(x)),req=(v,m)=>{if(!v)throw Error(m)};
const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
const present=x=>x!=null&&x!=='';
const note=x=>typeof x==='string'&&x.trim().length>0&&x.length<=500;
const baseDeps={source:['owner','issuer','title','scopeText','target','measure','output','quantity','coefficient','due','milestones','acceptanceCriteria'],owner:['title','scopeText','output'],title:['scopeText','target','measure','output'],output:['unit','quantity','milestones','acceptanceCriteria','evidenceType','template'],due:['milestones'],kind:['prior']};
const readOnly=k=>['system','event'].includes(A.fields[k]?.type);
function graph(custom){
 const g=cp(baseDeps),keys=new Set([...Object.keys(A.fields),...Object.keys(custom)]);
 for(const [k,s] of Object.entries(custom)){
  req(Array.isArray(s.dependsOn??[])&&(s.dependsOn??[]).every(x=>keys.has(x)&&x!==k&&!readOnly(x)),'Invalid dependency');
  for(const p of s.dependsOn??[])(g[p]??=[]).push(k);
 }
 const stack=new Set(),done=new Set();
 function walk(k){req(!stack.has(k),'Cyclic dependency');if(done.has(k))return;stack.add(k);for(const n of g[k]??[])walk(n);stack.delete(k);done.add(k)}
 for(const k of keys)walk(k);
 return g;
}
function descendants(g,starts){const seen=new Set(starts),queue=[...starts],out=[];while(queue.length){for(const n of g[queue.shift()]??[])if(!seen.has(n)){seen.add(n);queue.push(n);out.push(n)}}return out}
const eligible=(ctx,d)=>d.synthetic===true&&d.scope==='office_demo'&&d.status==='verified_demo'&&d.active===true&&d.month===ctx.month&&d.occurrence===ctx.occurrence;
const ref=d=>({id:d.id,revision:d.revision,locator:d.locator});
function checkRegistry(ctx,docs){
 req(Array.isArray(docs)&&docs.length<=1000,'Invalid registry');
 const a=docs.filter(d=>eligible(ctx,d));
 for(const d of a)req(/^DEMO-[A-Z0-9_-]{1,100}$/.test(d.id)&&Number.isInteger(d.revision)&&d.revision>0&&note(d.locator)&&d.values&&typeof d.values==='object'&&!Array.isArray(d.values),'Malformed verified source');
 // Different active revisions of the same source ID are not silently prioritized.
 const versions=new Map(),badIds=new Set(),unique=new Map();
 for(const d of a){
  if(versions.has(d.id)&&versions.get(d.id)!==d.revision)badIds.add(d.id);
  versions.set(d.id,d.revision);const k=JSON.stringify([d.id,d.revision,d.locator]);
  if(unique.has(k)&&!eq(unique.get(k),d.values))badIds.add(d.id);
  unique.set(k,d.values);
 }
 return {active:a,badIds};
}
export function prepare(ctx,docs,custom={},mode='auto',key=null){
 graph(custom);
 const {active,badIds}=checkRegistry(ctx,docs),p=A.build(ctx,active,custom,mode,key);
 for(const f of p.fields){
  f.current=cp(ctx.values?.[f.key]??null);
  f.help=readOnly(f.key)||ctx.receipt===true?'explain_check':'suggest_review';
  if(['read_only','not_applicable'].includes(f.status))continue;
  const sources=active.filter(d=>Object.hasOwn(d.values,f.key));
  // A claimed field that fails schema validation cannot disappear behind a valid competing value.
  const invalid=sources.filter(d=>!A.build(ctx,[d],custom,'semi',f.key).fields[0].candidates.length);
  const ambiguous=sources.filter(d=>badIds.has(d.id));
  if(invalid.length||ambiguous.length){
   f.status='blocked_source';f.candidates=[];f.issues=[...invalid.map(d=>({reason:'invalid_value',ref:ref(d)})),...ambiguous.map(d=>({reason:'ambiguous_revision',ref:ref(d)}))];f.message='Review malformed or ambiguous source values before selecting.';
  }
  for(const c of f.candidates)req(c.refs.length>0,'Untraceable candidate');
 }
 return {...p,requested:key,custom:cp(custom),registry:active.map(d=>cp(d))};
}
export function coverage(p){
 const fields=p.fields,offers=fields.flatMap(f=>f.candidates);
 return {fields:fields.length,supported:fields.filter(f=>f.help&&f.status).length,candidates:offers.length,traceable:offers.filter(c=>c.refs.length&&c.refs.every(r=>r.id&&r.revision&&r.locator)).length};
}
function fresh(ctx,docs,custom,p){const v=prepare(ctx,docs,custom,p.mode,p.requested);req(eq(v,p),'Context, source, schema or proposal changed; refresh');return v}
function finish(ctx,out,keys,custom,action,reason){
 const changed=keys.filter(k=>!eq(ctx.values?.[k],out.values?.[k]));
 const affected=descendants(graph(custom),changed).filter(k=>present(out.values?.[k]));
 // All related populated fields must be checked after a genuine change; do not erase values.
 out.reviewNeeded=[...new Set([...(ctx.reviewNeeded??[]).filter(k=>!keys.includes(k)),...affected])];
 out.revision=ctx.revision+1;out.decisions=[...(ctx.decisions??[]),{revision:out.revision,action,fields:[...keys],changed,reason:reason??null}];return out;
}
export function select(ctx,docs,custom,p,selections,confirmed){
 req(confirmed===true&&ctx.receipt!==true,'Explicit user selection required');
 const v=fresh(ctx,docs,custom,p);req(Array.isArray(selections)&&selections.length>0&&selections.length<=v.fields.length,'Invalid selection');
 const keys=selections.map(x=>x.key);req(new Set(keys).size===keys.length,'Duplicate selection');
 const out=cp(ctx);out.values={...(out.values??{})};out.lineage={...(out.lineage??{})};
 for(const s of selections){
  const f=v.fields.find(x=>x.key===s.key);req(f?.status==='suggested'&&!readOnly(s.key),'Unavailable choice');
  const c=f.candidates.find(x=>x.id===s.candidateId);req(c,'Unknown candidate');
  if(present(out.values[s.key])&&!eq(out.values[s.key],c.value))req(s.replace===true,'Replacement requires separate explicit choice');
  out.values[s.key]=cp(c.value);out.lineage[s.key]={kind:'source_demo',refs:cp(c.refs)};
 }
 // Validate chosen values against the final field context, including conditional fields.
 const final=prepare(out,docs,custom,'auto');
 for(const k of keys){const f=final.fields.find(x=>x.key===k);req(f?.status==='suggested'&&f.candidates.some(c=>eq(c.value,out.values[k])),'Selected fields inconsistent in final context')}
 const result=finish(ctx,out,keys,custom,'select_source');
 // A field chosen from a current, consistent source in this same confirmed batch was explicitly reviewed.
 result.reviewNeeded=result.reviewNeeded.filter(k=>!keys.includes(k));return result;
}
export function manual(ctx,docs,custom,key,value,reason,confirmed){
 req(confirmed===true&&ctx.receipt!==true&&note(reason),'Manual change requires explicit user decision and reason');
 const p=prepare(ctx,docs,custom,'semi',key),f=p.fields[0];req(f.status!=='read_only'&&!readOnly(key),'Read-only field');
 const out=cp(ctx);out.values={...(out.values??{})};out.lineage={...(out.lineage??{})};
 if(value==null||value===''){delete out.values[key];delete out.lineage[key]}
 else{
  req(!A.readiness({...ctx,values:{...ctx.values,[key]:value}},custom).issues.some(x=>x.key===key&&['invalid','invalid_prior'].includes(x.reason)),'Invalid manual value');
  out.values[key]=cp(value);out.lineage[key]={kind:'user_declared',reason:reason.trim()};
 }
 return finish(ctx,out,[key],custom,'manual',reason.trim());
}
export function dismiss(ctx,docs,custom,p,key,reason,confirmed){
 req(confirmed===true&&note(reason),'Explicit dismissal required');
 const v=fresh(ctx,docs,custom,p);req(v.fields.some(f=>f.key===key),'Unknown field');
 const out=cp(ctx);out.revision++;out.decisions=[...(out.decisions??[]),{revision:out.revision,action:'dismiss',fields:[key],changed:[],reason:reason.trim()}];return out;
}
export function inspect(ctx,docs,custom={}){
 const p=prepare(ctx,docs,custom,'auto'),issues=[...A.readiness(ctx,custom).issues],v=ctx.values??{};
 for(const f of p.fields){
  if(f.status==='read_only')continue;
  if(['conflict','blocked_source'].includes(f.status))issues.push({key:f.key,reason:f.status});
  if(!present(v[f.key])||f.status==='not_applicable')continue;
  const l=ctx.lineage?.[f.key],current=f.candidates.find(c=>eq(c.value,v[f.key]));
  if(l?.kind==='source_demo'){
   if(f.status!=='suggested'||!current||!eq(l.refs,current.refs))issues.push({key:f.key,reason:'source_recheck'});
  }else issues.push({key:f.key,reason:l?.kind==='user_declared'?'user_value_review':'unrecorded_origin'});
 }
 return {readyForHumanReview:ctx.receipt!==true&&issues.length===0,issues,notApproval:true,coverage:coverage(p)};
}
