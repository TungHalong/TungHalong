import {mountAssignment} from './assign.mjs';
import {readRegistration,columns} from './registration.mjs';
import {templateURL} from './registration-template.mjs';
const el=(tag,value)=>{const n=document.createElement(tag);if(value!=null)n.textContent=value;return n};
const moduleNames={board:'CQ00 · Tổng quan',bank:'DMNV00 · Ngân hàng nhiệm vụ',seats:'Theo chức danh',assign:'Giao nhiệm vụ',register:'Tự đăng ký',tasks:'Sổ nhiệm vụ',kpi:'Phân tích KPI',forms:'Biểu mẫu',policy:'Quản trị',history:'Chốt kỳ và nhật ký'};
const nav=el('nav');nav.className='module-nav';nav.setAttribute('aria-label','Phân hệ');
export function navigate(key){
 if(key.startsWith('seats/'))key='seats';
 if(!moduleNames[key])key='board';
 for(const panel of document.querySelectorAll('[data-panel]'))panel.hidden=panel.dataset.panel!==key;
 for(const button of nav.querySelectorAll('button[data-key]'))button.setAttribute('aria-pressed',String(button.dataset.key===key));
}
export function setupBoard({month,mutate,show}){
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
 const message=document.getElementById('message');nav.after(message);
 for(const [key,label] of Object.entries(moduleNames)){
  const b=el('button',label);b.dataset.key=key;b.onclick=()=>{location.hash=key;navigate(key)};nav.append(b);
 }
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
  location.hash='register';navigate('register');document.querySelector('#register [name=title]').focus();
 });
 shortcut('Chọn việc gợi ý',()=>{
  const picker=document.getElementById('ribbonSuggestions');picker.hidden=!picker.hidden;
  if(!picker.hidden)picker.querySelector('select')?.focus();
 });
 shortcut('Nhập Word',()=>{location.hash='register';navigate('register');document.querySelector('.word-upload input[type=file]').focus()});
 shortcut('Xem KPI',()=>{location.hash='kpi';navigate('kpi')});
 const picker=el('div');picker.id='ribbonSuggestions';picker.hidden=true;picker.className='ribbon-picker';
 main.insertBefore(ribbon,period);ribbon.after(picker);
 addEventListener('hashchange',()=>navigate(location.hash.slice(1)));
 navigate(location.hash.slice(1));
 overview.querySelector('h2').textContent='Tổng quan công việc';
 const charts=el('div');charts.id='boardCharts';overview.append(charts);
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
}
export function drawBoard(state,month,day,report){
 const root=document.getElementById('boardCharts');root.replaceChildren();
 const tasks=state.tasks.filter(t=>t.month===month&&t.created<=day);
 function chart(title,items,maxValue){
  const card=el('article');card.append(el('h3',title));root.append(card);
  if(title==='Nguồn nhiệm vụ'){
   const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
   svg.setAttribute('viewBox','0 0 100 100');svg.setAttribute('aria-hidden','true');svg.classList.add('source-ring');
   const total=items.reduce((sum,item)=>sum+item[1],0);
   let offset=0;
   for(const [index,item] of (total?items:[['',1]]).entries()){
    const part=item[1]/(total||1)*100;
    const ring=document.createElementNS(svg.namespaceURI,'circle');
    for(const [k,v] of Object.entries({cx:50,cy:50,r:38,fill:'none',stroke:total?['#08796f','#bd691e','#526eb3'][index]:'#cdd9d7','stroke-width':12,pathLength:100,'stroke-dasharray':part+' '+(100-part),'stroke-dashoffset':-offset,transform:'rotate(-90 50 50)'}))ring.setAttribute(k,v);
    svg.append(ring);offset+=part;
   }
   const number=document.createElementNS(svg.namespaceURI,'text');number.setAttribute('x','50');number.setAttribute('y','56');number.setAttribute('text-anchor','middle');number.textContent=total;svg.append(number);card.append(svg);
  }
  const max=maxValue??Math.max(1,...items.map(i=>i[1]??0));
  for(const [label,value,unit] of items){
   const line=el('div');line.className='chart-line';line.append(el('span',label),el('strong',value==null?'—':value+(unit??'')));
   const meter=el('meter');meter.min=0;meter.max=max;meter.value=value??0;meter.setAttribute('aria-label',label);
   line.append(meter);card.append(line);
  }
 }
 chart('Trạng thái nhiệm vụ',Object.entries({draft:'Chờ duyệt',active:'Đang thực hiện',submitted:'Chờ nghiệm thu',rework:'Đang bổ sung',accepted:'Đã nghiệm thu',canceled:'Đã hủy'}).map(([key,label])=>[label,tasks.filter(t=>t.stage===key).length]));
 chart('Nguồn nhiệm vụ',Object.entries({planned:'Kế hoạch',extra:'Phát sinh',carry:'Chuyển tiếp'}).map(([key,label])=>[label,tasks.filter(t=>t.kind===key).length]));
 chart('Tiến độ theo khối lượng',[['Kế hoạch đến hôm nay',report.planPct,'%'],['Thực hiện',report.actualPct,'%'],['Nghiệm thu đúng hạn',report.onTimePct,'%']],100);
}
