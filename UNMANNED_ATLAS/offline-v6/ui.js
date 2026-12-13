// Runs inside the catalogue's classic script after the embedded modules.
const pack=DB.study6;
const candidates=reconcile(DB.candidates6,all);
const source=(id)=>DB.references6.find(x=>x.id===id);
const info6=stageEducationalReferences(JSON.stringify(DB.extra6),DB.allow6);
if(info6.errors.length)throw Error('Invalid reference list');
const levels={mesh:'Có mô hình riêng',box:'Chỉ có khung 3D',partial:'Có 1–2 chiều',missing:'Chưa có số đo'};
const mark={exact:'Khớp tên',family:'Nhiều phiên bản',combined:'Tên hệ thống',unmatched:'Chưa thấy tên',ambiguous:'Trùng tên'};
const choice={pending:'Chưa ghi ý kiến',check:'Cần kiểm tra',hold:'Giữ riêng',match:'Đã đối chiếu'};
const ids=candidates.map(c=>c.candidate_id),localKey='atlas-v6-local-review';
let review=Object.create(null), stored=true;
try{if(localStorage.getItem(localKey))review=readReview(localStorage.getItem(localKey),ids)}catch{stored=false}
const snapshot=()=>JSON.stringify({schema:'atlas-review/1',rows:Object.values(review)},null,2);
function save(){
  try{localStorage.setItem(localKey,snapshot());stored=true}catch{stored=false}
  if($('revStatus'))$('revStatus').textContent=stored?'Đã lưu ý kiến trên trình duyệt này.':'Chỉ giữ tạm trong phiên. Hãy tải bản sao trước khi đóng.';
}
function download(name,body,mime='text/csv;charset=utf-8'){
  const a=document.createElement('a'),uri=URL.createObjectURL(new Blob([body],{type:mime}));
  a.href=uri;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(uri),1000);
}
function pick(key){
  $('quality').value=$('quality').value===key?'':key;
  run();
}
const cards=$('break6');
const basic=Object.entries(levels);
cards.innerHTML=basic.map(([k,l])=>'<button data-level="'+k+'" aria-pressed="false"><span>'+l+'</span><strong></strong></button>').join('');
// Counts depend on search, domain and type. The last filter chooses one group.
window.refreshAtlas6=()=>{
  const words=$('q').value.split(/\s+/).map(fold).filter(Boolean);
  const code=$('q').value.trim().toUpperCase();
  const pool=all.filter((r,i)=>(!domain||domain===r.d)&&(!$('kind').value||r.t===$('kind').value)&&(!byId.has(code)||r.id===code)&&words.every(w=>indices[i].includes(w)));
  for(const b of cards.children){
    b.querySelector('strong').textContent=fmt(pool.filter(x=>geometryLevel(x)===b.dataset.level).length);
    b.setAttribute('aria-pressed',$('quality').value==='six'+b.dataset.level);
  }
  $('csv6').disabled=rs.length===0;
  $('new6').setAttribute('aria-pressed',$('quality').value==='sixNew');
};
for(const [k,l] of basic)filters['six'+k]=[l,r=>geometryLevel(r)===k];
filters.sixNew=['V6 · Bổ sung kích thước',r=>!!r.update6];
filters.sixModel=['V6 · Mô hình Neobotix',r=>r.structure?.lic==='neo'];
filters.sixReview=['V6 · Đã tìm thấy tên hoặc dòng thiết bị',r=>candidates.some(c=>c.records.includes(r.id))];
document.addEventListener('click',ev=>{
  const b=ev.target.closest('button');
  if(!b||b.disabled)return;
  const p=b.dataset;
  if(p.level)pick('six'+p.level);
  if(b.id==='new6')pick('sixNew');
  if(b.id==='neo6'){reset();$('quality').value='sixModel';run();$('break6').scrollIntoView({block:'nearest'})}
  if(b.id==='csv6'){
    let rows=[['Mã','Tên','Nhóm','Hãng','Trạng thái hình học','Số trường','Cấu hình và số đo (mm)','Nguồn số đo','Liên kết mô hình','Lưu ý V6']];
    for(const r of rs){
      const ms=r.measures||[];
      rows.push([r.id,r.name,r.d,r.maker,levels[geometryLevel(r)],Object.keys(r.s).length,
        ms.map(m=>m.label+' · '+m.values.join(' × ')).join(' | '),
        [...new Set(ms.flatMap(m=>m.f.map(f=>r.sources[r.refmap[f]-1])))].join(' | '),r.structure?.source,r.update6?.note])
    }
    download('Atlas_V6_'+rs.length+'_ho_so.csv',csvText(rows));
  }
  if(b.id==='verify6')openReview();
  if(b.id==='learn6'||p.goLesson!==undefined)learn(Number(p.goLesson||0));
  if(p.take6)quiz(p.take6);
  if(p.toReview)openReview(p.toReview);
  if(p.inspect6){
    details(p.inspect6);
    D.querySelector('.dhead .line').insertAdjacentHTML('afterbegin','<button class="ghost" data-to-review="'+p.from+'">Rà soát</button>');
  }
  if(p.link6)lab(p.link6);
  if(p.read6)list6();
});
function openReview(anchor=''){
  stop();current=null;
  const rows=candidates.map(c=>{
    const id=c.candidate_id, saved=review[id]||{};
    return '<article class="review6" id="'+id+'" data-match="'+c.result+'"><div><small>'+id+' · '+e(c.category)+'</small><h3>'+e(c.name)+'</h3><p>'+e(c.application)+'</p>'+
      c.source_ids.map(ref=>out(source(ref).url,e(source(ref).publisher)+' ↗')).join(' · ')+
      '</div><div><b>'+mark[c.result]+'</b>'+c.records.map(k=>'<button class="link6" data-inspect6="'+k+'" data-from="'+id+'">'+k+' · '+e(byId.get(k).name)+' ↗</button>').join('')+
      (c.result==='combined'?'<p>Hồ sơ đơn chưa đại diện cho cả hệ thống.</p>':'')+'</div><div><select aria-label="Ý kiến '+id+'">'+Object.entries(choice).map(([k,v])=>'<option value="'+k+'" '+(saved.value===k?'selected':'')+'>'+v+'</option>').join('')+'</select>'+
      '<textarea placeholder="Ghi chú biên tập…" aria-label="Ghi chú '+id+'" maxlength="500" rows="2">'+e(saved.note)+'</textarea></div></article>';
  });
  modal('ATLAS 1000   /   BIÊN TẬP','Đối chiếu '+rows.length+' hồ sơ đề xuất',
    '<section class="space6"><p>Khớp tên theo nhóm và tên hãng chỉ là gợi ý. Ý kiến được lưu riêng, không thay đổi danh mục gốc. Hãy sao lưu nếu cần chuyển máy.</p>'+
    '<div class="line6"><select id="revFilter" aria-label="Lọc kết quả"><option value="">Tất cả đề xuất</option>'+Object.entries(mark).filter(([k])=>candidates.some(c=>c.result===k)).map(([k,v])=>'<option value="'+k+'">'+v+' ('+candidates.filter(c=>c.result===k).length+')</option>').join('')+'</select><button class="ghost" id="reviewCsv">Xuất CSV</button><button class="ghost" id="reviewBackup">Sao lưu JSON</button><button class="ghost" id="reviewRestore">Đọc bản sao</button><input id="loadReview" type="file" accept=".json" hidden></div>'+
    '<p class="fine6" role="status" id="revStatus">'+(stored?'Ý kiến chỉ lưu tại trình duyệt trên máy này.':'Hãy tải bản sao để giữ ý kiến sau phiên.')+'</p><div id="import6"></div><div id="reviewRows">'+rows.join('')+'</div></section>');
  const items=[...D.querySelectorAll('.review6')];
  $('revFilter').value=reviewFilter;
  const change=()=>{reviewFilter=$('revFilter').value;items.forEach(a=>a.hidden=!!reviewFilter&&a.dataset.match!==reviewFilter)};
  $('revFilter').onchange=change;change();
  $('reviewRows').oninput=ev=>{
    const row=ev.target.closest('.review6');
    if(!row)return;
    review[row.id]={id:row.id,value:row.querySelector('select').value,note:row.querySelector('textarea').value};
    save()
  };
  $('reviewBackup').onclick=()=>download('Atlas_V6_y_kien.json',snapshot(),'application/json');
  $('reviewCsv').onclick=()=>download('Atlas_V6_doi_chieu.csv',csvText([['Đề xuất','Tên','Phân loại','Gợi ý theo tên','Mã liên quan','Nguồn','Ý kiến','Ghi chú'],...candidates.filter(c=>!reviewFilter||c.result===reviewFilter).map(c=>[c.candidate_id,c.name,c.category,mark[c.result],c.records.join(' | '),c.source_ids.map(x=>source(x).url).join(' | '),choice[review[c.candidate_id]?.value||'pending'],review[c.candidate_id]?.note])]));
  $('reviewRestore').onclick=()=>$('loadReview').click();
  $('loadReview').onchange=async ev=>{
    let f=ev.target.files[0],host=$('import6');ev.target.value='';if(!f)return;
    try{
      host.replaceChildren();if(f.size>300000)throw Error();
      const staged=readReview(await f.text(),ids);
      if(!host.isConnected)return;
      const n=Object.keys(staged).length;
      if(!n)throw Error();
      host.innerHTML='<div class="brief5 flag5">Đã đọc '+n+' ý kiến. Khi nhập, ý kiến có cùng mã sẽ bị thay thế. <button id="apply6" class="solid">Nhập ý kiến</button> <button id="cancel6" class="ghost">Hủy</button></div>';
      $('apply6').onclick=()=>{Object.assign(review,staged);save();openReview();toast('Đã nhập '+n+' ý kiến')};
      $('cancel6').onclick=()=>host.replaceChildren();
    }catch{host.textContent='Bản sao không hợp lệ hoặc quá lớn. Các ý kiến hiện có vẫn được giữ nguyên.'}
  };
  if(anchor&&$(anchor))$(anchor).scrollIntoView({block:'center'});
}
let reviewFilter='',lastLesson=0;
function learn(i=0){
  stop();current=null;lastLesson=i;
  const lesson=pack.lessons[i];
  const refs=lesson.source_ids.map(s=>pack.sources.find(x=>x.id===s));
  modal('HỌC LIỆU THAM KHẢO   /   CHỜ DUYỆT','Khoa học và kỹ năng đọc nguồn',
    '<section class="space6 learn6"><div class="tabs6">'+pack.lessons.map((x,j)=>'<button aria-pressed="'+(i===j)+'" data-go-lesson="'+j+'">0'+(j+1)+' &nbsp; '+e(x.title)+'</button>').join('')+
    '<button class="solid" data-take6="all">Tự kiểm tra 12 câu</button></div><div><h2>'+e(lesson.title)+'</h2><p class="brief5">'+lesson.objectives.map(e).join(' · ')+'</p>'+
    lesson.paragraphs.map(p=>'<p>'+e(p.replaceAll('; ','. ').replace(/\. ([a-zà-ỹ])/g,(s,c)=>'. '+c.toUpperCase()))+'</p>').join('')+
    '<div class="line6"><button class="solid" data-take6="'+lesson.id+'">Luyện 3 câu bài này</button><button class="ghost" data-go-lesson="'+((i+1)%pack.lessons.length)+'">Bài tiếp theo →</button></div>'+
    '<h3>Đọc thêm</h3>'+refs.map(s=>'<p>'+out(s.url,e(s.publisher+' · '+s.title)+' ↗')+'</p>').join('')+
    '<details><summary>Thư mục tham khảo · '+info6.accepted.length+' liên kết</summary>'+info6.accepted.map(s=>'<p>'+out(s.url,e(s.title)+' ↗')+'</p>').join('')+'</details><small>Liên kết ngoài cần Internet. Nội dung này tách riêng với ngân hàng câu hỏi chính.</small></div></section>');
}
function quiz(mode,custom=null){
  const q=custom||pack.questions.filter(x=>mode==='all'||mode===x.lesson_id),answers=Object.create(null);
  let n=0;
  function ask(){
    const x=q[n];
    modal('TỰ KIỂM TRA   /   CÂU '+(n+1)+' TRÊN '+q.length,'Khoa học và kỹ năng đọc nguồn',
      '<section class="space6 ask6"><progress max="'+q.length+'" value="'+(n+1)+'"></progress><h3>'+e(x.prompt)+'</h3>'+
      x.choices.map((a,j)=>'<button class="answer6" aria-pressed="'+(answers[x.id]===j)+'" data-answer6="'+j+'">'+String.fromCharCode(65+j)+' &nbsp; '+e(a)+'</button>').join('')+
      '<div class="line6"><button id="back6" class="ghost" '+(!n?'disabled':'')+'>← Câu trước</button><button id="next6" class="solid" '+(Object.hasOwn(answers,x.id)?'':'disabled')+'>'+(n===q.length-1?'Chấm bài':'Câu tiếp →')+'</button></div></section>');
    D.querySelectorAll('.answer6').forEach(b=>b.onclick=()=>{answers[x.id]=Number(b.dataset.answer6);D.querySelectorAll('.answer6').forEach(k=>k.setAttribute('aria-pressed',k===b));$('next6').disabled=false});
    $('back6').onclick=()=>{if(n){n--;ask()}};
    $('next6').onclick=()=>{if(!Object.hasOwn(answers,x.id))return;if(++n<q.length)ask();else finish()};
  }
  function finish(){
    const g=gradeStudyPack({questions:q},answers);
    const errors=q.filter((x,i)=>!g.items[i].correct);
    modal('KẾT QUẢ TỰ KIỂM TRA','Đúng '+g.correct+' / '+g.total+' câu · '+fmt(g.percent)+'%',
      '<section class="space6"><div class="line6"><button class="ghost" data-go-lesson="'+lastLesson+'">Về bài học</button>'+
      (errors.length?'<button class="solid" id="retry6">Ôn '+errors.length+' câu sai</button>':'')+'<button class="ghost" id="score6">Xuất kết quả</button></div>'+
      g.items.map((item,i)=>{const s=pack.sources.find(x=>x.id===item.source_id),x=q[i];return '<div class="brief5 '+(item.correct?'':'flag5')+'"><b>'+(item.correct?'Đúng':'Chưa đúng')+' · '+e(x.prompt)+'</b><p>Bạn chọn '+e(x.choices[answers[x.id]])+'. '+(item.correct?'':'Đáp án đúng là '+e(x.choices[x.key])+'. ')+'</p><p>'+e(item.explanation)+'</p>'+out(s.url,e(s.publisher+' · '+s.title)+' ↗')+'</div>'}).join('')+'</section>');
    if(errors.length)$('retry6').onclick=()=>quiz(mode,errors);
    $('score6').onclick=()=>download('Atlas_V6_tu_kiem_tra.csv',csvText([['Mã','Câu hỏi','Lựa chọn','Đáp án','Kết quả','Giải thích','Nguồn'],...q.map((x,i)=>[x.id,x.prompt,x.choices[answers[x.id]],x.choices[x.key],g.items[i].correct?'Đúng':'Sai',x.explanation,pack.sources.find(s=>s.id===x.source_id).url])]));
  }
  ask()
}
function list6(){
  stop();current=null;
  const items=all.filter(r=>r.update6);
  modal('NGUỒN KÍCH THƯỚC   /   V6','Số đo bổ sung cho '+items.length+' thiết bị',
   '<div class="space6"><p>Phân biệt số đo công bố, khung bao và mô hình mô phỏng. Bấm tên thiết bị để xem cấu hình.</p>'+
   items.map(r=>'<article class="review6"><div><small>'+e(r.id)+'</small><button class="link6" data-link6="'+r.id+'">'+e(r.name)+' ↗</button>'+out(r.update6.url,'Tài liệu hãng ↗')+'</div><div>'+r.update6.configs.map(x=>'<p>'+e(x.label)+'<br><b>'+e(triple(x.mm))+'</b></p>').join('')+'</div><p>'+e(r.update6.note)+'</p></article>').join('')+'</div>');
}
