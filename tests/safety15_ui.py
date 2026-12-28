from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,json
root=Path(__file__).resolve().parent.parent
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('""")',1)[0]
bridge=bridge.replace("name==='begin_capture'||","name==='begin_shortcut_record'||name==='begin_capture'||").replace("purpose:name==='show_point'?", "purpose:name==='begin_shortcut_record'?'shortcut':name==='show_point'?").replace("if(name==='cancel_capture'||name==='stop')","if(name==='finish_shortcut_record'||name==='cancel_capture'||name==='stop')")
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  def fresh(seed=None):
   page=b.new_page(viewport={'width':1360,'height':1020})
   page.add_init_script(bridge)
   if seed:page.add_init_script("if(!localStorage.getItem('clickglass.vault.v2'))localStorage.setItem('clickglass.vault.v2',"+json.dumps(json.dumps(seed))+")")
   page.goto(url);page.locator('#tutorialSkip').click();page.wait_for_function("window.__testBridge.status.armed")
   return page
  page=fresh()
  page.locator('[data-page=shortcuts]').click();page.locator('#recordHotkey').click()
  page.wait_for_timeout(250)
  assert not page.evaluate('window.__testBridge.status.armed'), 'recording must disarm native engine'
  assert page.evaluate("window.__testBridge.status.selecting"), 'native selection interlock must be engaged'
  page.locator('[data-page=workspace]').click()
  page.wait_for_selector('#page-workspace')
  page.wait_for_function("window.__testBridge.status.armed&&!window.__testBridge.status.selecting")
  page.locator('#count').fill('0');page.locator('input[name=mode][value=duration]').check()
  page.wait_for_function("!document.querySelector('#start').disabled")
  page.locator('input[name=mode][value=count]').check();page.locator('#count').fill('20')
  page.locator('input[name=kind][value=long]').check();page.locator('#hold').fill('0');page.locator('input[name=kind][value=single]').check()
  page.wait_for_function("!document.querySelector('#start').disabled")
  page.locator('#lockWindow').check();page.locator('#selectWindow').click();page.wait_for_function("window.__testBridge.status.selecting")
  page.evaluate("window.__testBridge.finish({x:100,y:100,target:{handle:55,pid:42,title:'Test receiver'}})");page.wait_for_function("window.__testBridge.status.armed")
  page.locator('[data-page=profiles]').click();page.locator('#profileName').fill('Protected');page.locator('#saveProfile').click();page.wait_for_selector('#profileList .list-item')
  assert page.evaluate("JSON.parse(localStorage.getItem('clickglass.vault.v2'))['profiles.v2'][0].values.lockWindow")
  page.locator('#profileList .list-item button').first.click();page.wait_for_selector('#page-workspace')
  page.wait_for_function("!window.__testBridge.status.armed")
  assert page.locator('#lockWindow').is_checked() and page.locator('#start').is_disabled()
  page.close()
  seed={'profiles.v2':[{'name':'Old fixed','values':{'position':'fixed','x':100,'y':100,'pointConfirmed':True}}]}
  page=fresh(seed)
  page.locator('[data-page=profiles]').click();page.locator('#profileList .list-item button').first.click()
  page.wait_for_function("!window.__testBridge.status.armed")
  assert page.locator('#start').is_disabled(), 'legacy point must be reconfirmed'
  page.locator('#advancedCoords summary').click();page.locator('#confirmCoordinates').click();page.wait_for_function("window.__testBridge.status.armed")
  page.locator('input[name=position][value=sequence]').check()
  page.locator('#x').fill('101');page.locator('#y').fill('101')
  page.locator('input[name=position][value=fixed]').check()
  page.wait_for_timeout(250)
  assert page.locator('#start').is_disabled(), 'editing shared sequence coordinates must invalidate old fixed confirmation'
  page.locator('#confirmCoordinates').click();page.wait_for_function("window.__testBridge.status.armed")
  page.locator('[data-page=profiles]').click();page.locator('#profileName').fill('New fixed');page.locator('#saveProfile').click()
  page.locator('[data-page=workspace]').click()
  page.evaluate("window.__testBridge.layout=[{left:0,top:0,right:2000,bottom:1200,dpi:120}]")
  page.wait_for_function("document.querySelector('#start').disabled&&!window.__testBridge.status.armed",timeout=6000)
  page.locator('[data-page=profiles]').click();page.locator('#profileList .list-item').last.locator('button').first.click()
  page.wait_for_function("!window.__testBridge.status.armed")
  assert page.locator('#start').is_disabled(), 'changed display must remain blocked after profile reload'
  page.close()
  seed={'profiles.v2':[{'name':f'P{i:03}','values':{}} for i in range(100)]}
  page=fresh(seed);page.locator('[data-page=profiles]').click()
  page.locator('#profileList .list-item').first.locator('button').last.click();page.locator('#dialogYes').click();page.wait_for_function("document.querySelector('#profileCount').textContent==='99'")
  page.locator('#profileName').fill('Replacement');page.locator('#saveProfile').click();page.wait_for_function("document.querySelector('#profileCount').textContent==='100'")
  assert page.locator('#undoProfile').is_disabled()
  assert page.locator('#profileCount').inner_text()=='100'
  page.close();b.close()
finally:srv.shutdown()
print('PASS all seven logical regression scenarios; no OS input.')
