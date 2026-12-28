from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import json,os
root=Path(__file__).resolve().parent.parent
results=root/'qa';results.mkdir(exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root/'frontend')))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  executable=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.is_file() else None)
  browser=p.chromium.launch(executable_path=executable,headless=True,args=['--disable-background-networking'])
  page=browser.new_page(viewport={'width':1220,'height':860},device_scale_factor=1.5)
  errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
  page.goto(url);page.wait_for_selector('#themes button',state='attached')
  if page.locator('#tutorialDialog').is_visible():page.locator('#tutorialSkip').click()
  assert page.locator('html').get_attribute('data-theme')=='liquid'
  assert page.locator('html').get_attribute('data-font')=='estedad'
  page.evaluate("document.fonts.ready")
  assert page.evaluate("document.fonts.load('700 20px Vazirmatn').then(f=>f.length>0)")
  page.screenshot(path=str(results/'Liquid-Workspace-FA.png'),scale='css')
  page.locator('[data-page=settings]').click();page.wait_for_selector('#themes button')
  assert page.locator('#themes button').count()==6
  page.screenshot(path=str(results/'Theme-Gallery-FA.png'),scale='css')
  page.locator('#font').scroll_into_view_if_needed()
  page.screenshot(path=str(results/'Font-Settings-FA.png'),scale='css')
  for key in ['obsidian','arctic','aurora','crimson','oled','liquid']:
   card=page.locator(f'[data-theme-key={key}]');card.click()
   assert page.locator('html').get_attribute('data-theme')==key
   assert card.get_attribute('aria-pressed')=='true'
   assert page.locator('#themes button[aria-pressed=true]').count()==1
  for font in ['vazirmatn','estedad']:
   page.locator('#font').select_option(font)
   assert page.locator('html').get_attribute('data-font')==font
  page.locator('#motion').uncheck()
  assert page.locator('html').get_attribute('data-motion')=='false'
  page.reload();page.wait_for_selector('#themes button',state='attached')
  assert page.locator('html').get_attribute('data-theme')=='liquid'
  assert page.locator('html').get_attribute('data-font')=='estedad'
  assert page.locator('html').get_attribute('data-motion')=='false'
  page.locator('#lang').click();assert page.locator('html').get_attribute('dir')=='ltr'
  page.screenshot(path=str(results/'Liquid-Workspace-EN.png'),scale='css')
  for width,height in [(550,520),(810,640),(1220,860)]:
   page.set_viewport_size({'width':width,'height':height})
   for lang in ['en','fa']:
    if page.locator('html').get_attribute('lang') != lang: page.locator('#lang').click()
    assert page.locator('footer').inner_text().strip()=='v1.6.4'
    assert page.locator('footer [data-i18n=localOnly]').count()==0
    for nav in ['workspace','settings']:
     page.locator(f'[data-page={nav}]').click()
     page.wait_for_selector(f'#page-{nav}')
     overflow=page.evaluate('document.documentElement.scrollWidth - innerWidth')
     assert overflow<=1,(width,lang,nav,overflow)
     sizes=page.locator('.command-buttons button').evaluate_all('(bs)=>bs.map(b=>({w:b.getBoundingClientRect().width,h:b.getBoundingClientRect().height,r:getComputedStyle(b).borderRadius}))')
     assert max(x['w'] for x in sizes)-min(x['w'] for x in sizes)<1,(width,lang,sizes)
     assert max(x['h'] for x in sizes)-min(x['h'] for x in sizes)<1,(width,lang,sizes)
     assert len(set(x['r'] for x in sizes))==1,sizes
  print('Command controls:',json.dumps(sizes))
  page.set_viewport_size({'width':550,'height':520});page.locator('[data-page=settings]').click()
  page.screenshot(path=str(results/'Small-Settings-FA.png'),scale='css')
  assert not errors,errors
  browser.close()
finally:
 server.shutdown()
print('PASS: six themes, two font options, persistence, motion, equal controls, 3 sizes x 2 languages x 2 pages at device scale 1.5.')
