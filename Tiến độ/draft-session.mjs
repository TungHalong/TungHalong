// Local UI guard. No storage, task creation, or authority decisions.
const monthOK=m=>typeof m==='string'&&/^\d{4}-(0[1-9]|1[0-2])$/.test(m);
const key=e=>e.name||e.dataset?.field||'';
const editable=e=>key(e)&&['INPUT','TEXTAREA','SELECT'].includes(String(e.tagName).toUpperCase())&&!['submit','button','reset','file','hidden'].includes(e.type);
function value(e){return ['checkbox','radio'].includes(e.type)?Boolean(e.checked):String(e.value??'')}
function initial(e){
 if(['checkbox','radio'].includes(e.type))return Boolean(e.defaultChecked);
 if(String(e.tagName).toUpperCase()==='SELECT'){
  const options=Array.from(e.options??[]),chosen=options.filter(o=>o.defaultSelected).at(-1)??options.find(o=>!o.disabled);
  return String(chosen?.value??'');
 }
 return String(e.defaultValue??'');
}
export function draftSignature(form){return JSON.stringify(Array.from(form.elements).filter(editable).map(e=>[key(e),value(e)]))}
export function hasDraft(form){return Array.from(form.elements).filter(editable).some(e=>value(e)!==initial(e))}
export function periodDecision(current,requested,{busy=false,dirty=false,confirmed=false}={}){
 if(!monthOK(current)||!monthOK(requested))return {allow:false,reason:'invalid'};
 if(current===requested)return {allow:false,reason:'same'};
 if(busy)return {allow:false,reason:'busy'};
 if(dirty&&!confirmed)return {allow:false,reason:'confirm'};
 return {allow:true,reason:'change'};
}
export function mayClearSaved(form,signature,saved){return saved===true&&draftSignature(form)===signature}
export function clearFormDraft(form){form.reset();form.dispatchEvent(new Event('input',{bubbles:true}));}
