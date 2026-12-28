import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
root=Path.cwd()
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1220,'height':860})
  page.goto(f'http://127.0.0.1:{srv.server_port}/')
  if page.locator('#tutorialDialog').is_visible():page.locator('#tutorialSkip').click()
  page.wait_for_selector('legend[data-i18n=target]')
  count=0
  for width,height in [(1220,860),(550,520)]:
   page.set_viewport_size({'width':width,'height':height})
   for lang in ['fa','en']:
    if page.locator('html').get_attribute('lang')!=lang:page.locator('#lang').click()
    for font in ('estedad','vazirmatn'):
     page.locator('[data-page=settings]').click();page.locator('#font').select_option(font);page.locator('#scale').select_option('120');page.locator('[data-page=workspace]').click()
     page.locator('input[name=position][value=fixed]').check()
     page.evaluate('document.fonts.ready')
     for key in ('target','runLimit'):
      result=page.locator(f'legend[data-i18n={key}]').evaluate('(l)=>{const f=l.closest(".field"),s=l.parentElement.querySelector(l.dataset.i18n==="target"?".location-intro":".seg"),r=l.getBoundingClientRect();return [r.top-f.getBoundingClientRect().top,s.getBoundingClientRect().top-r.bottom]}')
      assert abs(result[0]-8)<1 and abs(result[1]-6)<1,(width,lang,font,key,result)
     assert page.evaluate('document.documentElement.scrollWidth-innerWidth')<=1,(width,lang,font)
     count+=1
  print('Verified both bundled font selections in',count,'fixed-mode font/viewport/language cases with UI scale 120%.')
  b.close()
finally:srv.shutdown()
