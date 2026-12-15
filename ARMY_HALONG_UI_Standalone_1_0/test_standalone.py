from pathlib import Path
from playwright.sync_api import sync_playwright
import json,base64,re,mimetypes,sys
B=Path(__file__).resolve().parent
P=json.loads((B/'module-profiles.json').read_text())['profiles']; assets={p.name:'data:'+mimetypes.guess_type(p.name)[0]+';base64,'+base64.b64encode(p.read_bytes()).decode() for p in (B/'shared/assets').iterdir() if p.is_file()}

def standalone(d,demo=True):
 name='demo.html' if demo else 'index.html'; h=(d/name).read_text(); u=d/'ui';css=(u/'themes.css').read_text()+(u/'ui.css').read_text();css=re.sub(r'url\(assets/([^\)]+)\)',lambda m:'url('+assets[m[1]]+')',css)
 h=re.sub(r'<link rel="stylesheet" href="ui/[^\"]+">','',h);h=h.replace('</head>','<style>'+css+'</style></head>')
 def js(m):
  src=m[1];s=(d/src).read_text()
  if src=='ui/ui.js':
   s=s.replace("const script=document.currentScript, assetBase=new URL('assets/',script&&script.src?script.src:document.baseURI);",'const embeddedAssets='+json.dumps(assets,separators=(',',':'))+';')
   s=s.replace("return new URL(name,assetBase).href;","return embeddedAssets[name]||'';")
  return '<script>'+s.replace('</script','<\\/script')+'</script>'
 h=re.sub(r'<script src="([^\"]+)"></script>',js,h)
 return h

checks=[]; errors=[];requests=[]
def check(name,value):
 if not value:raise AssertionError(name)
 checks.append(name)

