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
   page=browser.new_page(viewport={'width':1440,'height':900},accept_downloads=True);errors=[];remote=[]
   page.on('pageerror',lambda e:errors.append(str(e)))
   page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else (remote.append(route.request.url),route.abort()))
   page.goto(base);page.locator('#setupcode').fill(setup);page.locator('#loginPw').fill('DEMO-local-browser-test-123!');page.locator('#loginBtn').click();page.wait_for_selector('.metric')
   for i in range(1,30):
    ident=f'PH{i:02}'
    with page.expect_response(lambda r:f'/api/{ident}?' in r.url and r.status==200):page.locator(f'[data-module="{ident}"]').click()
    page.wait_for_timeout(80);assert page.locator('#notice').get_attribute('class')!='error';assert page.locator('#eyebrow').inner_text()==ident
   page.locator('[data-module="PH03"]').click();page.wait_for_selector('#add');page.locator('#add').click();page.wait_for_timeout(400)
   page.locator('[data-module="PH27"]').click();page.wait_for_selector('#caseread');page.locator('#caseread').click();page.wait_for_selector('#caseview .panel')
   page.locator('#casereport').click();page.wait_for_selector('#rcreate');page.locator('#rcreate').click();page.wait_for_selector('#rid option')
   page.locator('#rread').click();page.wait_for_selector('#rview .panel')
   for name in ('rdocx','rxlsx','rhtml'):
    with page.expect_download() as d:page.locator('#'+name).click()
    assert d.value.suggested_filename.startswith('AM22-')
   assert not errors,errors;assert not remote,remote;print('PASS 29 modules, create visit, linked case, frozen report, 3 downloads, no external network/JS errors',flush=True);browser.close()
 finally:proc.terminate();proc.wait(timeout=5);proc.stdout.close()
