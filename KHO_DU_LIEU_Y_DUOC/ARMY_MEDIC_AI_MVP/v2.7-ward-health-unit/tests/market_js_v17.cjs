const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm'), path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../app.js'),'utf8');
const p=source.indexOf("async function render(id,q=''){");assert.ok(p>0);
const ctx=vm.createContext({URL});vm.runInContext(source.slice(0,p),ctx);
function run(code){return vm.runInContext(code,ctx)}
assert.equal(run("modules.length"),39);assert.ok(run("modules.some(x=>x[0]==='PH22')"));console.log('39 modules, PH22 registered PASS');
assert.equal(run("sourceLink('javascript:alert(1)','x')"),'');assert.equal(run("sourceLink('https://dav.gov.vn.evil.invalid/x','x')"),'');assert.equal(run("sourceLink('https://bad@dav.gov.vn/x','x')"),'');console.log('Source links reject unsafe destinations PASS');
assert.match(run("sourceLink('https://dav.gov.vn/upload_images/files/abc.pdf','<img>')"),/&lt;img&gt;/);console.log('Source link text escaped PASS');
let sample={stats:{},total:1,offset:0,notice:'<script>',withdrawal_notice:'Không đồng nghĩa thu hồi mọi lô',rows:[{trade_name:'<script>alert(1)</script>',composition:'test',dosage_form:'test',registration_id:'000123456789',previous_registration_id:'VD-1-10',manufacturer:'test',event:'WITHDRAWAL',withdrawal_evidence:[{}],registrant:'test',source_url:'https://dav.gov.vn/x.pdf',source_line_start:1,source_line_end:2}],company_total:1,company_notice:'<b>Không tự ghép</b>',company_rows:[{company:'DHG',trade_name:'Hapacol',link_status:'DIFFERENT_PRESENTATION',source_url:'https://dhgpharma.com.vn/x',note:'test'}]};
ctx.sample=sample;
let h=run("marketRows(sample,true)");assert.match(h,/Có QĐ thu hồi/);assert.match(h,/000123456789/);assert.match(h,/Không đồng nghĩa thu hồi mọi lô/);assert.ok(!h.includes('<script>'));console.log('DAV render warnings, ID as text, HTML escaping PASS');
let c=run("companyRows(sample)");assert.match(c,/Khác quy cách\/dạng/);assert.ok(!c.includes('<b>'));assert.match(c,/Không tự ghép/);console.log('Company observations separate, mismatch warning and HTML escaping PASS');
assert.match(source,/serial!==requestSerial/);assert.match(source,/market_page_v20/);assert.match(source,/marketOpen/);console.log('Pagination race gate and PH05 wiring present (static) PASS');
