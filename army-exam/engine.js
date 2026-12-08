// Original demo engine; no third-party source included.
const ExamEngine = (function makeEngine(){
  const types=["single","multi","tf","text","match","order","number","group","sjt","hotspot"];
  const obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
  const norm=x=>x.normalize("NFC").trim().replace(/\s+/g," ").toLocaleLowerCase("vi");
  const unique=a=>Array.isArray(a)&&new Set(a).size===a.length;
  const strings=a=>Array.isArray(a)&&a.every(x=>typeof x==="string"&&x.length>0);
  const seteq=(a,b)=>unique(a)&&a.length===b.length&&a.every(x=>b.includes(x));
  const opts=a=>Array.isArray(a)&&a.length>0&&a.every(x=>obj(x)&&typeof x.id==="string"&&x.id&&typeof x.label==="string"&&x.label)&&unique(a.map(x=>x.id));
  function validate(q){
    if(!obj(q)||!types.includes(q.type)||typeof q.id!=="string"||!q.id||typeof q.prompt!=="string"||!q.prompt||!Number.isFinite(q.maxPoints)||q.maxPoints<=0||q.status!=="demo"||typeof q.explanation!=="string")return false;
    const a=q.answer;const ids=opts(q.options)?q.options.map(x=>x.id):[];
    switch(q.type){
      case "single":case "tf":return ids.length>=2&&ids.includes(a)&&(q.type!=="tf"||seteq(ids,["true","false"]));
      case "multi":case "hotspot":return ids.length>=2&&strings(a)&&unique(a)&&a.length>0&&a.every(x=>ids.includes(x))&&(q.scoring===undefined||["all","partial"].includes(q.scoring));
      case "text":return strings(a)&&a.length>0&&a.every(x=>norm(x).length>0);
      case "number":return Number.isFinite(a)&&Number.isFinite(q.tolerance)&&q.tolerance>=0;
      case "order":return ids.length>=2&&strings(a)&&seteq(a,ids);
      case "match":case "group":return ids.length>=2&&opts(q.items)&&obj(a)&&seteq(Object.keys(a),q.items.map(x=>x.id))&&Object.values(a).every(x=>ids.includes(x));
      case "sjt":return ids.length>=2&&obj(a)&&ids.includes(a.best)&&ids.includes(a.worst)&&a.best!==a.worst;
      default:return false;
    }
  }
  function grade(q,r){
    if(!validate(q))throw new Error("Invalid or non-demo question");
    const a=q.answer,ids=(q.options||[]).map(x=>x.id);let valid=false,ratio=0;
    switch(q.type){
      case "single":case "tf":valid=ids.includes(r);if(valid)ratio=Number(r===a);break;
      case "multi":case "hotspot":
        valid=Array.isArray(r)&&r.length>0&&unique(r)&&r.every(x=>ids.includes(x));
        if(valid)ratio=q.scoring==="partial"?Math.max(0,(r.filter(x=>a.includes(x)).length-r.filter(x=>!a.includes(x)).length)/a.length):Number(seteq(r,a));
        break;
      case "text":valid=typeof r==="string"&&norm(r).length>0;if(valid)ratio=Number(a.some(x=>norm(x)===norm(r)));break;
      case "number":valid=(typeof r==="number"||typeof r==="string"&&/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(r.trim()))&&Number.isFinite(Number(r));if(valid){const n=Number(r);ratio=Number(Math.abs(n-a)<=q.tolerance+Number.EPSILON*Math.max(1,Math.abs(n),Math.abs(a))*4)}break;
      case "order":valid=Array.isArray(r)&&seteq(r,ids);if(valid)ratio=r.filter((x,i)=>x===a[i]).length/a.length;break;
      case "match":case "group":
        valid=obj(r)&&seteq(Object.keys(r),q.items.map(x=>x.id))&&Object.values(r).every(x=>ids.includes(x));
        if(valid)ratio=q.items.filter(x=>r[x.id]===a[x.id]).length/q.items.length;break;
      case "sjt":valid=obj(r)&&ids.includes(r.best)&&ids.includes(r.worst)&&r.best!==r.worst;if(valid)ratio=(Number(r.best===a.best)+Number(r.worst===a.worst))/2;break;
    }
    return {valid,points:Number((Math.min(1,Math.max(0,ratio))*q.maxPoints).toFixed(6)),maxPoints:q.maxPoints,correct:valid&&ratio===1};
  }
  function gradeExam(bank,responses){
    if(!Array.isArray(bank)||!bank.length||!bank.every(validate)||!unique(bank.map(x=>x.id))||!obj(responses))throw new Error("Invalid demo exam");
    const items=bank.map(q=>({id:q.id,...grade(q,responses[q.id])}));
    const points=Number(items.reduce((s,x)=>s+x.points,0).toFixed(6));const maxPoints=items.reduce((s,x)=>s+x.maxPoints,0);
    return {points,maxPoints,percent:Number((100*points/maxPoints).toFixed(2)),answered:items.filter(x=>x.valid).length,total:items.length,items};
  }
  return {types,validate,grade,gradeExam};
})();
const ExamEngineV03=(typeof module!=="undefined"&&module.exports?require("./visual-core.js"):window.ExamVisual).wrap(ExamEngine);
const ExamEngineV04=(typeof module!=="undefined"&&module.exports?require("./scenario-core.js"):window.ExamScenario).wrap(ExamEngineV03);
if(typeof module!=="undefined"&&module.exports)module.exports=ExamEngineV04;
if(typeof window!=="undefined")window.ExamEngine=ExamEngineV04;
