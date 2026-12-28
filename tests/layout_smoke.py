from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import json,os
root=Path(__file__).resolve().parent.parent
qa=root/'qa';qa.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')))
Thread(target=srv.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1408,'height':1026},device_scale_factor=1.5)
  page.goto(f'http://127.0.0.1:{srv.server_port}/')
  if page.locator('#tutorialDialog').is_visible():page.locator('#tutorialSkip').click()
  page.wait_for_selector('legend[data-i18n=target]')
  page.locator('input[name=position][value=fixed]').check();page.locator('#advancedCoords summary').click()
  page.locator('#x').fill('274');page.locator('#y').fill('629')
  page.locator('#rateMode').select_option('ms');page.locator('#rate').fill('48')
  page.evaluate('document.fonts.ready')
  page.screenshot(path=str(qa/'Fixed-Layout-FA.png'),scale='css')
  n=0
  for width,height in [(1408,1026),(1220,860),(810,640),(550,520)]:
   page.set_viewport_size({'width':width,'height':height})
   for lang in ('fa','en'):
    if page.locator('html').get_attribute('lang') != lang:page.locator('#lang').click()
    for scale in (90,100,120):
     page.locator('[data-page=settings]').click();page.locator('#scale').select_option(str(scale));page.locator('[data-page=workspace]').click()
     for mode in ('cursor','fixed','sequence'):
      page.locator(f'input[name=position][value={mode}]').check()
      data=page.evaluate("""() => [...document.querySelectorAll('.configuration legend')].map(l=>{const field=l.closest('.field'),seg=l.parentElement.querySelector(l.dataset.i18n==='target'?'.location-intro':'.seg');const r=l.getBoundingClientRect(),f=field.getBoundingClientRect(),s=seg.getBoundingClientRect();return {key:l.dataset.i18n,top:r.top-f.top,gap:s.top-r.bottom}})""")
      for a in data:
       if a['key'] in ('target','runLimit'):
        assert abs(a['top']-8)<1,(width,lang,scale,mode,a)
        assert abs(a['gap']-6)<1,(width,lang,scale,mode,a)
       elif a['key'] in ('button','kind') and width>620:
        assert abs(a['top']-8)<1,(width,lang,scale,mode,a)
        assert abs(a['gap']-6)<1,(width,lang,scale,mode,a)
      overflow=page.evaluate('document.documentElement.scrollWidth-innerWidth')
      assert overflow<=1,(width,lang,scale,mode,overflow)
      n+=1
  print('Layout verified across',n,'mode/window/language/scale cases.')
  print('Final measured geometry:',json.dumps(data))
  b.close()
finally:srv.shutdown()
