import {kpi} from './kpi.mjs';
export const catalog = (function makeCatalog(kpi){
 const clone=x=>JSON.parse(JSON.stringify(x)),require=(x,m)=>{if(!x)throw Error(m)};
 const str=(x,n)=>{require(typeof x==="string"&&x.trim()&&x.length<=4000,"Thiếu hoặc sai "+n);return x.trim()};
 const id=(x,n)=>{require(typeof x==="string"&&/^[A-Z][A-Z0-9_]{0,39}$/.test(x),"Mã "+n+" không hợp lệ");return x};
 const month=x=>{require(typeof x==="string"&&/^\d{4}-(0[1-9]|1[0-2])$/.test(x),"Tháng sai");return x};
 const date=x=>{require(typeof x==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(x),"Ngày sai");const d=new Date(x+"T00:00:00Z");require(Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===x,"Ngày sai");return x};
 const finite=(x,min,max,n)=>{require(typeof x==="number"&&Number.isFinite(x)&&x>=min&&x<=max,"Sai "+n);return x};
 const round=x=>Math.round(x*100)/100;
 const median=xs=>{if(!xs.length)return null;const a=xs.slice().sort((a,b)=>a-b),i=Math.floor(a.length/2);return a.length%2?a[i]:(a[i-1]+a[i])/2};
 function init(s){
  kpi.init(s);
  if(!s.catalog)s.catalog={schema:1,versions:[],measurements:[],improvements:[]};
  require(s.catalog.schema===1,"Phiên bản danh mục không hỗ trợ");
  return s;
 }
 function validateSeed(seed){
  require(seed?.schema===1&&seed.status==="draft"&&seed.approvalRequired===true&&Array.isArray(seed.items)&&seed.items.length>0&&seed.items.length<=1000&&Array.isArray(seed.sourceRegistry),"Chỉ nhập danh mục dự thảo có nguồn");
  const ids=new Set(),sources=new Set(seed.sourceRegistry.map(x=>x.id));
  return seed.items.map(x=>{
   const key=id(x.id,"sản phẩm");require(!ids.has(key),"Trùng mã "+key);ids.add(key);
   require(x.approved===false&&x.coefficient===null&&x.target===null,"Không nhập hệ số/chỉ tiêu chưa thẩm định");
   require(Array.isArray(x.sourceRefs)&&x.sourceRefs.length>0&&x.sourceRefs.every(r=>sources.has(r)),"Nguồn tham chiếu thiếu");
   return {id:key,group:id(x.group,"nhóm"),groupName:str(x.groupName,"nhóm"),name:str(x.name,"tên công việc"),product:str(x.product,"sản phẩm"),unit:str(x.unit,"đơn vị"),cadence:str(x.cadence,"chu kỳ"),acceptance:str(x.acceptance,"nghiệm thu"),sourceRefs:clone(x.sourceRefs),complexity:finite(x.complexityProposal,1,5,"độ phức tạp dự thảo"),enabled:false,positions:[],coefficient:null,coefficientRef:null,roleSuggestions:Array.isArray(x.roleSuggestions)?x.roleSuggestions.filter(r=>typeof r==="string"&&/^CV\d{2}$/.test(r)):[],authority:typeof x.authority==="string"?x.authority:"Theo phân công",countPolicy:typeof x.countPolicy==="string"?x.countPolicy:"Không tính trùng sản phẩm",sourceTransitions:Array.isArray(x.sourceTransitions)?clone(x.sourceTransitions):[]};
  });
 }
 function draft(s){const d=s.catalog.versions.find(v=>v.status==="draft");require(d,"Chưa có bản nháp");return d}
 function latest(s,m){return s.catalog.versions.filter(x=>x.status==="approved"&&x.effective<=month(m)).sort((a,b)=>b.effective.localeCompare(a.effective))[0]??null}
 function items(s,m){const v=latest(init(s),m);return v?clone(v.items.filter(x=>x.enabled)):[]}
 function getProduct(s,m,key,position){
  const v=latest(init(s),m);require(v,"Chưa có danh mục được xác nhận cho tháng");
  const p=v.items.find(x=>x.id===key&&x.enabled);require(p,"Sản phẩm chưa được duyệt sử dụng");
  require(p.positions.includes(position),"Chức trách chưa được gắn với sản phẩm");
  return {v,p};
 }
 function measurements(s,version,product){
  const ms=init(s).catalog.measurements.filter(x=>x.version===version&&x.product===product&&x.status==="verified");
  const med=median(ms.map(x=>x.minutes/x.quantity));
  return {count:ms.length,minutesPerProduct:med===null?null:round(med)};
 }
 function improvement(b){
  const before=finite(b.before,0.01,100000,"phút trước"),after=finite(b.after,0,100000,"phút sau"),quantity=finite(b.quantity,1,1000000,"sản lượng"),overhead=finite(b.overhead,0,1000000,"giờ phát sinh");
  require(Number.isInteger(quantity),"Sản lượng phải nguyên");
  return {before,after,quantity,overhead,grossHours:round((before-after)*quantity/60),netHours:round((before-after)*quantity/60-overhead),reductionPct:round(100*(before-after)/before)};
 }
 function apply(state,c,d){
  date(d);let s=init(clone(state));
  const event=(type,details)=>s.events.push({seq:++s.sequence,day:d,type,task:null,details:clone(details)});
  const result=()=>({state:s,result:{created:0,updated:0,skipped:0}});
  if(c.type==="catalog_import"){
   require(!s.catalog.versions.length,"Đã có danh mục; tạo phiên bản mới thay vì nhập đè");
   const rows=validateSeed(c.seed);
   s.catalog.versions.push({id:"CAT1",status:"draft",created:d,positions:[],items:rows,sourceRegistry:clone(c.seed.sourceRegistry),seedVersion:str(c.seed.version,"phiên bản nguồn")});
   event(c.type,{version:"CAT1",count:rows.length});return result();
  }
  if(c.type==="catalog_revision"){
   require(!s.catalog.versions.some(v=>v.status==="draft"),"Đã có bản nháp");
   const v=s.catalog.versions.filter(v=>v.status==="approved").at(-1);require(v,"Chưa có bản được xác nhận");
   const next={id:"CAT"+(s.catalog.versions.length+1),status:"draft",created:d,prior:v.id,positions:clone(v.positions),items:clone(v.items),sourceRegistry:clone(v.sourceRegistry),seedVersion:v.seedVersion};
   s.catalog.versions.push(next);event(c.type,{version:next.id,prior:v.id});return result();
  }
  if(c.type==="catalog_position"){
   const v=draft(s),key=id(c.id,"chức trách");require(!v.positions.some(x=>x.id===key),"Mã chức trách trùng");
   v.positions.push({id:key,title:str(c.title,"tên chức trách"),basis:str(c.basis,"căn cứ phân công")});
   event(c.type,{version:v.id,id:key});return result();
  }
  if(c.type==="catalog_product"){
   const v=draft(s),p=v.items.find(x=>x.id===c.id);require(p,"Không tìm thấy sản phẩm");
   const enabled=c.enabled===true;
   require(Array.isArray(c.positions)&&new Set(c.positions).size===c.positions.length&&c.positions.every(k=>v.positions.some(x=>x.id===k)),"Chức trách không tồn tại hoặc trùng");
   const patch={enabled,positions:clone(c.positions),coefficient:enabled?finite(c.coefficient,0.1,100,"hệ số"):null,coefficientRef:enabled?str(c.coefficientRef,"căn cứ hệ số"):null};
   if(enabled)require(patch.positions.length,"Cần gắn chức trách");
   p.name=str(c.name??p.name,"tên");p.product=str(c.product??p.product,"sản phẩm");p.acceptance=str(c.acceptance??p.acceptance,"nghiệm thu");Object.assign(p,patch);
   event(c.type,{version:v.id,id:p.id,enabled,coefficient:p.coefficient});return result();
  }
  if(c.type==="catalog_approve"){
   const v=draft(s),m=month(c.effective),ref=str(c.evidence,"căn cứ xác nhận"),enabled=v.items.filter(x=>x.enabled);
   require(m>=d.slice(0,7),"Không hồi tố hiệu lực danh mục");
   require(!s.catalog.versions.some(x=>x.status==="approved"&&x.effective>=m),"Hiệu lực phải sau phiên bản cũ");
   require(!s.tasks.some(t=>t.catalogRef&&t.month>=m),"Đã có đăng ký theo phiên bản cũ ở kỳ này hoặc sau đó");
   require(enabled.length&&enabled.every(p=>p.positions.length&&p.coefficient!==null&&p.coefficientRef),"Chưa đủ sản phẩm, chức trách hoặc hệ số");
   v.status="approved";v.effective=m;v.approvedDay=d;v.approvalRef=ref;
   event(c.type,{version:v.id,effective:m,count:enabled.length,ref});return result();
  }
  if(c.type==="catalog_measure"){
   const v=s.catalog.versions.find(x=>x.id===c.version);require(v&&v.items.some(p=>p.id===c.product),"Mã phiên bản/sản phẩm sai");
   const quantity=finite(c.quantity,1,100000,"số sản phẩm"),minutes=finite(c.minutes,0.01,10000000,"tổng phút");
   require(Number.isInteger(quantity),"Số sản phẩm phải nguyên");
   const ref=str(c.evidence,"căn cứ phiên đo");require(!s.catalog.measurements.some(x=>x.version===v.id&&x.product===c.product&&x.ref===ref),"Phiên đo trùng");
   const key="DO"+(s.sequence+1);
   s.catalog.measurements.push({id:key,version:v.id,product:c.product,quantity,minutes,ref,day:d,status:"draft"});event(c.type,{id:key});return result();
  }
  if(c.type==="catalog_measure_verify"){
   const x=s.catalog.measurements.find(x=>x.id===c.id);require(x&&x.status==="draft","Phiên đo không tồn tại hoặc đã xác nhận");
   x.status="verified";x.verifiedDay=d;x.verifiedRef=str(c.evidence,"căn cứ xác nhận đo");event(c.type,{id:x.id});return result();
  }
  if(c.type==="catalog_improvement"){
   const v=s.catalog.versions.find(x=>x.id===c.version);require(v&&v.items.some(p=>p.id===c.product),"Mã phiên bản/sản phẩm sai");
   const period=month(c.month);require(period<=d.slice(0,7),"Không ghi kết quả kỳ tương lai");
   const ref=str(c.evidence,"căn cứ đo trước/sau"),key="DM"+(s.sequence+1);
   require(!s.catalog.improvements.some(x=>x.month===period&&x.product===c.product),"Mỗi sản phẩm một bản đo tổng hợp/tháng; tránh tính trùng");
   require(c.synthetic===true,"Chỉ dữ liệu giả lập");
   s.catalog.improvements.push({id:key,version:v.id,product:c.product,month:period,ref,day:d,status:"draft",...improvement(c)});event(c.type,{id:key});return result();
  }
  if(c.type==="catalog_improvement_verify"){
   const x=s.catalog.improvements.find(x=>x.id===c.id);require(x&&x.status==="draft","Bản đo không tồn tại hoặc đã xác nhận");
   x.status="verified";x.verifiedDay=d;x.verifiedRef=str(c.evidence,"căn cứ xác nhận");event(c.type,{id:x.id});return result();
  }
  if(c.type==="register"&&c.productId){
   const {v,p}=getProduct(s,c.month,c.productId,c.positionId),before=new Set(s.tasks.map(t=>t.id));
   require(!c.catalogVersion||c.catalogVersion===v.id,"Danh mục đã thay đổi; chọn lại sản phẩm");
   const out=kpi.apply(s,{...c,title:c.title||p.name,output:p.product,coefficient:p.coefficient},d),t=out.state.tasks.find(t=>!before.has(t.id));require(t,"Không tạo được nhiệm vụ");
   t.catalogRef={version:v.id,product:p.id,position:c.positionId,productName:p.name,output:p.product,unit:p.unit,acceptance:p.acceptance,coefficient:p.coefficient,coefficientRef:p.coefficientRef,approvalRef:v.approvalRef};
   return out;
  }
  if(c.type==="register"&&!c.productId)require(!c.positionId&&!c.catalogVersion,"Không được gắn chức trách danh mục khi thiếu mã sản phẩm");
  return kpi.apply(s,c,d);
 }
 return {init,apply,latest,items,measurements,improvement,validateSeed};
})(kpi);
