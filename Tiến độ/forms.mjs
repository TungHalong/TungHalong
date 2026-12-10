import {specificationFields,taskProjection} from './task-projection.mjs';
// Dynamic versioned forms; original implementation.
export const forms = (function makeForms(){
  const copy=x=>JSON.parse(JSON.stringify(x));
  const ok=(v,m)=>{if(!v)throw Error(m)};
  const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
  const key=v=>{ok(typeof v==="string"&&/^[a-z][a-z0-9_]{0,39}$/.test(v)&&!["constructor","prototype","__proto__"].includes(v),"Mã cần dùng chữ thường, số và dấu gạch dưới");return v};
  const label=(v,n=120)=>{ok(typeof v==="string"&&v.trim()&&v.length<=n,"Tên hoặc nội dung không hợp lệ");return v.trim()};
  const date=v=>{ok(typeof v==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(v),"Ngày không hợp lệ");const d=new Date(v+"T00:00:00Z");ok(Number.isFinite(d.getTime())&&d.toISOString().slice(0,10)===v,"Ngày không hợp lệ");return v};
  const month=v=>{ok(typeof v==="string"&&/^\d{4}-(0[1-9]|1[0-2])$/.test(v),"Tháng không hợp lệ");return v};
  const fixed=[
    ["task_id","Mã nhiệm vụ","text"],["title","Nhiệm vụ","text"],["owner","Đầu mối","text"],["source","Căn cứ","text"],["output","Sản phẩm","text"],["due","Hạn hoàn thành","date"],["status","Trạng thái","text"],["progress","Tiến độ (%)","number"],["quantity","Số lượng","number"],["coefficient","Hệ số","number"],["stage","Bước xử lý","text"]
  ].map(([key,label,type])=>({key,label,type,required:true,section:"Thông tin hệ thống",subsection:"Trường cố định",options:[]}));
  const f=(key,label,type="text",required=false,section="Thông tin nhiệm vụ",subsection="Nội dung")=>({key,label,type,required,section,subsection,options:[]});
  const reminder=[f("task_id","Mã nhiệm vụ","text",true),f("title","Nội dung","text",true),f("owner","Đầu mối","text",true),f("due","Hạn","date",true),f("status","Trạng thái","text",true),f("progress","Tiến độ (%)","number",true),f("note","Ghi chú đôn đốc","textarea",false,"Theo dõi","Kết quả")];
  const version=(t,n)=>{const v=t?.versions.find(x=>x.version===n);ok(v,"Không tìm thấy phiên bản mẫu");return v};
  const latest=t=>t?.versions.at(-1);
  const template=(s,id)=>{const t=s.forms.templates.find(t=>t.id===id);ok(t,"Không tìm thấy mẫu");return t};
  const taskFields=fields=>[...fixed,...specificationFields.filter(f=>!fields.some(x=>x.key===f.key)),...fields];
  const fieldList=(s,id,v)=>{const fields=version(template(s,id),v).fields;return id==="task"?taskFields(fields):fields};
  const init=s=>{
    if(!s.forms)s.forms={schema:1,next:1,templates:[{id:"task",versions:[{version:1,name:"Đăng ký nhiệm vụ (mở rộng)",fields:[]}]},{id:"reminder",versions:[{version:1,name:"Sổ đôn đốc",fields:copy(reminder)}]}],rules:[{id:"task__reminder",from:"task",to:"reminder",enabled:true,revisions:[{version:1,map:reminder.filter(x=>x.key!=="note").map(x=>({from:x.key,to:x.key}))}]}],taskMeta:[],records:[],audit:[],snapshots:[]};
    ok(s.forms.schema===1,"Phiên bản mẫu không hỗ trợ");
    for(const t of s.tasks)if(!s.forms.taskMeta.some(m=>m.id===t.id))s.forms.taskMeta.push({id:t.id,version:1,values:{}});
    return s;
  };
  const audit=(s,day,type,details)=>s.forms.audit.push({seq:s.forms.audit.length+1,day,type,details:copy(details)});
  function normalizeFields(fields){
    ok(Array.isArray(fields)&&fields.length<=100,"Tối đa 100 trường mỗi mẫu");
    const used=new Set();
    return fields.map(x=>{
      const k=key(x.key);ok(!used.has(k),"Trùng mã trường: "+k);used.add(k);
      ok(["text","textarea","number","date","boolean","select"].includes(x.type),"Kiểu dữ liệu không hỗ trợ");
      const opts=x.type==="select"?(Array.isArray(x.options)?x.options.map(y=>label(y,100)):[]):[];
      ok(x.type!=="select"||(opts.length>0&&opts.length<=50&&new Set(opts).size===opts.length),"Danh sách chọn cần 1–50 lựa chọn không trùng");
      return {key:k,label:label(x.label),section:label(x.section||"Thông tin chung"),subsection:label(x.subsection||"Nội dung"),type:x.type,required:x.required===true,options:opts};
    });
  }
  const empty=v=>v===null||v===undefined||v==="";
  function value(field,v){
    if(empty(v)){ok(!field.required,"Thiếu "+field.label);return null}
    if(field.type==="number"){ok(typeof v==="number"&&Number.isFinite(v),"Sai kiểu số: "+field.label);return v}
    if(field.type==="boolean"){ok(typeof v==="boolean","Sai kiểu có/không: "+field.label);return v}
    if(field.type==="date")return date(v);
    if(field.type==="select"){ok(field.options.includes(v),"Giá trị không thuộc danh mục: "+field.label);return v}
    return label(v,4000);
  }
  function values(fields,input){
    ok(input&&typeof input==="object"&&!Array.isArray(input),"Dữ liệu biểu mẫu không hợp lệ");
    for(const k of Object.keys(input))ok(fields.some(f=>f.key===k),"Trường không có trong mẫu: "+k);
    return Object.fromEntries(fields.map(f=>[f.key,value(f,own(input,f.key)?input[f.key]:null)]));
  }
  function compatible(a,b){return !!a&&!!b&&a.type===b.type&&(!b.required||a.required)&&(a.type!=="select"||a.options.every(x=>b.options.includes(x)))}
  function checkMap(sf,tf,map){
    ok(Array.isArray(map)&&map.length>0&&map.length<=100,"Cần ít nhất một ánh xạ");
    const used=new Set();
    for(const p of map){
      const a=sf.find(f=>f.key===p.from),b=tf.find(f=>f.key===p.to);
      ok(compatible(a,b),"Không tương thích trường "+p.from+" → "+p.to);
      ok(!used.has(p.to),"Trùng trường đích "+p.to);used.add(p.to);
    }
    for(const t of tf)ok(!t.required||used.has(t.key),"Trường đích bắt buộc chưa được ánh xạ: "+t.key);
  }
  function checkDag(rules){
    const visiting=new Set(),done=new Set();
    const visit=id=>{ok(!visiting.has(id),"Không cho phép luồng vòng");if(done.has(id))return;visiting.add(id);for(const r of rules.filter(r=>r.from===id))visit(r.to);visiting.delete(id);done.add(id)};
    for(const r of rules)visit(r.from);
  }
  function saveTemplate(s,c,day){
    const id=key(c.id),name=label(c.name),fields=normalizeFields(c.fields);
    let t=s.forms.templates.find(x=>x.id===id);
    ok(t||s.forms.templates.length<40,"Tối đa 40 mẫu");
    if(id==="task")ok(fields.every(x=>!fixed.some(y=>y.key===x.key)&&(!specificationFields.some(y=>y.key===x.key)||latest(t)?.fields.some(y=>y.key===x.key))),"Không được dùng mã trường hệ thống; giữ nguyên trường trùng đã tồn tại từ mẫu cũ");
    else ok(fields.length>0,"Mẫu cần ít nhất một trường");
    // Protect all previously published mapping keys; labels and section order may change.
    if(t){
      for(const r of s.forms.rules){
        const cur=r.revisions.at(-1);
        if(!r.enabled)continue;
        const sf=r.from===id?(id==="task"?taskFields(fields):fields):fieldList(s,r.from,latest(template(s,r.from)).version);
        const tf=r.to===id?fields:fieldList(s,r.to,latest(template(s,r.to)).version);
        if(r.from===id||r.to===id)checkMap(sf,tf,cur.map);
      }
    }
    if(!t){t={id,versions:[]};s.forms.templates.push(t)}
    const v={version:(latest(t)?.version??0)+1,name,fields};
    t.versions.push(v);audit(s,day,"publish_template",{id,version:v.version});
  }
  function saveRule(s,c,day){
    const from=key(c.from),to=key(c.to);ok(from!==to&&to!=="task","Không được nối vòng hoặc ghi ngược vào nhiệm vụ gốc");
    const sf=fieldList(s,from,latest(template(s,from)).version),tf=fieldList(s,to,latest(template(s,to)).version);
    const map=(c.map||[]).map(p=>({from:key(p.from),to:key(p.to)}));checkMap(sf,tf,map);
    let r=s.forms.rules.find(x=>x.from===from&&x.to===to);
    ok(r||s.forms.rules.length<60,"Tối đa 60 luồng");
    checkDag([...s.forms.rules.filter(x=>x!==r),{from,to}]);
    if(!r){r={id:from+"__"+to,from,to,enabled:true,revisions:[]};s.forms.rules.push(r)}
    r.revisions.push({version:(r.revisions.at(-1)?.version??0)+1,map});r.enabled=true;
    audit(s,day,"publish_rule",{id:r.id,version:r.revisions.at(-1).version});
  }
  function src(s,id,core,day){
    if(id==="task")return s.tasks.map(t=>{
      const meta=s.forms.taskMeta.find(m=>m.id===t.id);
      const custom=version(template(s,"task"),meta.version).fields;const projected=Object.fromEntries(Object.entries(taskProjection(t)).filter(([k])=>!custom.some(f=>f.key===k)));
      return {id:t.id,month:t.month,version:meta.version,values:{...projected,...meta.values,task_id:t.id,title:t.title,owner:t.owner,source:t.source,output:t.output,due:t.due,status:core.status(t,day),progress:core.progress(t),quantity:t.quantity,coefficient:t.coefficient,stage:t.stage}};
    });
    return s.forms.records.filter(r=>r.form===id);
  }
  function sync(s,core,day){
    init(s);date(day);const remaining=s.forms.rules.slice();const sorted=[];
    while(remaining.length){const i=remaining.findIndex(r=>!remaining.some(p=>p.to===r.from));ok(i>=0,"Luồng vòng");sorted.push(remaining.splice(i,1)[0])}
    let created=0,updated=0,skipped=0;
    for(const rule of sorted){
      if(!rule.enabled)continue;
      for(const source of src(s,rule.from,core,day)){
        if(s.closed.includes(source.month))continue;
        const old=s.forms.records.find(r=>r.link?.rule===rule.id&&r.link.source===source.id);
        if(old&&s.closed.includes(old.month))continue;
        const v=old?version(template(s,rule.to),old.version):latest(template(s,rule.to));
        const rev=old?rule.revisions.find(r=>r.version===old.link.revision):rule.revisions.at(-1);
        ok(rev,"Phiên bản luồng thất lạc");
        const sf=fieldList(s,rule.from,source.version);
        // Rules added later cannot safely invent missing fields in old records.
        try{checkMap(sf,v.fields,rev.map)}catch(e){skipped++;continue}
        const nextValues=Object.fromEntries(v.fields.map(f=>[f.key,old&&own(old.values,f.key)?old.values[f.key]:null]));
        for(const p of rev.map)nextValues[p.to]=source.values[p.from]??null;
        const normalized=values(v.fields,nextValues);
        if(old){
          if(JSON.stringify(old.values)!==JSON.stringify(normalized)){
            old.values=normalized;old.updated=day;updated++;audit(s,day,"sync_record",{id:old.id,rule:rule.id,source:source.id});
          }
        }else{
          ok(s.forms.records.length<10000,"Vượt giới hạn bản ghi demo");
          const id="FR-"+s.forms.next++;
          const r={id,form:rule.to,version:v.version,month:source.month,values:normalized,link:{rule:rule.id,revision:rev.version,source:source.id,from:rule.from},created:day,updated:day};
          s.forms.records.push(r);created++;audit(s,day,"create_link",{id,rule:rule.id,source:source.id});
        }
      }
    }
    return {created,updated,skipped};
  }
  function taskExtension(s,id){
    init(s);const m=s.forms.taskMeta.find(x=>x.id===id);return m?{schema:version(template(s,"task"),m.version),values:copy(m.values)}:{schema:latest(template(s,"task")),values:{}};
  }
  function apply(s0,c,day,core){
    const s=init(copy(s0));date(day);
    const guard=m=>{month(m);ok(!s.closed.includes(m),"Tháng đã khóa")};
    switch(c.type){
      case "form_template":saveTemplate(s,c,day);break;
      case "form_rule":saveRule(s,c,day);break;
      case "form_rule_toggle":{
        const r=s.forms.rules.find(x=>x.id===c.id);ok(r,"Không tìm thấy luồng");
        if(c.enabled){checkMap(fieldList(s,r.from,latest(template(s,r.from)).version),fieldList(s,r.to,latest(template(s,r.to)).version),r.revisions.at(-1).map)}
        r.enabled=c.enabled===true;audit(s,day,"toggle_rule",{id:r.id,enabled:r.enabled});break;
      }
      case "form_record":{
        const id=key(c.form);ok(id!=="task","Dùng sổ đăng ký nhiệm vụ");
        if(c.id){
          const r=s.forms.records.find(x=>x.id===c.id&&x.form===id);ok(r,"Bản ghi không tồn tại");guard(r.month);
          const v=version(template(s,id),r.version);
          const mapped=r.link?s.forms.rules.find(x=>x.id===r.link.rule).revisions.find(x=>x.version===r.link.revision).map.map(x=>x.to):[];
          for(const k of Object.keys(c.values||{}))ok(!mapped.includes(k),"Trường liên kết chỉ đọc: "+k);
          const old=copy(r.values);r.values=values(v.fields,{...r.values,...c.values});r.updated=day;audit(s,day,"edit_record",{id:r.id,old,next:r.values});
        }else{
          guard(c.month);const v=latest(template(s,id));ok(s.forms.records.length<10000,"Vượt giới hạn bản ghi demo");
          const r={id:"FR-"+s.forms.next++,form:id,version:v.version,month:c.month,values:values(v.fields,c.values),link:null,created:day,updated:day};s.forms.records.push(r);audit(s,day,"create_record",{id:r.id,form:id,version:v.version});
        }break;
      }
      case "form_task_fields":{
        const t=s.tasks.find(t=>t.id===c.id);ok(t,"Không tìm thấy nhiệm vụ");guard(t.month);
        const m=s.forms.taskMeta.find(m=>m.id===c.id),v=version(template(s,"task"),m.version);
        const old=copy(m.values);m.values=values(v.fields,{...m.values,...c.values});audit(s,day,"edit_task_fields",{id:t.id,old,next:m.values});break;
      }
      case "form_sync":break;
      default:throw Error("Lệnh biểu mẫu không hỗ trợ");
    }
    return {state:s,result:sync(s,core,day)};
  }
  function integrate(s0,c,day,core){
    if(c.type.startsWith("form_"))return apply(s0,c,day,core);
    let s=init(copy(s0));
    if(c.type==="register"){
      const v=latest(template(s,"task")),extra=values(v.fields,c.formValues||{});
      const prior=new Set(s.tasks.map(t=>t.id));s=core.apply(s,c,day);
      const t=s.tasks.find(t=>!prior.has(t.id));ok(t,"Không tìm thấy nhiệm vụ mới");
      s.forms.taskMeta.push({id:t.id,version:v.version,values:extra});
    }else{
      if(c.type==="snapshot"||c.type==="close")sync(s,core,day);
      s=core.apply(s,c,day);
      if(c.type==="snapshot"||c.type==="close"){
        const m=c.month;const snap=s.snapshots.at(-1);
        s.forms.snapshots.push({month:m,label:snap.label,day,records:copy(s.forms.records.filter(r=>r.month===m)),taskMeta:copy(s.forms.taskMeta.filter(x=>s.tasks.some(t=>t.month===m&&t.id===x.id)))});
      }
    }
    return {state:s,result:sync(s,core,day)};
  }
  function recordView(s,formId,recordId){
    init(s);const t=template(s,formId);const r=s.forms.records.find(x=>x.id===recordId&&x.form===formId);
    const v=r?version(t,r.version):latest(t);
    const locked=r?.link?s.forms.rules.find(x=>x.id===r.link.rule).revisions.find(x=>x.version===r.link.revision).map.map(p=>p.to):[];
    return {schema:copy(v),record:r?copy(r):null,locked};
  }
  function rootTask(s,r){
    const seen=new Set();while(r?.link){if(seen.has(r.id))return null;seen.add(r.id);if(r.link.from==="task")return r.link.source;r=s.forms.records.find(x=>x.id===r.link.source)}return null;
  }
  return {init,integrate,apply,sync,taskExtension,recordView,rootTask,fields:(s,id)=>fieldList(s,id,latest(template(s,id)).version),latest:(s,id)=>copy(latest(template(s,id)))};
})();
