import tempfile,subprocess,sys,time,urllib.request,io
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as t:
 proc=subprocess.Popen([sys.executable,str(root/'app.py'),'--no-browser','--port','18898','--db',t+'/test.sqlite'],stdout=subprocess.DEVNULL)
 try:
  for _ in range(50):
   try:urllib.request.urlopen('http://127.0.0.1:18898',timeout=.2);break
   except OSError:time.sleep(.1)
  with sync_playwright() as p:
   browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':1440,'height':900});errs=[];requests=[]
   page.on('pageerror',lambda e:errs.append(str(e)));page.on('request',lambda r:requests.append(r.url))
   page.goto('http://127.0.0.1:18898');page.wait_for_selector('.metric')
   for i in range(1,18):
    ident=f'PH{i:02}';page.locator(f'[data-module="{ident}"]').click();page.wait_for_function("id=>document.querySelector('#eyebrow').textContent===id && document.querySelector('#content').children.length>0",arg=ident);page.wait_for_timeout(150)
    assert page.locator('#notice').get_attribute('class')!='error',page.locator('#notice').inner_text()
    print(ident,'rendered')
   page.locator('#davq').fill('Silymarin');page.locator('#davsearch').click();page.wait_for_function("document.querySelector('#davresults').textContent.includes('Silymarin')")
   print('DAV search PASS')
   page.locator('[data-module="PH09"]').click();page.wait_for_selector('#photo')
   buf=io.BytesIO();Image.new('RGB',(640,640),(0,0,0)).save(buf,format='PNG')
   before=len(requests);page.locator('#photo').set_input_files({'name':'synthetic.png','mimeType':'image/png','buffer':buf.getvalue()})
   page.wait_for_function("document.querySelector('#quality').textContent.includes('quá tối')")
   assert len(requests)==before;print('Synthetic Camera, dark flag, zero network requests PASS')
   assert not errs,errs
   browser.close()
 finally:proc.terminate();proc.wait(timeout=5)
