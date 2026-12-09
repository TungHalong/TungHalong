import {wardDraft,recommendations,roleDisplay} from './role-suggestions.mjs';
import {migratePackage} from './migration.mjs';
import {mountPreview} from './template-preview.mjs';
import {policy} from './policy.mjs';
const cp=x=>JSON.parse(JSON.stringify(x));
const el=(tag,label)=>{const e=document.createElement(tag);if(label!==undefined)e.textContent=label;return e};
const tables={sources:"Căn cứ",roles:"Chức danh",domains:"Chuyên ngành",duties:"Chức trách",products:"Sản phẩm",criteria:"Tiêu chí",templates:"Biểu mẫu",rules:"Quy tắc",flows:"Liên thông"};
const fields={sources:[["id","Mã"],["number","Số hiệu"],["issuer","Cơ quan"],["clause","Điều khoản"]],roles:[["id","Mã"],["name","Tên"],["source","Căn cứ","sources"]],domains:[["id","Mã"],["name","Tên"],["source","Căn cứ","sources"],["parent","Nhóm cha","domains?"]],duties:[["id","Mã"],["name","Tên"],["source","Căn cứ","sources"],["domain","Chuyên ngành","domains"],["roles","Chức danh","roles*"]],products:[["id","Mã"],["name","Tên"],["source","Căn cứ","sources"],["duty","Chức trách","duties"],["unit","ĐVT"],["acceptance","Nghiệm thu"]],criteria:[["id","Mã"],["name","Tên"],["source","Căn cứ","sources"],["scope","Phạm vi",["collective","individual"]],["domain","Chuyên ngành","domains"],["mode","Chế độ",["manual_evidence","work_summary"]]],templates:[["id","Mã"],["name","Tên"],["source","Căn cứ","sources"],["scope","Phạm vi",["collective","individual"]],["domain","Chuyên ngành","domains"],["criteria","Tiêu chí","criteria*"]],rules:[["id","Mã"],["name","Tên"],["source","Căn cứ","sources"],["criterion","Tiêu chí","criteria"],["products","Sản phẩm","products*"],["metric","Phép tổng hợp",["accepted_count","accepted_pct","ontime_pct"]]],flows:[["id","Mã"],["name","Tên luồng"],["source","Căn cứ","sources"],["from","Mẫu nguồn","templates"],["to","Mẫu đích","templates"]]};
export function mountPolicy({getState,getMonth,getDay,mutate,show,download}){
 const root=document.getElementById("policyPanel");let pack=null,base=null,table="sources",selected=null,dirty=false,rowDirty=false;
 const toolbar=el("div"),editor=el("div"),listing=el("div"),status=el("p"),history=el("div"),preview=el("pre"),name=el("input"),ref=el("input"),effective=el("input");
 effective.type="month";name.placeholder="Tên gói cấu hình";ref.placeholder="Căn cứ xác nhận giả lập";toolbar.className="compact";
 const button=(t,f)=>{const b=el("button",t);b.type="button";b.onclick=()=>Promise.resolve().then(f).catch(e=>show(e.message));return b};
 const abandon=()=>!rowDirty||confirm("Bỏ thay đổi của mục chưa ghi vào bản nháp?");
 const requireRow=()=>{if(rowDirty)throw Error("Hãy ghi mục đang sửa vào bản nháp trước.")};
 const label=(t,e)=>{const l=el("label",t);l.append(e);return l};
 const blank=()=>({schema:1,name:"Gói thử nghiệm",...Object.fromEntries(Object.keys(tables).map(k=>[k,[]]))});
 const choose=(options,current,multi=false,optional=false)=>{const e=el("select");e.multiple=multi;if(optional||!multi){const o=el("option","— Chọn —");o.value="";e.append(o)}for(const [v,t] of options){const o=el("option",t);o.value=v;o.selected=multi?(current||[]).includes(v):v===current;e.append(o)}return e};
 function control(spec,v){const [k,t,type]=spec;let e;if(Array.isArray(type))e=choose(type.map(x=>[x,x]),v);else if(type){const key=type.replace(/[?*]$/,"");e=choose(pack[key].map(x=>[x.id,x.name||x.number]),v,type.endsWith("*"),type.endsWith("?"))}else{e=el("input");e.value=v??""}return {element:e,node:label(t,e),read:()=>[k,typeof type==="string"&&type.endsWith("*")?Array.from(e.selectedOptions).map(x=>x.value):typeof type==="string"&&type.endsWith("?")?(e.value||null):e.value]}}
 function syncName(){requireRow();if(!pack)throw Error("Hãy tạo hoặc mở gói cấu hình.");pack.name=name.value}
 function renderEditor(){editor.replaceChildren();rowDirty=false;if(!pack)return;const row=pack[table].find(x=>x.id===selected);const inputs=fields[table].map(f=>control(f,row?.[f[0]]));const grid=el("div");grid.className="fields";grid.append(...inputs.map(x=>x.node));editor.append(grid);grid.addEventListener("input",()=>{rowDirty=true});grid.addEventListener("change",()=>{rowDirty=true});
 let fieldRows=cp(row?.fields||[]);const fieldRoot=el("div");function drawFields(){fieldRoot.replaceChildren();for(let i=0;i<fieldRows.length;i++){const f=fieldRows[i],g=el("fieldset");g.append(el("legend","Trường "+(i+1)));const a=el("div");a.className="fields";for(const k of ["key","label","section","subsection"]){const e=el("input");e.value=f[k]||"";e.oninput=()=>f[k]=e.value;a.append(label(k,e))}const type=choose([["text","Văn bản ngắn"],["textarea","Văn bản dài"],["number","Số thập phân"],["integer","Số nguyên"],["percent","Phần trăm"],["date","Ngày tháng"],["boolean","Có/Không"],["select","Lựa chọn đơn"],["multiselect","Lựa chọn nhiều"]],f.type);type.onchange=()=>f.type=type.value;const req=el("input");req.type="checkbox";req.checked=f.required;req.onchange=()=>f.required=req.checked;const opts=el("input");opts.value=(f.options||[]).join("|");opts.oninput=()=>f.options=opts.value.split("|").map(x=>x.trim()).filter(Boolean);a.append(label("Kiểu",type),label("Bắt buộc",req),label("Lựa chọn (|)",opts));if(f.sourceField)g.append(el("p","Nguồn: "+f.sourceField.kind+" · "+f.sourceField.locations.join(", ")));g.append(a,button("Bỏ trường",()=>{rowDirty=true;fieldRows.splice(i,1);drawFields()}));fieldRoot.append(g)}fieldRoot.append(button("+ Thêm trường",()=>{rowDirty=true;fieldRows.push({key:"",label:"",section:"Thông tin",subsection:"Nội dung",type:"text",required:false,options:[]});drawFields()}))}
 if(table==="templates"){if(row?.importInfo)editor.append(el("p","Mẫu nguồn "+row.importInfo.kind.toUpperCase()+" · SHA-256 "+row.importInfo.sha256+" · chưa xác minh chính thức"));drawFields();editor.append(fieldRoot);fieldRoot.addEventListener("input",()=>{rowDirty=true});fieldRoot.addEventListener("change",()=>{rowDirty=true})}
 let mapping=cp(row?.map||[]);
 if(table==="flows"){
  const mapRoot=el("div"),from=inputs.find((x,i)=>fields.flows[i][0]==="from").element,to=inputs.find((x,i)=>fields.flows[i][0]==="to").element;
  function drawMap(){
   mapRoot.replaceChildren(el("h3","Ánh xạ trường nguồn → đích"));
   const a=pack.templates.find(t=>t.id===from.value),b=pack.templates.find(t=>t.id===to.value);
   if(!a||!b||a.id===b.id||a.scope!==b.scope){mapRoot.append(el("p","Chọn hai mẫu khác nhau, cùng phạm vi."));return}
   const compatible=(x,y)=>x&&y&&x.type===y.type&&(!y.required||x.required)&&(!["select","multiselect"].includes(x.type)||x.options.every(o=>y.options.includes(o)));
   for(let i=0;i<mapping.length;i++){
    const m=mapping[i],r=el("div");r.className="fields";
    const src=choose(a.fields.map(f=>[f.key,f.label+" ("+f.type+")"]),m.from);
    const dst=choose(b.fields.filter(f=>compatible(a.fields.find(x=>x.key===m.from),f)&&!mapping.some((x,j)=>j!==i&&x.to===f.key)).map(f=>[f.key,f.label+(f.required?" *":"")]),m.to);
    src.onchange=()=>{m.from=src.value;m.to="";rowDirty=true;drawMap()};
    dst.onchange=()=>{m.to=dst.value;rowDirty=true;drawMap()};
    r.append(label("Trường nguồn",src),label("Trường đích",dst),button("Bỏ liên kết",()=>{mapping.splice(i,1);rowDirty=true;drawMap()}));mapRoot.append(r);
   }
   const missing=b.fields.filter(f=>f.required&&!mapping.some(m=>m.to===f.key));
   mapRoot.append(el("p",missing.length?"Trường bắt buộc chưa nối: "+missing.map(f=>f.label).join(", "):"Đã nối đủ trường bắt buộc."),button("+ Nối trường",()=>{if(mapping.length>=100)throw Error("Tối đa 100 liên kết");mapping.push({from:"",to:""});rowDirty=true;drawMap()}));
  }
  const reset=()=>{mapping=[];rowDirty=true;drawMap()};from.onchange=reset;to.onchange=reset;drawMap();editor.append(mapRoot);
 }
 editor.append(button("Ghi mục vào bản nháp",()=>{pack.name=name.value;const x=Object.fromEntries(inputs.map(f=>f.read()));if(!/^[a-z][a-z0-9_]{0,39}$/.test(x.id)||["constructor","prototype","__proto__"].includes(x.id))throw Error("Mã phải bắt đầu bằng chữ thường; chỉ dùng a-z, 0-9, dấu gạch dưới.");if(row&&row.id!==x.id)throw Error("Không đổi mã của mục đã có. Tạo mục mới nếu cần.");if(pack[table].some(y=>y.id===x.id&&y.id!==selected))throw Error("Trùng mã");if(table==="templates"){x.fields=fieldRows;if(row?.importInfo)x.importInfo=cp(row.importInfo)}if(table==="flows"){
   x.map=cp(mapping);const candidate=cp(pack);candidate.flows=candidate.flows.filter(y=>y.id!==x.id);candidate.flows.push(x);policy.validate(candidate);
  }if(row)pack[table][pack[table].indexOf(row)]=x;else pack[table].push(x);dirty=true;selected=x.id;drawList();renderEditor();show("Đã ghi vào bản nháp trên màn hình; lưu gói để lưu lâu dài.")}));}
 function drawList(){listing.replaceChildren();if(!pack)return;for(const x of pack[table]){const r=el("div");r.className="compact";r.append(el("span",x.id+" — "+(x.name||x.number)),button("Sửa",()=>{if(!abandon())return;selected=x.id;renderEditor()}),button("Bỏ khỏi bản nháp",()=>{if(!abandon()||!confirm("Bỏ mục "+x.id+" khỏi gói nháp?"))return;pack[table]=pack[table].filter(y=>y.id!==x.id);dirty=true;selected=null;drawList();renderEditor()}));listing.append(r)}}
 function setPack(p,b){pack=cp(p);pack.flows??=[];base=b;dirty=false;rowDirty=false;preview.textContent="";name.value=pack.name;selected=null;drawList();renderEditor()}
 const tabs=choose(Object.entries(tables),table);tabs.onchange=()=>{if(!abandon()){tabs.value=table;return}table=tabs.value;selected=null;drawList();renderEditor()};name.oninput=()=>{if(pack)dirty=true};
 const file=el("input");file.type="file";file.accept=".json,application/json";file.onchange=async()=>{try{if((dirty||rowDirty)&&!confirm("Bỏ chỉnh sửa chưa lưu?"))return;const f=file.files[0];if(!f||f.size>1000000)throw Error("Tệp quá lớn");const result=migratePackage(JSON.parse(await f.text()));setPack(result.pack,null);show(result.changes.length?"Đã chuyển cấu hình vào bản nháp. "+result.changes.join(", "):"Đã nhập cấu hình vào bản nháp.")}catch(e){show(e.message)}finally{file.value=""}};
 const draft=()=>getState().policy.versions.find(v=>v.status==="draft");
 toolbar.append(button("Gói mới",()=>{if(!(dirty||rowDirty)||confirm("Bỏ chỉnh sửa chưa lưu?"))setPack(blank(),null)}),button("Mở bản nháp",()=>{if((dirty||rowDirty)&&!confirm("Bỏ chỉnh sửa chưa lưu?"))return;const v=draft();if(!v)throw Error("Chưa có bản nháp");setPack(v.pack,{id:v.id,revision:v.revision??1})}),button("Sao từ phiên bản đã xác nhận",()=>{if((dirty||rowDirty)&&!confirm("Bỏ chỉnh sửa chưa lưu?"))return;const v=getState().policy.versions.filter(x=>x.status==="confirmed_demo").at(-1);if(!v)throw Error("Chưa có phiên bản");setPack(v.pack,null)}),button("+ Mục mới",()=>{if(!abandon())return;selected=null;renderEditor()}));
 toolbar.append(button("Mở gói 12 vị trí Ban CHQS phường",()=>{
  if((dirty||rowDirty)&&!confirm("Thay phần chỉnh sửa chưa lưu bằng gói gợi ý?"))return;
  setPack(policy.validate(wardDraft()),null);
  show("Đã mở bản nháp. Đối chiếu chức danh và nhiệm vụ trước khi xác nhận.");
 }));
 const suggestionPanel=el("fieldset"),roleChoice=el("select"),choices=el("div"),origin=el("p");
 const proposal=wardDraft();
 let currentPack=proposal;
 function drawRecommendations(){
  choices.replaceChildren();
  const items=recommendations(currentPack,roleChoice.value);
  if(!items.length)choices.append(el("p","Chưa có nhiệm vụ và sản phẩm được gắn cho vị trí này."));
  for(const item of items){
   const group=el("div");
   group.append(el("p",item.title+" · Sản phẩm: "+item.output),button("Dùng gợi ý để đăng ký",()=>{
    const form=document.getElementById("register"),fields=form.elements;
    if(getState().closed.includes(getMonth()))throw Error("Tháng đã khóa.");
    if([fields.title,fields.output,fields.owner].some(node=>node.value.trim())&&!confirm("Thay tên việc, sản phẩm và đầu mối trong phiếu đang nhập?"))return;
    fields.title.value=item.title;fields.output.value=item.output;fields.owner.value=roleChoice.selectedOptions[0].textContent;
    fields.source.value="";location.hash="register";setTimeout(()=>fields.source.focus(),0);show("Bổ sung căn cứ giao việc, hạn và các mốc rồi đăng ký.");
   }));
   choices.append(group);
  }
 }
 roleChoice.onchange=drawRecommendations;
 function refreshRecommendations(version){
  const previous=roleChoice.value;
  currentPack=version?.pack??proposal;
  origin.textContent=version?"Theo cấu hình đã gắn vào tháng: "+currentPack.name:"Gợi ý cho 12 vị trí · hai vị trí Trợ lý Tác huấn có mã riêng.";
  roleChoice.replaceChildren();
  for(const role of currentPack.roles){const option=el("option",roleDisplay(role,currentPack.roles));option.value=role.id;roleChoice.append(option)}
  if(currentPack.roles.some(role=>role.id===previous))roleChoice.value=previous;
  drawRecommendations();
 }
 suggestionPanel.append(el("legend","Gợi ý nhiệm vụ theo chức danh"),origin,label("Chức danh",roleChoice),choices);
 const actions=el("div");actions.className="compact";
 const syncPanel=el("div"),syncStatus=el("p"),syncRows=el("div");syncPanel.append(el("h3","Liên thông theo phiên bản đã gắn"),syncStatus,syncRows);
 actions.append(button("Kiểm tra và so sánh",()=>{syncName();const p=policy.validate(pack);const v=getState().policy.versions.filter(x=>x.status==="confirmed_demo").at(-1);preview.textContent=JSON.stringify(policy.diff(v?.pack??null,p),null,2)}),button("Lưu gói nháp",async()=>{syncName();const p=policy.validate(pack);const cmd=base?{type:"policy_replace_draft",id:base.id,expectedRevision:base.revision,pack:p}:{type:"policy_import",pack:p};if(await mutate({...cmd,synthetic:true})){const v=draft();setPack(v.pack,{id:v.id,revision:v.revision??1})}}),button("Xuất JSON",()=>{syncName();download("policy-demo.json",JSON.stringify(policy.validate(pack),null,2),"application/json")}),button("Xác nhận thử nghiệm",async()=>{if(rowDirty||dirty||!base)throw Error("Lưu và mở bản nháp trước");if(await mutate({type:"policy_confirm",id:base.id,expectedRevision:base.revision,effective:effective.value,ref:ref.value,synthetic:true})){setPack(blank(),null)}}),button("Hủy bản nháp đã lưu",async()=>{const v=draft();if(!v||!confirm("Hủy bản nháp và các chỉnh sửa chưa lưu?"))return;if(await mutate({type:"policy_discard",id:v.id,ref:ref.value,synthetic:true})){setPack(blank(),null)}}),button("Gắn phiên bản vào tháng",()=>mutate({type:"policy_bind",month:getMonth(),ref:ref.value,synthetic:true})),button("Xuất kết quả tháng",()=>download("policy-results-"+getMonth()+".json",JSON.stringify(policy.report(getState(),getMonth(),getDay()),null,2),"application/json")));
 syncPanel.append(button("Xem trước đồng bộ",()=>{const r=policy.previewSync(getState(),getMonth(),getDay());show("Dự kiến: "+r.created+" mới, "+r.updated+" cập nhật, "+r.skipped+" giữ nguyên.")}),button("Xác nhận đồng bộ",async()=>{const m=getMonth(),r=policy.previewSync(getState(),m,getDay());if(!confirm("Đồng bộ "+r.created+" mới, "+r.updated+" cập nhật?"))return;await mutate({type:"policy_sync",month:m,ref:ref.value,synthetic:true})}));
 const importPanel=el("fieldset"),scanFile=el("input"),scanConsent=el("input"),scanOutput=el("div"),scanId=el("input"),scanTitle=el("input"),scanDomain=el("select"),scanSource=el("select"),scanScope=choose([["collective","Tập thể"],["individual","Cá nhân"]],"collective");
 scanFile.type="file";scanFile.accept=".docx,.xlsx,.pdf";scanConsent.type="checkbox";
 scanId.placeholder="Mã mẫu mới (a-z, 0-9, _)";scanTitle.placeholder="Tên biểu mẫu";
 let scanReport=null,scanChoices=[],scanGeneration=0;
 function clearScan(){scanGeneration++;scanReport=null;scanChoices=[];scanOutput.replaceChildren()}
 scanFile.onchange=clearScan;scanConsent.onchange=()=>{if(!scanConsent.checked)clearScan()};
 function fillScanOptions(){for(const [control,key] of [[scanDomain,"domains"],[scanSource,"sources"]]){const old=control.value;control.replaceChildren();const empty=el("option","— Chọn —");empty.value="";control.append(empty);for(const x of pack?.[key]??[]){const o=el("option",x.name||x.number);o.value=x.id;control.append(o)}control.value=old;if(!control.value)control.value=""}}
 async function scanTemplate(){
  if(!scanConsent.checked)throw Error("Chỉ quét tài liệu giả lập; cần xác nhận.");
  const file=scanFile.files[0];if(!file||!file.size||file.size>2*1024*1024)throw Error("Chọn tệp tối đa 2 MiB.");
  const kind=file.name.split(".").pop().toLowerCase();if(!["docx","xlsx","pdf"].includes(kind))throw Error("Định dạng không hỗ trợ.");
  clearScan();const generation=scanGeneration;
  const bytes=new Uint8Array(await file.arrayBuffer());let binary="";for(let i=0;i<bytes.length;i+=16384)binary+=String.fromCharCode(...bytes.subarray(i,i+16384));
  const response=await fetch("/api/template/scan",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({synthetic:true,kind,data:btoa(binary)})});
  const result=await response.json();if(!response.ok)throw Error(result.error||"Không quét được mẫu.");
  if(generation!==scanGeneration||!scanConsent.checked||scanFile.files[0]!==file)return;
  if(result.kind!==kind||result.status!=="draft_unverified"||!Array.isArray(result.candidates)||result.candidates.length>100||!/^[a-f0-9]{64}$/.test(result.sha256))throw Error("Báo cáo không hợp lệ.");
  scanReport=result;scanOutput.append(el("p","SHA-256: "+result.sha256));const blocks=el("details");blocks.append(el("summary","Xem văn bản và vị trí nguồn (không phải bản render)"));for(const x of result.blocks??[])blocks.append(el("p",x.location+" — "+x.text));if(result.blocksTruncated)blocks.append(el("p","Bản xem trước đã giới hạn số đoạn."));scanOutput.append(blocks);
  mountPreview(scanOutput,result,file,btoa(binary),()=>generation===scanGeneration&&scanConsent.checked&&scanFile.files[0]===file);
  for(const warning of result.warnings??[])scanOutput.append(el("p",String(warning)));
  for(const c of result.candidates){const row=el("div");row.className="fields";const pick=el("input");pick.type="checkbox";const title=el("input");title.value=c.label;row.append(label("Chọn trường",pick),label("Tên trường",title),el("p",c.key+" · "+c.kind+" · "+c.locations.join(", ")));scanOutput.append(row);scanChoices.push({candidate:c,pick,title})}
  fillScanOptions();show("Đã nhận diện "+scanChoices.length+" trường đề xuất; đối chiếu mẫu gốc trước khi chọn.");
 }
 function addImportedTemplate(){
  requireRow();if(!scanConsent.checked||!scanReport||!pack)throw Error("Quét và đối chiếu mẫu trước.");
  const selectedFields=scanChoices.filter(x=>x.pick.checked).map(x=>({key:x.candidate.key,label:x.title.value,section:"Thông tin",subsection:"Trường đề xuất",type:"text",required:false,options:[],sourceField:{candidateKey:x.candidate.key,kind:x.candidate.kind,marker:x.candidate.marker??null,locations:cp(x.candidate.locations)}}));
  if(!selectedFields.length)throw Error("Chọn ít nhất một trường.");
  const template={id:scanId.value.trim(),name:scanTitle.value.trim(),source:scanSource.value,scope:scanScope.value,domain:scanDomain.value,criteria:[],fields:selectedFields,importInfo:{kind:scanReport.kind,sha256:scanReport.sha256,status:"draft_unverified"}};
  if(pack.templates.some(x=>x.id===template.id))throw Error("Mã mẫu đã tồn tại; không ghi đè.");
  const next=cp(pack);next.name=name.value;next.templates.push(template);policy.validate(next);
  if(!confirm("Đã đối chiếu các trường đã chọn với mẫu gốc? Chỉ thêm vào bản nháp."))return;
  pack=next;dirty=true;table="templates";tabs.value=table;selected=template.id;drawList();renderEditor();show("Đã thêm mẫu vào bản nháp. Điều chỉnh kiểu trường và lưu gói; chưa xác nhận áp dụng.");
 }
 importPanel.append(el("legend","Nhập mẫu Office / PDF — DEMO"),label("Tài liệu giả lập",scanFile),label("Xác nhận chỉ sử dụng tài liệu giả lập",scanConsent),button("Quét mẫu",scanTemplate),scanOutput,label("Mã mẫu mới",scanId),label("Tên mẫu",scanTitle),button("Làm mới danh mục lựa chọn",fillScanOptions),label("Chuyên ngành",scanDomain),label("Căn cứ",scanSource),label("Phạm vi",scanScope),button("Thêm mẫu đã đối chiếu vào bản nháp",addImportedTemplate),button("Xuất báo cáo nhận diện",()=>{if(!scanReport||!scanConsent.checked)throw Error("Chưa quét mẫu.");download("template-discovery-demo.json",JSON.stringify(scanReport,null,2),"application/json")}));
 root.append(el("h2","Quản trị cấu hình nghiệp vụ — DEMO"),el("p","Chỉ dữ liệu giả lập. Không tự chấm điểm hoặc xếp loại cá nhân."),suggestionPanel,status,history,toolbar,label("Nhập gói JSON",file),label("Tên gói",name),label("Danh mục",tabs),listing,editor,label("Tháng áp dụng",effective),label("Căn cứ xác nhận",ref),actions,preview,syncPanel,importPanel);
 function render(){const s=getState(),m=getMonth();refreshRecommendations(policy.bound(s,m));status.textContent="Tháng "+m+" | Phiên bản gắn: "+(policy.bound(s,m)?.id||"chưa gắn")+" | Bản nháp: "+(draft()?.id||"chưa có");history.replaceChildren(...s.policy.versions.map(v=>el("p",v.id+" · "+v.pack.name+" · "+({draft:"Nháp",confirmed_demo:"Đã xác nhận thử nghiệm",discarded:"Đã hủy"}[v.status]||v.status)+(v.effective?" · Áp dụng "+v.effective:"")+(v.ref?" · "+v.ref:""))));const v=policy.bound(s,m);syncStatus.textContent=v?"Phiên bản "+v.id+" · "+(v.pack.flows??[]).length+" luồng":"Chưa gắn phiên bản.";syncRows.replaceChildren(...(v?.pack.flows??[]).map(f=>el("p",f.name+" · "+f.from+" → "+f.to+" · "+f.map.length+" trường")));if(!effective.value)effective.value=m}
 setPack(blank(),null);return {render,hasUnsaved:()=>dirty||rowDirty};
}
