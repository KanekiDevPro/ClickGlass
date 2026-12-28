from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import os
root=Path(__file__).resolve().parent.parent
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1360,'height':1020})
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.locator('#tutorialSkip').click();page.evaluate('document.fonts.ready')
  issues=[]
  for language in ('fa','en'):
   if page.locator('html').get_attribute('lang')!=language:page.locator('#lang').click()
   for scale in ('90','120','100','110','90'):
    page.locator('[data-page=settings]').click();page.locator('#scale').select_option(scale)
    assert not page.locator('.font-preview').count(), 'unnecessary large sample'
    page.locator('[data-page=workspace]').click()
    for mode in ('fixed','sequence'):
     page.locator(f'input[name=position][value={mode}]').check()
     r=page.evaluate("""()=>{const i=document.querySelector('#locationInspector'),m=document.querySelector('.location-map-box'),t=document.querySelector('.telemetry .panel-body'),root=document.documentElement;return{innerScroll:getComputedStyle(i).overflowY,mapScroll:getComputedStyle(m).overflowY,root:root.scrollHeight-innerHeight,track:getComputedStyle(t,'::-webkit-scrollbar-track').marginTop,command:document.querySelector('.command-bar').getBoundingClientRect().bottom,viewport:innerHeight}}""")
     assert r['innerScroll']=='visible' and r['mapScroll']=='visible' and r['root']<=1 and r['track']=='10px' and r['command']<=r['viewport']+1,(language,scale,mode,r)
  b.close()
finally:srv.shutdown()
print('PASS scale transitions, one scroll region per panel, no font sample.')
