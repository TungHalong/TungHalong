const assert=require('node:assert/strict'),fs=require('node:fs'),C=require('../camera_v25.js'),m=require('../data/quality_model_v25.json');
const a=new Array(1024).fill(0);assert.deepEqual(C.features(a,32,32),[0,0,1,0,0,0,1,0]);
for(const [w,h] of [[32,32],[96,62],[128,128]]){const p=Array.from({length:w*h},(_,i)=>(i*19+Math.floor(i/w)*7)%256);const f=C.features(p,w,h);assert.ok(f.every(Number.isFinite));}
assert.deepEqual(C.dimensions(1280,720),[96,54]);for(let [x,y] of [[1,100],[8000,8000],[5000,40]])assert.throws(()=>C.dimensions(x,y));
assert.equal(C.infer([NaN,0,0,0,0,0,0,0],m),'abstain');assert.equal(C.infer([1,1,1,1,1,1,1,1],{}),'abstain');
let mix=C.assess(C.features(a,32,32),32,32,m);assert.equal(mix.label,'abstain');assert.ok(mix.warnings.length>=3);assert.equal(mix.clinicalClearance,false);assert.equal(mix.diagnosis,null);
const handlers={},els={};for(const x of ['camconsent','camvideo','camcanvas','quality','photo','camshot','camstart','camstop'])els[x]={checked:false,hidden:true,value:'',pause(){},play:async()=>{},files:[]};
global.document={hidden:false,addEventListener:(k,v)=>handlers[k]=v,removeEventListener:k=>delete handlers[k]};
global.window={addEventListener:(k,v)=>handlers[k]=v,removeEventListener:k=>delete handlers[k]};
let pending,stops=0,requests=0;Object.defineProperty(global,'navigator',{configurable:true,value:{mediaDevices:{getUserMedia:()=>{requests++;return new Promise(r=>pending=r)}}}});
const stream=()=>({getTracks:()=>[{stop(){stops++}}]});
(async()=>{
 C.mount({querySelector:s=>els[s.slice(1)]},m);assert.equal(els.camstart.disabled,true);assert.equal(els.photo.disabled,true);
 await els.camstart.onclick();assert.equal(requests,0);
 els.camconsent.checked=true;els.camconsent.onchange();let p=els.camstart.onclick();assert.equal(requests,1);C.stop();pending(stream());await p;assert.equal(stops,1);assert.equal(els.camvideo.srcObject,null);
 C.mount({querySelector:s=>els[s.slice(1)]},m);els.camconsent.checked=true;els.camconsent.onchange();p=els.camstart.onclick();pending(stream());await p;assert.equal(els.camshot.disabled,false);document.hidden=true;handlers.visibilitychange();assert.equal(stops,2);assert.equal(els.camvideo.srcObject,null);assert.equal(els.camcanvas.width,0);C.stop();
 let src=fs.readFileSync(require('path').join(__dirname,'../camera_v25.js'),'utf8');assert.doesNotMatch(src,/fetch\(|localStorage|sessionStorage|indexedDB|XMLHttpRequest/);
 console.log('PASS 3 feature sizes, invalid model and dimensions, multiple defect abstention, consent, late camera grant, hide tab, no network/storage API (mock only)');
})().catch(e=>{console.error(e);process.exitCode=1});
