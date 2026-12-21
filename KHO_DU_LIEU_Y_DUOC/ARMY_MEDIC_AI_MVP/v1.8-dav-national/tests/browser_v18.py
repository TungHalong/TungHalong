"""Actual local Chromium test; requires installed Chromium. All data synthetic/public."""
from pathlib import Path
import subprocess,sys,socket,tempfile,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
 with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
 base=f'http://127.0.0.1:{port}'
 proc=subprocess.Popen([sys.executable,str(ROOT/'app.py'),'--no-browser','--port',str(port),'--db',t+'/browser.sqlite'],stdout=subprocess.PIPE,text=True)
 try:
  proc.stdout.readline();setup=proc.stdout.readline().strip().split(': ',1)[1]
  with sync_playwright() as p:
   browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':1440,'height':900});errors=[];remote=[]
   page.on('pageerror',lambda e:errors.append(str(e)))
   page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else (remote.append(route.request.url),route.abort()))
   page.goto(base);page.locator('#setupcode').fill(setup);page.locator('#loginPw').fill('DEMO-local-browser-test-123!');page.locator('#loginBtn').click();page.wait_for_selector('.metric')
   for i in range(1,24):
    ident=f'PH{i:02}'
    with page.expect_response(lambda r:f'/api/{ident}' in r.url and r.status==200):page.locator(f'[data-module="{ident}"]').click()
    page.wait_for_timeout(100);assert page.locator('#notice').get_attribute('class')!='error';assert page.locator('#eyebrow').inner_text()==ident
    print(ident,'authenticated render PASS',flush=True)
   page.wait_for_selector('#natresult')
   page.locator('#natq').fill('paracetamol');page.locator('#natSearch').click();page.wait_for_function("document.querySelector('#natresult').textContent.includes('304 dòng')")
   page.locator('#natNext').click();page.wait_for_function("document.querySelector('#natresult').textContent.includes('51–100')")
   page.locator('#natPrev').click();page.wait_for_function("document.querySelector('#natresult').textContent.includes('1–50')")
   page.locator('#natq').fill('VD-34362-20');page.locator('#natSearch').click();page.wait_for_function("document.querySelector('#natresult').textContent.includes('Có chứng cứ thu hồi')")
   page.locator('#natq').fill('');page.locator('#natmil').check();page.wait_for_function("document.querySelector('#natresult').textContent.includes('75 dòng')")
   page.locator('[data-module="PH05"]').click();page.wait_for_selector('#nationalOpen');page.locator('#nationalOpen').click();page.wait_for_selector('#natresult')
   assert not errors,errors;assert not remote,remote;print('PASS PH23 filters, pages, warnings, no external requests',flush=True);browser.close()
 finally:proc.terminate();proc.wait(timeout=5);proc.stdout.close()
