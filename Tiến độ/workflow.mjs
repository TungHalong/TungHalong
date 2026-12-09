import {policy} from './policy.mjs';
import {review} from './review.mjs';
import {forms} from './forms.mjs';
export const workflow = (function makeWorkflow(policy,review,forms){
 const cp=x=>JSON.parse(JSON.stringify(x));
 function init(s){return policy.init(review.init(forms.init(s)))}
 function apply(state,c,d){
  const s=init(cp(state));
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
