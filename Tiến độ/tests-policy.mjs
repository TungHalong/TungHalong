import {core} from './core.mjs';
import {policy} from './policy.mjs';
import {workflow} from './workflow.mjs';
export function demoPack(){const source="demo_source";return {schema:1,name:"Gói thử nghiệm hành chính",sources:[{id:source,number:"DEMO-01",issuer:"Cơ quan giả lập",clause:"Điều khoản minh họa"}],roles:[{id:"role1",name:"Chức danh mẫu",source}],domains:[{id:"admin",name:"Hành chính",source,parent:null}],duties:[{id:"duty1",name:"Tổng hợp báo cáo hành chính",source,domain:"admin",roles:["role1"]}],products:[{id:"product1",name:"Báo cáo hành chính",source,duty:"duty1",unit:"báo cáo",acceptance:"Được nghiệm thu"}],criteria:[{id:"criterion1",name:"Sản phẩm đã nghiệm thu",source,scope:"collective",domain:"admin",mode:"work_summary"},{id:"criterion2",name:"Minh chứng công việc",source,scope:"individual",domain:"admin",mode:"manual_evidence"}],templates:[{id:"form1",name:"Phiếu minh chứng",source,scope:"individual",domain:"admin",criteria:["criterion2"],fields:[{key:"evidence",label:"Mã minh chứng",section:"Hồ sơ",subsection:"Kết quả",type:"text",required:true,options:[]}]}],rules:[{id:"rule1",name:"Tỷ lệ nghiệm thu",source,criterion:"criterion1",products:["product1"],metric:"accepted_pct"}]}}
const runTests=function runTests(workflow,policy,core,demoPack){
 const passed=[],ok=(v,n)=>{if(!v)throw Error(n);passed.push(n)},bad=(f,n)=>{let b=false;try{f()}catch{b=true}ok(b,n)},cp=x=>JSON.parse(JSON.stringify(x));
 const p=demoPack(),m="2027-01",day="2027-01-02";let s=workflow.init(core.blank());const go=(c,d=day)=>{s=workflow.apply(s,{synthetic:true,...c},d).state};
 ok(policy.validate(p).products.length===1,"01 valid pack");
 for(const [n,edit] of [["02 duplicate roles",x=>x.roles.push(x.roles[0])],["03 missing duty",x=>x.products[0].duty="missing"],["04 domain cycle",x=>x.domains[0].parent="admin"],["05 unknown property",x=>x.rules[0].script="anything"],["06 arbitrary code",x=>x.rules[0].metric="eval"],["07 individual automatic score",x=>x.rules[0].criterion="criterion2"],["08 wrong scope",x=>x.templates[0].criteria=["criterion1"]],["09 dangerous key",x=>x.templates[0].fields[0].key="constructor"]]){const v=cp(p);edit(v);bad(()=>policy.validate(v),n)}
 go({type:"policy_import",pack:p});ok(!policy.active(s,m),"10 draft inactive");
 bad(()=>go({type:"policy_bind",month:m,ref:"DEMO"}),"11 unconfirmed binding blocked");
 bad(()=>go({type:"policy_confirm",id:"P1",effective:"2026-12",ref:"DEMO"}),"12 no retroactive");
 go({type:"policy_confirm",id:"P1",effective:m,ref:"DEMO"});go({type:"policy_bind",month:m,ref:"DEMO"});
 ok(policy.report(s,m,day).metrics[0].value===null,"13 zero denominator");
 go({type:"register",month:m,title:"Báo cáo mẫu",owner:"DEMO-A",source:"DEMO",output:"Báo cáo",quantity:1,coefficient:1,kind:"planned",due:"2027-01-20",milestones:[{title:"Báo cáo",weight:100,due:"2027-01-20"}]});const t=s.tasks[0].id;
 go({type:"approve",id:t,evidence:"DEMO"});go({type:"policy_link",task:t,product:"product1",ref:"DEMO"});
 bad(()=>go({type:"policy_link",task:t,product:"product1",ref:"DEMO"}),"14 duplicate task link blocked");
 ok(policy.report(s,m,day).metrics[0].value===0,"15 approved count");
 go({type:"verify",id:t,milestone:"M1",evidence:"DEMO"});go({type:"submit",id:t,evidence:"DEMO"});go({type:"accept",id:t,evidence:"DEMO"});
 ok(policy.report(s,m,day).metrics[0].value===100,"16 accepted count");
 const rec={type:"policy_record",month:m,template:"form1",subject:"DEMO-A",role:"role1",values:{evidence:"DEMO-REF"},ref:"DEMO",expectedRevision:0};
 bad(()=>go({...rec,values:{}}),"17 required field");bad(()=>go({...rec,role:"missing"}),"18 unknown role");go(rec);bad(()=>go(rec),"19 stale record");go({...rec,expectedRevision:1,values:{evidence:"DEMO-REF2"}});ok(policy.report(s,m,day).records[0].revision===2,"20 revision");
 const p2=cp(p);p2.roles.push({id:"role2",name:"Chức danh mẫu 2",source:"demo_source"});p2.templates[0].fields.push({key:"note",label:"Ghi chú",section:"Hồ sơ",subsection:"Bổ sung",type:"textarea",required:false,options:[]});
 ok(policy.diff(p,p2).roles.added[0]==="role2"&&policy.diff(p,p2).templates.changed[0]==="form1","21 diff");
 go({type:"policy_import",pack:p2});const v=s.policy.versions.at(-1).id;bad(()=>go({type:"policy_confirm",id:v,effective:m,ref:"DEMO"}),"22 pinned version");
 go({type:"policy_confirm",id:v,effective:"2027-02",ref:"DEMO"});go({type:"policy_bind",month:"2027-02",ref:"DEMO"});
 ok(policy.bound(s,m).pack.templates[0].fields.length===1&&policy.bound(s,"2027-02").pack.templates[0].fields.length===2,"23 isolated versions");
 go({type:"kpi_lock_baseline",month:m,evidence:"DEMO"});go({type:"close",month:m,evidence:"DEMO"},"2027-01-31");
 ok(policy.report(s,m,"2027-02-01").locked&&s.policy.snapshots.length===1,"24 workflow freezes month");
 bad(()=>go({...rec,expectedRevision:2},"2027-02-01"),"25 locked record");ok(JSON.stringify(policy.report(s,m,"2027-02-01"))===JSON.stringify(policy.report(cp(s),m,"2027-03-01")),"26 serialized snapshot");ok(policy.report(s,m,"2027-03-01").officialRating===null,"27 no official rating");bad(()=>workflow.apply(s,{type:"policy_import",pack:p},day),"28 synthetic guard");return passed
};
for(const n of runTests(workflow,policy,core,demoPack))console.log('PASS',n);
