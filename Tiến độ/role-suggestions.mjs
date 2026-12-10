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

/* V1.3: stable workspace registry, independent of a particular policy package.
 * Names below are user-supplied configuration, not verified official staffing.
 * Projection is a UI/data boundary, not an authentication mechanism.
 */
const workspaceTitles=[
 'Chỉ huy trưởng – Chi ủy viên',
 'Chính trị viên – Phó Bí thư Chi bộ',
 'Phó Chỉ huy trưởng',
 'Chính trị viên phó',
 'Trợ lý Tác huấn 1',
 'Trợ lý Tác huấn 2',
 'Trợ lý Quân lực',
 'Trợ lý Chính trị',
 'Nhân viên hậu cần tài chính kiêm nấu ăn',
 'Nhân viên quân lực, quân khí kiêm thủ kho',
 'Nhân viên văn thư kiêm công nghệ thông tin',
 'Nhân viên lái xe'
];
const normal=v=>String(v??'').normalize('NFC').trim().replace(/\s+/g,' ').toLocaleLowerCase('vi');
export function workspaceRoles(pack=null){
 const legacy=wardDraft().roles;
 const configured=Array.isArray(pack?.roles)?pack.roles:[];
 const base=legacy.map((r,i)=>{
  const match=configured.find(x=>x.id===r.id);
  const code=r.id.toUpperCase();
  const name=code+' · '+workspaceTitles[i];
  return {id:r.id,code,moduleId:'PH-'+code,name,configured:!!match,
   staffingStatus:i===1?'pending_official_staffing':'user_supplied_unverified',
   aliases:[r.name,workspaceTitles[i],name,...(match?[match.name]:[])],
   source:match?.source??null};
 });
 const extension=configured.filter(x=>!base.some(r=>r.id===x.id)).map(r=>({
  id:r.id,code:r.id,moduleId:'PH-EXT-'+r.id,name:r.name,configured:true,
  staffingStatus:'configuration_extension',aliases:[r.name],source:r.source
 }));
 return [...base,...extension];
}
export function resolveWorkspaceRole(owner,pack=null){
 const value=normal(owner);
 if(!value)return null;
 const roles=workspaceRoles(pack);
 const exact=roles.filter(r=>normal(r.id)===value||normal(r.moduleId)===value);
 if(exact.length===1)return exact[0].id;
 const matches=roles.filter(r=>r.aliases.some(a=>normal(a)===value));
 return matches.length===1?matches[0].id:null;
}
export function projectWorkspaces(state,month,version=null){
 if(!/^\d{4}-(0[1-9]|1[0-2])$/.test(month))throw Error('Kỳ không hợp lệ');
 const pack=version?.pack??null,roles=workspaceRoles(pack),buckets=new Map(roles.map(r=>[r.id,[]]));
 const rows=state.tasks.filter(t=>t.month===month),seen=new Set(),unresolved=[];
 for(const t of rows){
  if(seen.has(t.id))throw Error('Trùng mã nhiệm vụ '+t.id);
  seen.add(t.id);
  // Current owner controls the workspace. A definitionRef records history, not current ownership.
  const key=resolveWorkspaceRole(t.owner,pack);
  (buckets.get(key)??unresolved).push(JSON.parse(JSON.stringify(t)));
 }
 const counts=ts=>({total:ts.length,draft:ts.filter(t=>t.stage==='draft').length,
  active:ts.filter(t=>['active','rework'].includes(t.stage)).length,
  pending:ts.filter(t=>t.stage==='submitted').length,accepted:ts.filter(t=>t.stage==='accepted').length,
  canceled:ts.filter(t=>t.stage==='canceled').length});
 return {month,version:version?.id??null,locked:state.closed.includes(month),
  agency:{id:'CQ00',...counts(rows)},
  bank:{id:'DMNV00',version:version?.id??null,definitions:pack?.duties?.length??0,products:pack?.products?.length??0},
  roles:roles.map(r=>({...r,...counts(buckets.get(r.id)),tasks:buckets.get(r.id)})),
  unresolved:{...counts(unresolved),tasks:unresolved},officialRating:null};
}
