import * as D from './draft-session.mjs';
function test(D){
 const checks=[],ok=(n,v)=>{if(!v)throw Error(n);checks.push(n)};
 const m='2027-01',n='2027-02',input=(name,value='',defaultValue='')=>({tagName:'INPUT',name,value,defaultValue,type:'text'}),kind={tagName:'SELECT',name:'kind',value:'planned',options:[{value:'planned'},{value:'extra'}]},form={elements:[input('title'),input('quantity','1','1'),kind]};
 ok('default form is clean',!D.hasDraft(form));
 form.elements[0].value='DEMO hồ sơ';ok('manual edits detected',D.hasDraft(form));
 const sig=D.draftSignature(form);ok('failed save preserves draft',!D.mayClearSaved(form,sig,false));ok('successful unchanged form may clear',D.mayClearSaved(form,sig,true));
 form.elements[0].value='DEMO nội dung mới';ok('concurrent new edit not cleared',!D.mayClearSaved(form,sig,true));
 form.elements[0].value='';kind.value='extra';ok('nondefault task kind detected',D.hasDraft(form));kind.value='planned';
 form.elements.push({tagName:'TEXTAREA',name:'',dataset:{field:'local_note'},value:'DEMO ghi chú',defaultValue:''});ok('dynamic No-code field detected',D.hasDraft(form));form.elements.pop();
 form.elements.push({tagName:'INPUT',type:'checkbox',name:'flag',checked:true,defaultChecked:false});ok('checkbox edit detected',D.hasDraft(form));form.elements.pop();
 ok('clean period change allowed',D.periodDecision(m,n).allow);
 ok('dirty period requires confirmation',D.periodDecision(m,n,{dirty:true}).reason==='confirm');
 ok('explicit discard allows period change',D.periodDecision(m,n,{dirty:true,confirmed:true}).allow);
 ok('busy period change denied even with confirmation',D.periodDecision(m,n,{busy:true,dirty:true,confirmed:true}).reason==='busy');
 ok('invalid requested month rejected',D.periodDecision(m,'2027-13').reason==='invalid');
 ok('same month leaves draft alone',D.periodDecision(m,m,{dirty:true}).reason==='same');
 ok('empty month rejected',D.periodDecision(m,'').reason==='invalid');
 ok('signature and validation read only',!D.hasDraft(form)&&form.elements[0].value==='');
 return checks;
}
for(const n of test(D))console.log('PASS',n);
