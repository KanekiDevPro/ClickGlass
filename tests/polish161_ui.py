from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,json
root=Path(__file__).resolve().parent.parent
qa=root/'qa'/'visual161';qa.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('"""',1)[0]
bridge=bridge.replace("if(name==='get_hotkey')","if(name==='set_topmost')return null;if(name==='get_hotkey')")
seed={'prefs.v2':{'scale':120,'theme':'liquid','language':'fa','font':'estedad','appearanceV2':True,'motion':False},'settings.v2':{'rateMode':'ms','rate':48,'position':'sequence','points':[]}}
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1360,'height':1020});page.add_init_script(bridge)
  page.add_init_script("if(!localStorage.getItem('clickglass.vault.v2'))localStorage.setItem('clickglass.vault.v2',"+json.dumps(json.dumps(seed))+")")
  errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.locator('#tutorialSkip').click();page.evaluate('document.fonts.ready')
  page.locator('[data-page=logs]').click()
  assert page.evaluate("CSS.supports('appearance','base-select')"),'browser lacks customizable select support'
  assert page.locator('#logFilter').evaluate("(e)=>getComputedStyle(e).appearance")=='base-select','native system popup remains'
  page.locator('#logFilter').click()
  assert page.locator('#logFilter').evaluate("e=>e.matches(':open')"),'picker did not open'
  assert page.locator('#logFilter').evaluate("e=>parseFloat(getComputedStyle(e,'::picker(select)').borderTopLeftRadius)")>=10
  page.screenshot(path=str(qa/'picker-fa-120.png'))
  page.keyboard.press('End');page.keyboard.press('Enter')
  assert page.locator('#logFilter').input_value()=='error'
  page.locator('[data-page=workspace]').click()
  assert page.locator('#ratePlus').count()==1 and page.locator('#rateMinus').count()==1,'missing rate step buttons'
  page.locator('#rateMode').select_option('ms');page.locator('#rate').fill('48');page.locator('#ratePlus').click()
  assert float(page.locator('#rate').input_value())==49
  page.locator('#rateMinus').click();assert float(page.locator('#rate').input_value())==48
  page.locator('#rate').fill('10');assert page.locator('#rateMinus').is_disabled()
  page.locator('#rate').fill('600000');assert page.locator('#ratePlus').is_disabled()
  page.locator('#rateMode').select_option('cps');page.locator('#rate').fill('10');page.locator('#ratePlus').click();assert float(page.locator('#rate').input_value())==11
  for mode,base,expected in [('s','0.10',.11),('min','0.01',.011)]:
   page.locator('#rateMode').select_option(mode);page.locator('#rate').fill(base);page.locator('#ratePlus').click();assert abs(float(page.locator('#rate').input_value())-expected)<1e-8
   page.locator('#rateMinus').click();assert abs(float(page.locator('#rate').input_value())-float(base))<1e-8
  page.locator('input[name=position][value=sequence]').check()
  assert page.locator('#clearPoints').is_disabled(),'clear button active when no points exist'
  assert page.evaluate("""()=>{const a=document.querySelector('#pointList').getBoundingClientRect(),b=document.querySelector('#clearPoints').getBoundingClientRect(),c=document.querySelector('#pickScreen').getBoundingClientRect();return b.top-a.bottom>=7&&c.top-b.bottom>=7;}"""),'point controls have insufficient spacing'
  page.screenshot(path=str(qa/'sequence-fa-120.png'))
  page.locator('[data-page=settings]').click()
  assert page.locator('#liquidClear').is_visible() and page.locator('#liquidTinted').is_visible()
  page.locator('#liquidClear').click();assert page.locator('html').get_attribute('data-material')=='clear'
  color=page.locator('html').evaluate("e=>getComputedStyle(e).getPropertyValue('--glass')")
  page.screenshot(path=str(qa/'clear-fa-120.png'))
  page.locator('#liquidTinted').click();assert page.locator('html').get_attribute('data-material')=='tinted'
  assert color!=page.locator('html').evaluate("e=>getComputedStyle(e).getPropertyValue('--glass')")
  page.screenshot(path=str(qa/'tinted-fa-120.png'))
  page.locator('#backgroundTab').click()
  for val in ('mist','ocean','dusk','graphite','plain','theme'):
   page.locator('#backgroundChoice').select_option(val)
   assert page.locator('#personalBackdrop').get_attribute('data-mode')==val
  page.locator('#backgroundChoice').select_option('dusk')
  page.reload();page.wait_for_function("document.querySelector('#personalBackdrop').dataset.mode==='dusk'")
  assert page.locator('html').get_attribute('data-material')=='tinted'
  page.locator('[data-page=settings]').click();page.locator('#backgroundTab').click()
  page.locator('#backgroundChoice').click();page.screenshot(path=str(qa/'backdrops-fa-120.png'));page.keyboard.press('Escape')
  page.locator('.about-card summary').click();assert page.locator('.about-brand').is_visible();page.locator('#copyDiagnostic').scroll_into_view_if_needed();page.screenshot(path=str(qa/'about-fa-120.png'))
  assert not errors,errors
  assert not page.evaluate("window.__testBridge.calls.some(x=>x[0]==='start')")
  b.close()
finally:srv.shutdown()
print('PASS custom picker keyboard, bounded rate stepper, sequence spacing, both liquid materials, backdrop choices/persistence, About; no OS click injection.')

