// UAV ACADEMY V0.9: dependency-free regression suite; mock DOM, not a real browser.
import {readFileSync} from "node:fs";
function runChecks(html){
 const checks=[],check=(name,condition)=>checks.push({name,pass:Boolean(condition)});
 const script=html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
 check("script_found",!!script);
 const data=JSON.parse(html.match(/const DATA=(.*?);const engine=/s)[1]);
 check("civil_records_preserved",data.records.filter(r=>r.domain==="civil").length===150);
 check("historical_records_preserved",data.records.filter(r=>r.domain==="military").length===5);
 check("unique_record_ids",new Set(data.records.map(r=>r.id)).size===data.records.length);
 check("all_record_sources",data.records.every(r=>data.sources[r.source]&&data.sources[r.name_source]));
 check("asset_count",data.assets.length===12&&data.media_policy.embedded_count===data.assets.length);
 check("unique_asset_ids",new Set(data.assets.map(a=>a.id)).size===data.assets.length);
 check("asset_metadata",data.assets.every(a=>data.media_policy.required.every(k=>typeof a[k]==="string"&&a[k].length>0)));
 check("asset_scope",data.assets.every(a=>a.status==="original_embedded"&&a.kind==="concept_diagram"&&a.model_id===null));
 check("no_false_product_photos",data.media_policy.verified_product_photos===0);
 check("asset_parts",data.assets.every(a=>a.related_parts.every(p=>data.parts.some(x=>x[0]===p))));
 check("all_parts_have_diagram",data.parts.every(p=>data.assets.some(a=>a.related_parts.includes(p[0]))));
 check("svg_safe",data.assets.every(a=>/^<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg"/.test(a.svg)&&/<\/svg>$/.test(a.svg)&&!/<(?:script|foreignObject|image|iframe|use)\b|\bon\w+\s*=|\bhref\s*=|url\s*\(/i.test(a.svg)));
 check("offline_no_external_scripts",!/<script[^>]+src=/i.test(html));
 check("offline_no_fetch",!/\bfetch\s*\(/.test(script));
 check("csp_images_local",html.includes("img-src data:"));
 check("quiz_key_valid",data.quiz.every(q=>Number.isInteger(q[2])&&q[2]>=0&&q[2]<q[1].length));
 check("quiz_count",data.quiz.length===44);
 check("lesson_count",data.lessons.length===25);
 check("history_count",data.history.length===15);
 check("history_unique_ids",new Set(data.history.map(h=>h.id)).size===data.history.length);
 check("history_source_integrity",data.history.every(h=>data.sources[h.source_id]&&data.sources[h.source_id][1].startsWith("https://")));
 check("history_date_precision",data.history.every(h=>({year:4,month:7,day:10}[h.precision]===h.event_date.length)&&/^\d{4}(-\d{2}(-\d{2})?)?$/.test(h.event_date)));
 check("history_chronology",data.history.every((h,i,a)=>i===0||h.event_date>=a[i-1].event_date));
 check("history_publication_unknown_allowed",data.history.some(h=>h.published_on===null)&&data.history.every(h=>h.published_on===null||/^\d{4}-\d{2}-\d{2}$/.test(h.published_on)));
 check("history_distinct_dates",data.history.find(h=>h.id==="H09").event_date!==data.history.find(h=>h.id==="H09").published_on);
 check("history_civil_links",data.history.every(h=>h.related_record_ids.every(id=>data.records.some(r=>r.id===id&&r.domain==="civil"))));
 check("history_scope",data.history.every(h=>h.scope==="public_education"&&h.source_status==="source_reviewed"));
 check("spec_every_civil",Object.keys(data.spec_profiles).length===150&&data.records.filter(r=>r.domain==="civil").every(r=>data.spec_profiles[r.id]));
 check("spec_no_military",data.records.filter(r=>r.domain==="military").every(r=>!data.spec_profiles[r.id]));
 check("spec_fields",Object.values(data.spec_profiles).every(p=>Object.keys(p.fields).length===9));
 check("spec_unknown_integrity",Object.values(data.spec_profiles).every(p=>Object.values(p.fields).every(f=>f.value===null?f.status==="unknown"&&f.source_id===null&&f.checked_on===null:f.status==="manufacturer_published"&&!!data.sources[f.source_id]&&f.checked_on==="2026-12-11")));
 check("spec_verified_profile_count",Object.values(data.spec_profiles).filter(p=>p.status!=="pending_review").length===27);
 check("spec_verified_field_count",Object.values(data.spec_profiles).reduce((n,p)=>n+Object.values(p.fields).filter(f=>f.value!==null).length,0)===122);
 check("spec_unknown_not_guessed",data.spec_profiles[data.records.find(r=>r.name==="DJI Neo 2").id].fields.video.value===null);
 check("spec_video_modes_separated",data.spec_profiles[data.records.find(r=>r.name==="DJI Mini 5 Pro").id].fields.slow.value.includes("quay chậm"));
 check("3d_templates",data.models3d.templates.length===8&&data.models3d.parts.length===10);
 check("3d_educational_only",data.models3d.kind==="original_educational_virtual_geometry"&&data.models3d.scale==="dimensionless");
 check("vn_models_count",Object.keys(data.vietnam.models).length===20);
 check("vn_model_distinction",Object.values(data.vietnam.models).filter(x=>data.records.find(r=>r.id===x.record_id).record_kind!=="family").length===19);
 check("vn_organizations_count",data.vietnam.organizations.length===12);
 check("vn_cases_count",data.vietnam.cases.length===7);
 check("vn_sources",Object.values(data.vietnam.models).every(x=>data.sources[x.source_id])&&data.vietnam.organizations.every(x=>data.sources[x.source_id])&&data.vietnam.cases.every(x=>data.sources[x.source_id]));
 check("vn_integrity",Object.values(data.vietnam.models).every(x=>data.records.some(r=>r.id===x.record_id&&r.domain==="civil")&&data.vietnam.organizations.some(o=>o.id===x.org_id)&&x.developer_country==="VN"&&x.manufacturing_origin===null));
 check("vn_case_not_model",data.vietnam.cases.every(x=>x.counts_as_model===false)&&data.vietnam.cases.some(x=>x.org_id==="VN05"&&x.public_name===null));
 check("vn_market_not_domestic",data.vietnam.market_examples.every(x=>data.records.some(r=>r.id===x.record_id&&r.brand==="DJI")&&!data.vietnam.models[x.record_id]));
 check("vn_pending_specs",Object.keys(data.vietnam.models).every(id=>data.spec_profiles[id].status==="pending_review"&&Object.values(data.spec_profiles[id].fields).every(f=>f.value===null)));
 check("vn_no_military_profiles_added",data.records.filter(r=>r.domain==="military").length===5);
 check("3d_unique_templates",new Set(data.models3d.templates.map(t=>t.id)).size===8);
 check("3d_visual_scope",data.models3d.visual_policy.model_specific===false&&data.models3d.visual_policy.physical_assembly===false);
 check("3d_exterior_only",data.models3d.templates.filter(t=>t.mode==="exterior").length===2);
 check("3d_vn_links",Object.keys(data.models3d.vn_learning_links).length===17&&Object.entries(data.models3d.vn_learning_links).every(([id,t])=>data.vietnam.models[id]&&data.models3d.templates.some(m=>m.id===t)));
 class El{
 constructor(tag){this.tagName=tag;this.children=[];this._text="";this.value="";this.attrs={};this.className="";this.classList={toggle:(k,on)=>{const s=new Set(this.className.split(/\s+/).filter(Boolean));if(on)s.add(k);else s.delete(k);this.className=[...s].join(" ")}}}
 set textContent(x){this._text=String(x??"");this.children=[]}get textContent(){return this._text+this.children.map(c=>typeof c==="string"?c:c.textContent).join("")}
 append(...xs){this.children.push(...xs)}replaceChildren(...xs){this.children=xs;this._text=""}
 setAttribute(k,v){this.attrs[k]=String(v)}get firstChild(){return this.children[0]}click(){if(this.onclick)this.onclick()}
 }
 const nodes={view:new El("section"),nav:new El("nav"),stats:new El("section")};
 const doc={getElementById:id=>nodes[id],createElement:t=>new El(t),createElementNS:(ns,t)=>new El(t),createTextNode:s=>String(s)};
 let app;
 try{app=new Function("document",script+"\nreturn {DATA,api,findMedia,illustration,mediaDetail,gallery,anatomy,historyFind,historyDetail,modelFaces,modelMeshes,specCount,vnFind,modelGroups,modelMeta};")(doc);check("script_compiles_and_boots",true)}catch(err){check("script_compiles_and_boots",false);return {checks,error:String(err)}}
 const all=(el,p)=>[...(typeof el==="object"&&p(el)?[el]:[]),...(typeof el==="object"?el.children.flatMap(c=>all(c,p)):[])];
 const clickTab=label=>{const b=nodes.nav.children.find(x=>x.textContent===label);if(!b)throw Error("Missing "+label);b.click()};
 try{
 check("initial_vietnam",nodes.view.textContent.includes("20 hồ sơ sản phẩm Việt Nam"));
 clickTab("Dân sự");check("initial_catalog",nodes.view.textContent.includes("150 hồ sơ"));
 check("nav_count",nodes.nav.children.length===15);
 const navLabels=nodes.nav.children.map(b=>b.textContent);
 for(const name of navLabels){clickTab(name);check("tab_"+name,nodes.view.children.length>0)}
 clickTab("Thư viện ảnh");const imgs=all(nodes.view,n=>n.tagName==="img");check("gallery_12_images",imgs.length===12&&imgs.every(x=>x.src.startsWith("data:image/svg+xml;")&&x.alt));
 check("gallery_source_data",decodeURIComponent(imgs[0].src.split(",").slice(1).join(","))===data.assets[0].svg);
 const q=all(nodes.view,n=>n.tagName==="input")[0];q.value="diem anh";q.oninput();check("gallery_accent_filter",nodes.view.textContent.includes("1 sơ đồ")&&all(nodes.view,n=>n.tagName==="img").length===1);
 q.value="__not_found__";q.oninput();check("gallery_empty",nodes.view.textContent.includes("Không có sơ đồ phù hợp."));
 q.value="";q.oninput();const sel=all(nodes.view,n=>n.tagName==="select")[0];sel.value="Cấu tạo";sel.onchange();check("gallery_category",all(nodes.view,n=>n.tagName==="img").length===data.assets.filter(a=>a.category==="Cấu tạo").length);
 all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Xem học liệu")[0].click();check("gallery_detail",nodes.view.textContent.includes("không phải ảnh model cụ thể")&&all(nodes.view,n=>n.tagName==="img").length===1);all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Quay lại thư viện")[0].click();check("gallery_return",all(nodes.view,n=>n.tagName==="img").length===12);
 clickTab("Cấu tạo");all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Camera")[0].click();check("anatomy_related",all(nodes.view,n=>n.tagName==="img").length===data.assets.filter(a=>a.related_parts.includes("Camera")).length);
 clickTab("Kiểm tra");const radios=all(nodes.view,n=>n.tagName==="input"&&n.type==="radio");for(let i=0;i<data.quiz.length;i++)radios[i*3+data.quiz[i][2]].onchange();all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Chấm điểm")[0].click();check("quiz_perfect_ui",nodes.view.textContent.includes("44/44 câu đúng"));
 clickTab("Lịch sử");check("history_initial",nodes.view.textContent.includes("15 mốc lịch sử"));
 const hq=all(nodes.view,n=>n.tagName==="input")[0],hs=all(nodes.view,n=>n.tagName==="select");
 hq.value="sao hoa";hq.oninput();check("history_accent_search",nodes.view.textContent.includes("2 mốc lịch sử"));
 hq.value="";hq.oninput();hs[1].value="2016";hs[1].onchange();check("history_year_filter",nodes.view.textContent.includes("3 mốc lịch sử"));
 hs[1].value="";hs[1].onchange();hs[0].value="Cộng đồng";hs[0].onchange();check("history_category_filter",nodes.view.textContent.includes("3 mốc lịch sử"));
 hs[0].value="";hs[0].onchange();hs[2].value="desc";hs[2].onchange();check("history_reverse_order",all(nodes.view,n=>n.tagName==="time")[0].textContent==="18/01/2024");
 hq.value="__none__";hq.oninput();check("history_empty",nodes.view.textContent.includes("Không có mốc phù hợp."));
 hq.value="";hq.oninput();all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Xem sự kiện H09")[0].click();check("history_detail_source",nodes.view.textContent.includes("28/09/2016")&&all(nodes.view,n=>n.tagName==="a").some(a=>a.href===data.sources.hist_mavic[1]));
 all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Xem hồ sơ DJI Mavic Pro")[0].click();check("history_product_link",nodes.view.textContent.includes("DJI Mavic Pro")&&all(nodes.view,n=>n.tagName==="input")[0].value==="DJI Mavic Pro");
 clickTab("Lịch sử");all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Xem sự kiện H03")[0].click();check("history_unknown_publication",nodes.view.textContent.includes("Ngày xuất bản tài liệu nguồn: Chưa xác minh"));
 all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Quay lại dòng thời gian")[0].click();check("history_return",nodes.view.textContent.includes("15 mốc lịch sử"));
 check("history_search_order",app.historyFind("","", "", "desc")[0].id==="H15");
 clickTab("Thông số");check("spec_initial",nodes.view.textContent.includes("150 hồ sơ thông số"));
 const sq=all(nodes.view,n=>n.tagName==="input")[0],ss=all(nodes.view,n=>n.tagName==="select")[0];ss.value="verified";ss.onchange();check("spec_verified_filter",nodes.view.textContent.includes("27 hồ sơ thông số"));ss.value="pending";ss.onchange();check("spec_pending_filter",nodes.view.textContent.includes("123 hồ sơ thông số"));
 ss.value="";ss.onchange();sq.value="DJI Mini 5 Pro";sq.oninput();check("spec_search",nodes.view.textContent.includes("1 hồ sơ thông số"));all(nodes.view,n=>n.tagName==="button"&&n.textContent.startsWith("Thông số C"))[0].click();check("spec_detail",nodes.view.textContent.includes("CMOS 1 inch")&&nodes.view.textContent.includes("Chưa xác minh")&&all(nodes.view,n=>n.tagName==="a").some(a=>a.href===data.sources.sp_mini5[1]));
 clickTab("Mô hình 3D");const polys=()=>all(nodes.view,n=>n.tagName==="polygon");const partBtns=()=>all(nodes.view,n=>n.tagName==="button");const push=name=>partBtns().find(b=>b.textContent===name).click();
 check("3d_projection",polys().length>60&&polys().every(p=>!p.attrs.points.includes("NaN")&&!p.attrs.points.includes("Infinity")));const originalPoints=polys().map(p=>p.attrs.points).join(";");
 const rot=all(nodes.view,n=>n.tagName==="input"&&n.attrs["aria-label"]==="Xoay ngang")[0];rot.value="90";rot.oninput();check("3d_rotate",polys().map(p=>p.attrs.points).join(";")!==originalPoints);
 const ex=all(nodes.view,n=>n.tagName==="input"&&n.attrs["aria-label"]==="Tách lớp tổng thể")[0];const beforeExplode=polys().map(p=>p.attrs.points).join(";");ex.value="1";ex.oninput();check("3d_explode",nodes.view.textContent.includes("100%")&&polys().map(p=>p.attrs.points).join(";")!==beforeExplode);
 push("Camera");push("Tách cụm đã chọn");check("3d_detach",nodes.view.textContent.includes("Đã tách 1/10 cụm"));push("Tách cụm đã chọn");check("3d_no_double_detach",nodes.view.textContent.includes("Đã tách 1/10 cụm"));push("Chỉ xem cụm đã chọn");check("3d_isolation",polys().length===6&&polys().every(p=>p.attrs["data-part"]==="camera"));
 push("Lắp lại cụm đã chọn");check("3d_reattach",nodes.view.textContent.includes("Đã tách 0/10 cụm"));push("Lắp lại toàn bộ");check("3d_reset_assembly",nodes.view.textContent.includes("Mức tách lớp 0%")&&polys().length>60);push("Đặt lại góc nhìn");check("3d_reset_view",polys().map(p=>p.attrs.points).join(";")===originalPoints);
 const type=all(nodes.view,n=>n.tagName==="select")[0];type.value="toy";type.onchange();check("3d_template_change",polys().length>app.modelFaces("camera",{yaw:32,pitch:48,zoom:1,explode:0,detached:[],selected:"frame",isolate:false}).length);
 const modelState={yaw:32,pitch:48,zoom:1,explode:0,detached:[],selected:"frame",isolate:false};check("3d_all_parts_present",data.models3d.parts.every(p=>app.modelMeshes("camera").some(b=>b.part===p[0])));check("3d_stable_sort",app.modelFaces("camera",modelState).every((f,i,a)=>i===0||f.depth>=a[i-1].depth));
 clickTab("UAV Việt Nam");check("vn_default",nodes.view.textContent.includes("20 hồ sơ sản phẩm Việt Nam"));let vq=all(nodes.view,n=>n.tagName==="input")[0],vs=all(nodes.view,n=>n.tagName==="select")[0];vq.value="thai binh";vq.oninput();check("vn_accent_alias",nodes.view.textContent.includes("1 hồ sơ sản phẩm Việt Nam")&&nodes.view.textContent.includes("MAJ TB01"));vq.value="";vq.oninput();vs.value="VN01";vs.onchange();check("vn_org_filter",nodes.view.textContent.includes("4 hồ sơ sản phẩm Việt Nam"));vs.value="";vs.onchange();vq.value="__none__";vq.oninput();check("vn_empty",nodes.view.textContent.includes("Không có hồ sơ phù hợp."));
 all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Doanh nghiệp và viện trường")[0].click();check("vn_orgs",nodes.view.textContent.includes("12 tổ chức")&&nodes.view.textContent.includes("Viettel"));vq=all(nodes.view,n=>n.tagName==="input")[0];vq.value="viettel";vq.oninput();check("vn_viettel_org_search",nodes.view.textContent.includes("2 tổ chức"));all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Xem dự án / ứng dụng")[0].click();check("vn_viettel_case",nodes.view.textContent.includes("1 hồ sơ dự án / ứng dụng")&&nodes.view.textContent.includes("Không tính thành model thương mại."));
 all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Hãng nước ngoài tại Việt Nam")[0].click();check("vn_market",nodes.view.textContent.includes("2 ví dụ phân phối")&&nodes.view.textContent.includes("không phải sản phẩm Việt Nam"));
 all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Sản phẩm Việt Nam")[0].click();vq=all(nodes.view,n=>n.tagName==="input")[0];vq.value="TB01";vq.oninput();all(nodes.view,n=>n.tagName==="button"&&n.textContent.startsWith("Xem thông số C"))[0].click();check("vn_spec_detail",nodes.view.textContent.includes("MAJ TB01")&&nodes.view.textContent.includes("Chưa xác minh"));
 check("vn_queries",app.vnFind("models","demeter","VN01").length===4&&app.vnFind("cases","viettel").length===2);
 clickTab("Thư viện 3D");check("3d_gallery",all(nodes.view,n=>n.tagName==="svg").length===8);
 check("3d_gallery_buttons",all(nodes.view,n=>n.tagName==="button"&&n.textContent.startsWith("Mở mô hình ")).length===8);
 all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Mở mô hình fold")[0].click();check("3d_open_template",all(nodes.view,n=>n.tagName==="select")[0].value==="fold");
 const press9=label=>all(nodes.view,n=>n.tagName==="button"&&n.textContent===label)[0].click();
 press9("Camera");press9("Hiện nhãn bộ phận");check("3d_label",all(nodes.view,n=>n.tagName==="text"&&n.attrs["data-model-label"]==="camera").length===1);
 press9("Ẩn nhãn bộ phận");check("3d_hide_label",all(nodes.view,n=>n.tagName==="text"&&n.attrs["data-model-label"]).length===0);
 press9("Bài tập nhận biết");press9("Camera");press9("Kiểm tra lựa chọn");check("3d_study_correct",nodes.view.textContent.includes("Chính xác: Camera"));
 press9("Câu tiếp theo");press9("Camera");press9("Kiểm tra lựa chọn");check("3d_study_wrong",nodes.view.textContent.includes("Chưa đúng"));press9("Kết thúc bài tập");
 const chooser=all(nodes.view,n=>n.tagName==="select")[0];chooser.value="agri";chooser.onchange();check("3d_exterior_state",nodes.view.textContent.includes("Chỉ quan sát dáng ngoài")&&all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Tách cụm đã chọn")[0].disabled===true&&all(nodes.view,n=>n.tagName==="input"&&n.attrs["aria-label"]==="Tách lớp tổng thể")[0].disabled===true);
 chooser.value="wing";chooser.onchange();check("3d_wing_exterior",all(nodes.view,n=>n.tagName==="polygon").length>0&&app.modelGroups("wing").length===2);
 chooser.value="camera";chooser.onchange();check("3d_restore_learning",all(nodes.view,n=>n.tagName==="button"&&n.textContent==="Tách cụm đã chọn")[0].disabled===false);
 const ms9={yaw:32,pitch:48,zoom:1,explode:0,detached:[],selected:"frame",isolate:false};check("3d_all_models_finite",data.models3d.templates.every(t=>app.modelFaces(t.id,ms9).length>0&&app.modelFaces(t.id,ms9).every(f=>!f.points.includes("NaN")&&!f.points.includes("Infinity"))));
 check("3d_distinct_shapes",new Set(data.models3d.templates.map(t=>app.modelFaces(t.id,ms9).map(f=>f.points+f.color).join(";"))).size===8);
 check("3d_exterior_no_internal",["agri","wing"].every(t=>app.modelGroups(t).every(p=>!["battery","electronics","memory"].includes(p[0]))));
 clickTab("UAV Việt Nam");const q9=all(nodes.view,n=>n.tagName==="input")[0];q9.value="demeter vs20p";q9.oninput();press9("Học 3D theo chủ đề");check("3d_vietnam_link",nodes.view.textContent.includes("MiSmart DEMETER VS20P")&&nodes.view.textContent.includes("không phải mô hình chính xác")&&all(nodes.view,n=>n.tagName==="select")[0].value==="agri");
 clickTab("Dân sự");check("catalog_search",app.api.search("mavic 2","civil").length===3);check("domain_separation",app.api.search("DJI","military").length===0);check("grade_blank",app.api.grade({})===0);
 }catch(err){check("mock_dom_interactions",false);return {checks,error:String(err)}}
 return {checks};
}
const report=runChecks(readFileSync(new URL("../index.html",import.meta.url),"utf8"));
for(const c of report.checks)console.log((c.pass?"PASS":"FAIL")+" "+c.name);
if(report.error)console.error(report.error);
console.log(report.checks.filter(c=>c.pass).length+"/"+report.checks.length+" passed");
if(report.checks.some(c=>!c.pass))process.exitCode=1;
