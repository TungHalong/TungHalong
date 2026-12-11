// V0.14 deterministic offline assembly. Node.js, no dependencies.
import {readFileSync,writeFileSync} from 'node:fs';
function buildUnified(airHtml,extHtml,core){
 const first=airHtml.match(/<script>([\s\S]*?)<\/script>/)?.[1],ext=extHtml.match(/<script>([\s\S]*?)<\/script>/)?.[1];if(!first||!ext)throw Error("Missing script");
 const data=JSON.parse(ext.match(/const DATA=(.*?);\nfunction makeApi/s)[1]);
 const end=ext.lastIndexOf('for(const [t,fn] of [["Trang chủ"');if(end<0)throw Error("Extension startup missing");
 let body=ext.slice(ext.indexOf("function makeApi("),end).replace('const api=makeApi(DATA),root=document.getElementById("view"),nav=document.getElementById("nav");','const api=makeApi(DATA),root=airUi.view;').replace('const score=el("p"),values=DATA.checklist.map(()=>false);','const score=el("p"),values=familyProgress;').replace('c.type="checkbox";c.onchange=()=>{values[i]=c.checked;render()}','c.type="checkbox";c.checked=values[i];c.onchange=()=>{values[i]=c.checked;render()}');
 if(!body.includes("root=airUi.view")||!body.includes("values=familyProgress"))throw Error("Bridge patch failed");
 const tracks=[
 {id:"public",title:"Người dân và gia đình",lessons:["L1","L4","L7","L8","L13","L19"],scenarios:["S01","S09","S12"],questions:["Q4","Q5","Q8","Q11","Q16","Q19"]},
 {id:"school",title:"Học sinh và nhà trường",lessons:["L1","L5","L6","L9","L20"],scenarios:["S02","S09","S11"],questions:["Q1","Q6","Q7","Q14","Q17","Q22"]},
 {id:"coast",title:"Ven biển, ngư dân và khách du lịch",lessons:["L2","L4","L8","L12","L15","L17"],scenarios:["S05","S06","S07","S08"],questions:["Q2","Q5","Q12","Q16","Q18","Q21"]},
 {id:"educator",title:"Cán bộ tuyên truyền",lessons:["L10","L11","L14","L16","L18","L20"],scenarios:["S04","S10","S11","S12"],questions:["Q9","Q10","Q15","Q17","Q20","Q22"]}];
 const safeJson=o=>JSON.stringify(o).replace(/</g,"\\u003c");
 const second=`const Academy=((air,airUi)=>{\nconst DATA=${safeJson(data)};\nconst familyProgress=DATA.checklist.map(()=>false);\n${body}\n${core}\nreturn createUnifiedAcademy(air,DATA,{root,nav:document.getElementById("academy-nav"),airNav:airUi.nav,stats:document.getElementById("stats"),el,btn,link,start,catalog,defenseView,safety,scenariosView,prepView,legalView,learning,quiz,media,tracks:${safeJson(tracks)},encycloDetail:airUi.encycloDetail,modelView:airUi.modelView,mediaDetail:airUi.mediaDetail,historyDetail:airUi.historyDetail});\n})(DATA,{view:v,nav,encycloDetail,modelView,mediaDetail,historyDetail});`;
 let out=airHtml.slice(0,airHtml.indexOf("<script>")).replace("<title>UAV ACADEMY</title>","<title>UNMANNED SYSTEMS ACADEMY V0.14</title>").replace("<h1>UAV ACADEMY</h1><p>Phổ cập kiến thức hàng không không người lái · V0.11</p>","<h1>UNMANNED SYSTEMS ACADEMY</h1><p>UAV · UGV · USV · UUV | Bách khoa và phòng thủ dân sự · V0.14</p>").replace('<nav id="nav" aria-label="Phân hệ"></nav>','<nav id="academy-nav" aria-label="Điều hướng chính"></nav><nav id="nav" aria-label="Học liệu UAV"></nav>').replace("</style>","[hidden]{display:none!important}#academy-nav{border-bottom:2px solid #b99e68;padding-bottom:10px}#view label{display:block;padding:5px}#view details,#view fieldset{margin:10px 0;padding:12px;border:1px solid #cbd5ce;border-radius:8px}#view textarea{width:100%;font:13px monospace}#view button:focus-visible,#academy-nav button:focus-visible{outline:3px solid #b99e68;outline-offset:2px}</style>");
 if(!out.includes('id="academy-nav"'))throw Error("Main navigation patch failed");
 return out+"<script>"+first+"</script><script>"+second+"</script></body></html>\n";
}
const read=p=>readFileSync(new URL(p,import.meta.url),'utf8');
const out=buildUnified(read('../legacy/index-v0.11.html'),read('../multidomain/index.html'),read('../core/unified.js'));
writeFileSync(new URL('../index.html',import.meta.url),out);
console.log('Built V0.14: '+out.length+' characters');
