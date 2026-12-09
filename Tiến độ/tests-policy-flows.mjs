import {policy} from './policy.mjs';
const testFlows=function testFlows(P){
 const cp=x=>JSON.parse(JSON.stringify(x)), pass=[],ok=(v,n)=>{if(!v)throw Error(n);pass.push(n)},bad=(fn,n)=>{let rejected=false;try{fn()}catch{rejected=true}ok(rejected,n)};
 const field={key:"qty",label:"Số lượng hồ sơ",section:"I",subsection:"I.1",type:"integer",required:true,options:[]};
 const pack={schema:1,name:"DEMO",sources:[{id:"s",number:"DEMO",issuer:"DEMO",clause:"DEMO"}],roles:[],domains:[{id:"admin",name:"Hành chính",source:"s",parent:null}],duties:[],products:[],criteria:[],templates:["a","b","c"].map(id=>({id,name:id,source:"s",scope:"collective",domain:"admin",criteria:[],fields:[cp(field)]})),rules:[],flows:[{id:"bc",name:"B-C",source:"s",from:"b",to:"c",map:[{from:"qty",to:"qty"}]},{id:"ab",name:"A-B",source:"s",from:"a",to:"b",map:[{from:"qty",to:"qty"}]}]};
 const legacy=cp(pack);delete legacy.flows;ok(P.validate(legacy).flows.length===0,"01 legacy package compatible");
 for(const [n,edit] of [["02 cycle",x=>x.flows.push({id:"ca",name:"C-A",source:"s",from:"c",to:"a",map:[{from:"qty",to:"qty"}]})],["03 duplicate destination",x=>x.flows.push({id:"ac",name:"A-C",source:"s",from:"a",to:"c",map:[{from:"qty",to:"qty"}]})],["04 incompatible types",x=>x.templates[1].fields[0].type="number"],["05 missing field",x=>x.flows[0].map[0].to="missing"],["06 incompatible scope",x=>x.templates[1].scope="individual"],["07 optional to required",x=>x.templates[0].fields[0].required=false],["08 required unmapped",x=>x.templates[2].fields.push({...field,key:"extra"})],["09 duplicate mapped field",x=>x.flows[0].map.push(cp(x.flows[0].map[0]))]]){const p=cp(pack);edit(p);bad(()=>P.validate(p),n)}
 let s=P.init({schema:1,tasks:[],closed:[],snapshots:[]}),m="2027-01",day="2027-01-02";const go=c=>{const o=P.apply(s,{synthetic:true,...c},day);s=o.state;return o.result};
 go({type:"policy_import",pack});go({type:"policy_confirm",id:"P1",effective:m,ref:"DEMO"});go({type:"policy_bind",month:m,ref:"DEMO"});
 const rec={type:"policy_record",month:m,template:"a",subject:"DEMO-A",ref:"DEMO-SOURCE",expectedRevision:0,values:{qty:0}};
 go(rec);const before=JSON.stringify(s);ok(P.previewSync(s,m,day).created===2&&JSON.stringify(s)===before,"10 preview pure");ok(go({type:"policy_sync",month:m,ref:"DEMO-SYNC"}).created===2,"11 chained sync");const c=s.policy.records.find(r=>r.template==="c");ok(c.values.qty===0&&c.origin.sourceTemplate==="b","12 preserve zero and provenance");ok(go({type:"policy_sync",month:m,ref:"DEMO-SYNC"}).skipped===2&&s.policy.records.length===3,"13 idempotent");
 bad(()=>go({...rec,template:"b",expectedRevision:1}),"14 derived read only");
 go({...rec,expectedRevision:1,values:{qty:7}});ok(go({type:"policy_sync",month:m,ref:"DEMO-SYNC"}).updated===2&&s.policy.records.find(r=>r.template==="c").values.qty===7,"15 propagate revisions");
 go({...rec,subject:"DEMO-B",values:{qty:9}});ok(go({type:"policy_sync",month:m,ref:"DEMO-SYNC"}).created===2,"16 subject isolation");
 const conflict=cp(s);delete conflict.policy.records.find(r=>r.template==="b").origin;const snapshot=JSON.stringify(conflict);bad(()=>P.apply(conflict,{type:"policy_sync",month:m,ref:"DEMO",synthetic:true},day),"17 conflict blocks sync");ok(JSON.stringify(conflict)===snapshot,"18 conflict atomic");
 const closed=cp(s);closed.closed.push(m);bad(()=>P.previewSync(closed,m,day),"19 locked preview rejected");bad(()=>P.apply(closed,{type:"policy_sync",month:m,ref:"DEMO",synthetic:true},day),"20 locked sync rejected");ok(P.report(s,m,day).officialRating===null,"21 no automatic rating");
 bad(()=>P.apply(s,{type:"policy_sync",month:m,ref:"DEMO"},day),"22 synthetic guard");return pass;
};
for(const n of testFlows(policy))console.log('PASS',n);
