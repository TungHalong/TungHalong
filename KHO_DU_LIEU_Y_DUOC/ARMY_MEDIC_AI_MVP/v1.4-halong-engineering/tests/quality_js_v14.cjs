const assert=require('node:assert/strict');
const {classify}=require('../quality_v14.js');const m=require('../data/quality_model_v14.json');
for(const [v,label] of [[0,'too_dark'],[255,'too_bright'],[128,'low_detail']]){
 let r=classify(Array(4096).fill(v),m);assert.equal(r.label,label);assert.equal(r.clinical,false);console.log(label,'PASS');
}
assert.throws(()=>classify([NaN],m));assert.throws(()=>classify(Array(4096).fill(50),{...m,labels:['disease']}));
console.log('invalid pixel and disease label guards PASS');
