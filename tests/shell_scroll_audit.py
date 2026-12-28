from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import os,json
root=Path(__file__).resolve().parent.parent
qa=root/'qa';qa.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=browser.new_page(viewport={'width':1360,'height':1020})
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.wait_for_selector('#tutorialDialog',state='visible');page.locator('#tutorialSkip').click()
  page.evaluate('document.fonts.ready')
  results=[]
  for lang in ['fa','en']:
   if page.locator('html').get_attribute('lang')!=lang:page.locator('#lang').click()
   for section in ['workspace','profiles','shortcuts','history','test','settings']:
    page.locator(f'[data-page={section}]').click()
    page.wait_for_selector(f'#page-{section}')
    result=page.evaluate("""()=>({root:document.documentElement.scrollHeight-innerHeight,body:document.body.scrollHeight-innerHeight,header:document.querySelector('.header').getBoundingClientRect().top,main:document.querySelector('main').getBoundingClientRect().height,command:document.querySelector('.command-bar').getBoundingClientRect().bottom})""")
    page.screenshot(path=str(qa/f'baseline-{lang}-{section}.png'))
    page.mouse.move(600,600);page.mouse.wheel(0,550);page.wait_for_timeout(160)
    result['wheelY']=page.evaluate('window.scrollY')
    results.append([lang,section,result]);page.evaluate('window.scrollTo(0,0)')
  # All main controls must fit at normal desktop size, for all three location modes.
  page.locator('[data-page=workspace]').click()
  for mode in ('cursor','fixed','sequence'):
   page.locator(f'input[name=position][value={mode}]').check()
   result=page.evaluate("()=>{const c=document.querySelector('.configuration .panel-body'),d=document.querySelector('#delay').getBoundingClientRect();return {overflow:c.scrollHeight-c.clientHeight,delayBottom:d.bottom,panelBottom:c.getBoundingClientRect().bottom}}")
   assert result['overflow']<=1 and result['delayBottom']<=result['panelBottom'],(mode,result)
  cross=0
  for width,height in [(1360,1020),(1056,1020),(810,640),(550,520)]:
   page.set_viewport_size({'width':width,'height':height})
   for lang in ['fa','en']:
    if page.locator('html').get_attribute('lang')!=lang:page.locator('#lang').click()
    for scale in ['100','120']:
     page.locator('[data-page=settings]').click();page.locator('#scale').select_option(scale)
     for section in ['workspace','profiles','shortcuts','history','test','settings']:
      page.locator(f'[data-page={section}]').click()
      page.mouse.move(width/2, min(45,height/2));page.mouse.wheel(0,450)
      page.wait_for_timeout(30)
      assert page.evaluate('window.scrollY')==0,(width,height,lang,scale,section)
      assert page.evaluate('document.documentElement.scrollHeight-innerHeight')<=1,(width,height,lang,scale,section)
      cross+=1
  print('Cross-size shell checks:',cross)
  print(json.dumps(results,indent=2))
  assert all(x[2]['root']<=1 and x[2]['wheelY']==0 for x in results),'Root must never scroll; main shell and header must remain fixed'
  browser.close()
finally:srv.shutdown()