with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=browser.new_page(viewport={'width':1440,'height':960});page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:requests.append(r.url) if not r.url.startswith(('data:','about:')) else None)
 def load(pr,demo=True):
  page.set_content(standalone(B/'packages'/pr['id'],demo),wait_until='load');page.wait_for_function('window.appUI && appUI.getSnapshot()');
 # 13 packages, each independent, no module switch.
 for pr in P:
  page.set_viewport_size({'width':1440,'height':960});load(pr)
  check(pr['id']+': fixed profile + 104 themes',page.evaluate('id=>appUI.getState().moduleId===id && ArmyHalongUI.themeCount===104 && document.querySelectorAll("nav button").length===AH_PROFILE.sections.length+4',pr['id']))
  check(pr['id']+': 104 theme changes preserve snapshot',page.evaluate('''()=>{let before=JSON.stringify(appUI.getSnapshot());return AH_STANDALONE_THEMES.every(t=>appUI.setTheme(t.id)&&document.querySelector('#app').dataset.ahTheme===t.id&&JSON.stringify(appUI.getSnapshot())===before)}'''))
  page.evaluate('appUI.setTheme(AH_PROFILE.defaultTheme);appUI.route("workspace")')
  check(pr['id']+': workspace renderer '+pr['pattern'],page.evaluate('''()=>{const selectors={registry:'.ah-detail',ledger:'.ah-detail',board:'.ah-board',calendar:'.ah-calendar',document:'.ah-paper',dashboard:'.ah-donut',portal:'.ah-tiles',editorial:'.ah-editorial'};return !!document.querySelector(selectors[AH_PROFILE.pattern])}'''))
  page.screenshot(path=str(B/'previews'/f'{pr["id"]}.png'),full_page=True)
  for w in (768,390):
   page.set_viewport_size({'width':w,'height':844})
   check(pr['id']+f': no page overflow at {w}px',page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
  check(pr['id']+': navigation section restricts displayed items',page.evaluate('''()=>{appUI.route('section:0');return document.querySelector('.ah-metric strong').textContent==='3'}'''))
  # reset old instance (set_content does not recreate JS global state)
  page.evaluate('appUI.destroy()')
 page.set_viewport_size({'width':1440,'height':960});load(P[1]);page.evaluate('appUI.route("workspace")')
 page.locator('[data-control="query"]').fill('MAU-002');check('registry search',page.locator('tbody tr').count()==1)
 page.locator('[data-select="MAU-002"]').click();check('registry detail',page.locator('.ah-detail h3').inner_text().endswith('Mục mẫu 2'))
 page.locator('[data-action="open"]').click();check('host action callback',page.locator('#demo-action').inner_text().endswith('MAU-002'))
 page.locator('[data-control="filter"]').select_option('done');check('filter zero results',page.locator('tbody tr').count()==0)
 page.evaluate('appUI.route("overview")');check('overview charts',page.locator('.ah-donut').count()==1)
 check('invalid theme rejected',page.evaluate('appUI.setTheme("invalid")===false'))
 check('no cross-module navigation',page.evaluate('appUI.route("nvqs")===false'))
 a=page.evaluate('appUI.getMedia()');page.locator('[data-action="media-next"][data-lane-id="photo"]').click();z=page.evaluate('appUI.getMedia()');check('photo changes independent of banner',a['banner']['index']==z['banner']['index'] and a['photo']['index']!=z['photo']['index'])
 page.locator('[data-action="media-next"][data-lane-id="banner"]').click();z2=page.evaluate('appUI.getMedia()');check('banner changes independent of photo',z['photo']['index']==z2['photo']['index'] and z['banner']['index']!=z2['banner']['index'])
 page.locator('[data-action="media-pause"][data-lane-id="photo"]').click();check('pause photo only',page.evaluate('appUI.getMedia().photo.paused&&!appUI.getMedia().banner.paused'))
 page.locator('[data-action="media-pause"][data-lane-id="photo"]').click();check('clock simulation independent',page.evaluate('''()=>{const a=appUI.getMedia();appUI.tick(a.photo.next+1);let b=appUI.getMedia();return a.photo.index!==b.photo.index&&a.banner.index===b.banner.index}'''))
 page.locator('[data-action="focus"]').click();check('focus hides media',page.locator('.ah-media').is_hidden());page.locator('[data-action="focus"]').click();check('focus restores media',page.locator('.ah-media').is_visible())
 page.evaluate('appUI.route("settings")');page.locator('[data-minutes="photo"]').fill('2');page.locator('[data-unit="photo"]').select_option('hour');page.locator('[data-minutes="banner"]').fill('7');page.locator('[data-unit="banner"]').select_option('minute');page.locator('[data-action="save-media"]').click();check('independent minutes/hour config',page.evaluate('appUI.getMedia().photo.minutes===120&&appUI.getMedia().banner.minutes===7'))
 page.locator('[data-action="reset-prefs"]').click();check('reset media defaults',page.evaluate('appUI.getMedia().photo.minutes===5&&appUI.getMedia().banner.minutes===60'));page.screenshot(path=str(B/'previews/settings.png'),full_page=True)
 page.evaluate('appUI.route("overview")');page.screenshot(path=str(B/'previews/dqtv-overview.png'),full_page=True)
 page.evaluate('appUI.destroy()');check('destroy removes root and timer-owned interface',page.evaluate('document.getElementById("app").childElementCount===0&&!document.getElementById("app").__ahInstance'))
 # Production entrypoints explicitly contain no sample rows and no unapproved banner.
 for pr in P:
  load(pr,False);check(pr['id']+': production entry empty',page.evaluate('appUI.getSnapshot().items.length===0 && document.querySelector("[data-lane=banner]").textContent.includes("Chưa có nội dung đã duyệt")'))
  page.evaluate('appUI.destroy()')
 # Runtime boundary checks against hostile text, invalid rows, stale fetches.
 page.evaluate('''()=>{window.testAdapter={getSnapshot:async()=>({source:'TEST',items:[{id:'x',title:'<img src=x onerror=alert(1)>',section:'Danh mục A',status:'invalid',progress:999,description:'<script>bad</script>'}]})};window.appUI=ArmyHalongUI.mount(document.getElementById('app'),{profile:AH_PROFILE,adapter:testAdapter,storage:false});}''');page.wait_for_function('appUI.getSnapshot()');check('host data escaped and enum/progress normalized',page.evaluate('appUI.getSnapshot().items[0].progress===100&&appUI.getSnapshot().items[0].status==="new"&&!document.querySelector("tbody img")&&document.querySelector("tbody").textContent.includes("<img src=x")'))
 page.evaluate('testAdapter.getSnapshot=async()=>({items:[{id:"x"},{id:"x"}]});appUI.refresh()');page.wait_for_selector('.ah-error');check('reject duplicate identifiers',page.locator('.ah-error').inner_text().find('trùng')>=0)
 page.evaluate('testAdapter.getSnapshot=async()=>({items:[]});appUI.refresh()');page.wait_for_function('appUI.getSnapshot()&&appUI.getSnapshot().items.length===0');check('recover after invalid data',page.locator('.ah-error').count()==0)
 page.evaluate('appUI.destroy()');check('no uncaught JS errors',not errors);check('no network request from embedded test',not requests)
 browser.close()
print('PASS',len(checks),'assertions')
print('\n'.join('PASS: '+x for x in checks))
print('LIMIT: file:// and direct HTTP navigation blocked by environment. Chromium used inlined source with asset path resolver replaced by equivalent embedded data URLs. Actual filesystem paths and asset copies checked separately; native file access and storage persistence not verified.')
