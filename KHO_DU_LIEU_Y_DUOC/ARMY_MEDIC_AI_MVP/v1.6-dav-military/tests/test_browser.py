"""Optional Chromium smoke test, synthetic data and temporary database."""
import subprocess,tempfile,time,sys,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
 proc=subprocess.Popen([sys.executable,str(root/'app.py'),'--legacy-demo','--no-browser','--port','18899','--db',t+'/test.sqlite'],stdout=subprocess.DEVNULL)
 try:
  for _ in range(40):
   try:urllib.request.urlopen('http://127.0.0.1:18899',timeout=.2);break
   except OSError:time.sleep(.1)
  with sync_playwright() as p:
   browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':1440,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto('http://127.0.0.1:18899');page.wait_for_selector('.metric')
   for i in range(1,17):
    ident=f'PH{i:02}';page.locator(f'[data-module="{ident}"]').click();page.wait_for_function("id=>document.querySelector('#eyebrow').textContent===id && document.querySelector('#content').children.length>0",arg=ident);page.wait_for_timeout(120)
    assert not page.locator('#notice').get_attribute('class')=='error', page.locator('#notice').inner_text()
    print(ident,'rendered')
   page.locator('[data-module="PH11"]').click();page.locator('#flag-breathing').select_option('yes');page.locator('#triage').click();page.wait_for_function("document.querySelector('#notice').textContent.includes('CÓ dấu hiệu')")
   page.locator('[data-module="PH05"]').click();page.locator('#q').fill('paracetamol');page.locator('#search').click();page.wait_for_timeout(300);assert 'Paracetamol' in page.locator('#results').inner_text()
   page.locator('[data-module="PH10"]').click();page.wait_for_selector('#sdk.ah-ui');print('Hạ Long SDK mounted')
   page.locator('[data-module="PH01"]').click();page.wait_for_selector('.metric');page.screenshot(path=str(root/'tests/dashboard.png'))
   assert not errors,errors
   browser.close()
 finally:proc.terminate();proc.wait(timeout=5)
