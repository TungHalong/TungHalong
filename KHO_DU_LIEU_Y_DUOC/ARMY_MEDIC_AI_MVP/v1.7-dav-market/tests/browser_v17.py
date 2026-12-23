"""Actual headless Chromium on Linux, secure local demo, no patient data, no remote network."""
from pathlib import Path
import subprocess,sys,socket,tempfile
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
 with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
 base=f'http://127.0.0.1:{port}'
 proc=subprocess.Popen([sys.executable,str(ROOT/'app.py'),'--no-browser','--port',str(port),'--db',t+'/browser.sqlite'],stdout=subprocess.PIPE,text=True)
 try:
  proc.stdout.readline();setup=proc.stdout.readline().strip().split(': ',1)[1]
  with sync_playwright() as p:
   browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':1440,'height':900});errs=[];remote=[]
   page.on('pageerror',lambda e:errs.append(str(e)))
   page.on('request',lambda r:remote.append(r.url) if not r.url.startswith(base) and not r.url.startswith(('blob:','data:')) else None)
   page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
   page.goto(base);page.locator('#setupcode').fill(setup);page.locator('#loginPw').fill('DEMO-local-browser-test-123!');page.locator('#loginBtn').click();page.wait_for_selector('.metric')
   for i in range(1,23):
    ident=f'PH{i:02}'
    with page.expect_response(lambda r:f'/api/{ident}' in r.url and r.status==200):page.locator(f'[data-module="{ident}"]').click()
    page.wait_for_timeout(100)
    assert page.locator('#notice').get_attribute('class')!='error',page.locator('#notice').inner_text()
    assert page.locator('#eyebrow').inner_text()==ident
    print(ident,'authenticated render PASS',flush=True)
   page.wait_for_selector('#marketresult')
   def search(q='',m='',e='ALL'):
    page.locator('#marketq').fill(q);page.locator('#marketm').fill(m);page.locator('#marketevent').select_option(e);page.locator('#marketoff').fill('0')
    with page.expect_response(lambda r:'/api/market_page_v17' in r.url and r.status==200):page.locator('#marketSearch').click()
   search(m='Bidiphar');page.wait_for_function("document.querySelector('#marketresult').textContent.includes('99 chứng cứ')")
   print('Manufacturer filter PASS',flush=True)
   with page.expect_response(lambda r:'/api/market_page_v17' in r.url and r.status==200):page.locator('#marketNext').click()
   page.wait_for_function("document.querySelector('#marketoff').value==='50'")
   with page.expect_response(lambda r:'/api/market_page_v17' in r.url and r.status==200):page.locator('#marketPrev').click()
   page.wait_for_function("document.querySelector('#marketoff').value==='0'");print('Next/previous page PASS',flush=True)
   search(q='VD-34362-20',e='WITHDRAWAL');page.wait_for_function("document.querySelector('#marketresult').textContent.includes('Acetylcysteine EG 200mg')")
   assert 'Có QĐ thu hồi' in page.locator('#marketresult').inner_text();print('Exact historic registration and withdrawal warning PASS',flush=True)
   search(q='Hapacol 80');page.wait_for_function("document.querySelector('#companyresult').textContent.includes('Khác quy cách/dạng')")
   assert 'Hapacol 80 Granule' in page.locator('#marketresult').inner_text();print('Company evidence mismatch PASS',flush=True)
   page.locator('[data-module="PH05"]').click();page.wait_for_selector('#marketOpen');page.locator('#q').fill('Glucofine XR 750');page.locator('#search').click();page.wait_for_function("document.querySelector('#results').textContent.includes('893110104825')")
   page.locator('#marketOpen').click();page.wait_for_selector('#marketresult');page.wait_for_function("document.querySelector('#marketresult').textContent.includes('893110104825')")
   print('PH05 → PH22 query transfer PASS',flush=True)
   search(m='Bidiphar');page.wait_for_function("document.querySelector('#marketresult').textContent.includes('99 chứng cứ')")
   page.screenshot(path=str(ROOT/'tests/PH22_preview.png'))
   assert not errs,errs;assert not remote,remote;print('No JS error; zero external requests PASS',flush=True)
   browser.close()
 finally:proc.terminate();proc.wait(timeout=5);proc.stdout.close()
