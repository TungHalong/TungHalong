export const columns=['Nhiệm vụ','Đầu mối','Căn cứ giao việc','Sản phẩm','Số lượng','Hệ số','Hạn hoàn thành'];
export function readRegistration(report){
 const structure=report.structure;
 if(report.kind!=='docx'||structure.truncated)throw Error('Cần bảng Word đầy đủ, chưa bị cắt.');
 const rows=[];
 for(const table of structure.tables){
  const headers=(table.rows[0]?.cells??[]).map(c=>c.text.trim().toLocaleLowerCase('vi'));
  const indices=columns.map(k=>headers.indexOf(k.toLocaleLowerCase('vi')));
  if(indices.includes(-1))continue;
  if(new Set(headers).size!==headers.length)throw Error('Bảng có tên cột trùng.');
  for(const row of table.rows.slice(1)){
   if(row.cells.every(c=>!c.text.trim()))continue;
   if(row.cells.length!==headers.length||row.cells.some(c=>c.span!==1||c.verticalMerge||c.text.length>=200))throw Error('Kiểm tra ô gộp hoặc nội dung dài tại dòng '+row.row);
   const [title,owner,source,output,quantity,coefficient,due]=indices.map(i=>row.cells[i].text.trim());
   rows.push({title,owner,source,output,quantity:Number(quantity),coefficient:Number(coefficient.replace(',','.')),due,kind:'planned',milestones:[{title:'Sản phẩm cuối',due,weight:100}]});
  }
 }
 if(!rows.length)throw Error('Chưa tìm thấy dòng nhiệm vụ. Dùng các tiêu đề cột trong mẫu đăng ký.');
 return rows;
}
