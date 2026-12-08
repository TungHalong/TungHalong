// ARMY EXAM V0.2 original studio core
const ExamStudio=(function makeStudio(){
  const clone=x=>JSON.parse(JSON.stringify(x)), plain=x=>x!==null&&typeof x==="object"&&!Array.isArray(x), norm=x=>x.normalize("NFC").trim().replace(/\s+/g," ").toLocaleLowerCase("vi"), nonempty=(x,max=5000)=>typeof x==="string"&&x.trim().length>0&&x.length<=max, unique=a=>new Set(a).size===a.length;
  const visual=typeof module!=="undefined"&&module.exports?require("./visual-core.js"):window.ExamVisual;
  const scenario=typeof module!=="undefined"&&module.exports?require("./scenario-core.js"):window.ExamScenario;
  const types=["single","multi","tf","text","match","order","number","group","sjt","hotspot",...visual.types,...scenario.types];
  const states=["draft","review","approved_demo","retired"];
  const safeId=x=>typeof x==="string"&&/^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/.test(x)&&!["constructor","prototype","__proto__","toString","valueOf"].includes(x);
  const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
  const fail=m=>{throw new Error(m)};
  const eq=(a,b)=>Array.isArray(a)&&a.length===b.length&&unique(a)&&a.every(x=>b.includes(x));
  const list=(a)=>Array.isArray(a)&&a.length>=1&&a.length<=100&&a.every(x=>plain(x)&&safeId(x.id)&&nonempty(x.label,1000))&&unique(a.map(x=>x.id));
  function entry(input){
    if(!plain(input)||!plain(input.question)||!plain(input.source))fail("Thiếu câu hỏi hoặc thông tin nguồn.");
    const q=input.question,s=input.source;
    if(!safeId(q.id)||!types.includes(q.type)||!nonempty(q.prompt)||!nonempty(q.explanation)||!Number.isFinite(q.maxPoints)||q.maxPoints<=0||q.maxPoints>100)fail("Mã, dạng câu, nội dung, giải thích hoặc điểm không hợp lệ.");
    if(!nonempty(input.category,120)||!nonempty(input.topic,120)||!["easy","medium","hard"].includes(input.difficulty)||!["recall","understand","apply"].includes(input.competency))fail("Thiếu phân loại chuyên ngành, chủ đề, độ khó hoặc năng lực.");
    if(!["synthetic","public_reference"].includes(s.kind)||!nonempty(s.title,250)||typeof s.locator!=="string"||s.locator.length>1000)fail("Nguồn không hợp lệ.");
    if(s.kind==="public_reference"&&!/^https:\/\/[^\s/]+(?:\/[^\s]*)?$/i.test(s.locator))fail("Nguồn công khai phải có liên kết HTTPS.");
    const x={id:q.id,type:q.type,prompt:q.prompt.trim(),maxPoints:q.maxPoints,status:"demo",explanation:q.explanation.trim(),source:s.title.trim()};
    if(visual.types.includes(q.type)){
      const n=visual.normalize({...q,source:s.title.trim()});
      Object.assign(x,n);
    }
    if(scenario.types.includes(q.type))Object.assign(x,scenario.normalize({...q,source:s.title.trim()}));
    const a=q.answer;
    const choice=()=>{if(!list(q.options)||q.options.length<2)fail("Cần ít nhất hai lựa chọn, mã không trùng.");x.options=q.options.map(o=>({id:o.id,label:o.label.trim()}));return x.options.map(o=>o.id)};
    switch(q.type){
      case "single":case "tf":{const ids=choice();if(!ids.includes(a)||(q.type==="tf"&&!eq(ids,["true","false"])))fail("Đáp án đơn hoặc đúng/sai không hợp lệ.");x.answer=a;break;}
      case "multi":case "hotspot":{const ids=choice();if(!Array.isArray(a)||!a.length||!unique(a)||!a.every(v=>ids.includes(v)))fail("Đáp án nhiều lựa chọn không hợp lệ.");if(q.scoring!==undefined&&!["all","partial"].includes(q.scoring))fail("Quy tắc điểm không hợp lệ.");x.answer=[...a];x.scoring=q.scoring||"all";break;}
      case "text":if(!Array.isArray(a)||!a.length||a.length>30||!a.every(v=>nonempty(v,500))||!unique(a.map(norm)))fail("Cần danh sách đáp án chữ không trùng.");x.answer=a.map(v=>v.trim());break;
      case "number":if(!Number.isFinite(a)||Math.abs(a)>1e12||!Number.isFinite(q.tolerance)||q.tolerance<0||q.tolerance>1e12)fail("Đáp án số/sai số không hợp lệ.");x.answer=a;x.tolerance=q.tolerance;break;
      case "order":{const ids=choice();if(!eq(a,ids))fail("Thứ tự đáp án phải chứa đủ mã lựa chọn một lần.");x.answer=[...a];break;}
      case "match":case "group":{const ids=choice();if(!list(q.items)||!plain(a)||!eq(Object.keys(a),q.items.map(v=>v.id))||!Object.values(a).every(v=>ids.includes(v)))fail("Đáp án ghép nối/phân nhóm không đầy đủ.");x.items=q.items.map(v=>({id:v.id,label:v.label.trim()}));x.answer=Object.fromEntries(x.items.map(v=>[v.id,a[v.id]]));break;}
      case "sjt":{const ids=choice();if(!plain(a)||!ids.includes(a.best)||!ids.includes(a.worst)||a.best===a.worst)fail("Hai phương án SJT phải hợp lệ và khác nhau.");x.answer={best:a.best,worst:a.worst};break;}
    }
    return {question:x,category:input.category.trim(),topic:input.topic.trim(),difficulty:input.difficulty,competency:input.competency,source:{kind:s.kind,title:s.title.trim(),locator:s.locator.trim(),verification:s.kind==="synthetic"?"demo_only":"unverified"}};
  }
  function blank(){return {schemaVersion:1,records:[]}}
  const last=r=>r.history[r.history.length-1];
  function find(state,id){return state.records.find(r=>r.id===id)}
  function time(at){if(typeof at!=="string"||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/.test(at)||!Number.isFinite(Date.parse(at))||new Date(at).toISOString()!==at)fail("Thời điểm nhật ký không hợp lệ.");return at}
  const transitions={submit:{from:"draft",to:"review"},return:{from:"review",to:"draft"},approve:{from:"review",to:"approved_demo"},retire:{from:"approved_demo",to:"retired"}};
  function conflict(state,e,id){return state.records.some(r=>r.id!==id&&norm(last(r).entry.question.prompt)===norm(e.question.prompt))}
  function apply(state,id,event,payload,at){
    time(at); if(!safeId(id))fail("Mã câu hỏi không hợp lệ.");
    const existing=find(state,id); let next,phase;
    if(event==="create"){
      if(existing)fail("Trùng mã câu hỏi: "+id);
      next=entry(payload);phase="draft";
    } else {
      if(!existing)fail("Không tìm thấy câu hỏi.");
      const cur=last(existing);if(at<cur.at)fail("Thời điểm nhật ký không được lùi.");
      if(event==="edit"||event==="revise"){
        if(cur.phase!==(event==="edit"?"draft":"approved_demo"))fail("Không được sửa ở trạng thái này.");
        next=entry(payload);phase="draft";
      }else{
        const t=own(transitions,event)?transitions[event]:null;
        if(!t||cur.phase!==t.from)fail("Chuyển trạng thái không hợp lệ.");
        next=clone(cur.entry);phase=t.to;
        if(event==="approve"&&next.source.kind!=="synthetic")fail("Nguồn chưa xác minh; không được duyệt thử nghiệm.");
      }
    }
    if(next.question.id!==id)fail("Không được đổi mã câu hỏi.");
    if(conflict(state,next,id))fail("Trùng nội dung câu hỏi.");
    const h={version:existing?existing.history.length+1:1,event,phase,at,entry:next};
    const rec={id,history:[...(existing?clone(existing.history):[]),h]};
    return {schemaVersion:1,records:existing?state.records.map(r=>r.id===id?rec:clone(r)):[...clone(state.records),rec]};
  }
  function restore(raw){
    if(!plain(raw)||raw.schemaVersion!==1||!Array.isArray(raw.records)||raw.records.length>5000)fail("Kho lưu không hợp lệ.");
    let out=blank();let events=0;
    for(const record of raw.records){
      if(!plain(record)||!safeId(record.id)||!Array.isArray(record.history)||!record.history.length||find(out,record.id))fail("Lịch sử câu hỏi không hợp lệ.");
      let one=blank();
      for(const h of record.history){
        if(++events>20000||!plain(h))fail("Lịch sử quá lớn hoặc không hợp lệ.");
        one=apply(one,record.id,h.event,h.entry,h.at);
        const rebuilt=last(one.records[0]);
        if(rebuilt.version!==h.version||rebuilt.phase!==h.phase||JSON.stringify(rebuilt.entry)!==JSON.stringify(h.entry))fail("Lịch sử không nhất quán.");
      }
      const latest=last(one.records[0]).entry;
      if(conflict(out,latest,record.id))fail("Nội dung kho bị trùng.");
      out.records.push(one.records[0]);
    }
    return out;
  }
  function approved(state){return state.records.filter(r=>last(r).phase==="approved_demo"&&last(r).entry.source.kind==="synthetic").map(r=>clone(last(r).entry.question))}
  function packet(state){return {schemaVersion:1,kind:"army-exam-demo-bank",entries:state.records.filter(r=>last(r).phase!=="retired").map(r=>clone(last(r).entry))}}
  function importJSON(text){
    if(typeof text!=="string"||text.length>2e6)fail("Tệp quá lớn.");
    let p;try{p=JSON.parse(text.replace(/^\uFEFF/,""))}catch{fail("JSON không đúng cú pháp.")}
    if(!plain(p)||p.schemaVersion!==1||p.kind!=="army-exam-demo-bank"||!Array.isArray(p.entries)||!p.entries.length||p.entries.length>500)fail("Gói JSON phải có schemaVersion=1, kind=army-exam-demo-bank, 1–500 entries.");
    return p.entries.map(entry);
  }
  const headers=["id","type","prompt","options","answer","explanation","category","topic","difficulty","competency","source_kind","source_title","source_locator","maxPoints","items","tolerance","scoring"];
  function importTSV(text){
    if(typeof text!=="string"||text.length>2e6)fail("Tệp quá lớn.");
    const lines=text.replace(/^\uFEFF/,"").split(/\r?\n/).filter(l=>l.trim());
    if(lines.length<2||lines.length>501||lines[0].split("\t").join("\t")!==headers.join("\t"))fail("Sai dòng tiêu đề TSV hoặc số dòng.");
    const parse=(s,field)=>{try{return JSON.parse(s)}catch{fail("JSON ô "+field+" không hợp lệ.")}};
    return lines.slice(1).map((line,i)=>{try{
      const cells=line.split("\t");if(cells.length!==headers.length)fail("Sai số cột.");
      const r=Object.fromEntries(headers.map((k,j)=>[k,cells[j]]));
      if(visual.types.includes(r.type)||scenario.types.includes(r.type))fail("Câu đa phương tiện/thực hành phải nhập qua gói JSON.");
      const q={id:r.id,type:r.type,prompt:r.prompt,answer:parse(r.answer,"answer"),explanation:r.explanation,maxPoints:r.maxPoints.trim()?Number(r.maxPoints):NaN};
      if(r.options)q.options=parse(r.options,"options");
      if(r.items)q.items=parse(r.items,"items");
      if(r.tolerance!=="")q.tolerance=Number(r.tolerance);
      if(r.scoring)q.scoring=r.scoring;
      return entry({question:q,category:r.category,topic:r.topic,difficulty:r.difficulty,competency:r.competency,source:{kind:r.source_kind,title:r.source_title,locator:r.source_locator}});
    }catch(e){fail("Dòng "+(i+2)+": "+e.message)}});
  }
  function importEntries(state,entries,at){
    if(!Array.isArray(entries)||!entries.length||entries.length>500||state.records.length+entries.length>5000)fail("Số lượng nhập không hợp lệ.");
    let next=state;
    for(const item of entries){const e=entry(item);next=apply(next,e.question.id,"create",e,at)}
    return next;
  }
  return {types,states,headers,entry,blank,last,find,apply,restore,approved,packet,importJSON,importTSV,importEntries};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=ExamStudio;
if(typeof window!=="undefined")window.ExamStudio=ExamStudio;
