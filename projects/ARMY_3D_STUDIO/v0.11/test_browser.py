import json, hashlib, os
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).parent
html=(p/'index.html').read_bytes()
results=[]
def check(name, ok):
    results.append({'name':name,'ok':bool(ok)})
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-gpu'])
    c=b.new_context(offline=True,viewport={'width':1280,'height':880})
    page=c.new_page(); errors=[]; requests=[]
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: requests.append(r.url))
    page.set_content(html.decode(),wait_until='load')
    shot=lambda:page.locator('#view').evaluate('(c)=>c.toDataURL()')
    initial=shot(); check('initial canvas drawn',page.locator('#status').inner_text().startswith('Mẫu cố định: 18'))
    page.click('#front'); check('front changes rendering',shot()!=initial)
    front=shot();page.click('#side');check('side changes rendering',shot()!=front)
    side=shot(); page.locator('#zoom').fill('140');check('zoom changes rendering',shot()!=side)
    page.click('#reset');check('reset restores image',shot()==initial)
    page.click('#notes');check('notes hide',page.locator('#narration').is_hidden())
    page.click('#notes');check('notes show',page.locator('#narration').is_visible())
    check('fixed source artwork',page.locator('svg[role=img]').count()==1)
    check('no arbitrary input',page.locator('input[type=file]').count()==0)
    check('no remote requests',not requests)
    check('no uncaught JS errors',not errors)
    page.screenshot(path=str(p/'preview.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844});check('mobile width no overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    b.close()
r={'version':'0.11','scope':'Chromium headless, offline set_content, fixed educational illustration only; not photo-to-3D reconstruction; direct file launch not tested','html_sha256':hashlib.sha256(html).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(html)).encode()+b'\0'+html).hexdigest(),'passed':sum(x['ok'] for x in results),'total':len(results),'tests':results}
(p/'test-results.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(r,ensure_ascii=False))
raise SystemExit(0 if r['passed']==r['total'] else 1)
