function listNumbers7(q){
  return q.configs.map(c=>'<div class="nums7"><span>'+e(c.label)+'</span><small>'+e(c.axes.join(' × '))+'</small><b>'+(c.approx?'≈ ':'')+e(c.mm.join(' × '))+' mm</b>'+(c.unit==='mm'?'':'<small>Gốc · '+e(c.raw.join(' × '))+' '+e(c.unit)+'</small>')+'</div>').join('');
}
function extraNote7(id){
  const x=DB.notes7[id];
  return x?'<div class="brief5"><b>V7 · Phân biệt phiên bản</b><p>'+e(x.note)+'</p>'+out(x.url,'Tài liệu đối chiếu ↗')+'</div>':'';
}
function researchNote7(r){
  const q=r.research7;
  if(!q)return extraNote7(r.id);
  const hold=q.status==='review';
  return '<div class="brief5 '+(hold?'flag5':'')+'"><b>V7 · '+(hold?'Chờ đối chiếu':'Đã nhập số đo')+'</b><p>'+e(q.note)+'</p>'+
    (hold?'<p class="caution">'+e(q.reason)+' Các số đo dưới đây chỉ để tham khảo.</p>':'')+
    '<details><summary>Số liệu gốc và quy đổi ('+q.configs.length+')</summary>'+listNumbers7(q)+'</details><p>'+e(q.sourceType)+' · '+out(q.url,e(q.domain)+' ↗')+(q.extra?' · '+out(q.extra,'Nguồn thứ hai ↗'):'')+'</p></div>';
}
