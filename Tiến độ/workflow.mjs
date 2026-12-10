import {initKnowledge,applyKnowledge,validateKnowledgeRefs} from './knowledge.mjs';
import {initSources,applySourceCommand,sourceRegistrationCommands} from './source-registry.mjs';
import {policy} from './policy.mjs';
import {review} from './review.mjs';
import {forms} from './forms.mjs';
export const workflow = (function makeWorkflow(policy,review,forms){
 const cp=x=>JSON.parse(JSON.stringify(x));
 function init(s){return initKnowledge(initSources(policy.init(review.init(forms.init(s)))))}
 function apply(state,c,d){
  const s=init(cp(state));
  if(["knowledge_capture","knowledge_approve","knowledge_withdraw"].includes(c.type))return applyKnowledge(s,c,d);
  if(c.type==="register"&&c.knowledgeRefs!=null){const refs=validateKnowledgeRefs(s,c,d),out=review.apply(s,c,d);if(refs.length){const t=out.state.tasks.at(-1);t.knowledgeRefs=refs;out.state.events.push({seq:++out.state.sequence,day:d,type:"knowledge_use",task:t.id,details:cp(refs)})}return out;}
  if(["source_import","source_verify","source_discard","source_withdraw"].includes(c.type))return applySourceCommand(s,c,d);
  if(c.type==="source_register_batch"){
   const rows=sourceRegistrationCommands(s,c,d);let next=s;
   for(const row of rows){
    next=apply(next,row.command,d).state;
    const task=next.tasks.at(-1);task.sourceRegistration=row.provenance;
    next.events.push({seq:++next.sequence,day:d,type:"source_register_link",task:task.id,details:cp(row.provenance)});
   }
   const synced=review.apply(next,{type:"form_sync"},d);
   return {state:synced.state,result:{created:rows.length,updated:synced.result.updated,skipped:synced.result.skipped}};
  }
  if(c.type==="bank_register_batch"){
   if(c.synthetic!==true||c.confirmed!==true||c.expectedSequence!==s.sequence)throw Error("Phiếu chưa xác nhận hoặc dữ liệu đã thay đổi.");
   if(!Array.isArray(c.rows)||!c.rows.length||c.rows.length>30)throw Error("Chọn từ 1 đến 30 nhiệm vụ.");
   const role=c.rows[0]?.role,seen=new Set();let next=s;
   for(const [i,row] of c.rows.entries()){
    if(!row||row.role!==role||seen.has(row.product))throw Error("Dòng "+(i+1)+": chức danh hoặc sản phẩm trùng/sai.");
    seen.add(row.product);
    try{next=apply(next,{type:"bank_register",month:c.month,version:c.version,role:row.role,product:row.product,source:row.source,due:row.due,quantity:row.quantity,coefficient:row.coefficient},d).state}
    catch(e){throw Error("Dòng "+(i+1)+": "+e.message)}
   }
   return {state:next,result:{created:c.rows.length,updated:0,skipped:0}};
  }
  if(c.type==="bank_register"){
   const version=policy.bound(s,c.month);
   if(!version||version.id!==c.version)throw Error("Danh mục chưa được xác nhận và gắn đúng kỳ.");
   const product=version.pack.products.find(p=>p.id===c.product);
   const duty=version.pack.duties.find(x=>x.id===product?.duty);
   const role=version.pack.roles.find(x=>x.id===c.role);
   if(!role||!duty?.roles.includes(role.id))throw Error("Sản phẩm chưa gắn chức danh đã chọn.");
   const command={type:"register",month:c.month,title:duty.name,output:product.name,owner:role.id,
    kind:"planned",quantity:c.quantity,coefficient:c.coefficient,source:c.source,due:c.due,
    milestones:[{title:product.name,due:c.due,weight:100}],...(c.taskSpec?{taskSpec:c.taskSpec}:{})};
   const registered=review.apply(s,command,d).state;
   const task=registered.tasks.at(-1);
   task.definitionRef={id:duty.id,version:version.id,role:role.id,product:product.id};
   return policy.apply(registered,{type:"policy_link",synthetic:true,month:c.month,task:task.id,product:product.id,ref:c.source},d);
  }
  if(c.type==="assign"){
   const issuer=typeof c.issuer==="string"?c.issuer.trim():"";
   if(!issuer||issuer.length>160)throw Error("Cần ghi rõ người giao việc.");
   const registered=review.apply(s,{...c,type:"register"},d);
   const task=registered.state.tasks.at(-1);
   const out=review.apply(registered.state,{type:"approve",id:task.id,evidence:c.source},d);
   const saved=out.state.tasks.find(t=>t.id===task.id);
   saved.assignment={issuer,recipient:saved.owner,day:d,reference:saved.source};
   out.state.events.push({seq:++out.state.sequence,type:"assign",day:d,task:task.id,details:{...saved.assignment}});
   return out;
  }
  if(c.type==="register_batch"){
   if(!Array.isArray(c.rows)||!c.rows.length||c.rows.length>100)throw Error("Mỗi lần nhập từ 1 đến 100 nhiệm vụ.");
   let next=s;
   for(const [i,task] of c.rows.entries()){
    try{next=review.apply(next,{...task,type:"register",month:c.month},d).state}
    catch(error){throw Error("Dòng nhiệm vụ "+(i+1)+": "+error.message)}
   }
   return {state:next,result:{created:c.rows.length}};
  }
  if(c.type.startsWith("policy_"))return policy.apply(s,c,d);
  // The underlying monthly close and the policy snapshot are saved together.
  const out=review.apply(s,c,d);
  if(c.type==="close"||c.type==="review_snapshot"){
   out.state=policy.freeze(out.state,c.month,d);
  }
  return out;
 }
 return {init,apply};
})(policy,review,forms);
