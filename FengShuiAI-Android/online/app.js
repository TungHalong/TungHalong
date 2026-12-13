import {DIR,TRIGRAM,SON,STARS,NAMES,norm,sector,distance,kua,evaluate,heading,validate} from './engine.js';
const $=id=>document.getElementById(id);
let rules=null,angle=null,origin="Chưa đo",lastAt=0,stream=null,request=0,report="",enabled=false;
function readNumber(id){const s=$(id).value.trim();return s===""?null:Number(s)}
function uncertainty(){const e=readNumber("error");return $("confirm").checked&&Number.isFinite(e)&&e>=0&&e<=180?e:null}
function currentAngle(){return origin==="Cảm biến web"&&Date.now()-lastAt>2500?null:angle}
function svg(tag,attrs,text){const el=document.createElementNS("http://www.w3.org/2000/svg",tag);for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);if(text)el.textContent=text;return el}
function pt(a,r){let t=a*Math.PI/180;return [220+r*Math.sin(t),220-r*Math.cos(t)]}
function wedge(a,b,r1,r2){let p=pt(a,r2),q=pt(b,r2),s=pt(b,r1),t=pt(a,r1);return "M"+p.join(" ")+" A"+r2+" "+r2+" 0 0 1 "+q.join(" ")+" L"+s.join(" ")+" A"+r1+" "+r1+" 0 0 0 "+t.join(" ")+"Z"}
function ring(g,n,r1,r2,labels,colors,offset=0){for(let i=0;i<n;i++){let a=i*360/n+offset,w=180/n;g.append(svg("path",{d:wedge(a-w,a+w,r1,r2),fill:colors(i),stroke:"#385646","stroke-width":".8"}));let p=pt(a,(r1+r2)/2),t=svg("text",{x:p[0],y:p[1],"text-anchor":"middle","dominant-baseline":"central","font-size":n===24?10:11,"font-weight":"600",fill:n===8&&r2===188&&colors(i)==="#205e3c"?"white":"#172d24",transform:"rotate("+a+" "+p.join(" ")+")"},labels[i]);g.append(t)}}
function draw(a,k){const s=$("dial");s.replaceChildren();const g=svg("g",{transform:"rotate("+(-a)+" 220 220)"});s.append(g);
g.append(svg("circle",{cx:220,cy:220,r:207,fill:"#faf9f0",stroke:"#43604a"}));
for(let i=0;i<360;i++){let p=pt(i,i%10===0?196:i%5===0?199:203),q=pt(i,207);g.append(svg("line",{x1:p[0],y1:p[1],x2:q[0],y2:q[1],stroke:i%10===0?"#b64034":"#42614b","stroke-width":i%10===0?1.3:.6}));if(i%30===0){let l=pt(i,215);g.append(svg("text",{x:l[0],y:l[1],"text-anchor":"middle","dominant-baseline":"central","font-size":9,fill:"#31543b"},String(i)))}}
const row=rules&&k?rules.rows[k]:null;ring(g,8,149,188,row?row.map(i=>STARS[i]):Array(8).fill("—"),i=>row?(row[i]<4?"#f6df75":"#205e3c"):"#eceae0");
ring(g,24,123,149,SON,()=>"#fffdf7");ring(g,8,96,123,DIR,()=>"#e1efcb");ring(g,8,70,96,TRIGRAM,()=>"#ffffff");
const bits=["010","001","100","110","101","000","110","111"]; // replaced below by explicit bottom-to-top values
const lines=["010","001","100","011","101","000","110","111"];
for(let i=0;i<8;i++){let t=svg("g",{transform:"rotate("+(i*45)+" 220 220)"});for(let j=0;j<3;j++){let y=156+j*6;let full=lines[i][2-j]==="1";for(let [x1,x2] of full?[[206,234]]:[[206,218],[222,234]])t.append(svg("line",{x1,y1:y,x2,y2:y,stroke:"#bc342b","stroke-width":4}));}g.append(t)}
g.append(svg("circle",{cx:220,cy:220,r:44,fill:"#f7df7a",stroke:"#285738","stroke-width":2}));g.append(svg("path",{d:"M220 176 A44 44 0 0 1 220 264 A22 22 0 0 1 220 220 A22 22 0 0 0 220 176",fill:"#205e3c"}));g.append(svg("circle",{cx:220,cy:198,r:5,fill:"#205e3c"}));g.append(svg("circle",{cx:220,cy:242,r:5,fill:"#f7df7a"}));s.append(svg("path",{d:"M220 14V426 M14 220H426",stroke:"#a93530","stroke-width":".6",opacity:".55"}))}
function refresh(){let k=kua(readNumber("year"),$("sex").value),a=currentAngle(),e=uncertainty(),r=evaluate(rules,k,a,e);$("profile").textContent=k?NAMES[k]+" · "+([1,3,4,9].includes(k)?"Đông tứ mệnh":"Tây tứ mệnh"):"Chưa chọn năm và giới tính";
$("heading").textContent=a===null?"—°":a.toFixed(1)+"°";$("direction").textContent=a===null?"Chưa có hướng":DIR[sector(a,45)]+" · "+origin;
$("result").textContent=r?.star||"Chưa chốt du niên";$("detail").textContent=r?(r.son?"Sơn "+r.son:"Chưa chốt sơn")+" · "+(r.star?(STARS.indexOf(r.star)<4?"Hướng cát theo Bát trạch":"Hướng hung theo Bát trạch"):"Thiếu sai số hoặc gần ranh"):"Cần đủ cung phi, hướng và bộ quy tắc";
$("overlay").textContent=$("heading").textContent+" · "+$("direction").textContent;
draw(a??0,k);$("table").replaceChildren();if(k&&rules)DIR.forEach((d,i)=>{let div=document.createElement("div"),b=document.createElement("strong");div.append(document.createTextNode(d));b.textContent=STARS[rules.rows[k][i]];div.append(b);$("table").append(div)})}
function invalidate(){angle=null;origin="Chưa đo";lastAt=0;$("confirm").checked=false;refresh()}
for(let id of ["year","sex","error","confirm"])$(id).addEventListener("change",refresh);
$("mode").addEventListener("change",invalidate);
$("apply").onclick=()=>{let a=readNumber("manual");if(!Number.isFinite(a)||a<0||a>360){$("sensorStatus").textContent="Nhập góc từ 0 đến 360.";return}enabled=false;angle=norm(a);origin="Nhập tay";lastAt=Date.now();$("sensorStatus").textContent="Hướng nhập tay. Kiểm tra mốc Bắc và sai số trước khi chốt.";refresh()};
function onOrientation(event){if(!enabled||event.absolute!==true)return;let a=heading(event.alpha,event.beta,event.gamma,$("mode").value);if(a===null){invalidate();$("sensorStatus").textContent="Trục đo quá nghiêng hoặc thiếu dữ liệu.";return}angle=a;origin="Cảm biến web";lastAt=Date.now();$("sensorStatus").textContent="Dữ liệu tuyệt đối theo trình duyệt; mốc Bắc và độ chính xác chưa được kiểm chứng.";refresh()}
window.addEventListener("deviceorientationabsolute",onOrientation);window.addEventListener("deviceorientation",onOrientation);
$("sensor").onclick=async()=>{invalidate();try{if(!window.isSecureContext||!window.DeviceOrientationEvent)throw Error();if(typeof DeviceOrientationEvent.requestPermission==="function"&&await DeviceOrientationEvent.requestPermission()!=="granted")throw Error();enabled=true;$("sensorStatus").textContent="Đang chờ hướng tuyệt đối. Nếu không có, nhập tay."}catch{enabled=false;$("sensorStatus").textContent="Không thể truy cập cảm biến; dùng nhập tay."}};
function stop(){request++;if(stream)stream.getTracks().forEach(t=>t.stop());stream=null;$("preview").srcObject=null;$("cameraPanel").hidden=true}
$("camera").onclick=async()=>{stop();let token=request;try{if(!navigator.mediaDevices)throw Error();let s=await navigator.mediaDevices.getUserMedia({video:{facingMode:{exact:"environment"}},audio:false});if(token!==request||document.hidden){s.getTracks().forEach(t=>t.stop());return}stream=s;$("preview").srcObject=s;$("cameraPanel").hidden=false;$("mode").value="camera";invalidate();await $("preview").play()}catch{if(token===request){stop();$("sensorStatus").textContent="Không mở được camera sau. Kiểm tra quyền, HTTPS và thiết bị."}}};
$("stop").onclick=stop;document.addEventListener("visibilitychange",()=>{if(document.hidden){stop();enabled=false;invalidate()}});window.addEventListener("pagehide",stop);setInterval(()=>{if(origin==="Cảm biến web"&&Date.now()-lastAt>2500){invalidate();$("sensorStatus").textContent="Dữ liệu cảm biến đã cũ; đo lại."}},500);
$("record").onclick=()=>{let k=kua(readNumber("year"),$("sex").value),a=currentAngle(),r=evaluate(rules,k,a,uncertainty());report=["FENG SHUI AI ONLINE V0.2",new Date().toISOString(),"Khu vực: "+($("area").value||"Chưa đặt tên"),"Cung: "+(k?NAMES[k]:"Chưa xác định"),"Trục: "+$("mode").selectedOptions[0].textContent,"Hướng: "+(a===null?"Chưa đo":a.toFixed(1)+"° — "+origin),"Sai số đã xác nhận: "+(uncertainty()??"Chưa biết"),"Du niên (tham khảo): "+(r?.star||"Chưa kết luận"),"Sơn: "+(r?.son||"Chưa kết luận"),"Ghi nhận kiến trúc (người dùng): "+$("notes").value,"Nguồn: bảng đối chiếu bên ngoài; chưa xác minh sách. Không thay thế tư vấn kiến trúc."].join("\n");$("report").textContent=report;$("download").disabled=false};
$("download").onclick=()=>{let u=URL.createObjectURL(new Blob([report],{type:"text/plain;charset=utf-8"})),a=document.createElement("a");a.href=u;a.download="feng-shui-survey.txt";a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)};
fetch("./rules.json",{cache:"no-store"}).then(r=>{if(!r.ok)throw Error();return r.json()}).then(r=>{if(!validate(r))throw Error();rules=r;$("ruleStatus").textContent="Đã tải quy tắc "+r.version+" · tham khảo ngoài sách";refresh()}).catch(()=>{$("ruleStatus").textContent="Không tải được quy tắc; tạm khóa kết luận Bát trạch.";refresh()});refresh();

