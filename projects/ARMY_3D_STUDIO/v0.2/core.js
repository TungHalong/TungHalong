"use strict";
const createCore = function createCore(){
  "use strict";
  const catalog=[
    {id:"orientation",title:"Quan sát mô hình 3D",category:"Đồ họa",body:"Mô hình hộp minh họa chỉ dùng để nhận biết góc nhìn, tỷ lệ hiển thị và hình dạng. Không dùng hình minh họa thay cho bản vẽ kỹ thuật.",source:"Học liệu minh họa tự biên soạn V0.2",status:"demo",model:"box",question:"Mô hình minh họa có thể thay thế bản vẽ kỹ thuật đã duyệt không?",choices:["Có","Không","Chỉ cần phóng to"],answer:1,explain:"Hình minh họa không xác lập thông số hoặc kích thước kỹ thuật."},
    {id:"provenance",title:"Xác minh nguồn học liệu",category:"Dữ liệu",body:"Mỗi học liệu cần có tên nguồn, ngày phiên bản nếu biết, và trạng thái xác minh. Khi chưa đủ căn cứ, giữ nhãn minh họa hoặc chưa xác minh; không trình bày như tài liệu chính thức.",source:"Học liệu minh họa tự biên soạn V0.2",status:"demo",model:null,question:"Khi chưa có nguồn đáng tin cậy, cần làm gì?",choices:["Tự điền thông số","Gắn nhãn chưa xác minh","Đánh dấu đã duyệt"],answer:1,explain:"Phải phân biệt dữ liệu có căn cứ với dữ liệu chưa xác minh."},
    {id:"copyright",title:"Quyền sử dụng hình ảnh",category:"Dữ liệu",body:"Trước khi công bố hình ảnh, video hoặc mô hình, kiểm tra quyền sử dụng và phạm vi cấp phép. Chỉ công bố tư liệu được phép; không tải dữ liệu nội bộ lên kho công khai.",source:"Học liệu minh họa tự biên soạn V0.2",status:"demo",model:null,question:"Có nên công bố ảnh chưa rõ quyền sử dụng không?",choices:["Có","Có nếu đổi tên","Không"],answer:2,explain:"Cần kiểm tra quyền sử dụng trước khi công bố."},
    {id:"electric",title:"An toàn thiết bị điện",category:"An toàn",body:"Không sử dụng thiết bị điện có dấu hiệu hư hỏng. Không tự tháo hoặc sửa thiết bị khi chưa có chuyên môn và thẩm quyền. Báo người phụ trách khi phát hiện nguy cơ.",source:"Học liệu minh họa tự biên soạn V0.2",status:"demo",model:"case",question:"Khi dây điện có dấu hiệu hư hỏng, lựa chọn phù hợp là gì?",choices:["Tiếp tục sử dụng","Ngừng sử dụng và báo người phụ trách","Tự sửa khi đang có điện"],answer:1,explain:"Không tiếp tục sử dụng thiết bị có nguy cơ mất an toàn."},
    {id:"evacuation",title:"Lối thoát hiểm và biển báo",category:"An toàn",body:"Giữ lối thoát hiểm thông thoáng. Khi có tình huống khẩn cấp, tuân theo hướng dẫn của người có trách nhiệm và sơ đồ thoát hiểm đã được phê duyệt tại cơ sở.",source:"Học liệu minh họa tự biên soạn V0.2",status:"demo",model:null,question:"Có được đặt đồ đạc che lối thoát hiểm không?",choices:["Không","Có nếu trong thời gian ngắn","Có nếu ít người"],answer:0,explain:"Lối thoát hiểm cần luôn thông thoáng."},
    {id:"backup",title:"Sao lưu dữ liệu học tập",category:"Dữ liệu",body:"Sao lưu định kỳ dữ liệu tiến độ học tập. Bản sao lưu chỉ chứa mã bài và kết quả học tập, không chứa danh sách cá nhân hay tài liệu nội bộ. Kiểm tra tệp trước khi phục hồi.",source:"Học liệu minh họa tự biên soạn V0.2",status:"demo",model:null,question:"Tệp sao lưu của bản thử chứa gì?",choices:["Ảnh nội bộ","Mã bài và tiến độ","Mật khẩu"],answer:1,explain:"Dữ liệu sao lưu bản thử chỉ phục vụ tiến độ học tập."}
  ];
  const ids=new Set(catalog.map(x=>x.id));
  function fold(v){return String(v).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/đ/g,"d").trim();}
  function search(query="",category="all"){const q=fold(query);return catalog.filter(x=>(category==="all"||x.category===category)&&fold(x.title+" "+x.body+" "+x.category).includes(q));}
  function empty(){return {schema:1,records:{}};}
  function clean(input){
    if(!input||input.schema!==1||!input.records||typeof input.records!=="object"||Array.isArray(input.records))throw new Error("Định dạng sao lưu không hợp lệ");
    const out=empty();
    for(const [id,v] of Object.entries(input.records)){
      if(!ids.has(id)||!v||typeof v!=="object"||Array.isArray(v)||typeof v.read!=="boolean"||!Number.isSafeInteger(v.attempts)||v.attempts<0||v.attempts>100000||!Number.isSafeInteger(v.best)||v.best<0||v.best>1||(v.attempts===0&&v.best!==0))throw new Error("Dữ liệu tiến độ không hợp lệ");
      out.records[id]={read:v.read,attempts:v.attempts,best:v.best};
    }
    return out;
  }
  function record(state,id,action,choice){
    if(!ids.has(id))throw new Error("Mã bài không hợp lệ");
    const s=clean(state),item=catalog.find(x=>x.id===id);
    const r=s.records[id]||{read:false,attempts:0,best:0};
    if(action==="read")r.read=true;
    else if(action==="answer"){
      if(!Number.isInteger(choice)||choice<0||choice>=item.choices.length)throw new Error("Câu trả lời không hợp lệ");
      r.attempts=Math.min(100000,r.attempts+1);r.best=Math.max(r.best,Number(choice===item.answer));
    }else throw new Error("Thao tác không hợp lệ");
    s.records[id]=r;return s;
  }
  function stats(state){const rs=Object.values(clean(state).records);return {total:catalog.length,read:rs.filter(r=>r.read).length,passed:rs.filter(r=>r.best===1).length,attempts:rs.reduce((n,r)=>n+r.attempts,0)};}
  function decode(raw){if(typeof raw!=="string"||raw.length>32768)throw new Error("Tệp sao lưu vượt giới hạn");return clean(JSON.parse(raw));}
  function load(store){try{const raw=store.getItem("army3d-v02-progress");return {state:raw?decode(raw):empty(),ok:true};}catch(e){return {state:empty(),ok:false};}}
  function save(store,state){try{store.setItem("army3d-v02-progress",JSON.stringify(clean(state)));return true;}catch(e){return false;}}
  function project(p,az,el,zoom,w,h){
    const x=p[0]*Math.cos(az)-p[2]*Math.sin(az), z=p[0]*Math.sin(az)+p[2]*Math.cos(az),y=p[1]*Math.cos(el)-z*Math.sin(el),d=p[1]*Math.sin(el)+z*Math.cos(el);
    const scale=Math.min(w,h)*0.31*zoom/(1+d/6);
    return {x:w/2+x*scale,y:h/2-y*scale,depth:d};
  }
  return {catalog,fold,search,empty,clean,record,stats,decode,load,save,project};
};
const ArmyStudy = createCore();
if(typeof module!=="undefined"&&module.exports)module.exports=ArmyStudy;
if(typeof globalThis!=="undefined")globalThis.ArmyStudy=ArmyStudy;
