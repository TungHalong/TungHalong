// V0.3 original media and interaction core. No external requests.
const ExamVisual=(function makeVisual(){
 const types=["image_point","audio_choice","video_choice","video_checkpoint"];
 const object=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
 const id=x=>typeof x==="string"&&/^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/.test(x)&&!["constructor","prototype","__proto__","toString","valueOf"].includes(x);
 const finite=x=>typeof x==="number"&&Number.isFinite(x);
 const unit=x=>finite(x)&&x>=0&&x<=1;
 const fail=m=>{throw Error(m)};
 const text=(x,n)=>typeof x==="string"&&x.trim().length>0&&x.length<=n;
 const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
 const mimes={image:["image/png","image/jpeg","image/webp"],audio:["audio/wav","audio/mpeg","audio/ogg"],video:["video/webm","video/mp4"]};
 const kinds={image_point:"image",audio_choice:"audio",video_choice:"video",video_checkpoint:"video"};
 const maxData=600000;
 function prefix(b64){
  const out=[];let acc=0,bits=0;
  for(const c of b64.slice(0,32)){if(c==="=")break;acc=(acc<<6)|alphabet.indexOf(c);bits+=6;if(bits>=8){bits-=8;out.push((acc>>bits)&255)}}
  return out;
 }
 function media(m,kind){
  if(!object(m)||m.kind!==kind||!text(m.alt,250)||typeof m.data!=="string"||m.data.length>maxData)fail("Tư liệu không hợp lệ hoặc vượt 600.000 ký tự.");
  const match=/^data:([a-z]+\/[a-z0-9.-]+);base64,([A-Za-z0-9+/]+={0,2})$/.exec(m.data);
  if(!match||!mimes[kind]?.includes(match[1])||match[2].length%4!==0)fail("Chỉ chấp nhận tệp nhúng base64 với định dạng được hỗ trợ.");
  const b=prefix(match[2]),s=(i,t)=>Array.from(t).every((c,j)=>b[i+j]===c.charCodeAt(0)),has=(arr)=>arr.every((v,i)=>b[i]===v);
  const ok={
   "image/png":has([137,80,78,71,13,10,26,10])&&s(12,"IHDR"),
   "image/jpeg":has([255,216,255]),
   "image/webp":s(0,"RIFF")&&s(8,"WEBP"),
   "audio/wav":s(0,"RIFF")&&s(8,"WAVE"),
   "audio/mpeg":s(0,"ID3")||(b[0]===255&&(b[1]&224)===224),
   "audio/ogg":s(0,"OggS"),
   "video/webm":has([26,69,223,163]),
   "video/mp4":s(4,"ftyp")
  }[match[1]];
  if(!ok)fail("Đầu tệp không phù hợp định dạng đã khai báo.");
  return {kind,alt:m.alt.trim(),data:m.data};
 }
 const rect=r=>object(r)&&unit(r.x)&&unit(r.y)&&finite(r.w)&&finite(r.h)&&r.w>0&&r.h>0&&r.x+r.w<=1+1e-9&&r.y+r.h<=1+1e-9;
 const point=r=>object(r)&&unit(r.x)&&unit(r.y);
 function normalize(q){
  if(!object(q)||!types.includes(q.type)||!id(q.id)||!text(q.prompt,5000)||!text(q.explanation,5000)||!finite(q.maxPoints)||q.maxPoints<=0||q.maxPoints>100)fail("Thông tin câu đa phương tiện không hợp lệ.");
  const x={id:q.id,type:q.type,prompt:q.prompt.trim(),maxPoints:q.maxPoints,status:"demo",explanation:q.explanation.trim(),source:typeof q.source==="string"?q.source:"",media:media(q.media,kinds[q.type])};
  if(q.type==="image_point"){
   if(!Array.isArray(q.answer)||!q.answer.length||q.answer.length>20||!q.answer.every(rect))fail("Đáp án ảnh cần 1–20 hình chữ nhật chuẩn hóa x,y,w,h từ 0 đến 1.");
   x.answer=q.answer.map(r=>({x:r.x,y:r.y,w:r.w,h:r.h}));
  }else{
   if(!Array.isArray(q.options)||q.options.length<2||q.options.length>100||!q.options.every(o=>object(o)&&id(o.id)&&text(o.label,1000))||new Set(q.options.map(o=>o.id)).size!==q.options.length||!q.options.some(o=>o.id===q.answer))fail("Phương án hoặc đáp án đa phương tiện không hợp lệ.");
   x.options=q.options.map(o=>({id:o.id,label:o.label.trim()}));x.answer=q.answer;
   if(q.type==="video_checkpoint"){
    if(!finite(q.checkpoint)||q.checkpoint<=0||q.checkpoint>3600)fail("Mốc dừng phải lớn hơn 0 và không quá 3600 giây.");
    x.checkpoint=q.checkpoint;
   }
  }
  return x;
 }
 function validate(q){try{if(q.status!=="demo")return false;normalize(q);return true}catch{return false}}
 function grade(q,r){
  if(!validate(q))fail("Invalid visual question");
  let valid=false,correct=false;
  if(q.type==="image_point"){
   valid=point(r);
   correct=valid&&q.answer.some(a=>r.x>=a.x-1e-9&&r.x<=a.x+a.w+1e-9&&r.y>=a.y-1e-9&&r.y<=a.y+a.h+1e-9);
  }else if(q.type==="video_checkpoint"){
   valid=object(r)&&r.checkpointReached===true&&q.options.some(o=>o.id===r.choice);correct=valid&&r.choice===q.answer;
  }else{valid=q.options.some(o=>o.id===r);correct=valid&&r===q.answer}
  return {valid,points:correct?q.maxPoints:0,maxPoints:q.maxPoints,correct};
 }
 function wrap(base){
  const validateAll=q=>types.includes(q?.type)?validate(q):base.validate(q);
  const gradeAll=(q,r)=>types.includes(q?.type)?grade(q,r):base.grade(q,r);
  function gradeExam(bank,responses){
   if(!Array.isArray(bank)||!bank.length||!bank.every(validateAll)||new Set(bank.map(q=>q.id)).size!==bank.length||!object(responses))fail("Invalid demo exam");
   const items=bank.map(q=>({id:q.id,...gradeAll(q,Object.prototype.hasOwnProperty.call(responses,q.id)?responses[q.id]:undefined)}));
   const points=Number(items.reduce((s,x)=>s+x.points,0).toFixed(6)),maxPoints=items.reduce((s,x)=>s+x.maxPoints,0);
   return {points,maxPoints,percent:Number((100*points/maxPoints).toFixed(2)),answered:items.filter(x=>x.valid).length,total:items.length,items};
  }
  return {types:[...base.types,...types],validate:validateAll,grade:gradeAll,gradeExam};
 }
 function move(order,from,to){
  if(!Array.isArray(order)||!Number.isInteger(from)||!Number.isInteger(to)||from<0||to<0||from>=order.length||to>=order.length)fail("Vị trí kéo thả không hợp lệ.");
  const result=[...order];const [item]=result.splice(from,1);result.splice(to,0,item);return result;
 }
 function pointFromRect(clientX,clientY,box){
  if(![clientX,clientY,box?.left,box?.top,box?.width,box?.height].every(finite)||box.width<=0||box.height<=0)fail("Kích thước ảnh không hợp lệ.");
  const x=(clientX-box.left)/box.width,y=(clientY-box.top)/box.height;
  if(!unit(x)||!unit(y))return null;
  return {x,y};
 }
 function checkpoint(current,target,duration,reached){
  if(!finite(current)||!finite(target)||!finite(duration)||target<=0||duration<=target||current<0)return "invalid";
  return reached?"unlocked":current>=target?"pause_unlock":"wait";
 }
 return {types,normalize,validate,grade,wrap,move,pointFromRect,checkpoint,media,maxData,mimes,kinds};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=ExamVisual;
if(typeof window!=="undefined")window.ExamVisual=ExamVisual;
