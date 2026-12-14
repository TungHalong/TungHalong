async function audit(){
 const tests=[],ok=t=>tests.push(t)
 const click=id=>dispatch({},id)
 for(const [name,n] of Object.entries({browse7:162,hold7:43,gap7:351})){
  click(name);assert.equal(rs.length,n);assert.equal($(name)['aria-pressed'],true);click(name);assert.equal(rs.length,1000)
 }
 ok('Lọc riêng 162 hồ sơ đã nhập, 43 hồ sơ chờ và 351 hồ sơ còn thiếu')
 const batch=all.filter(r=>r.research7)
 assert.equal(batch.length,205)
 for(const r of batch){
  const x=r.research7
  assert.equal(x.id,r.id)
  if(x.status==='recorded'){
   assert.equal(r.fields7.length,x.configs.length)
   for(const [i,f] of r.fields7.entries()){
    const z=x.configs[i]
    assert.equal(r.sources[r.refmap[f]-1],x.url)
    assert.deepEqual(r.measures[i].values,z.mm)
    assert.equal(!!r.measures[i].frame,z.mm.length===3)
   }
  }else{
   assert(!r.measures&&!r.fields7&&x.reason)
  }
 }
 ok('Khớp nguồn, số đo và khung theo cấu hình, loại riêng bản chờ')
 click('ledger7')
 assert.equal(($('rows7').innerHTML.match(/data-read7=/g)||[]).length,205)
 assert($('count7').textContent.includes('330 cấu hình'))
 assert(!$('rows7').innerHTML.includes('undefined'))
 $('save7').onclick()
 assert.equal((await written.text()).trim().split('\r\n').length,331)
 ok('Mở và tải sổ nguồn 205 hồ sơ, 330 cấu hình')
 $('state7').value='review';$('state7').onchange()
 assert.equal(($('rows7').innerHTML.match(/data-read7=/g)||[]).length,43)
 $('save7').onclick()
 assert.equal((await written.text()).trim().split('\r\n').length,60)
 assert.equal(downloaded,'Atlas_V7_43_nguon_so_do.csv')
 $('group7').value='USV';$('group7').onchange()
 assert($('count7').textContent.startsWith('3 hồ sơ'))
 ok('Kết hợp trạng thái, nhóm thiết bị và xuất riêng 59 cấu hình chờ')
 $('term7').value='khong_ton_tai_000';$('term7').oninput();assert($('save7').disabled)
 const r=batch.find(r=>r.d==='USV'&&r.research7.status==='review')
 $('term7').value=r.id.toLowerCase();$('term7').oninput()
 assert($('count7').textContent.startsWith('1 hồ sơ'))
 dispatch({read7:r.id});assert(D.innerHTML.includes('V7 · Chờ đối chiếu'));assert(D.innerHTML.includes(e(r.research7.reason)))
 assert(!D.innerHTML.includes('data-lab="'+r.id+'"'))
 dispatch({back7:'1'});assert.equal($('term7').value,r.id.toLowerCase())
 assert($('count7').textContent.startsWith('1 hồ sơ'));D.close()
 ok('Giữ bộ lọc khi trở lại sổ và khóa xuất lúc không có kết quả')
 for(const r of batch){
  const block=researchNote7(r)
  assert(block.includes(e(r.research7.url)))
  assert(!block.includes('undefined'))
  for(const c of r.research7.configs)assert(block.includes(c.mm.join(' × ')+' mm'))
 }
 const record=batch.find(r=>r.research7.status==='recorded')
 details(record.id)
 assert(D.innerHTML.includes('V7 · Đã nhập số đo'))
 assert(D.innerHTML.includes('class="fieldMark">V7'))
 D.close()
 ok('Ghi chú, quy đổi và liên kết của 205 hồ sơ')
 click('verify6');assert.equal((D.innerHTML.match(/V7 · Phân biệt phiên bản/g)||[]).length,8);D.close()
 for(const id of Object.keys(DB.notes7).filter(id=>byId.has(id))){
  details(id);assert(D.innerHTML.includes(e(DB.notes7[id].note)));D.close()
 }
 ok('Ghi chú có nguồn cho 8 đề xuất và 3 hồ sơ đã có')
 reset();click('hold7');click('csv6')
 const text=await written.text()
 assert.equal(text.trim().split('\r\n').length,44)
 for(const r of rs)assert(text.includes(r.research7.url))
 reset();$('q').value=record.research7.domain;run();assert(rs.find(r=>r.id===record.id))
 ok('Xuất danh mục chờ và tìm theo miền nguồn')
 console.log(JSON.stringify({pack:PACK,mode:'DOM giả lập',passed:tests.length,tests},null,2))
}
eval(script+'\n('+audit.toString()+')()').catch(e=>{console.error(e.stack);process.exitCode=1})
