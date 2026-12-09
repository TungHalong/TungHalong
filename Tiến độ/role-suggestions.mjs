// Draft functional labels from section 3.1 of the supplied specification.
const proposals=[
 ['Chỉ huy trưởng','Rà soát tiến độ nhiệm vụ hành chính tháng','Bảng tổng hợp việc đến hạn và nội dung cần quyết định','Tổng hợp kết quả giao ban','Danh mục kết luận và đầu mối theo dõi'],
 ['Phó Chỉ huy trưởng','Đối chiếu tiến độ các phần việc được phân công','Phiếu đối chiếu tiến độ','Theo dõi việc khắc phục sau kiểm tra','Bảng theo dõi kiến nghị và kết quả'],
 ['Chính trị viên','Rà soát kế hoạch sinh hoạt chuyên đề','Dự thảo chương trình sinh hoạt','Tổng hợp kiến nghị sau sinh hoạt','Bảng tổng hợp ý kiến theo chủ đề'],
 ['Chính trị viên phó','Chuẩn bị tài liệu sinh hoạt theo phân công','Danh mục tài liệu và dự thảo nội dung','Theo dõi kết luận sinh hoạt','Phiếu cập nhật kết quả thực hiện'],
 ['Trợ lý Tác huấn','Tổng hợp lịch học tập đã phê duyệt','Bảng lịch và nguồn phê duyệt','Đối chiếu hồ sơ lớp học đã kết thúc','Danh mục hồ sơ và mục còn thiếu'],
 ['Trợ lý Quân lực','Đối chiếu số liệu tổng hợp của kỳ báo cáo','Bảng đối chiếu số liệu giả lập','Rà soát phiên bản biểu mẫu thống kê','Danh mục mẫu và phiên bản sử dụng'],
 ['Trợ lý Chính trị','Chuẩn bị bản tin sinh hoạt từ nguồn công khai','Bản tin dự thảo kèm danh mục nguồn','Tổng hợp kết quả hoạt động tuyên truyền','Báo cáo tổng hợp và danh mục minh chứng']
];
export function wardDraft(){
 const source='de_xuat',domain='hanh_chinh';
 const pack={schema:1,name:'Gợi ý chức trách Ban CHQS phường',sources:[{id:source,number:'DEMO',issuer:'Dự án ARMY KPI',clause:'Đề xuất thử nghiệm, đối chiếu phân công trước khi dùng'}],domains:[{id:domain,name:'Hành chính',source,parent:null}],roles:[],duties:[],products:[],criteria:[],templates:[],rules:[],flows:[]};
 for(let i=0;i<12;i++){
  const id='vt_'+String(i+1).padStart(2,'0'),entry=proposals[i];
  pack.roles.push({id,name:entry?.[0]??('Vị trí '+(i+1)+' · chờ xác minh'),source});
  if(!entry)continue;
  for(const k of [1,3]){
   const duty=id+'_'+k;
   pack.duties.push({id:duty,name:entry[k],roles:[id],source,domain});
   pack.products.push({id:duty+'_sp',name:entry[k+1],source,duty,unit:'sản phẩm',acceptance:'Đối chiếu nội dung với phân công và minh chứng của kỳ.'});
  }
 }
 return pack;
}
export function recommendations(pack,role){
 return pack.duties.filter(d=>d.roles.includes(role)).flatMap(d=>pack.products.filter(p=>p.duty===d.id).map(p=>({title:d.name,output:p.name})));
}
