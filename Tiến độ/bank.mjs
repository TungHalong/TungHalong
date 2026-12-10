import {attachFieldRibbons} from './field-ribbon.mjs';
import {policy} from './policy.mjs';
import {wardDraft} from './role-suggestions.mjs';

function element(tag,text){
 const node=document.createElement(tag);
 if(text!==undefined)node.textContent=text;
 return node;
}
function field(form,title,control){
 const label=element('label',title);label.append(control);form.append(label);return control;
}
const proposed=wardDraft();
export function drawBank(state,month,mutate){
 const panel=document.getElementById('bankPanel');
 const version=policy.bound(state,month),pack=version?.pack??proposed;
 panel.replaceChildren(element('h2','Ngân hàng nhiệm vụ'),element('p',version?
  'Phiên bản '+version.id+' · Kỳ '+month+' · Dữ liệu giả lập':
  'Danh mục đề xuất. Để đăng ký từ ngân hàng, xác nhận cấu hình thử nghiệm và gắn với kỳ trong Quản trị.'));
 const filter=field(panel,'Tìm nhiệm vụ hoặc sản phẩm',element('input'));
 const role=field(panel,'Chức danh',element('select'));
 for(const item of pack.roles){const option=element('option',item.name);option.value=item.id;role.append(option)}
 const list=element('div');panel.append(list);
 function search(){
  list.replaceChildren();
  if(role.value==='bc02')list.append(element('p','BC02 đang chờ đối chiếu biểu biên chế chính thức.'));
  const query=filter.value.trim().toLocaleLowerCase('vi');
  for(const duty of pack.duties.filter(d=>d.roles.includes(role.value))){
   for(const product of pack.products.filter(p=>p.duty===duty.id)){
    if(!(duty.name+' '+product.name).toLocaleLowerCase('vi').includes(query))continue;
    const details=element('details');details.append(element('summary',duty.name+' · '+product.name),
     element('p',product.acceptance),element('p','Căn cứ danh mục: '+(pack.sources.find(s=>s.id===duty.source)?.clause??duty.source)));
    list.append(details);
    if(!version||state.closed.includes(month))continue;
    const form=element('form');details.append(form);
    const source=field(form,'Căn cứ giao việc',element('input'));source.required=true;
    const due=field(form,'Hạn hoàn thành',element('input'));due.type='date';due.required=true;
    const quantity=field(form,'Số lượng',element('input'));Object.assign(quantity,{type:'number',min:'1',max:'10000',required:true});
    const coefficient=field(form,'Hệ số thử nghiệm',element('input'));Object.assign(coefficient,{type:'number',min:'0.1',max:'100',step:'.01',required:true});
    for(const [name,control] of Object.entries({source,due,quantity,coefficient}))control.name=name;
    attachFieldRibbons(form,state,month);
    form.append(element('button','Lưu đăng ký nháp'));
    form.onsubmit=async event=>{
     event.preventDefault();
     if(await mutate({type:'bank_register',month,role:role.value,version:version.id,product:product.id,
      source:source.value,due:due.value,quantity:quantity.valueAsNumber,coefficient:coefficient.valueAsNumber}))location.hash='tasks';
    };
   }
  }
  if(!list.querySelector('details'))list.append(element('p','Không tìm thấy nhiệm vụ phù hợp.'));
 }
 filter.oninput=search;role.onchange=search;search();
}