// The catalogue is for reading only. Never feed its contents to the compass engine.
function installReferenceReader() {
  const make = (tag, text) => {
    const item = document.createElement(tag);
    if (text != null) item.textContent = text;
    return item;
  };
  const open = make("button", "Tư liệu");
  open.id = "openReferences";
  open.type = "button";
  open.setAttribute("aria-haspopup", "dialog");
  const dialog = make("dialog");
  dialog.id = "references";
  dialog.setAttribute("aria-labelledby", "referencesTitle");
  // Static shell only. All catalogue values are rendered as text, never HTML.
  dialog.innerHTML = `
    <div class="refBar">
      <h2 id="referencesTitle">Tư liệu</h2>
      <button type="button" autofocus>Đóng</button>
    </div>
    <div class="refBody">
      <p>Chỉ tra cứu danh mục. Chưa nhận dạng chữ (OCR) hoặc xác minh quy tắc từ sách. Tư liệu không thay đổi kết quả la bàn.</p>
      <div id="refFilters" hidden>
        <label for="refQuery">Tìm tên sách, tác giả, chủ đề hoặc ấn bản</label>
        <input id="refQuery" type="search" maxlength="120" placeholder="Ví dụ: bat trach, bếp, 1880" autocomplete="off">
        <fieldset>
          <legend>Loại tư liệu</legend>
          <label><input type="radio" name="refType" value="all" checked>Tất cả</label>
          <label><input type="radio" name="refType" value="old">Bản cổ</label>
          <label><input type="radio" name="refType" value="link">Liên kết</label>
        </fieldset>
      </div>
      <p role="status" id="refCount"></p>
      <button type="button" id="refRetry" hidden>Thử lại</button>
      <p role="status" id="refNetwork"></p>
      <div id="refList"></div>
    </div>`;
  const style = make("style", `
    #openReferences {color:#17573d;background:#e2ebdf;min-height:44px;font-weight:650}
    #references {width:min(536px,96%);max-width:96%;max-height:90vh;max-height:90dvh;
      border:0;border-radius:20px;padding:0;color:inherit;font-size:15px;overscroll-behavior:contain}
    #references::backdrop {background:#10261eca}
    #references .refBar {display:flex;align-items:center;justify-content:space-between;
      padding:4px 16px;border-bottom:1px solid #dfe6dd;background:white;position:sticky;top:0;z-index:1}
    #references h2 {margin:0}
    #references .refBody {padding:6px 16px 18px;overflow-wrap:anywhere}
    #references label,#references p,#references small {font-size:14px}
    #references #refQuery {font-size:16px;margin:0}
    #references fieldset {border:0;padding:0;margin:6px 0;display:flex;gap:4px;flex-wrap:wrap}
    #references legend {position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}
    #references fieldset label {flex:auto;display:flex;justify-content:center;align-items:center;
      gap:4px;background:#f1f4ee;min-height:44px;border-radius:10px;margin:0;padding:4px 6px;cursor:pointer}
    #references input[type=radio] {width:auto;margin:0;padding:0;accent-color:#226147}
    #references fieldset label:has(:checked) {background:#daebdd;color:#154e37;font-weight:bold}
    #references h3 {font-size:17px;margin:18px 0 4px}
    #references details {border-bottom:1px solid #e0e7de;padding:2px 0}
    #references summary {padding:12px 0;cursor:pointer;font-weight:650;color:#17573d}
    #references small {display:block;font-weight:normal;color:#48584e;margin-top:3px}
    #references a {color:#17573d;display:inline-block;padding:12px 8px 12px 0;min-height:44px}
    #references :focus-visible {outline:3px solid #92651a;outline-offset:2px;scroll-margin-top:74px}
    #refCount,#refNetwork {color:#495d4e}
    #refNetwork:empty {display:none}
  `);
  document.head.append(style);
  document.querySelector("main header").append(open);
  document.body.append(dialog);
  dialog.querySelector("button").onclick = () => dialog.close();
  dialog.onclose = () => open.focus({preventScroll:true});

  const query = $("refQuery"), filters = $("refFilters"), list = $("refList");
  const count = $("refCount"), retry = $("refRetry");
  const fold = text => text.toLowerCase().normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "").replace(/đ/g, "d").replace(/[\s,;:–/-]+/g, " ").trim();
  let entries, loading = false;

  function readPlan({referenceLibrary: lib, topics}) {
    const names = new Map(topics.map(t => [t.id, t.title]));
    const result = [];
    function read(row, old) {
      // Fail closed on a new rights model; a reference link must never become a PDF.
      if (!row.title || typeof row.title !== "string" || row.ruleUseAllowed !== false ||
          (old ? row.rightsStatus !== "public-domain-labelled-scan" ||
                 row.retrieval !== "source-review-only" || !row.rightsLabel ||
                 !Number.isSafeInteger(row.pages) || row.pages < 1 ||
                 !Number.isSafeInteger(row.bytes) || row.bytes < 1
               : row.rightsStatus !== "reuse-unverified" || row.contentMode !== "metadata-and-link-only"))
        throw Error("Unexpected catalogue record");
      const tags = row.topics.map(id => names.get(id) || id);
      const search = fold([row.id, row.title, row.originalTitle, row.edition,
        row.asListed, row.postedAt, row.note, ...row.topics, ...tags].join(" "));
      result.push({row, tags, search, type: old ? "old" : "link"});
    }
    lib.publicArchive.forEach(row => read(row, true));
    lib.referenceOnly.forEach(row => read(row, false));
    return result;
  }

  function addLink(container, label, raw, pattern) {
    if (typeof raw !== "string" || !pattern.test(raw)) return;
    const a = make("a", label);
    a.href = raw;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    container.append(a);
  }

  function record({row, tags, type}) {
    const old = type === "old";
    const card = make("details"), title = make("summary", row.title);
    const size = old ? (row.bytes / 1e6).toFixed(1).replace(".", ",") + " MB" : "";
    const meta = old ? row.pages + " trang · " + size : [row.asListed, row.postedAt].filter(Boolean).join(" · ");
    if (meta) title.append(make("small", meta));
    card.append(title);
    if (old) card.append(make("p", row.originalTitle), make("p", row.edition));
    else card.append(make("p", row.note));
    card.append(make("p", "Chủ đề: " + tags.join(" · ")));
    const links = make("div");
    if (old) {
      card.append(make("small", "Nhãn quyền của bản quét: " + row.rightsLabel));
      addLink(links, "Mở PDF", row.downloadUrl,
        /^https:\/\/upload\.wikimedia\.org\/wikipedia\/commons\/[a-f0-9]\/[a-f0-9]{2}\/[^/?#\\\s]+\.pdf$/);
      addLink(links, "Nguồn", row.sourceUrl, /^https:\/\/commons\.wikimedia\.org\/wiki\/File:[^/?#\\\s]+\.pdf$/);
      addLink(links, "Quyền sử dụng", row.rightsUrl, /^https:\/\/commons\.wikimedia\.org\/wiki\/File:[^/?#\\\s]+\.pdf#Licensing$/);
    } else {
      addLink(links, "Bài giới thiệu", row.sourceUrl, /^https:\/\/www\.dantocking\.com\/\d{4}\/\d{2}\/[\w-]+\.html$/);
    }
    if (!links.childElementCount) links.append(make("small", "Không có liên kết nguồn hợp lệ."));
    card.append(links);
    return card;
  }

  function render() {
    if (!entries) return;
    const terms = fold(query.value).split(" ");
    const type = filters.querySelector(":checked").value;
    const hits = entries.filter(item => (type === "all" || item.type === type) &&
      terms.every(term => item.search.includes(term)));
    count.textContent = hits.length ? hits.length + " / " + entries.length + " mục · Chọn tên để xem chi tiết."
      : "Không có mục phù hợp. Thử đổi từ khóa hoặc loại tư liệu.";
    list.replaceChildren();
    for (const group of ["old", "link"]) {
      const items = hits.filter(item => item.type === group);
      if (!items.length) continue;
      const old = group === "old";
      list.append(make("h3", (old ? "Bản cổ" : "Liên kết tham khảo") + " (" + items.length + ")"),
        make("small", old ? "Nhãn quyền chỉ áp dụng cho từng bản quét, không áp dụng cho bản dịch."
          : "Chỉ có thông tin và liên kết. Chưa xác minh quyền sử dụng lại toàn văn."),
        ...items.map(record));
    }
  }

  function network() {
    $("refNetwork").textContent = navigator.onLine === false && entries
      ? "Đang ngoại tuyến. Bạn vẫn có thể tra danh mục đã tải. Mở nguồn và PDF cần có mạng." : "";
  }
  async function load() {
    if (entries || loading) return;
    loading = true;
    retry.hidden = true;
    count.textContent = "Đang tải danh mục…";
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 10000);
    try {
      const response = await fetch("./knowledge-plan.json", {mode:"same-origin", signal:controller.signal});
      if (!response.ok) throw Error();
      entries = readPlan(await response.json());
      if (entries.length) {
        render();
        filters.hidden = false;
      } else {
        count.textContent = "Danh mục hiện chưa có tư liệu.";
        entries = null;
        retry.hidden = false;
      }
      network();
    } catch {
      entries = null;
      list.replaceChildren();
      filters.hidden = true;
      count.textContent = "Không tải được danh mục. Kiểm tra kết nối hoặc dữ liệu rồi thử lại.";
      retry.hidden = false;
    } finally {
      clearTimeout(timer);
      loading = false;
    }
  }
  query.oninput = render;
  filters.onchange = e => { if (e.target.type === "radio") render(); };
  retry.onclick = load;
  open.onclick = () => { dialog.showModal(); load(); };
  window.addEventListener("online", network);
  window.addEventListener("offline", network);
}
installReferenceReader();
