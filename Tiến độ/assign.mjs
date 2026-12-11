import {draftSignature,mayClearSaved,clearFormDraft} from './draft-session.mjs';
export function mountAssignment(main,mutate,month,show){
 const section=document.createElement('section');
 section.dataset.panel='assign';
 section.innerHTML=`<h2>Giao nhiệm vụ</h2><p>Khi xác nhận giao, nhiệm vụ xuất hiện trong sổ của người nhận ở trạng thái đang thực hiện.</p>
 <form id="assignForm"><fieldset><legend>Phân công</legend><div class="fields">
 <label>Người giao<input name="issuer" list="seatOwners" required maxlength="160"></label>
 <label>Người nhận<input name="owner" list="seatOwners" required></label>
 <label>Hạn hoàn thành<input name="due" type="date" required></label></div></fieldset>
 <fieldset><legend>Công việc và kết quả</legend><div class="fields">
 <label>Tên nhiệm vụ<input name="title" required></label><label>Sản phẩm cần nộp<input name="output" required></label>
 <label>Căn cứ giao việc<input name="source" required></label></div></fieldset>
 <details><summary>Khối lượng và loại nhiệm vụ</summary><div class="fields">
 <label>Số lượng<input name="quantity" type="number" min="1" max="10000" value="1" required></label>
 <label>Hệ số thử nghiệm<input name="coefficient" type="number" min="0.1" max="100" step="0.01" value="1" required></label>
 <label>Loại nhiệm vụ<select name="kind"><option value="planned">Theo kế hoạch</option><option value="extra">Phát sinh</option></select></label></div></details>
 <p id="assignSummary" aria-live="polite"></p><button type="submit">Xác nhận giao nhiệm vụ</button></form>`;
 main.append(section);
 const form=section.querySelector('form'),submit=form.querySelector('[type=submit]');
 function summary(){
  const f=form.elements;
  section.querySelector('#assignSummary').textContent=[f.title.value||'Nhiệm vụ mới',f.owner.value||'Chưa chọn người nhận',f.due.value||'Chưa có hạn',f.quantity.value+' sản phẩm'].join(' · ');
 }
 form.oninput=summary;summary();
 form.onsubmit=async e=>{
  e.preventDefault();if(submit.disabled)return;
  const f=Object.fromEntries(new FormData(form)),signature=draftSignature(form);
  submit.disabled=true;
  try{
   if(await mutate({...f,type:'assign',month:month(),quantity:Number(f.quantity),coefficient:Number(f.coefficient),milestones:[{title:'Sản phẩm cuối',due:f.due,weight:100}]})){
    if(mayClearSaved(form,signature,true)){clearFormDraft(form);summary();location.hash='tasks'}show('Đã giao nhiệm vụ cho '+f.owner+'.');
   }
  }finally{submit.disabled=false}
 };
}
