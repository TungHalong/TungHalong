import {createCalendarUI} from './calendar-ui.mjs';
import {mountAssignment} from './assign.mjs';
import {readRegistration,columns} from './registration.mjs';
import {templateURL} from './registration-template.mjs';
const el=(tag,value)=>{const n=document.createElement(tag);if(value!=null)n.textContent=value;return n};
const moduleNames={board:'CQ00 · Tổng quan',bank:'DMNV00 · Ngân hàng nhiệm vụ',seats:'Theo chức danh',assign:'Giao nhiệm vụ',register:'Tự đăng ký',tasks:'Sổ nhiệm vụ',kpi:'Phân tích KPI',forms:'Biểu mẫu',policy:'Quản trị',history:'Chốt kỳ và nhật ký'};
let calendarUI=null,more=null,periodTools=null,periodSummary=null;
const nav=el('nav');nav.className='module-nav';nav.setAttribute('aria-label','Phân hệ');
export function navigate(key){
 if(key.startsWith('seats/'))key='seats';
 if(!moduleNames[key])key='board';
 for(const panel of document.querySelectorAll('[data-panel]'))panel.hidden=panel.dataset.panel!==key;
 for(const button of nav.querySelectorAll('button[data-key]'))button.setAttribute('aria-pressed',String(button.dataset.key===key));
 if(more&& !['board','register','assign','tasks'].includes(key))more.open=true;
 if(more&&key==='board')more.open=false;
 if(periodTools)periodTools.open=key!=='board';
}
export function setupBoard({month,mutate,show,openTask}){
 const main=document.querySelector('main'),sections=[...main.querySelectorAll(':scope > section')];
 const panelKeys=['board','policy','kpi','register','tasks','forms','forms','forms','history','history'];
 sections.forEach((s,i)=>s.dataset.panel=panelKeys[i]);
 const bankPanel=el('section');bankPanel.id='bankPanel';bankPanel.dataset.panel='bank';main.append(bankPanel);
 mountAssignment(main,mutate,month,show);
 const seatPanel=el('section');seatPanel.id='seatPanel';seatPanel.dataset.panel='seats';main.append(seatPanel);
 const ownerList=el('datalist');ownerList.id='seatOwners';main.append(ownerList);
 for(const f of ['register','action'])document.getElementById(f).elements.owner.setAttribute('list','seatOwners');
 const overview=sections[0],period=document.getElementById('month').closest('.fields')??document.getElementById('month').parentElement.parentElement;
 main.insertBefore(nav,overview);nav.before(period);
 periodTools=el('details');periodTools.className='period-tools';periodSummary=el('summary','Kỳ nhập liệu và xuất dữ liệu');period.before(periodTools);periodTools.append(periodSummary,period);
 const message=document.getElementById('message');nav.after(message);
 const primary=['board','register','assign','tasks'];
 for(const key of primary){const b=el('button',({board:'Dashboard',register:'Đăng ký',assign:'Giao việc',tasks:'Sổ nhiệm vụ'})[key]);b.dataset.key=key;b.onclick=()=>{location.hash=key;navigate(key)};nav.append(b)}
 more=el('details');more.className='more-nav';more.append(el('summary','Chức năng khác'));nav.append(more);
 for(const [key,label] of Object.entries(moduleNames)){if(primary.includes(key))continue;const b=el('button',label);b.dataset.key=key;b.onclick=()=>{location.hash=key;navigate(key)};more.append(b)}
 const sidebar=el('aside');sidebar.className='workspace-side';main.before(sidebar);
 sidebar.append(el('h2','Phân hệ'),nav);
 const tree=el('div');tree.id='seatTree';
 nav.querySelector('[data-key=seats]').after(tree);
 const shell=el('div');shell.className='workspace-shell';sidebar.before(shell);shell.append(sidebar,main);
 const ribbon=el('div');ribbon.className='task-ribbon';ribbon.setAttribute('role','toolbar');ribbon.setAttribute('aria-label','Thao tác nhanh');
 function shortcut(title,action){const b=el('button',title);b.type='button';b.onclick=action;ribbon.append(b)}
 shortcut('Giao nhiệm vụ',()=>{location.hash='assign';navigate('assign');document.querySelector('#assignForm [name=issuer]').focus()});
 shortcut('Tự đăng ký',()=>{
  const current=location.hash.startsWith('#seats/')?document.querySelector('.seat-detail button'):null;
  if(current?.dataset.registerSeat){current.click();return}
  location.hash='register';navigate('register');document.getElementById('register').dispatchEvent(new Event('registration:manual'));document.querySelector('#register [name=title]').focus();
 });
 shortcut('Chọn việc gợi ý',()=>{
  const picker=document.getElementById('ribbonSuggestions');picker.hidden=!picker.hidden;
  if(!picker.hidden)picker.querySelector('select')?.focus();
 });
 const picker=el('div');picker.id='ribbonSuggestions';picker.hidden=true;picker.className='ribbon-picker';
 main.insertBefore(ribbon,periodTools);ribbon.after(picker);
 addEventListener('hashchange',()=>navigate(location.hash.slice(1)));
 navigate(location.hash.slice(1));
 overview.querySelector('h2').textContent='Tổng quan công việc';
 const charts=el('div');charts.id='boardCharts';overview.classList.add('board-shell');document.getElementById('stats').hidden=true;overview.append(charts);calendarUI=createCalendarUI(charts,{openTask,openRegistration:(route,scope)=>{
  if(month()!==scope.month){show('Kỳ nhập đã đổi; kiểm tra lại.');return}
  location.hash='register';navigate('register');document.getElementById('register').dispatchEvent(new CustomEvent('registration:open',{detail:{route,role:scope.role}}));
 }});
 const form=document.getElementById('register'),panel=el('section');
 form.before(panel);panel.className='word-upload';panel.append(el('h3','Đăng ký theo mẫu Word'));
 const link=el('a','Tải mẫu DOCX');link.href=templateURL;link.download='Mau_dang_ky_nhiem_vu.docx';
 const file=el('input');file.type='file';file.accept='.docx';file.setAttribute('aria-label','Chọn mẫu đăng ký DOCX');
 const consent=el('input');consent.type='checkbox';const label=el('label');label.append(consent,' Tệp chứa dữ liệu giả lập');
 const preview=el('div'),scan=el('button','Đọc và đối chiếu'),save=el('button','Ghi các dòng thành nhiệm vụ nháp');save.disabled=true;
 panel.append(link,file,label,scan,preview,save);
 let rows=[],periodRead='',generation=0;
 function clear(){generation++;rows=[];save.disabled=true;preview.replaceChildren()}
 file.onchange=clear;consent.onchange=clear;document.getElementById('month').addEventListener('change',clear);
 scan.onclick=async()=>{
  clear();const request=generation;
  try{
   const f=file.files[0];if(!consent.checked||!f||f.size>2*1024*1024)throw Error('Chọn DOCX giả lập tối đa 2 MiB và xác nhận.');
   let text='';const bytes=new Uint8Array(await f.arrayBuffer());for(let i=0;i<bytes.length;i+=8192)text+=String.fromCharCode(...bytes.subarray(i,i+8192));
   const response=await fetch('/api/template/scan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({kind:'docx',synthetic:true,data:btoa(text)})});
   const report=await response.json();if(request!==generation)return;if(!response.ok)throw Error(report.error);
   rows=readRegistration(report);periodRead=month();
   const table=el('table');const add=(tag,values)=>{const tr=el('tr');for(const v of values)tr.append(el(tag,v));table.append(tr)};
   add('th',columns);for(const r of rows)add('td',[r.title,r.owner,r.source,r.output,r.quantity,r.coefficient,r.due]);
   preview.append(el('p',rows.length+' nhiệm vụ · Kỳ '+periodRead),table);save.disabled=false;
  }catch(e){show(e.message)}
 };
 save.onclick=async()=>{if(!rows.length||!consent.checked||month()!==periodRead)return;save.disabled=true;
  if(await mutate({type:'register_batch',month:periodRead,rows})){clear();show('Đã lưu nhiệm vụ nháp. Mở Sổ nhiệm vụ để duyệt.')}else save.disabled=false;
 };
 return {hasUnsaved:()=>rows.length>0,discardDraft:clear};
}
export function drawBoard(state,month,day,report){
 if(periodSummary)periodSummary.textContent='Kỳ nhập liệu '+month+' · Tải lại / xuất dữ liệu';
 if(calendarUI)calendarUI.draw(state,month,day);
}
