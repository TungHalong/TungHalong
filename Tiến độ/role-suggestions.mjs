// Proposed duties for the ward positions supplied in the specification and by the user.
const proposals=[
 ['Chỉ huy trưởng','Rà soát tiến độ nhiệm vụ hành chính tháng','Bảng tổng hợp việc đến hạn và nội dung cần quyết định','Tổng hợp kết quả giao ban','Danh mục kết luận và đầu mối theo dõi'],
 ['Phó Chỉ huy trưởng','Đối chiếu tiến độ các phần việc được phân công','Phiếu đối chiếu tiến độ','Theo dõi việc khắc phục sau kiểm tra','Bảng theo dõi kiến nghị và kết quả'],
 ['Chính trị viên','Rà soát kế hoạch sinh hoạt chuyên đề','Dự thảo chương trình sinh hoạt','Tổng hợp kiến nghị sau sinh hoạt','Bảng tổng hợp ý kiến theo chủ đề'],
 ['Chính trị viên phó','Chuẩn bị tài liệu sinh hoạt theo phân công','Danh mục tài liệu và dự thảo nội dung','Theo dõi kết luận sinh hoạt','Phiếu cập nhật kết quả thực hiện'],
 ['Trợ lý Tác huấn','Tổng hợp lịch học tập đã phê duyệt','Bảng lịch và nguồn phê duyệt','Đối chiếu hồ sơ lớp học đã kết thúc','Danh mục hồ sơ và mục còn thiếu'],
 ['Trợ lý Quân lực','Đối chiếu số liệu tổng hợp của kỳ báo cáo','Bảng đối chiếu số liệu giả lập','Rà soát phiên bản biểu mẫu thống kê','Danh mục mẫu và phiên bản sử dụng'],
 ['Trợ lý Chính trị','Chuẩn bị bản tin sinh hoạt từ nguồn công khai','Bản tin dự thảo kèm danh mục nguồn','Tổng hợp kết quả hoạt động tuyên truyền','Báo cáo tổng hợp và danh mục minh chứng'],
 ['Nhân viên lái xe','Hoàn thiện nhật trình xe theo phiếu đã duyệt','Nhật trình và phiếu đối chiếu','Theo dõi lịch bảo dưỡng định kỳ','Danh sách hạng mục đến hạn bảo dưỡng'],
 ['Nhân viên Quân lực, quân khí kiêm thủ kho','Tổng hợp biến động số liệu quân lực của kỳ','Phiếu đối chiếu số liệu tổng hợp','Rà soát tính đầy đủ của chứng từ quân khí','Danh mục chứng từ cần bổ sung','Đối chiếu sổ kho với biên bản kiểm kê','Bảng chênh lệch trình người phụ trách'],
 ['Nhân viên Hậu cần, tài chính kiêm nấu ăn','Tổng hợp nhu cầu thực phẩm theo thực đơn','Bảng nhu cầu theo ngày','Đối chiếu chứng từ tiền ăn trong kỳ','Bảng đối chiếu thu chi tiền ăn','Ghi nhận số suất ăn và bàn giao bữa ăn','Sổ giao nhận suất ăn'],
 ['Nhân viên văn thư kiêm CNTT','Đối chiếu sổ văn bản đến và đi','Danh mục văn bản cần hoàn thiện hồ sơ','Tổng hợp yêu cầu hỗ trợ CNTT','Sổ yêu cầu và kết quả xử lý'],

];
const proposalOrder=[0,2,1,3,4,4,5,6,9,8,10,7];
export function roleDisplay(role,roles){
 return roles.some(other=>other.id!==role.id && other.name===role.name)
  ? role.name+' · '+role.id : role.name;
}
export function wardDraft(){
 const source='de_xuat',domain='hanh_chinh';
 const pack={schema:1,name:'Gợi ý chức trách Ban CHQS phường',sources:[{id:source,number:'DEMO',issuer:'Dự án ARMY KPI',clause:'Đề xuất thử nghiệm, đối chiếu phân công trước khi dùng'}],domains:[{id:domain,name:'Hành chính',source,parent:null}],roles:[],duties:[],products:[],criteria:[],templates:[],rules:[],flows:[]};
 for(let i=0;i<12;i++){
  const code='BC'+String(i+1).padStart(2,'0'),id=code.toLowerCase(),entry=proposals[proposalOrder[i]];
  pack.roles.push({id,name:code+' · '+entry[0]+(i===4?' 1':i===5?' 2':''),source});
  for(let k=1;k<entry.length;k+=2){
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
