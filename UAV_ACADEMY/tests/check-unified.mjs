// V0.19 offline integration and data quality regression; synthetic DOM.
import {readFileSync} from 'node:fs';
function runUnified(html){
 const checks=[],check=(name,pass)=>checks.push({name,pass:Boolean(pass)});let counts,quality;
 try{
 const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);check("two_scripts",scripts.length===2);check("offline_no_external_script",!/<script\s+[^>]*src=/i.test(html));check("no_iframe",!/<iframe\b/i.test(html));
 class El{constructor(tag){this.tagName=tag;this.children=[];this._text="";this.value="";this.checked=false;this.attrs={};this.className="";this.hidden=false;this.classList={toggle:(k,on)=>{const s=new Set(this.className.split(/\s+/).filter(Boolean));if(on)s.add(k);else s.delete(k);this.className=[...s].join(" ")}}}set textContent(x){this._text=String(x??"");this.children=[]}get textContent(){return this._text+this.children.map(c=>typeof c==="string"?c:c.textContent).join("")}append(...xs){this.children.push(...xs)}replaceChildren(...xs){this.children=xs;this._text=""}setAttribute(k,v){this.attrs[k]=String(v)}get firstChild(){return this.children[0]}click(){this.onclick?.()}}
 const nodes={view:new El("section"),nav:new El("nav"),stats:new El("section"),"academy-nav":new El("nav")},doc={getElementById:k=>nodes[k],createElement:k=>new El(k),createElementNS:(ns,k)=>new El(k),createTextNode:s=>String(s)};
 const app=new Function("document",scripts.join("\n")+"\nreturn Academy;")(doc),view=nodes.view,nav=nodes["academy-nav"];
 const all=(n,p)=>typeof n==="object"?(p(n)?[n]:[]).concat(n.children.flatMap(c=>all(c,p))):[];
 const button=(label,root=view)=>{const b=all(root,n=>n.tagName==="button"&&n.textContent===label)[0];if(!b)throw Error("Button not found: "+label);b.click()};
 const tab=label=>button(label,nav),input=label=>{const a=all(view,n=>n.attrs["aria-label"]===label)[0];if(!a)throw Error("Input missing: "+label);return a},change=(label,v)=>{const a=input(label);a.value=v;(a.oninput??a.onchange)()};
 counts=app.counts();quality=app.qualityCounts();const valid=app.validate();
 check("boot",app.version==="0.19.0"&&view.textContent.includes("Bách khoa phương tiện không người lái"));
 check("four_domains",JSON.stringify(counts.domains)===JSON.stringify({UAV:216,UGV:7,USV:5,UUV:24}));
 check("catalog_total",counts.civil===252);check("historical_separated",counts.history===17);check("awareness_and_scenarios",counts.awareness===38&&counts.scenarios===36);
 check("lesson_quiz_counts",counts.lessons===61&&counts.quiz===92);check("tracks",counts.tracks===5&&valid.tracks);
 check("index_unique",valid.ids);check("source_integrity",valid.sources);check("source_dedup",counts.sourceEntries===183&&counts.uniqueSourceUrls===175);
 check("index_count",counts.search===475);check("profile_count",quality.profiles===252);
 check("metadata_completeness",quality.commonComplete===140&&quality.gaps.metadata===112);
 check("verified_specs",quality.specProfiles===216&&quality.specCovered===31&&quality.specValues===165&&quality.specSlots===1944);
 check("unknown_spec_schema",quality.schemaPending===36);
 check("media_coverage",quality.videoLinked===10&&quality.photoRefs===6&&quality.embeddedPhotos===0);
 check("explicit_missing_values",app.profiles.filter(p=>p.spec).every(p=>p.spec.every(f=>f.value!==null||f.status==="unknown")));
 check("duplicate_detection",Array.isArray(app.duplicateCandidates)&&app.duplicateCandidates.length===0);
 check("main_nav_count",nav.children.length===18);
 for(const b of nav.children){b.click();check("nav:"+b.textContent,view.children.length>0)}
 tab("UAV / Flycam");check("legacy_nav_visible",!nodes.nav.hidden&&view.textContent.includes("216 hồ sơ bách khoa"));
 tab("UUV");check("shared_view",nodes.nav.hidden&&view.textContent.includes("24 hồ sơ"));
 tab("Tìm kiếm chung");change("Môi trường","UAV");change("Loại học liệu","device");change("Tìm kiếm chung","DJI Mini 4 Pro");check("exact_name_rank",app.find("DJI Mini 4 Pro","UAV","device")[0]?.title==="DJI Mini 4 Pro");button("Mở DJI Mini 4 Pro");check("open_legacy_profile",view.textContent.includes("DJI Mini 4 Pro")&&view.textContent.includes("Hồ sơ kỹ thuật"));button("Quay lại tìm kiếm chung");check("search_state_preserved",input("Tìm kiếm chung").value==="DJI Mini 4 Pro");
 change("Môi trường","UUV");change("Khu vực","VN");change("Tìm kiếm chung","san ho");check("accent_search",view.textContent.includes("1 kết quả"));button("Mở Robot bảo tồn rạn san hô");check("open_extended_profile",view.textContent.includes("Robot bảo tồn rạn san hô"));
 tab("Quốc phòng");button("Tư liệu lịch sử toàn hệ thống");check("history_filter",view.textContent.includes("17 kết quả"));tab("Phòng thủ dân sự");check("emergency_reference",view.textContent.includes("112"));check("quick_safety_card",view.textContent.includes("Gặp vật thể nghi nguy hiểm")&&view.textContent.includes("Không tiếp cận hoặc chạm vào."));button("Thuật ngữ phòng thủ dân sự");check("glossary_view",view.textContent.includes("EORE")&&view.textContent.includes("UXO"));check("glossary_search",app.find("EORE","","glossary").length===1);button("Về phòng thủ dân sự");button("Lộ trình nguy cơ vật thể bay");check("new_track",view.textContent.includes("Học liệu 1/14"));for(let i=0;i<14;i++)button("Tiếp theo");const airborneRadios=all(view,n=>n.tagName==="input"&&n.type==="radio");check("new_track_quiz",airborneRadios.length===24);for(let i=0;i<8;i++)airborneRadios[i*3+i%3].onchange();button("Chấm điểm lộ trình");check("new_track_perfect_score",view.textContent.includes("8/8 câu đúng"));
 tab("Gia đình");let boxes=all(view,n=>n.tagName==="input"&&n.type==="checkbox");boxes[0].checked=true;boxes[0].onchange();tab("Trang chủ");tab("Gia đình");boxes=all(view,n=>n.tagName==="input"&&n.type==="checkbox");check("family_session_state",boxes[0].checked&&view.textContent.includes("1/7 nội dung"));
 tab("Chất lượng dữ liệu");check("quality_dashboard",view.textContent.includes("165/1944")&&view.textContent.includes("31/216"));button("Hàng đợi rà soát");change("Nhóm phương tiện","UUV");change("Nội dung còn thiếu","schema");check("review_filter",view.textContent.includes("24 hồ sơ"));change("Tìm hồ sơ rà soát","san ho");check("review_search",view.textContent.includes("1 hồ sơ"));button("Chọn");check("queue_selection",app.exportReview().records.length===1);button("Xuất danh sách đã chọn");const output=JSON.parse(input("JSON danh sách rà soát").value);check("export_json",output.records.length===1&&output.records[0].review_status==="pending_review"&&output.records[0].domain==="UUV");button("Về hàng đợi");button("Bỏ chọn");check("review_remove",app.exportReview().records.length===0);
 tab("Lộ trình học");button("Bắt đầu public");for(let i=0;i<9;i++)button("Tiếp theo");button("Chấm điểm lộ trình");check("track_incomplete",view.textContent.includes("Hãy trả lời đủ câu hỏi"));const radios=all(view,n=>n.tagName==="input"&&n.type==="radio");check("track_question_count",radios.length===18);for(let i=0;i<radios.length;i+=3)radios[i].onchange();button("Chấm điểm lộ trình");check("track_grade",view.textContent.includes("/6 câu đúng"));
 }catch(e){check("exception",false);return {checks,counts,quality,error:String(e)}}return {checks,counts,quality}
}
const r=runUnified(readFileSync(new URL('../index.html',import.meta.url),'utf8'));for(const c of r.checks)console.log((c.pass?'PASS':'FAIL')+' '+c.name);if(r.error)console.error(r.error);console.log(r.checks.filter(c=>c.pass).length+'/'+r.checks.length+' passed');if(r.checks.some(c=>!c.pass))process.exitCode=1;
