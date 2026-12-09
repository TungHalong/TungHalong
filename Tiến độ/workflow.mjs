import {policy} from './policy.mjs';
import {review} from './review.mjs';
import {forms} from './forms.mjs';
export const workflow = (function makeWorkflow(policy,review,forms){
 const cp=x=>JSON.parse(JSON.stringify(x));
 function init(s){return policy.init(review.init(forms.init(s)))}
 function apply(state,c,d){
  const s=init(cp(state));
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
