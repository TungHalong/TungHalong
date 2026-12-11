// Synthetic office-form research; no model access, network, or workflow writes.
const cp=x=>JSON.parse(JSON.stringify(x)), req=(v,m)=>{if(!v)throw Error(m)};
const nonempty=x=>typeof x==='string'&&x.trim().length>0&&x.length<=2000;
const date=x=>typeof x==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&Number.isFinite(Date.parse(x+'T00:00:00Z'))&&new Date(x+'T00:00:00Z').toISOString().slice(0,10)===x;
const canon=x=>Array.isArray(x)?x.map(canon):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canon(x[k])])):x;
const eq=(a,b)=>JSON.stringify(canon(a))===JSON.stringify(canon(b));
export const fields=Object.freeze(Object.fromEntries([
 ['title','text',1],['scopeText','text',1],['source','text',1],['owner','text',1],['issuer','text',0],['target','text',1],['measure','text',1],['output','text',1],['unit','text',1],['quantity','integer',1],['coefficient','decimal',0],['kind','kind',1],['prior','text',0],['due','date',1],['milestones','milestones',0],['acceptanceCriteria','text',1],['evidenceType','text',1],['template','text',0],['note','text',0],
 ['taskId','system',0],['month','system',0],['occurrence','system',0],['receiptActor','event',0],['recorder','event',0],['receiptDate','event',0],['receiptEvidence','event',0],['receiptStatus','event',0],['approval','event',0],['signature','event',0],['actualResult','event',0]
].map(([k,type,required])=>[k,Object.freeze({type,required:!!required})])));
const deps={title:['scopeText','target','measure','output','unit','quantity','milestones','acceptanceCriteria','evidenceType','template'],source:['owner','issuer','target','measure','quantity','coefficient','due','milestones','acceptanceCriteria'],output:['unit','quantity','milestones','acceptanceCriteria','evidenceType','template'],kind:['prior'],due:['milestones'],owner:['title','scopeText','output']};
const generic=/^(thực hiện nhiệm vụ|hoàn thành tốt nhiệm vụ|làm tốt công tác|đúng quy định|đạt yêu cầu|công việc|báo cáo|sản phẩm|đầy đủ|tốt|kiểm tra|rà soát)[.! ]*$/iu;
function registry(custom={}){
 const out={...fields};
 for(const [k,v] of Object.entries(custom)){req(/^custom_[a-z0-9_]{1,60}$/.test(k)&&['text','integer','decimal','date','enum'].includes(v.type),'Invalid custom schema');if(v.type==='enum')req(Array.isArray(v.options)&&v.options.length>0&&v.options.every(nonempty),'Missing enum options');out[k]={type:v.type,required:v.required===true,options:v.options??[]}}
 return out;
}
function valid(v,s,m,values={}){
 switch(s.type){
 case 'text':return nonempty(v);
 case 'integer':return Number.isInteger(v)&&v>0&&v<=10000;
 case 'decimal':return typeof v==='number'&&Number.isFinite(v)&&v>=.1&&v<=100&&Math.abs(v*100-Math.round(v*100))<1e-8;
 case 'date':return date(v)&&v.startsWith(m+'-');
 case 'kind':return ['planned','extra','carry'].includes(v);
 case 'enum':return s.options.includes(v);
 case 'milestones':return Array.isArray(v)&&v.length>0&&v.length<=30&&v.every(x=>nonempty(x.title)&&date(x.due)&&x.due.startsWith(m+'-')&&(!values.due||x.due<=values.due)&&Number.isInteger(x.weight)&&x.weight>0)&&v.reduce((s,x)=>s+x.weight,0)===100;
 default:return false;
 }
}
export function build(ctx,docs,custom={},mode='auto',requested=null){
 req(ctx.synthetic===true&&ctx.scope==='office_demo'&&/^DEMO-[A-Z0-9_-]+$/.test(ctx.occurrence)&&/^\d{4}-(0[1-9]|1[0-2])$/.test(ctx.month)&&Number.isInteger(ctx.revision)&&ctx.revision>=0,'Synthetic context required');
 req(['auto','semi','pro'].includes(mode),'Invalid mode');
 const schema=registry(custom),keys=mode==='auto'?Object.keys(schema):[requested];req(keys.every(k=>Object.hasOwn(schema,k)),'Unknown field');
 const eligible=docs.filter(d=>d.synthetic===true&&d.scope==='office_demo'&&d.status==='verified_demo'&&d.month===ctx.month&&d.occurrence===ctx.occurrence&&d.active===true&&nonempty(d.id)&&Number.isInteger(d.revision)&&d.revision>0&&nonempty(d.locator));
 return {context:cp(ctx),mode,fields:keys.map(k=>{
  const s=schema[k],values=ctx.values??{};
  if(['system','event'].includes(s.type)||ctx.receipt===true)return {key:k,status:'read_only',candidates:[],message:'Explain or check existing record; never generate event facts or modify received record.'};
  if(k==='prior'&&values.kind!=='carry')return {key:k,status:'not_applicable',candidates:[]};
  const candidates=[];
  for(const d of eligible){const v=d.values?.[k];if(!valid(v,s,ctx.month,values))continue;if(k==='prior'&&!(ctx.validPriorIds??[]).includes(v))continue;
   const prev=candidates.find(c=>eq(c.value,v)),ref={id:d.id,revision:d.revision,locator:d.locator};
   if(prev){if(!prev.refs.some(x=>eq(x,ref)))prev.refs.push(ref)}else candidates.push({id:k+':'+(candidates.length+1),value:cp(v),refs:[ref],status:'source_demo'});
  }
  const status=candidates.length>1?'conflict':candidates.length===1?'suggested':'needs_clarification';
  return {key:k,status,candidates,message:status==='conflict'?'Resolve source discrepancy before applying.':status==='needs_clarification'?'No verified matching value; ask user to clarify.':'Review source before choosing.'};
 })};
}
export function rank(field,modelChoice){
 if(field.status!=='suggested')return null;
 return field.candidates.find(x=>x.id===modelChoice)??null;
}
export function choose(ctx,proposal,key,candidateId,confirmed){
 req(confirmed===true&&eq(ctx,proposal.context),'Stale context or missing confirmation');
 const f=proposal.fields.find(x=>x.key===key);req(f?.status==='suggested'&&ctx.receipt!==true,'Field is not selectable');
 const c=f.candidates.find(x=>x.id===candidateId);req(c,'Unknown candidate');
 const out=cp(ctx);out.values={...out.values,[key]:cp(c.value)};out.revision++;
 out.reviewNeeded=[...new Set([...(out.reviewNeeded??[]).filter(x=>x!==key),...(deps[key]??[]).filter(x=>out.values[x]!=null)])];
 out.lineage={...out.lineage,[key]:cp(c.refs)};return out;
}
export function readiness(ctx,custom={}){
 const schema=registry(custom),v=ctx.values??{},issues=[];
 for(const [k,s] of Object.entries(schema)){
  if(['system','event'].includes(s.type))continue;
  const present=v[k]!=null&&v[k]!=='',required=s.required||(k==='prior'&&v.kind==='carry');
  if(!present){if(required)issues.push({key:k,reason:'missing'});continue}
  if(!valid(v[k],s,ctx.month,v))issues.push({key:k,reason:'invalid'});
  if(k==='prior'&&(v.kind!=='carry'||!(ctx.validPriorIds??[]).includes(v[k])))issues.push({key:k,reason:'invalid_prior'});
  if(['title','scopeText','target','measure','output','acceptanceCriteria'].includes(k)&&typeof v[k]==='string'&&generic.test(v[k].trim()))issues.push({key:k,reason:'generic'});
 }
 for(const k of ctx.reviewNeeded??[])issues.push({key:k,reason:'dependent_review'});
 return {readyForHumanReview:issues.length===0,issues,notApproval:true};
}
