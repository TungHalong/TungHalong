function buildCore(){
 const ensure=(v,m)=>{if(!v)throw Error(m)};
 const id=x=>typeof x==="string"&&/^[A-Za-z][A-Za-z0-9_-]{0,63}$/.test(x)&&!["constructor","prototype","__proto__"].includes(x);
 const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
 const obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
 const cp=x=>JSON.parse(JSON.stringify(x));
 const index=(arr,kind,max=300)=>{ensure(Array.isArray(arr)&&arr.length<=max,kind+": danh sách không hợp lệ");const m=new Map();for(const x of arr){ensure(obj(x)&&id(x.id),kind+": mã không hợp lệ");ensure(!m.has(x.id),kind+": mã trùng "+x.id);m.set(x.id,x)}return m};
 const primitive=["text","number","boolean"];
 const scalar=(v,t)=>t==="text"?typeof v==="string"&&v.length<=100000:t==="number"?typeof v==="number"&&Number.isFinite(v):t==="boolean"?typeof v==="boolean":false;
 const missing=v=>v===undefined||v===null||v==="";
 const equalFields=(a,b)=>a.type===b.type&&(a.type!=="list"||(a.columns.length===b.columns.length&&a.columns.every(c=>b.columns.some(d=>c.id===d.id&&c.type===d.type))));
 const checkLabel=(x,m)=>ensure(typeof x==="string"&&x.length<=10000,m);
 function validate(w){
  ensure(obj(w)&&w.version===2&&id(w.id),"Phiên bản/mã dự án không hợp lệ");checkLabel(w.name,"Tên dự án không hợp lệ");
  const templates=index(w.templates,"Mẫu",200),rules=index(w.rules,"Luồng",1000),fields=new Map(),inbound=new Map(),outbound=new Map(),indeg=new Map();
  ensure(templates.size>0,"Cần ít nhất một mẫu");
  for(const [tid,t] of templates){
   checkLabel(t.name,"Tên mẫu không hợp lệ");const fm=index(t.fields,"Trường "+tid,300);fields.set(tid,fm);inbound.set(tid,[]);outbound.set(tid,[]);indeg.set(tid,0);
   for(const f of fm.values()){
    checkLabel(f.label,"Nhãn trường không hợp lệ");ensure([...primitive,"list"].includes(f.type),"Sai kiểu trường "+f.id);ensure(f.required===undefined||typeof f.required==="boolean","Sai cờ required");
    if(f.type==="list"){const cols=index(f.columns,"Cột "+f.id,100);ensure(cols.size>0,"Danh sách thiếu cột");for(const c of cols.values()){ensure(primitive.includes(c.type),"Sai kiểu cột");checkLabel(c.label,"Nhãn cột không hợp lệ")};ensure(cols.has(f.rowKey)&&["text","number"].includes(cols.get(f.rowKey).type),"Danh sách cần khóa dòng ổn định")}
   }
   let count=0;const seen=new Set();
   const walk=(blocks,depth)=>{ensure(depth<=32&&Array.isArray(blocks),"Cây nội dung quá sâu hoặc sai cấu trúc");for(const b of blocks){
    ensure(++count<=3000&&obj(b)&&id(b.id)&&!seen.has(b.id),"Mã khối trùng/không hợp lệ hoặc vượt giới hạn");seen.add(b.id);
    ensure(["group","section","paragraph","field","table"].includes(b.kind),"Loại khối không hợp lệ");
    if(b.kind==="group"||b.kind==="section"){checkLabel(b.title,"Tiêu đề không hợp lệ");ensure(["none","roman","decimal","alpha","dash"].includes(b.numbering??"none"),"Kiểu đánh số không hợp lệ");walk(b.children,depth+1)}
    else{ensure(!own(b,"children"),"Khối lá không có khối con");if(b.kind==="paragraph"){checkLabel(b.text,"Đoạn văn không hợp lệ");for(const m of b.text.matchAll(/\{\{([^{}]+)\}\}/g)){const f=fm.get(m[1]);ensure(f&&f.type!=="list","Biến văn bản không hợp lệ "+m[1])}}else{const f=fm.get(b.field);ensure(f&&(b.kind==="table"?f.type==="list":f.type!=="list"),"Khối tham chiếu sai trường "+b.field)}}
   }};
   walk(t.blocks,0);
  }
  function checkCondition(c,fm,depth=0,budget={n:0}){
   ensure(depth<=15&&++budget.n<=100,"Điều kiện quá phức tạp");if(c===undefined||c===null)return;
   ensure(obj(c),"Điều kiện không hợp lệ");const groups=["all","any","not"].filter(k=>own(c,k));if(groups.length){ensure(groups.length===1&&Object.keys(c).length===1,"Nhóm điều kiện không hợp lệ");const k=groups[0];if(k==="not"){ensure(obj(c.not),"NOT cần điều kiện");checkCondition(c.not,fm,depth+1,budget)}else{ensure(Array.isArray(c[k])&&c[k].length>0,"Nhóm logic rỗng");for(const q of c[k]){ensure(obj(q),"Điều kiện con không hợp lệ");checkCondition(q,fm,depth+1,budget)}}return}
   const f=fm.get(c.field);ensure(f&&primitive.includes(f.type),"Điều kiện tham chiếu trường sai");ensure(["eq","ne","gt","ge","lt","le","exists"].includes(c.op),"Toán tử không hỗ trợ");if(c.op!=="exists")ensure(scalar(c.value,f.type),"Giá trị điều kiện sai kiểu");if(["gt","ge","lt","le"].includes(c.op))ensure(f.type==="number","Chỉ so sánh thứ tự trên số");
  }
  for(const r of rules.values()){
   ensure(templates.has(r.from)&&templates.has(r.to)&&r.from!==r.to,"Đầu nối không hợp lệ");const sf=fields.get(r.from),tf=fields.get(r.to);checkCondition(r.when,sf);
   const profiles=index(r.profiles,"Phương án "+r.id,20);ensure(profiles.has(r.defaultProfile),"Thiếu phương án mặc định");
   for(const p of profiles.values()){
    checkLabel(p.label,"Nhãn phương án không hợp lệ");ensure(["single","each"].includes(p.mode),"Phương án không hợp lệ");
    const list=p.mode==="each"?sf.get(p.list):null;if(p.mode==="each")ensure(list?.type==="list","Thiếu danh sách tách");
    ensure(Array.isArray(p.mappings)&&p.mappings.length>0&&p.mappings.length<=300,"Thiếu ánh xạ");const dest=new Set();
    for(const m of p.mappings){ensure(obj(m)&&tf.has(m.dst)&&!dest.has(m.dst),"Trường đích thiếu/trùng");dest.add(m.dst);const d=tf.get(m.dst),s=sf.get(m.src);
     if(m.op==="copy")ensure(s&&equalFields(s,d),"Ánh xạ copy sai kiểu");
     else if(m.op==="count")ensure(s?.type==="list"&&d.type==="number","Ánh xạ count sai kiểu");
     else if(m.op==="row")ensure(list&&list.columns.some(c=>c.id===m.src&&c.type===d.type),"Ánh xạ dòng sai kiểu");
     else if(m.op==="rowList")ensure(list&&equalFields(list,d),"Ánh xạ danh sách một dòng sai kiểu");
     else if(m.op==="one")ensure(list&&d.type==="number","Ánh xạ số dòng sai kiểu");
     else ensure(false,"Phép ánh xạ không hỗ trợ");
    }
   }
   inbound.get(r.to).push(r);outbound.get(r.from).push(r);indeg.set(r.to,indeg.get(r.to)+1);
  }
  const order=[...templates.keys()].filter(k=>indeg.get(k)===0);
  for(let i=0;i<order.length;i++)for(const r of outbound.get(order[i])){indeg.set(r.to,indeg.get(r.to)-1);if(indeg.get(r.to)===0)order.push(r.to)}
  ensure(order.length===templates.size,"Phát hiện vòng lặp");
  return {templates,fields,rules,inbound,outbound,order};
 }
 function dataCheck(fm,data){
  ensure(obj(data),"Dữ liệu phải là đối tượng");for(const k of Object.keys(data))ensure(fm.has(k),"Trường không tồn tại: "+k);
  for(const f of fm.values()){const v=own(data,f.id)?data[f.id]:undefined;if(missing(v)){ensure(!f.required,"Thiếu trường "+f.id);continue}
   if(f.type!=="list"){ensure(scalar(v,f.type),"Sai kiểu "+f.id);continue}
   ensure(Array.isArray(v)&&v.length<=1000,"Danh sách quá lớn hoặc sai kiểu "+f.id);
   const cols=new Map(f.columns.map(c=>[c.id,c])),keys=new Set();
   for(const row of v){ensure(obj(row),"Dòng không hợp lệ");for(const k of Object.keys(row))ensure(cols.has(k),"Cột không tồn tại "+k);for(const c of cols.values())ensure(own(row,c.id)&&scalar(row[c.id],c.type),"Sai kiểu hoặc thiếu cột "+c.id);
    const key=JSON.stringify(row[f.rowKey]);ensure(!missing(row[f.rowKey])&&!keys.has(key),"Khóa dòng thiếu/trùng");keys.add(key);
   }
  }
 }
 function condition(c,data){
  if(c===null||c===undefined)return true;
  if(own(c,"all")){const a=c.all.map(q=>condition(q,data));return a.includes(false)?false:a.includes(null)?null:true}
  if(own(c,"any")){const a=c.any.map(q=>condition(q,data));return a.includes(true)?true:a.includes(null)?null:false}
  if(own(c,"not")){const a=condition(c.not,data);return a===null?null:!a}
  const x=data[c.field];if(c.op==="exists")return !missing(x);if(missing(x))return null;switch(c.op){case "eq":return x===c.value;case "ne":return x!==c.value;case "gt":return x>c.value;case "ge":return x>=c.value;case "lt":return x<c.value;case "le":return x<=c.value}
 }
 function roman(n){const pairs=[[1000,"M"],[900,"CM"],[500,"D"],[400,"CD"],[100,"C"],[90,"XC"],[50,"L"],[40,"XL"],[10,"X"],[9,"IX"],[5,"V"],[4,"IV"],[1,"I"]];let out="";for(const [v,s] of pairs)while(n>=v){n-=v;out+=s}return out}
 function alpha(n){let s="";while(n>0){n--;s=String.fromCharCode(97+n%26)+s;n=Math.floor(n/26)}return s}
 function number(style,n){return style==="roman"?roman(n)+". ":style==="decimal"?n+". ":style==="alpha"?alpha(n)+") ":style==="dash"?"– ":""}
 function outline(t){const out=[];const walk=(bs,depth)=>{const counters={roman:0,decimal:0,alpha:0,dash:0,none:0};for(const b of bs){const s=b.numbering??"none",prefix=b.kind==="section"?number(s,++counters[s]):"";out.push({id:b.id,depth,kind:b.kind,prefix,label:b.title??b.text??b.field});if(b.children)walk(b.children,depth+1)}};walk(t.blocks,0);return out}
 function preview(w,tid,data){
  const g=validate(w),t=g.templates.get(tid);ensure(t,"Không tìm thấy mẫu");dataCheck(g.fields.get(tid),data);
  const fm=g.fields.get(tid),out=[];const walk=(bs,depth)=>{const counts={roman:0,decimal:0,alpha:0,dash:0,none:0};for(const b of bs){const s=b.numbering??"none";if(b.children){out.push({id:b.id,kind:b.kind,depth,text:(b.kind==="section"?number(s,++counts[s]):"")+b.title});walk(b.children,depth+1)}else if(b.kind==="paragraph")out.push({id:b.id,kind:b.kind,depth,text:b.text.replace(/\{\{([^{}]+)\}\}/g,(_,k)=>missing(data[k])?"[Chưa nhập]":String(data[k]))});else if(b.kind==="field")out.push({id:b.id,kind:b.kind,depth,text:fm.get(b.field).label+": "+(missing(data[b.field])?"[Chưa nhập]":String(data[b.field]))});else out.push({id:b.id,kind:b.kind,depth,columns:cp(fm.get(b.field).columns),rows:cp(data[b.field]??[])})}};walk(t.blocks,0);return out;
 }
 function edit(w,tid,op){
  const n=cp(w),t=n.templates.find(x=>x.id===tid);ensure(t,"Mẫu không tồn tại");
  function locate(bs,k){for(let i=0;i<bs.length;i++){const b=bs[i];if(b.id===k)return {bs,i,b};if(b.children){const f=locate(b.children,k);if(f)return f}}return null}
  function parent(k){if(k===null||k===undefined)return t.blocks;const x=locate(t.blocks,k);ensure(x&&Array.isArray(x.b.children),"Khối cha không tồn tại");return x.b.children}
  if(op.kind==="add"){const p=parent(op.parent);const i=op.index??p.length;ensure(Number.isInteger(i)&&i>=0&&i<=p.length,"Vị trí không hợp lệ");p.splice(i,0,cp(op.block))}
  else if(op.kind==="remove"){const x=locate(t.blocks,op.id);ensure(x,"Khối không tồn tại");x.bs.splice(x.i,1)}
  else if(op.kind==="rename"){const x=locate(t.blocks,op.id);ensure(x&&x.b.children,"Chỉ đổi tên khối cha");x.b.title=op.title}
  else if(op.kind==="move"){const x=locate(t.blocks,op.id);ensure(x,"Khối không tồn tại");ensure(op.parent!==op.id&&!(x.b.children&&locate(x.b.children,op.parent)),"Không thể chuyển khối vào chính nó");x.bs.splice(x.i,1);const p=parent(op.parent),i=op.index??p.length;ensure(Number.isInteger(i)&&i>=0&&i<=p.length,"Vị trí không hợp lệ");p.splice(i,0,x.b)}
  else ensure(false,"Lệnh sửa không hỗ trợ");
  validate(n);return n;
 }
 function run(w,{root,data,choices={},caseId="DEMO"}){
  const g=validate(w);ensure(id(caseId)&&g.templates.has(root)&&g.inbound.get(root).length===0,"Mã hồ sơ/nút gốc không hợp lệ");ensure(obj(choices),"Lựa chọn phương án không hợp lệ");for(const [k,v] of Object.entries(choices))ensure(g.rules.has(k)&&g.rules.get(k).profiles.some(p=>p.id===v),"Phương án không tồn tại");
  dataCheck(g.fields.get(root),data);
  const docs=[{id:caseId+"/"+root,template:root,data:cp(data),provenance:{}}],edges=[];
  for(let i=0;i<docs.length;i++){const source=docs[i];for(const r of g.outbound.get(source.template)){
   const cond=condition(r.when,source.data);if(cond!==true){edges.push({source:source.id,rule:r.id,status:cond===null?"unknown":"inactive",count:0});continue}
   const p=r.profiles.find(x=>x.id===(choices[r.id]??r.defaultProfile)),sf=g.fields.get(r.from);
   const rows=p.mode==="each"?source.data[p.list]:[null];ensure(Array.isArray(rows),"Thiếu danh sách để tách");ensure(docs.length+rows.length<=5000,"Vượt giới hạn số văn bản sinh");
   for(const row of rows){const key=row===null?"group":encodeURIComponent(JSON.stringify(row[sf.get(p.list).rowKey]));const d={},provenance={};
    for(const m of p.mappings){let v,field=m.src;if(m.op==="copy")v=source.data[m.src];else if(m.op==="count"){const list=source.data[m.src];ensure(Array.isArray(list),"Thiếu danh sách để đếm");v=list.length}else if(m.op==="row"){v=row[m.src];field=p.list+"."+m.src}else if(m.op==="rowList"){v=[row];field=p.list}else if(m.op==="one"){v=1;field=p.list}
     if(v!==undefined){d[m.dst]=cp(v);provenance[m.dst]={document:source.id,field,operation:m.op,...(row===null?{}:{rowKey:row[sf.get(p.list).rowKey]})}}
    }
    dataCheck(g.fields.get(r.to),d);docs.push({id:source.id+"/"+r.id+"/"+p.id+"/"+key,template:r.to,data:d,provenance})
   }
   edges.push({source:source.id,rule:r.id,profile:p.id,status:"active",count:rows.length});
  }}
  return {workspace:w.id,caseId,documents:docs,edges};
 }
 function fork(w,newId,newName){validate(w);ensure(newId!==w.id,"Dự án mới cần mã khác");const n={version:2,id:newId,name:newName,templates:cp(w.templates),rules:cp(w.rules)};validate(n);return n}
 return {validate,outline,edit,run,preview,fork,condition};
}
export const core=buildCore();
