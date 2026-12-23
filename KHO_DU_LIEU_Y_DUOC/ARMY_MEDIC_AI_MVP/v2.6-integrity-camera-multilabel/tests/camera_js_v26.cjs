const assert=require('node:assert/strict'),fs=require('node:fs'),C=require('../camera_v26.js'),m=require('../data/quality_model_v26.json'),cases=require('./quality_parity_v26.json');
function close(a,b){assert.ok(Math.abs(a-b)<1e-9,[a,b]);}
for(const x of cases){const p=Array.from({length:x.w*x.h},(_,i)=>(i*x.k+Math.floor(i/x.w)*7)%256),{f,tiles}=C.features(p,x.w,x.h);
 f.forEach((v,i)=>close(v,x.f[i]));tiles.forEach((t,i)=>t.forEach((v,j)=>close(v,x.tiles[i][j])));
 const s=C.score(f,m);if(x.score===null)assert.equal(s,null);else Object.keys(s).forEach(k=>close(s[k],x.score[k]));
 const r=C.assess(f,tiles,1280,720,m);assert.deepEqual(r.flags,x.flags);assert.equal(r.technical_state,x.state);assert.equal(r.diagnosis,null);assert.equal(r.clinical_clearance,false);}
assert.deepEqual(C.dimensions(1280,720),[128,72]);for(const [w,h] of [[1,100],[8000,8000],[5000,40]])assert.throws(()=>C.dimensions(w,h));
assert.equal(C.score(Array(15).fill(NaN),m),null);assert.equal(C.score(Array(15).fill(1),{}),null);
const {f,tiles}=C.features(Array(1024).fill(0),32,32);const r=C.assess(f,tiles,32,32,m);assert.ok(r.flags.length>=3);assert.equal(r.clinical_clearance,false);assert.equal(r.diagnosis,null);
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
 let src=fs.readFileSync(require('path').join(__dirname,'../camera_v26.js'),'utf8');assert.doesNotMatch(src,/fetch\(|localStorage|sessionStorage|indexedDB|XMLHttpRequest/);
 console.log('PASS 9 Python/JS parity fixtures, invalid model and dimensions, multiple defect abstention, consent, late camera grant, hide tab, no network/storage API (mock only)');
})().catch(e=>{console.error(e);process.exitCode=1});
