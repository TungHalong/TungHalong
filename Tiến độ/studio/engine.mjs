// Deterministic field graph; no AI dependency and no eval.
export const engine = (function makeEngine(){
  const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
  const fail=m=>{throw Error(m)};
  const check=(b,m)=>{if(!b)fail(m)};
  const clone=x=>JSON.parse(JSON.stringify(x));
  const obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
  const id=x=>typeof x==="string"&&/^[A-Z][A-Z0-9_]{0,39}$/.test(x)&&!["CONSTRUCTOR","PROTOTYPE"].includes(x);
  const str=(x,n)=>typeof x==="string"&&x.length<=n;
  const scalar=["text","number","boolean","date"];
  const date=v=>{if(typeof v!=="string"||!/^\d{4}-\d{2}-\d{2}$/.test(v))return false;const d=new Date(v+"T00:00:00Z");return Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===v};
  function val(t,v,path){
    if(t.type==="text")check(str(v,30000),path+": yêu cầu văn bản ≤ 30000 ký tự");
    else if(t.type==="number")check(typeof v==="number"&&Number.isFinite(v),path+": yêu cầu số hữu hạn");
    else if(t.type==="boolean")check(typeof v==="boolean",path+": yêu cầu true/false");
    else if(t.type==="date")check(date(v),path+": ngày YYYY-MM-DD không hợp lệ");
    else if(t.type==="table"){
      check(Array.isArray(v)&&v.length<=1000,path+": yêu cầu bảng tối đa 1000 dòng");
      v.forEach((r,i)=>{check(obj(r)&&Object.keys(r).length===t.columns.length,path+": sai cột dòng "+(i+1));for(const c of t.columns){check(own(r,c.id),path+": thiếu cột "+c.id);val(c,r[c.id],path+"."+c.id)}});
    }else if(t.type==="list"){check(Array.isArray(v)&&v.length<=1000,path+": yêu cầu danh sách");v.forEach(x=>val({type:t.item},x,path))}
    else fail("Kiểu dữ liệu không hỗ trợ");
    return v;
  }
  function normalize(spec){
    check(obj(spec)&&spec.schema===1&&str(spec.name,120)&&spec.name.trim(),"Cấu hình schema:1 và tên là bắt buộc");
    check(Array.isArray(spec.documents)&&spec.documents.length>0&&spec.documents.length<=30,"Cần 1–30 văn bản");
    const docs=[],fields=new Map(),seen=new Set();
    for(const d of spec.documents){
      check(obj(d)&&id(d.id)&&!seen.has(d.id)&&str(d.title,200)&&d.title.trim()&&str(d.body??"",30000),"Văn bản sai hoặc trùng mã");seen.add(d.id);
      check(Array.isArray(d.fields)&&d.fields.length>0&&d.fields.length<=100,"Mỗi văn bản cần 1–100 trường");
      const fd=[];
      for(const f of d.fields){
        check(obj(f)&&id(f.id)&&str(f.label,200)&&f.label.trim()&&["text","number","boolean","date","table"].includes(f.type),"Trường không hợp lệ tại "+d.id);
        const ref=d.id+"."+f.id;check(!fields.has(ref),"Trùng trường "+ref);
        const t={id:f.id,label:f.label,type:f.type,section:str(f.section??"",200)?(f.section??""):"",subsection:str(f.subsection??"",200)?(f.subsection??""):""};
        if(f.type==="table"){
          check(Array.isArray(f.columns)&&f.columns.length>0&&f.columns.length<=30,"Bảng cần 1–30 cột");
          const ks=new Set();t.columns=f.columns.map(c=>{check(obj(c)&&id(c.id)&&!ks.has(c.id)&&scalar.includes(c.type),"Cột sai hoặc trùng "+ref);ks.add(c.id);return {id:c.id,type:c.type,label:str(c.label??c.id,100)?(c.label??c.id):c.id}});
        }
        fields.set(ref,t);fd.push(t);
      }
      const body=d.body??"";
      for(const match of body.matchAll(/\{\{([^{}]+)\}\}/g))check(fields.has(d.id+"."+match[1]),"Từ khóa in không tồn tại: "+d.id+"."+match[1]);
      check(!/\{\{|\}\}/.test(body.replace(/\{\{[A-Z][A-Z0-9_]{0,39}\}\}/g,"")),"Từ khóa in sai cú pháp: "+d.id);
      docs.push({id:d.id,title:d.title,body,fields:fd});
    }
    check(fields.size<=500,"Tối đa 500 trường");
    check(Array.isArray(spec.rules)&&spec.rules.length<=500,"Danh sách quy tắc không hợp lệ");
    return {name:spec.name,docs,fields,rules:spec.rules};
  }
  function parse(expression){
    check(str(expression,4000)&&expression.trim(),"Câu lệnh trống hoặc quá dài");
    let s=expression.trim();if(s[0]==="=")s=s.slice(1);
    let i=0,n=0;const ws=()=>{while(i<s.length&&/\s/.test(s[i]))i++};
    function read(depth){
      ws();check(depth<=16&&++n<=150,"Biểu thức quá phức tạp");
      const rest=s.slice(i);
      if(s[i]==='"'){
        const m=rest.match(/^"(?:[^"\\\x00-\x1f]|\\["\\/bfnrt]|\\u[0-9a-fA-F]{4})*"/);check(m,"Chuỗi phải dùng dấu ngoặc kép JSON");i+=m[0].length;return {kind:"literal",value:JSON.parse(m[0])};
      }
      const num=rest.match(/^-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?/);
      if(num){i+=num[0].length;const v=Number(num[0]);check(Number.isFinite(v),"Số không hữu hạn");return {kind:"literal",value:v}}
      const b=rest.match(/^(true|false)\b/);if(b){i+=b[0].length;return {kind:"literal",value:b[0]==="true"}}
      const tok=rest.match(/^[A-Z][A-Z0-9_]{0,39}(?:\.[A-Z][A-Z0-9_]{0,39})?/);check(tok,"Cú pháp không hợp lệ tại vị trí "+i);i+=tok[0].length;ws();
      if(tok[0].includes(".")){return {kind:"ref",ref:tok[0]}}
      check(s[i]==="(","Thiếu dấu ( sau "+tok[0]);i++;ws();const args=[];
      if(s[i]!==")"){for(;;){args.push(read(depth+1));ws();if(s[i]!==",")break;i++}}
      check(s[i]===")","Thiếu dấu )");i++;return {kind:"call",op:tok[0],args};
    }
    const ast=read(0);ws();check(i===s.length,"Không cho phép nội dung thừa sau biểu thức");return ast;
  }
  const same=(a,b)=>a.type===b.type&&(a.type==="table"?JSON.stringify(a.columns.map(x=>[x.id,x.type]))===JSON.stringify(b.columns.map(x=>[x.id,x.type])):a.type==="list"?a.item===b.item:true);
  const t=type=>({type});
  function infer(node,fields,refs){
    if(node.kind==="literal")return t(typeof node.value==="string"?"text":typeof node.value);
    if(node.kind==="ref"){check(fields.has(node.ref),"Không tìm thấy trường "+node.ref);refs.add(node.ref);return fields.get(node.ref)}
    const ts=node.args.map(a=>infer(a,fields,refs)),op=node.op,len=ts.length;
    const count=(a,b=a)=>check(len>=a&&len<=b,op+": sai số đối số");
    const is=(i,type)=>check(ts[i]?.type===type,op+": đối số "+(i+1)+" phải là "+type);
    const col=()=>{is(0,"table");check(node.args[1]?.kind==="literal"&&typeof node.args[1].value==="string",op+": mã cột phải là chuỗi cố định");const c=ts[0].columns.find(c=>c.id===node.args[1].value);check(c,"Không tồn tại cột "+node.args[1].value);return c};
    switch(op){
      case "LAY":count(1);return ts[0];
      case "GHEP":count(2,30);is(0,"text");check(ts.slice(1).every(x=>scalar.includes(x.type)),"GHEP chỉ nhận trường đơn");return t("text");
      case "TONG":count(1,30);check((len===1&&ts[0].type==="list"&&ts[0].item==="number")||ts.every(x=>x.type==="number"),"TONG yêu cầu số");return t("number");
      case "DEM":count(1);check(["table","list"].includes(ts[0].type),"DEM yêu cầu bảng hoặc danh sách");return t("number");
      case "TY_LE":count(2);is(0,"number");is(1,"number");return t("number");
      case "BANG":count(1);is(0,"table");return ts[0];
      case "COT":count(2);return {type:"list",item:col().type};
      case "LOC":{count(3);const c=col();check(ts[2].type===c.type||(c.type==="date"&&ts[2].type==="text"),"LOC: sai kiểu giá trị so sánh");return ts[0]}
      case "NOI":count(2);is(0,"text");is(1,"list");return t("text");
      case "BANG_NHAU":count(2);check(scalar.includes(ts[0].type)&&same(ts[0],ts[1]),"BANG_NHAU: sai kiểu");return t("boolean");
      case "LON_HON":count(2);is(0,"number");is(1,"number");return t("boolean");
      case "NEU":count(3);is(0,"boolean");check(same(ts[1],ts[2]),"NEU: hai nhánh phải cùng kiểu");return ts[1];
      case "TRICH":count(3);is(0,"text");is(1,"text");is(2,"text");return t("text");
      case "VIET_HOA":count(1);is(0,"text");return t("text");
      case "NGAY":count(1);is(0,"text");return t("date");
      default:fail("Hàm không được hỗ trợ: "+op);
    }
  }
  function compile(spec){
    const n=normalize(spec),rules=new Map();
    for(const r of n.rules){
      check(obj(r)&&n.fields.has(r.target)&&!rules.has(r.target),"Đích không tồn tại hoặc trùng: "+r?.target);
      const ast=parse(r.expression),refs=new Set(),type=infer(ast,n.fields,refs);
      check(same(type,n.fields.get(r.target)),"Kiểu kết quả không khớp: "+r.target);
      rules.set(r.target,{target:r.target,expression:r.expression,ast,refs:[...refs]});
    }
    const visiting=new Set(),done=new Set(),order=[];
    function visit(k){check(!visiting.has(k),"Vòng phụ thuộc: "+k);if(done.has(k)||!rules.has(k))return;visiting.add(k);for(const r of rules.get(k).refs)visit(r);visiting.delete(k);done.add(k);order.push(k)}
    for(const k of rules.keys())visit(k);
    const inputs=[...n.fields.keys()].filter(x=>!rules.has(x));
    const clean={schema:1,name:n.name,documents:n.docs,rules:[...rules.values()].map(r=>({target:r.target,expression:r.expression}))};
    return {spec:clean,fields:n.fields,rules,order,inputs};
  }
  function evaluate(node,vals){
    if(node.kind==="literal")return node.value;
    if(node.kind==="ref"){check(own(vals,node.ref),"Thiếu nguồn "+node.ref);return vals[node.ref]}
    if(node.op==="NEU")return evaluate(node.args[evaluate(node.args[0],vals)?1:2],vals);
    const a=node.args.map(x=>evaluate(x,vals));
    switch(node.op){
      case "LAY":case "BANG":return a[0];
      case "GHEP":return a.slice(1).join(a[0]);
      case "TONG":return (Array.isArray(a[0])?a[0]:a).reduce((x,y)=>x+y,0);
      case "DEM":return a[0].length;
      case "TY_LE":check(a[1]!==0,"Không thể chia cho 0");return Math.round(a[0]/a[1]*10000)/100;
      case "COT":return a[0].map(x=>x[a[1]]);
      case "LOC":return a[0].filter(x=>x[a[1]]===a[2]);
      case "NOI":return a[1].join(a[0]);
      case "BANG_NHAU":return a[0]===a[1];
      case "LON_HON":return a[0]>a[1];
      case "TRICH":{const [s,start,end]=a;check(start&&end,"Mốc trích không được rỗng");const i=s.indexOf(start);check(i>=0&&s.indexOf(start,i+start.length)===-1,"Mốc đầu thiếu hoặc không duy nhất");const j=s.indexOf(end,i+start.length);check(j>=0&&s.indexOf(end,j+end.length)===-1,"Mốc cuối thiếu hoặc không duy nhất");return s.slice(i+start.length,j).trim()}
      case "VIET_HOA":return a[0].toLocaleUpperCase("vi-VN");
      case "NGAY":check(date(a[0]),"Ngày không hợp lệ");return a[0];
      default:fail("Hàm không hỗ trợ");
    }
  }
  function run(spec,input){
    const c=compile(spec);check(obj(input),"Đầu vào phải là đối tượng JSON");
    const vals=Object.create(null);
    for(const k of Object.keys(input))check(c.inputs.includes(k),"Không được ghi vào trường liên kết hoặc trường lạ: "+k);
    for(const k of c.inputs){check(own(input,k),"Thiếu dữ liệu đầu vào: "+k);vals[k]=clone(val(c.fields.get(k),input[k],k))}
    for(const k of c.order)vals[k]=clone(val(c.fields.get(k),evaluate(c.rules.get(k).ast,vals),k));
    const print=(f,v)=>f.type==="table"?[f.columns.map(x=>x.label).join("\t"),...v.map(r=>f.columns.map(x=>String(r[x.id])).join("\t"))].join("\n"):String(v);
    const documents=c.spec.documents.map(d=>({id:d.id,title:d.title,text:(d.body||d.fields.map(f=>f.label+": {{"+f.id+"}}").join("\n")).replace(/\{\{([A-Z][A-Z0-9_]{0,39})\}\}/g,(_,k)=>print(c.fields.get(d.id+"."+k),vals[d.id+"."+k]))}));
    return {values:clone(vals),documents,order:c.order};
  }
  function canonical(v){return Array.isArray(v)?v.map(canonical):obj(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v}
  function test(spec,cases){
    const c=compile(spec);check(Array.isArray(cases)&&cases.length>0&&cases.length<=50,"Cần 1–50 ca kiểm thử");
    const covered=new Set(),results=[];
    for(const [i,tc] of cases.entries()){
      check(obj(tc)&&obj(tc.expected)&&Object.keys(tc.expected).length>0,"Ca kiểm thử cần kết quả kỳ vọng");
      const r=run(c.spec,tc.input);for(const [k,v] of Object.entries(tc.expected)){check(c.rules.has(k),"Chỉ kiểm thử trường tính: "+k);covered.add(k);check(JSON.stringify(canonical(r.values[k]))===JSON.stringify(canonical(v)),"Ca "+(i+1)+" sai: "+k)}
      results.push({name:str(tc.name??"",120)?(tc.name||"Ca "+(i+1)):"Ca "+(i+1),checks:Object.keys(tc.expected).length});
    }
    check(c.order.every(k=>covered.has(k)),"Chưa có kỳ vọng cho mọi trường tính: "+c.order.filter(k=>!covered.has(k)).join(", "));
    return results;
  }
  function freeze(spec,cases,approval){
    check(approval==="XAC_NHAN_KHOA","Cần xác nhận khóa quy trình");
    const c=compile(spec);check(c.rules.size>0,"Chưa có quy tắc liên kết");
    const results=test(c.spec,cases);
    return {schema:1,kind:"TIEN_DO_FROZEN",engine:"0.3.0",workflow:c.spec,validation:{cases:results.length,checks:results.reduce((s,r)=>s+r.checks,0)}};
  }
  function inspectSuggestions(spec,items){
    const c=compile(spec);check(Array.isArray(items)&&items.length<=100,"AI trả về danh sách không hợp lệ");
    const results=[];
    for(const item of items){
      try{
        check(obj(item)&&str(item.target,100)&&str(item.expression,4000)&&str(item.reason,1000)&&item.reason.trim()&&Array.isArray(item.sources)&&item.sources.length<=30,"Đề xuất thiếu trường");
        check(!c.rules.has(item.target),"Đích đã có quy tắc; cần sửa thủ công");
        const ast=parse(item.expression),refs=new Set();const typ=infer(ast,c.fields,refs);
        check(refs.size>0,"Đề xuất AI cần ít nhất một nguồn");
        check(item.sources.every(x=>typeof x==="string")&&new Set(item.sources).size===item.sources.length&&item.sources.length===refs.size&&item.sources.every(k=>refs.has(k)),"Nguồn AI không khớp câu lệnh");
        check(c.fields.has(item.target)&&same(typ,c.fields.get(item.target)),"Đích không hợp lệ hoặc sai kiểu");
        compile({...c.spec,rules:[...c.spec.rules,{target:item.target,expression:item.expression}]});
        results.push({valid:true,target:item.target,expression:item.expression,reason:item.reason,sources:[...refs]});
      }catch(e){results.push({valid:false,target:typeof item?.target==="string"?item.target.slice(0,100):"",error:String(e.message)})}
    }
    return results;
  }
  function applySuggestions(spec,selected){
    const c=compile(spec);const checks=inspectSuggestions(c.spec,selected);
    check(checks.every(x=>x.valid),"Có đề xuất không hợp lệ");
    return compile({...c.spec,rules:[...c.spec.rules,...checks.map(x=>({target:x.target,expression:x.expression}))]}).spec;
  }
  return {compile,run,test,freeze,inspectSuggestions,applySuggestions,parse};
})();
