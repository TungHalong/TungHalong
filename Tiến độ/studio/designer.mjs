import {engine} from './engine.mjs';
export const designer = (function makeDesigner(engine){
  const clone=x=>JSON.parse(JSON.stringify(x));
  const req=(b,msg)=>{if(!b)throw Error(msg)};
  const id=x=>typeof x==="string"&&/^[A-Z][A-Z0-9_]{0,39}$/.test(x);
  const doc=(s,k)=>{const d=s.documents.find(x=>x.id===k);req(d,"Không tìm thấy văn bản "+k);return d};
  function edit(spec,c){
    const before=engine.compile(spec).spec,s=clone(before);
    switch(c.type){
      case "add_document":{
        req(id(c.id)&&!s.documents.some(x=>x.id===c.id),"Mã văn bản sai hoặc trùng");
        s.documents.push({id:c.id,title:c.title,body:c.body||"",fields:[clone(c.field)]});break;
      }
      case "edit_document":{
        const d=doc(s,c.id);d.title=c.title;d.body=c.body;break;
      }
      case "delete_document":{
        doc(s,c.id);req(s.documents.length>1,"Cần ít nhất một văn bản");
        req(!s.rules.some(r=>r.target.startsWith(c.id+".")||[...engine.compile(s).rules.get(r.target).refs].some(x=>x.startsWith(c.id+"."))),"Gỡ liên kết đến/đi từ văn bản trước khi xóa");
        s.documents=s.documents.filter(x=>x.id!==c.id);break;
      }
      case "add_field":{
        const d=doc(s,c.document);req(!d.fields.some(x=>x.id===c.field.id),"Mã trường đã tồn tại");
        d.fields.push(clone(c.field));break;
      }
      case "edit_field":{
        const d=doc(s,c.document),i=d.fields.findIndex(x=>x.id===c.field.id);
        req(i>=0,"Mã trường không được đổi; chọn trường đã có");d.fields[i]=clone(c.field);break;
      }
      case "delete_field":{
        const d=doc(s,c.document),ref=d.id+"."+c.id;
        req(d.fields.some(x=>x.id===c.id),"Không tìm thấy trường");
        const current=engine.compile(s);
        req(!current.rules.has(ref)&&!Array.from(current.rules.values()).some(r=>r.refs.includes(ref)),"Gỡ quy tắc phụ thuộc trước khi xóa");
        req(d.fields.length>1,"Mỗi văn bản cần ít nhất một trường");
        d.fields=d.fields.filter(f=>f.id!==c.id);break;
      }
      case "move_field":{
        const d=doc(s,c.document),i=d.fields.findIndex(f=>f.id===c.id),j=i+c.delta;
        req(i>=0&&[-1,1].includes(c.delta)&&j>=0&&j<d.fields.length,"Không thể đổi vị trí");
        [d.fields[i],d.fields[j]]=[d.fields[j],d.fields[i]];break;
      }
      case "put_rule":{
        const i=s.rules.findIndex(x=>x.target===c.target);
        req(i<0||c.replace===true,"Đích đã có quy tắc; cần xác nhận thay thế");
        const r={target:c.target,expression:c.expression};
        if(i>=0)s.rules[i]=r;else s.rules.push(r);break;
      }
      case "delete_rule":{
        req(s.rules.some(r=>r.target===c.target),"Không có quy tắc");
        s.rules=s.rules.filter(r=>r.target!==c.target);break;
      }
      default:throw Error("Thao tác thiết kế chưa hỗ trợ");
    }
    return engine.compile(s).spec;
  }
  function graph(spec){
    const c=engine.compile(spec);
    return {documents:c.spec.documents.map(d=>({id:d.id,title:d.title,fields:d.fields.map(f=>({ref:d.id+"."+f.id,label:f.label,type:f.type,input:!c.rules.has(d.id+"."+f.id)}))})),edges:c.order.flatMap(target=>c.rules.get(target).refs.map(source=>({source,target}))),order:c.order.slice()};
  }
  // Preserve compatible user input; removed or newly computed fields disappear.
  function reconcile(spec,old){
    const c=engine.compile(spec),out={};
    for(const k of c.inputs){
      const f=c.fields.get(k);let v=old&&Object.prototype.hasOwnProperty.call(old,k)?old[k]:undefined;
      if(f.type==="text"&&typeof v!=="string")v="";
      if(f.type==="number"&&(typeof v!=="number"||!Number.isFinite(v)))v=null;
      if(f.type==="boolean"&&typeof v!=="boolean")v=false;
      if(f.type==="date"&&(typeof v!=="string"||!/^\d{4}-\d{2}-\d{2}$/.test(v)))v="";
      if(f.type==="table"&&!Array.isArray(v))v=[];
      out[k]=clone(v);
    }
    return out;
  }
  function project(spec,input,cases,sample){
    const clean=engine.compile(spec).spec;
    req(Array.isArray(cases)&&cases.length<=50,"Ca kiểm thử không hợp lệ");
    req(input&&typeof input==="object"&&!Array.isArray(input),"Dữ liệu đầu vào không hợp lệ");
    req(sample&&typeof sample==="object"&&!Array.isArray(sample),"Dữ liệu mẫu không hợp lệ");
    const p={kind:"TIEN_DO_DESIGN_PROJECT",schema:1,spec:clean,input:reconcile(clean,input),cases:clone(cases),sample:clone(sample)};
    req(JSON.stringify(p).length<=2000000,"Dự án quá lớn (2 triệu ký tự)");
    return p;
  }
  function openProject(p){
    req(p&&p.kind==="TIEN_DO_DESIGN_PROJECT"&&p.schema===1,"Không đúng định dạng dự án thiết kế");
    return project(p.spec,p.input,p.cases,p.sample);
  }
  // Explicit marker import: no inference, no executing content. User declares {{KEY}}.
  function importText(spec,docId,title,text){
    req(id(docId)&&typeof text==="string"&&text.length>0&&text.length<=30000,"Văn bản nhập không hợp lệ");
    const keys=[...new Set([...text.matchAll(/\{\{([A-Z][A-Z0-9_]{0,39})\}\}/g)].map(m=>m[1]))];
    req(keys.length>0&&keys.length<=100,"Đánh dấu 1–100 từ khóa dạng {{MA_TRUONG}} trước khi nhập");
    const clean=engine.compile(spec).spec;
    req(!clean.documents.some(d=>d.id===docId),"Mã văn bản đã tồn tại");
    return engine.compile({...clean,documents:[...clean.documents,{id:docId,title,body:text,fields:keys.map(k=>({id:k,label:k,type:"text"}))}]}).spec;
  }
  return {edit,graph,reconcile,project,openProject,importText};
})(engine);
