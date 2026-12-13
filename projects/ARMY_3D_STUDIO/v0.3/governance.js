"use strict";
const createGovernance = function governance(){
 "use strict";
 const lessons=Object.freeze([
 ["orientation","Quan sát mô hình 3D","Đồ họa"],["provenance","Xác minh nguồn học liệu","Dữ liệu"],["copyright","Quyền sử dụng hình ảnh","Dữ liệu"],["electric","An toàn thiết bị điện","An toàn"],["evacuation","Lối thoát hiểm và biển báo","An toàn"],["backup","Sao lưu dữ liệu học tập","Dữ liệu"]
 ].map(([id,title,category])=>Object.freeze({id,title,category,version:"0.2",source:"Học liệu minh họa tự biên soạn V0.2",rights:"Chỉ dùng dữ liệu minh họa trong bản thử; chưa có hồ sơ cấp quyền chính thức.",classification:"demo"})));
 const ids=new Set(lessons.map(x=>x.id)), checks=["source","rights","accuracy","safety"];
 const maxEvents=1000;
 const key="army3d-v03-review";
 const plain=o=>o!==null&&typeof o==="object"&&!Array.isArray(o)&&(Object.getPrototypeOf(o)===Object.prototype||Object.getPrototypeOf(o)===null);
 const exact=(o,ks)=>plain(o)&&Object.keys(o).length===ks.length&&ks.every(k=>Object.prototype.hasOwnProperty.call(o,k));
 const blank=()=>({stage:"draft",checks:{source:false,rights:false,accuracy:false,safety:false},cycles:0});
 const empty=()=>({schema:1,mode:"simulation",events:[]});
 function validatedEvent(e){
  if(!exact(e,["lesson","action","check","value"])||!ids.has(e.lesson))throw Error("Sự kiện hoặc mã học liệu không hợp lệ");
  if(e.action==="check"){if(!checks.includes(e.check)||typeof e.value!=="boolean")throw Error("Mục kiểm tra không hợp lệ");}
  else if(!["submit","return","complete","reopen"].includes(e.action)||e.check!==null||e.value!==null)throw Error("Thao tác không hợp lệ");
  return {lesson:e.lesson,action:e.action,check:e.check,value:e.value};
 }
 function apply(r,e){
  if(e.action==="check"){if(r.stage!=="draft")throw Error("Chỉ chỉnh phiếu ở trạng thái dự thảo");r.checks[e.check]=e.value;}
  if(e.action==="submit"){if(r.stage!=="draft"||!checks.every(k=>r.checks[k]))throw Error("Cần hoàn tất 4 mục trước khi gửi");r.stage="pending";}
  if(e.action==="return"){if(r.stage!=="pending")throw Error("Chỉ trả lại phiếu đang chờ");r.stage="draft";r.checks=blank().checks;r.cycles++;}
  if(e.action==="complete"){if(r.stage!=="pending")throw Error("Phiếu chưa được gửi");r.stage="simulated_complete";}
  if(e.action==="reopen"){if(r.stage!=="simulated_complete")throw Error("Chỉ mở lại phiếu đã hoàn thành thử");r.stage="draft";r.checks=blank().checks;r.cycles++;}
 }
 function replay(input){
  if(!exact(input,["schema","mode","events"])||input.schema!==1||input.mode!=="simulation"||!Array.isArray(input.events)||input.events.length>maxEvents)throw Error("Cấu trúc nhật ký không hợp lệ");
  const rows=Object.fromEntries(lessons.map(x=>[x.id,blank()])),events=[];
  for(const event of input.events){const e=validatedEvent(event);apply(rows[e.lesson],e);events.push(e);}
  return {document:{schema:1,mode:"simulation",events},rows};
 }
 function record(doc,lesson,action,check=null,value=null){const old=replay(doc).document;if(old.events.length===maxEvents)throw Error("Nhật ký đã đạt giới hạn");return replay({...old,events:[...old.events,{lesson,action,check,value}]}).document;}
 function summary(doc){const rows=replay(doc).rows;const vals=Object.values(rows);return {total:vals.length,draft:vals.filter(r=>r.stage==="draft").length,pending:vals.filter(r=>r.stage==="pending").length,simulated:vals.filter(r=>r.stage==="simulated_complete").length,official:0,events:doc.events.length};}
 function parse(raw){if(typeof raw!=="string"||raw.length>200000)throw Error("Tệp nhật ký vượt giới hạn");return replay(JSON.parse(raw)).document;}
 function search(q="",category="all"){const fold=v=>String(v).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/đ/g,"d").trim();return lessons.filter(x=>(category==="all"||x.category===category)&&fold(x.title+" "+x.source).includes(fold(q)));}
 function load(store){try{const raw=store.getItem(key);return {document:raw===null?empty():parse(raw),ok:true};}catch(e){return {document:empty(),ok:false};}}
 function save(store,doc){try{store.setItem(key,JSON.stringify(replay(doc).document));return true;}catch(e){return false;}}
 return {lessons,checks:Object.freeze(checks),empty,replay,record,summary,parse,search,load,save,maxEvents};
};
const ArmyReview=createGovernance();
if(typeof module!=="undefined"&&module.exports)module.exports=ArmyReview;
if(typeof globalThis!=="undefined")globalThis.ArmyReview=ArmyReview;
