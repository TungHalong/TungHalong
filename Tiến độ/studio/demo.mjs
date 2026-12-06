export const demo = (function demoFixture(){
  const field=(id,label,type="text",extra={})=>({id,label,type,...extra});
  const table=[{id:"TEN",label:"Nhiệm vụ",type:"text"},{id:"TRANG_THAI",label:"Trạng thái",type:"text"}];
  const spec={schema:1,name:"Bộ hồ sơ hành chính giả lập",documents:[
    {id:"A",title:"Kế hoạch A",fields:[field("PHAN_2","Nội dung","text",{section:"II. Nội dung"}),field("NGAY","Ngày","date"),field("DANH_SACH","Danh sách","table",{columns:table})],body:"Nội dung: {{PHAN_2}}\nNgày: {{NGAY}}\n{{DANH_SACH}}"},
    {id:"B",title:"Văn bản triển khai B",fields:[field("PHAN_1","Nội dung"),field("NGAY","Ngày","date"),field("NHIEM_VU","Danh sách","table",{columns:table})]},
    {id:"C",title:"Sổ tổng hợp C",fields:[field("NOI_DUNG","Nội dung"),field("TONG","Tổng số","number"),field("DA_XONG","Số hoàn thành","number")]},
    {id:"D",title:"Báo cáo D",fields:[field("TRICH_YEU","Trích yếu"),field("TY_LE","Tỷ lệ %","number")],body:"{{TRICH_YEU}}\nTỷ lệ hoàn thành: {{TY_LE}}%"}
  ],rules:[
    {target:"B.PHAN_1",expression:"=LAY(A.PHAN_2)"},
    {target:"B.NGAY",expression:"=LAY(A.NGAY)"},
    {target:"B.NHIEM_VU",expression:"=BANG(A.DANH_SACH)"},
    {target:"C.NOI_DUNG",expression:"=LAY(B.PHAN_1)"},
    {target:"C.TONG",expression:"=DEM(B.NHIEM_VU)"},
    {target:"C.DA_XONG",expression:'=DEM(LOC(B.NHIEM_VU,"TRANG_THAI","Hoàn thành"))'},
    {target:"D.TRICH_YEU",expression:'=GHEP(" | ",C.NOI_DUNG,B.NGAY)'},
    {target:"D.TY_LE",expression:"=TY_LE(C.DA_XONG,C.TONG)"}
  ]};
  const input={"A.PHAN_2":"Hội nghị hành chính mẫu","A.NGAY":"2027-01-15","A.DANH_SACH":[{TEN:"Soạn chương trình",TRANG_THAI:"Hoàn thành"},{TEN:"Chuẩn bị tài liệu",TRANG_THAI:"Chưa xong"}]};
  const expected={"B.PHAN_1":"Hội nghị hành chính mẫu","B.NGAY":"2027-01-15","B.NHIEM_VU":input["A.DANH_SACH"],"C.NOI_DUNG":"Hội nghị hành chính mẫu","C.TONG":2,"C.DA_XONG":1,"D.TRICH_YEU":"Hội nghị hành chính mẫu | 2027-01-15","D.TY_LE":50};
  const changed={...input,"A.PHAN_2":"Hội nghị mẫu điều chỉnh","A.DANH_SACH":[{TEN:"Soạn chương trình",TRANG_THAI:"Hoàn thành"},{TEN:"Chuẩn bị tài liệu",TRANG_THAI:"Hoàn thành"}]};
  const expected2={"B.PHAN_1":"Hội nghị mẫu điều chỉnh","B.NHIEM_VU":changed["A.DANH_SACH"],"C.NOI_DUNG":"Hội nghị mẫu điều chỉnh","C.DA_XONG":2,"D.TRICH_YEU":"Hội nghị mẫu điều chỉnh | 2027-01-15","D.TY_LE":100};
  return {spec,input,cases:[{name:"Luồng ban đầu",input,expected},{name:"Thay nguồn",input:changed,expected:expected2}]};
})();
