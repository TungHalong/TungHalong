const S=require("./studio-core.js");
const engine=require("./engine.js");
const seed={
  "category": "Văn thư – hành chính",
  "topic": "Rà soát dữ liệu giả lập",
  "difficulty": "easy",
  "competency": "understand",
  "source": {
    "kind": "synthetic",
    "title": "Tình huống tự biên soạn",
    "locator": "DEMO-2026"
  },
  "question": {
    "id": "ST01",
    "type": "single",
    "prompt": "Bảng giả lập ghi 2 + 2 bằng bao nhiêu?",
    "options": [
      {
        "id": "a",
        "label": "4"
      },
      {
        "id": "b",
        "label": "5"
      }
    ],
    "answer": "a",
    "maxPoints": 10,
    "explanation": "2 + 2 = 4."
  }
};
const runStudioTests=function runStudioTests(S,base,at){
 let n=0;const check=(name,cond)=>{if(!cond)throw Error("FAIL "+name);n++};
 const throws=(name,fn)=>{let hit=false;try{fn()}catch{hit=true}check(name,hit)};
 const copy=x=>JSON.parse(JSON.stringify(x)),withQ=(patch)=>({...base,question:{...base.question,...patch}});
 const blank=S.blank();
 let a=S.apply(blank,"ST01","create",base,at);
 check("create draft",S.last(a.records[0]).phase==="draft");
 check("immutable",blank.records.length===0);
 check("force demo",S.last(a.records[0]).entry.question.status==="demo");
 check("version 1",S.last(a.records[0]).version===1);
 throws("duplicate id",()=>S.apply(a,"ST01","create",base,at));
 throws("duplicate normalized prompt",()=>S.apply(a,"ST02","create",withQ({id:"ST02",prompt:"  "+base.question.prompt.toUpperCase()+"  "}),at));
 throws("invalid id",()=>S.entry(withQ({id:"__proto__"})));
 throws("invalid answer",()=>S.entry(withQ({answer:"x"})));
 throws("zero score",()=>S.entry(withQ({maxPoints:0})));
 throws("oversize score",()=>S.entry(withQ({maxPoints:101})));
 throws("missing explanation",()=>S.entry(withQ({explanation:" "})));
 throws("missing category",()=>S.entry({...base,category:""}));
 throws("invalid difficulty",()=>S.entry({...base,difficulty:"extreme"}));
 throws("unknown source",()=>S.entry({...base,source:{...base.source,kind:"internal"}}));
 throws("public source not HTTPS",()=>S.entry({...base,source:{kind:"public_reference",title:"Public",locator:"http://example.org"}}));
 throws("direct approve",()=>S.apply(a,"ST01","approve",null,at));
 throws("change id",()=>S.apply(a,"ST01","edit",withQ({id:"ST02"}),at));
 let edited=S.apply(a,"ST01","edit",withQ({prompt:"Bảng giả lập: tính 2 + 2."}),at);
 check("edit v2",S.last(edited.records[0]).version===2);
 check("old prompt retained",edited.records[0].history[0].entry.question.prompt===base.question.prompt);
 let review=S.apply(edited,"ST01","submit",null,at);
 check("review",S.last(review.records[0]).phase==="review");
 throws("edit locked",()=>S.apply(review,"ST01","edit",base,at));
 let returned=S.apply(review,"ST01","return",null,at);
 check("returned draft",S.last(returned.records[0]).phase==="draft");
 let approved=S.apply(review,"ST01","approve",null,at);
 check("approved only demo",S.approved(approved).length===1&&S.approved(approved)[0].status==="demo");
 throws("approved edit locked",()=>S.apply(approved,"ST01","edit",base,at));
 check("revise draft",S.approved(S.apply(approved,"ST01","revise",base,at)).length===0);
 let retired=S.apply(approved,"ST01","retire",null,at);
 check("retire removed",S.approved(retired).length===0);
 check("retired omitted export",S.packet(retired).entries.length===0);
 throws("retired reapprove",()=>S.apply(retired,"ST01","approve",null,at));
 const pub={...base,source:{kind:"public_reference",title:"Tài liệu tham khảo công khai chưa xác minh",locator:"https://example.org/document"}};
 let p=S.apply(blank,"ST01","create",pub,at);p=S.apply(p,"ST01","submit",null,at);
 throws("public blocked",()=>S.apply(p,"ST01","approve",null,at));
 check("source status",S.last(p.records[0]).entry.source.verification==="unverified");
 const parsed=S.importJSON(JSON.stringify(S.packet(approved)));
 check("packet round trip",parsed.length===1&&parsed[0].question.id==="ST01");
 check("import resets lifecycle",S.last(S.importEntries(blank,parsed,at).records[0]).phase==="draft");
 throws("wrong schema",()=>S.importJSON('{"schemaVersion":2,"kind":"army-exam-demo-bank","entries":[]}'));
 throws("wrong json",()=>S.importJSON("{broken"));
 throws("atomic duplicate",()=>S.importEntries(blank,[base,base],at));
 check("atomic unchanged",blank.records.length===0);
 throws("duplicate import existing",()=>S.importEntries(a,[base],at));
 const r={id:"ST03",type:"single",prompt:"Câu TSV giả lập?",options:JSON.stringify(base.question.options),answer:'"a"',explanation:"Mẫu",category:"Hành chính",topic:"Mẫu",difficulty:"easy",competency:"recall",source_kind:"synthetic",source_title:"Tự biên soạn",source_locator:"",maxPoints:"10",items:"",tolerance:"",scoring:""};
 const tsv=S.headers.join("\t")+"\n"+S.headers.map(k=>r[k]).join("\t");
 check("valid TSV",S.importTSV(tsv)[0].question.id==="ST03");
 throws("invalid TSV header",()=>S.importTSV("id\tanswer\n1\t2"));
 throws("TSV invalid json cell",()=>S.importTSV(tsv.replace('"a"\tMẫu','bad\tMẫu')));
 check("restore exact",JSON.stringify(S.restore(copy(approved)))===JSON.stringify(approved));
 const forged=copy(approved);forged.records[0].history[0].phase="approved_demo";
 throws("reject forged state",()=>S.restore(forged));
 const forged2=copy(approved);forged2.records[0].history[1].version=10;
 throws("reject forged revision",()=>S.restore(forged2));
 const forged3=copy(approved);forged3.records[0].history[3].entry.question.answer="b";
 throws("reject changed approval answer",()=>S.restore(forged3));
 throws("reject time regression",()=>S.apply(a,"ST01","submit",null,"2026-12-07T10:00:00.000Z"));
 throws("reject bad timestamp",()=>S.apply(blank,"ST01","create",base,"2026-02-30T10:00:00.000Z"));
 check("multi",S.entry(withQ({type:"multi",answer:["a"],scoring:"partial"})).question.scoring==="partial");
 throws("multi repeated",()=>S.entry(withQ({type:"multi",answer:["a","a"]})));
 check("tf",S.entry(withQ({type:"tf",options:[{id:"true",label:"Đúng"},{id:"false",label:"Sai"}],answer:"true"})).question.type==="tf");
 check("text",S.entry(withQ({type:"text",answer:["Bản sao"]})).question.answer[0]==="Bản sao");
 throws("text duplicate normalized",()=>S.entry(withQ({type:"text",answer:["Bản sao"," BẢN  SAO "]})));
 check("number",S.entry(withQ({type:"number",answer:4,tolerance:0})).question.answer===4);
 throws("number invalid tolerance",()=>S.entry(withQ({type:"number",answer:4,tolerance:-1})));
 check("order",S.entry(withQ({type:"order",answer:["b","a"]})).question.answer[0]==="b");
 throws("order missing",()=>S.entry(withQ({type:"order",answer:["a"]})));
 check("match",S.entry(withQ({type:"match",items:[{id:"i1",label:"Mục 1"}],answer:{i1:"a"}})).question.answer.i1==="a");
 check("group",S.entry(withQ({type:"group",items:[{id:"i1",label:"Mục 1"}],answer:{i1:"b"}})).question.answer.i1==="b");
 check("sjt",S.entry(withQ({type:"sjt",answer:{best:"a",worst:"b"}})).question.answer.worst==="b");
 throws("sjt same",()=>S.entry(withQ({type:"sjt",answer:{best:"a",worst:"a"}})));
 check("hotspot",S.entry(withQ({type:"hotspot",answer:["a"]})).question.type==="hotspot");
 throws("unknown type",()=>S.entry(withQ({type:"video"})));
 check("at least ten legacy types",S.types.length>=10);
 return n;
};
console.log(runStudioTests(S,seed,"2026-12-08T10:00:00.000Z")+" studio logic checks passed");
const demo=require("./demo-bank.js");
for(const q of demo){const e=S.entry({question:q,category:"Demo",topic:"Demo",difficulty:"easy",competency:"understand",source:{kind:"synthetic",title:"Demo",locator:""}});if(!engine.validate(e.question))throw Error("Integration mismatch "+q.id)}
console.log("10 demo question compatibility checks passed (run locally)");
