import {policy} from './policy.mjs';
const checkTypes=function checkTypes(P){
 const fields=[{key:"qty",label:"Số lượng",type:"integer",required:true},{key:"pct",label:"Tỷ lệ minh họa",type:"percent",required:true},{key:"types",label:"Loại minh chứng",type:"multiselect",required:true,options:["A","B"]},{key:"confirmed",label:"Đã xác nhận",type:"boolean",required:true},{key:"note",label:"Ghi chú",type:"text",required:false}].map(x=>({section:"Hồ sơ",subsection:"Thông tin",options:[],...x}));
 const pack={schema:1,name:"DEMO",sources:[{id:"s",number:"DEMO",issuer:"DEMO",clause:"DEMO"}],roles:[],domains:[{id:"admin",name:"Hành chính",source:"s",parent:null}],duties:[],products:[],criteria:[],templates:[{id:"f",name:"Mẫu",source:"s",scope:"collective",domain:"admin",criteria:[],fields}],rules:[]};
 let state=P.init({schema:1,tasks:[],closed:[],snapshots:[]});const day="2027-01-02",m="2027-01";const go=c=>state=P.apply(state,{synthetic:true,...c},day).state;
 go({type:"policy_import",pack});go({type:"policy_confirm",id:"P1",effective:m,ref:"DEMO"});go({type:"policy_bind",month:m,ref:"DEMO"});
 const rec={type:"policy_record",month:m,template:"f",subject:"DEMO-CB",ref:"DEMO",expectedRevision:0,values:{qty:0,pct:100,types:["B","A"],confirmed:false}};
 const pass=[];const check=(v,n)=>{if(!v)throw Error(n);pass.push(n)},bad=(c,n)=>{let b=false;try{go(c)}catch(e){b=true}check(b,n)};
 for(const [k,v,n] of [["qty",1.2,"fraction rejected"],["qty",9007199254740992,"unsafe integer rejected"],["pct",101,"percentage upper limit"],["pct",-1,"percentage lower limit"],["types",[],"required multiple choices"],["types",["C"],"unknown choice"],["types",["A","A"],"duplicate choice"],["confirmed","false","boolean type"]])bad({...rec,values:{...rec.values,[k]:v}},n);
 go(rec);const val=state.policy.records[0].values;
 check(val.qty===0&&val.confirmed===false,"zero and false preserved");check(val.types.join(",")==="A,B","canonical choice order");check(val.note===null,"optional field null");check(val.pct===100,"boundary percent accepted");
 return pass;
};
for(const n of checkTypes(policy)) console.log('PASS',n);
