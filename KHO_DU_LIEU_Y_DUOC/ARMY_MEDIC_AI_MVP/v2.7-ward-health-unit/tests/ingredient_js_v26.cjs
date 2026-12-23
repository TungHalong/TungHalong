const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const src=fs.readFileSync(path.join(__dirname,'../app.js'),'utf8');
const ctx=vm.createContext({URL,crypto:require('node:crypto').webcrypto});vm.runInContext(src.slice(0,src.indexOf("async function render(id,q=''){")),ctx);
assert.equal(vm.runInContext("modules.length",ctx),39);
assert.equal(vm.runInContext("modules.find(m=>m[0]==='PH37')[0]",ctx),'PH37');
ctx.j={total:1,rows:[{registration_id:'000123456789',trade_name:'<img src=x onerror=x>',composition:'<script>alert(1)</script>',parts:[{name_literal:'<b>X</b>',strength_literal:'500 mg'}],method:'MANUAL_REVIEW',source_url:'javascript:alert(1)',clinical_status:'NOT_VERIFIED'}]};
let h=vm.runInContext('ingredientRows26(j)',ctx);assert.match(h,/000123456789/);assert.match(h,/&lt;img/);assert.match(h,/&lt;script/);assert.match(h,/&lt;b&gt;/);assert.doesNotMatch(h,/<script>|<img|<b>X<\/b>|href="javascript:/);assert.match(h,/NOT_VERIFIED/);
for(const name of ["'ingredient_page_v26'","'national_page_v26'","seq!==serial","clinical_status","Mở kho DAV toàn quốc PH23","CameraV26.stop()"])assert.ok(src.includes(name),name);
console.log('PASS PH37 module, evidence IDs as text, escaped ingredient fields, route/pagination/camera teardown bindings (VM/static)');
