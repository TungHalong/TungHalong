// Research ledger. Pending entries are visible for review but never rendered as confirmed dimensions.
filters.seven=['V7 · Đã nhập số đo',r=>r.research7?.status==='recorded'];
filters.hold7=['V7 · Chờ đối chiếu',r=>r.research7?.status==='review'];
filters.gap7=['Còn thiếu nguồn số đo',r=>!r.measures&&!r.research7];
const keys7={browse7:'seven',hold7:'hold7',gap7:'gap7'};
const previousRefresh7=window.refreshAtlas6;
window.refreshAtlas6=()=>{
  previousRefresh7();
  for(const [id,k] of Object.entries(keys7))$(id).setAttribute('aria-pressed',$('quality').value===k);
};
document.addEventListener('click',event=>{
  const b=event.target.closest('button');
  if(!b||b.disabled)return;
  if(Object.hasOwn(keys7,b.id))pick(keys7[b.id]);
  if(b.id==='ledger7'||b.dataset.back7)openLedger7();
  if(b.dataset.read7){
    details(b.dataset.read7);
    D.querySelector('.dhead .line')?.insertAdjacentHTML?.('afterbegin','<button class="ghost" data-back7="1">‹ Sổ nguồn</button>');
  }
});
const ledger7={term:'',state:'',group:''};
function openLedger7(){
  stop();current=null;
  const batch=all.filter(r=>r.research7);
  modal('ATLAS 1000  /  14.12.2026','Sổ nguồn V7',
    '<div class="space6 ledger7"><p><b>205 hồ sơ</b> có số liệu tham khảo từ 5 nhóm. Các bản chờ đối chiếu được lưu riêng. Bấm tên thiết bị để xem hồ sơ, bấm tên nguồn để mở tài liệu trực tuyến.</p>'+
    '<div class="bar7"><input id="term7" aria-label="Tìm trong sổ nguồn" placeholder="Tên, hãng, mã, nguồn…"><select id="state7" aria-label="Tình trạng"><option value="">Tất cả trạng thái</option><option value="recorded">Đã nhập</option><option value="review">Chờ đối chiếu</option></select>'+
    '<select id="group7" aria-label="Nhóm thiết bị"><option value="">Tất cả nhóm</option>'+[...new Set(batch.map(r=>r.d))].sort().map(t=>'<option>'+e(t)+'</option>').join('')+'</select>'+
    '<button id="save7" class="solid">Xuất CSV</button></div><p aria-live="polite" id="count7"></p><div id="rows7"></div></div>');
  $('term7').value=ledger7.term;$('group7').value=ledger7.group;$('state7').value=ledger7.state;
  let shown=[];
  function display(){
    ledger7.term=$('term7').value;ledger7.group=$('group7').value;ledger7.state=$('state7').value;
    const words=fold(ledger7.term).split(/\s+/).filter(Boolean);
    shown=batch.filter(r=>{
      const q=r.research7;
      return (!ledger7.state||q.status===ledger7.state)&&(!ledger7.group||ledger7.group===r.d)
        && words.every(w=>fold([r.name,r.id,r.maker,q.url,q.extra,q.reason,q.note,q.sourceType,...q.configs.map(c=>c.label)].join(' ')).includes(w));
    });
    $('save7').disabled=!shown.length;
    $('count7').textContent=shown.length+' hồ sơ  ·  '+shown.reduce((n,r)=>n+r.research7.configs.length,0)+' cấu hình';
    $('rows7').innerHTML=shown.map(r=>{
      const q=r.research7;
      return '<article class="row7"><div><small>'+e(r.id)+' · '+e(r.d)+'</small><button class="link6" data-read7="'+e(r.id)+'">'+e(r.name)+' ↗</button><span class="flag '+(q.status==='review'?'warn':'ok')+'">'+(q.status==='review'?'Chờ đối chiếu':'Đã nhập')+'</span><p>'+e(q.sourceType)+'</p>'+
        out(q.url,e(q.domain)+' ↗')+(q.extra?'<p>'+out(q.extra,'Nguồn thứ hai ↗')+'</p>':'')+'</div>'+
        '<div>'+listNumbers7(q)+'</div><div><p>'+e(q.note)+'</p>'+(q.reason?'<p class="caution">'+e(q.reason)+'</p>':'')+'</div></article>';
    }).join('')||'<p>Không tìm thấy hồ sơ phù hợp. Hãy đổi từ khóa hoặc nhóm thiết bị.</p>';
  }
  $('term7').oninput=display;$('state7').onchange=display;$('group7').onchange=display;
  $('save7').onclick=()=>{
    const lines=[['Mã','Thiết bị','Nhóm','Trạng thái','Cấu hình','Thứ tự trục','Giá trị gốc','Đơn vị','Quy đổi mm','Xấp xỉ','Loại nguồn','Nguồn','Nguồn bổ sung','Ngày tra cứu','Ghi chú','Lý do chờ']];
    for(const r of shown){
      const q=r.research7;
      for(const c of q.configs)lines.push([r.id,r.name,r.d,q.status==='recorded'?'Đã nhập':'Chờ đối chiếu',c.label,c.axes.join(' × '),c.raw.join(' × '),c.unit,c.mm.join(' × '),c.approx?'Có':'',q.sourceType,q.url,q.extra,q.checked,q.note,q.reason]);
    }
    download('Atlas_V7_'+shown.length+'_nguon_so_do.csv',csvText(lines));
  };
  display();
}
