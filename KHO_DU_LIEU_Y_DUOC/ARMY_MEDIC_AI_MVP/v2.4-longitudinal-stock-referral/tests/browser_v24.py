"""Physical Chromium Linux integration, synthetic database; never patient data."""
import sys,tempfile,subprocess,socket,time,urllib.request,os
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from app import DB,FLAGS
with tempfile.TemporaryDirectory() as t:
 dbpath=Path(t)/'demo.sqlite';db=DB(str(dbpath))
 v=db.post('visit',dict(patient='DEMO-001',symptoms='DEMO',observations='DEMO',flags={k:'unknown' for k in FLAGS}))['id']
 db.post('referral',dict(visit=v,destination='DEMO-UP',reason='DEMO'))
 db.post('lot',dict(reg='890100221626',lot='DEMO-BROWSER',qty=12,unit='DEMO',expiry='2035-01-01'))
 with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
 url=f'http://127.0.0.1:{port}'
 proc=subprocess.Popen([sys.executable,str(ROOT/'app.py'),'--legacy-demo','--no-browser','--port',str(port),'--db',str(dbpath)],stdout=subprocess.DEVNULL)
 try:
  for _ in range(100):
   try:urllib.request.urlopen(url,timeout=.2);break
   except OSError:time.sleep(.1)
  with sync_playwright() as p:
   browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':1440,'height':900});errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
   page.goto(url);page.wait_for_selector('.metric')
   def goto(mid,selector):
    page.locator(f'[data-module="{mid}"]').click();page.wait_for_selector(selector);expect(page.locator('#eyebrow')).to_have_text(mid)
   goto('PH33','#ecreate');page.locator('#ecreate').click();page.wait_for_function("document.querySelector('#eid option') !== null");page.locator('#eread').click();expect(page.locator('#eview')).to_contain_text('DEMO-001')
   page.locator('#efcreate').click();expect(page.locator('#notice')).to_contain_text('Đã lập lịch')
   page.locator('#eread').click();expect(page.locator('#eview')).to_contain_text('due_today')
   page.locator('#efcancel').click();page.wait_for_function("document.querySelector('#eid option') !== null && !document.querySelector('#efid').value")
   page.locator('#eread').click();expect(page.locator('#eview')).to_contain_text('cancelled')
   page.locator('#ereport').click();page.wait_for_selector('#rcreate');expect(page.locator('#rkind')).to_have_value('EPISODE')
   page.locator('#rcreate').click();page.wait_for_function("document.querySelector('#rid option') !== null")
   with page.expect_download() as dl:page.locator('#rdocx').click()
   assert dl.value.suggested_filename.startswith('AM24-')
   print('PH33 episode / follow-up / form → PH28 / DOCX PASS',flush=True)
   goto('PH34','#wcreate');page.locator('#witems').fill('1,10');page.locator('#wcreate').click();page.wait_for_function("document.querySelector('#wcount option') !== null")
   page.locator('#wread').click();expect(page.locator('#wview')).to_contain_text('Nguồn khớp');expect(page.locator('#wview')).to_contain_text('-2')
   page.locator('#wreport').click();page.wait_for_selector('#rcreate');expect(page.locator('#rkind')).to_have_value('STOCK_COUNT')
   print('PH34 count / discrepancy / form linkage PASS',flush=True)
   goto('PH35','#rnext24');page.locator('#rread24').click();expect(page.locator('#rview24')).to_contain_text('draft')
   page.locator('#rnext24').click();page.wait_for_function("document.querySelector('#rid24 option').textContent.includes('simulated_sent')")
   page.locator('#rread24').click();expect(page.locator('#rview24')).to_contain_text('simulated_sent')
   print('PH35 guarded referral history PASS',flush=True)
   if os.getenv('AM24_SCREEN'):
    page.screenshot(path=os.getenv('AM24_SCREEN'))
   assert not errs,errs
   browser.close()
 finally:proc.terminate();proc.wait(timeout=5)
