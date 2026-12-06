function makeReleaseGate(){
 const assert=(v,m)=>{if(!v)throw Error(m)};
 const id=x=>typeof x==="string"&&/^[A-Za-z][A-Za-z0-9_-]{0,63}$/.test(x)&&!["constructor","prototype","__proto__"].includes(x);
 const plain=x=>x!==null&&typeof x==="object"&&!Array.isArray(x)&&(Object.getPrototypeOf(x)===Object.prototype||Object.getPrototypeOf(x)===null);
 function canonical(x){
  let budget=0;const active=new Set();
  const walk=(v,depth)=>{assert(++budget<=200000&&depth<=48,"Configuration too complex");if(v===null||typeof v==="boolean"||typeof v==="string"){if(typeof v==="string")assert(v.length<=1000000,"String too long");return v}if(typeof v==="number"){assert(Number.isFinite(v),"Invalid number");return v}assert(Array.isArray(v)||plain(v),"Only JSON values accepted");assert(!active.has(v),"Cyclic JSON");active.add(v);let n;if(Array.isArray(v)){n=Array.from(v,item=>walk(item,depth+1))}else{n=Object.create(null);for(const k of Object.keys(v).sort()){assert(!["__proto__","constructor","prototype"].includes(k),"Forbidden key");const desc=Object.getOwnPropertyDescriptor(v,k);assert(desc&&Object.hasOwn(desc,"value"),"Accessors not allowed");n[k]=walk(desc.value,depth+1)}}active.delete(v);return n};
  return JSON.stringify(walk(x,0));
 }
 const clone=x=>JSON.parse(canonical(x));
 function freeze(x){if(x&&typeof x==="object"){for(const v of Object.values(x))freeze(v);Object.freeze(x)}return x}
 const frozen=x=>freeze(clone(x));
 const cleanConfig=c=>{assert(plain(c)&&id(c.id)&&typeof c.name==="string"&&c.name.trim().length>0,"Invalid application ID/name");assert(Number.isInteger(c.revision)&&c.revision>=1,"Invalid revision");assert(plain(c.definition),"Missing definition");assert(Object.keys(c).every(k=>["id","name","revision","definition"].includes(k)),"Unexpected config key (case data must stay separate)");return clone(c)};
 function checkSuite(fixtures){
  assert(Array.isArray(fixtures)&&fixtures.length>0&&fixtures.length<=1000,"Acceptance suite required");
  const keys=new Set();for(const f of fixtures){assert(plain(f)&&id(f.id)&&!keys.has(f.id),"Duplicate/invalid acceptance ID");keys.add(f.id);assert(Object.hasOwn(f,"input")&&Object.hasOwn(f,"expected"),"Fixture requires input and expected output");assert(Object.keys(f).every(k=>["id","input","expected"].includes(k)),"Unexpected fixture field")}return clone(fixtures);
 }
 function prepare(config,fixtures,adapters){
  const c=cleanConfig(config),suite=checkSuite(fixtures);
  assert(typeof adapters?.validate==="function"&&typeof adapters?.execute==="function","Trusted adapters required");
  assert(adapters.validate(frozen(c))===true,"Invalid application definition");
  const results=suite.map(f=>{try{const actual=adapters.execute(frozen(c),frozen(f.input));return {id:f.id,pass:canonical(actual)===canonical(f.expected)}}catch{return {id:f.id,pass:false}}});
  return frozen({kind:"review",status:results.every(r=>r.pass)?"READY":"FAILED",config:c,fixtures:suite,results});
 }
 function publish(config,fixtures,review,confirmed,adapters){
  assert(confirmed===true,"Explicit user confirmation required");assert(review?.kind==="review"&&review.status==="READY","Acceptance has not passed");
  const c=cleanConfig(config),suite=checkSuite(fixtures);
  assert(canonical(c)===canonical(review.config)&&canonical(suite)===canonical(review.fixtures),"Configuration or acceptance suite changed");
  const fresh=prepare(c,suite,adapters);assert(fresh.status==="READY","Acceptance recheck failed");
  return frozen({format:"workflow-release-prototype",schema:1,application:c,state:"PUBLISHED",acceptance:fresh.results.map(x=>({id:x.id,pass:x.pass})),policy:{editing:false,caseDataIncluded:false}});
 }
 function open(release,adapters){
  assert(plain(release)&&release.format==="workflow-release-prototype"&&release.schema===1&&release.state==="PUBLISHED","Release format/state invalid");
  assert(release.policy?.editing===false&&release.policy.caseDataIncluded===false,"Release policy invalid");assert(Array.isArray(release.acceptance)&&release.acceptance.length>0&&release.acceptance.every(x=>id(x.id)&&x.pass===true),"Acceptance evidence invalid");assert(new Set(release.acceptance.map(x=>x.id)).size===release.acceptance.length,"Duplicate evidence ID");
  const config=frozen(cleanConfig(release.application));assert(typeof adapters?.validate==="function"&&typeof adapters?.execute==="function"&&adapters.validate(config)===true,"Invalid runtime configuration");
  return Object.freeze({id:config.id,name:config.name,revision:config.revision,run:input=>clone(adapters.execute(config,frozen(input)))});
 }
 function nextRevision(release){
  assert(release?.format==="workflow-release-prototype"&&release.state==="PUBLISHED","Published release required");const c=cleanConfig(release.application);assert(c.revision<Number.MAX_SAFE_INTEGER,"Revision overflow");return {...c,revision:c.revision+1};
 }
 return {canonical,prepare,publish,open,nextRevision};
}
export const releaseGate=makeReleaseGate();
