// Advisory editorial checks for synthetic administrative records; not legal validation or KPI.
export const wordingVersion='W1-demo';
const norm=x=>String(x??'').normalize('NFC').trim().replace(/\s+/g,' ').toLocaleLowerCase('vi');
const fields=['title','owner','source','output','due','target','measure'];
export const wordingLabels={title:'Nhiệm vụ',owner:'Đầu mối',source:'Căn cứ',output:'Sản phẩm',due:'Thời hạn',target:'Chỉ tiêu',measure:'Biện pháp'};
export const wordingGuides={title:'Nêu hành động và đối tượng hoặc phạm vi cụ thể.',owner:'Xác định đầu mối theo phân công đã kiểm tra.',source:'Ghi căn cứ có thật, phù hợp kỳ; không tự sinh số hiệu hoặc điều khoản.',output:'Nêu tài liệu hoặc kết quả có thể kiểm tra.',due:'Đối chiếu hạn được giao và kỳ công tác.',target:'Nêu yêu cầu cần đạt; giữ đúng số liệu, không tự đặt định mức.',measure:'Nêu cách tổ chức thực hiện đã xác nhận.'};
const placeholders=new Set(['...','…','tbd','n/a','chưa rõ','chưa xác định','đang cập nhật']);
const generic=new Set(['thực hiện nhiệm vụ','hoàn thành nhiệm vụ','làm tốt công tác','thực hiện theo kế hoạch','theo quy định','đảm bảo chất lượng','bảo đảm chất lượng','hoàn thành tốt','hoàn thành tốt nhiệm vụ','tăng cường công tác','phối hợp thực hiện','tổ chức thực hiện','kết quả công việc','sản phẩm cuối','báo cáo','kiểm tra','rà soát','đạt yêu cầu']);
const dateOk=x=>typeof x==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&Number.isFinite(Date.parse(x+'T00:00:00Z'))&&new Date(x+'T00:00:00Z').toISOString().slice(0,10)===x;
const tidy=x=>String(x??'').normalize('NFC').replace(/\r\n/g,'\n').split('\n').map(l=>l.replace(/[ \t]+/g,' ').trim()).join('\n').trim();
export function fieldReview(key,values,{month='',scope='draft'}={}){
 if(!fields.includes(key))return [];
 const raw=values[key],s=norm(raw),out=[],add=(code,level,message)=>out.push({field:key,code,level,message});
 if(!s){const optional=['target','measure'].includes(key);add('missing',optional?'note':'review',optional?'Chưa ghi nhận; không tự bổ sung khi thiếu nguồn.':'Chưa có thông tin.');return out}
 if(placeholders.has(s))add('placeholder','review','Nội dung giữ chỗ; cần xác định lại.');
 if(['title','output','target','measure'].includes(key)&&generic.has(s.replace(/[.!;]+$/,'')))add('generic','review','Cách diễn đạt còn chung; kiểm tra phạm vi hoặc kết quả cụ thể.');
 if(['title','output','target','measure'].includes(key)&&/(^|[^\p{L}\p{N}])(?:ko|k0|hok|ok|oke)(?=$|[^\p{L}\p{N}])/iu.test(String(raw)))add('shorthand','review','Có từ viết tắt giao tiếp; đối chiếu trước khi sửa.');
 if(['title','output','target','measure'].includes(key)&&String(raw)!==tidy(raw))add('spacing','format','Có khoảng trắng hoặc định dạng không đều.');
 if(key==='target'&&norm(values.title)===s)add('target_repeats_title','review','Chỉ tiêu lặp tên nhiệm vụ; kiểm tra yêu cầu cần đạt.');
 if(key==='measure'&&norm(values.target)===s)add('measure_repeats_target','review','Biện pháp trùng chỉ tiêu; kiểm tra cách thực hiện.');
 if(key==='output'&&norm(values.title)===s)add('output_repeats_title','review','Sản phẩm trùng tên nhiệm vụ; kiểm tra kết quả bàn giao.');
 if(key==='due'&&(!dateOk(raw)||(month&&!raw.startsWith(month+'-'))))add('date_context','review','Hạn không hợp lệ hoặc khác kỳ; đối chiếu văn bản.');
 if(key==='source'&&scope==='draft'&&['theo quy định','theo kế hoạch','cấp trên giao','theo chỉ đạo'].includes(s))add('source_unspecific','review','Căn cứ chưa cụ thể để truy vết.');
 return out;
}
export function wordingReview(values,opts={}){return {version:wordingVersion,issues:fields.flatMap(k=>fieldReview(k,values,opts))}}
export function reviewMessages(values,opts={}){return wordingReview(values,opts).issues.filter(x=>x.level==='review').map(x=>wordingLabels[x.field]+': '+x.message)}
export function taskWording(t){return wordingReview({title:t.title,owner:t.owner,source:t.source,output:t.output,due:t.due,target:t.taskSpec?.target,measure:t.taskSpec?.measure},{month:t.month,scope:t.sourceRegistration?'source':'draft'})}
