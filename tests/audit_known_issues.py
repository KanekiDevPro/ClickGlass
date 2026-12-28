# Manual reproduction; expected known issues, not a release-pass test.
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
# Use controlled native bridge from the project's existing selector test, not a live mouse sender.
source=(root/'tests/selector_smoke.py').read_text(encoding='utf-8')
bridge=source.split('page.add_init_script("""',1)[1].split('""")',1)[0]
results=[]
def add(name,data):
 results.append({'finding':name,**data});print(json.dumps(results[-1],ensure_ascii=False),flush=True)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(headless=True,executable_path=r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  def fresh(seed=None):
   page=b.new_page(viewport={'width':1360,'height':1020})
   page.add_init_script(bridge)
   if seed:page.add_init_script("if(!localStorage.getItem('clickglass.vault.v2'))localStorage.setItem('clickglass.vault.v2',"+json.dumps(json.dumps(seed))+")")
   page.goto(url);page.wait_for_selector('#tutorialDialog',state='visible');page.locator('#tutorialSkip').click();page.wait_for_function("window.__testBridge.status.armed")
   return page
  page=fresh()
  # Inactive count invalidates duration runs even though count box is hidden.
  page.locator('#count').fill('0');page.locator('input[name=mode][value=duration]').check();page.wait_for_timeout(250)
  add('inactive count blocks duration',{ 'count_visible':page.locator('#count').is_visible(),'start_disabled':page.locator('#start').is_disabled(),'error':page.locator('#limitError').inner_text()})
  page.locator('input[name=mode][value=count]').check();page.locator('#count').fill('20')
  page.locator('input[name=kind][value=long]').check();page.locator('#hold').fill('0');page.locator('input[name=kind][value=single]').check();page.wait_for_timeout(200)
  add('inactive hold silently blocks single click',{'hold_visible':page.locator('#hold').is_visible(),'error_visible':page.locator('#gestureError').is_visible(),'start_disabled':page.locator('#start').is_disabled(),'error':page.locator('#gestureError').text_content()})
  page.locator('input[name=kind][value=long]').check();page.locator('#hold').fill('250');page.locator('input[name=kind][value=single]').check()
  page.wait_for_function("window.__testBridge.status.armed")
  # Recording hotkey doesn't disarm existing engine config; native global handler has no recording state.
  page.locator('[data-page=shortcuts]').click();page.locator('#recordHotkey').click();page.wait_for_timeout(200)
  add('shortcut recording leaves engine armed',{'armed':page.evaluate('window.__testBridge.status.armed'),'start_button_disabled':page.locator('#start').is_disabled(),'record_label':page.locator('#recordHotkey').inner_text()})
  page.locator('[data-page=workspace]').click();add('recording continues after tab switch',{'workspace_visible':page.locator('#page-workspace').is_visible(),'start_disabled':page.locator('#start').is_disabled(),'record_label':page.locator('#recordHotkey').text_content()})
  page.keyboard.press('Escape');page.wait_for_function("window.__testBridge.status.armed")
  # Window lock drops on save/load even though user explicitly selected a target.
  page.locator('#lockWindow').check();page.locator('#selectWindow').click();page.wait_for_function("window.__testBridge.status.selecting");page.evaluate("window.__testBridge.finish({x:100,y:100,target:{handle:55,pid:42,title:'Test receiver'}})");page.wait_for_function("window.__testBridge.status.armed")
  before=page.locator('#lockWindow').is_checked();page.locator('[data-page=profiles]').click();page.locator('#profileName').fill('Protected target');page.locator('#saveProfile').click();page.wait_for_selector('#profileList .list-item')
  saved=page.evaluate("JSON.parse(localStorage.getItem('clickglass.vault.v2'))['profiles.v2'][0].values.lockWindow")
  page.locator('#profileList .list-item button').first.click();page.wait_for_selector('#page-workspace');page.wait_for_function("window.__testBridge.status.armed")
  add('window lock silently lost on profile load',{'before_checked':before,'stored_lock':saved,'after_checked':page.locator('#lockWindow').is_checked(),'start_disabled':page.locator('#start').is_disabled()})
  page.close()
  # Old profile point lies inside new display but topology changed. It should require reconfirmation.
  seed={'profiles.v2':[{'name':'Old fixed','values':{'position':'fixed','x':100,'y':100,'pointConfirmed':True}}]}
  page=fresh(seed)
  page.locator('[data-page=profiles]').click();page.locator('#profileList .list-item button').first.click();page.wait_for_function('window.__testBridge.status.armed')
  page.evaluate("window.__testBridge.layout=[{left:0,top:0,right:2000,bottom:1200,dpi:120}]")
  page.wait_for_function("document.querySelector('#start').disabled",timeout=5000)
  before=page.locator('#start').is_disabled()
  page.locator('[data-page=profiles]').click();page.locator('#profileList .list-item button').first.click();page.wait_for_function('window.__testBridge.status.armed')
  add('loading old profile bypasses topology reconfirmation',{'after_layout_change_disabled':before,'after_profile_reload_disabled':page.locator('#start').is_disabled(),'point_status':page.locator('#pointStatus').inner_text()})
  page.close()
  # 100-profile limit can be exceeded by delete, save, undo.
  seed={'profiles.v2':[{'name':f'P{i:03}', 'values':{}} for i in range(100)]}
  page=fresh(seed);page.locator('[data-page=profiles]').click();page.wait_for_selector('#profileList .list-item')
  page.locator('#profileList .list-item').first.locator('button').last.click();page.locator('#dialogYes').click();page.wait_for_function("document.querySelector('#profileCount').textContent==='99'")
  page.locator('#profileName').fill('Replacement');page.locator('#saveProfile').click();page.wait_for_function("document.querySelector('#profileCount').textContent==='100'")
  page.locator('#undoProfile').click();page.wait_for_timeout(100);n=page.locator('#profileCount').inner_text()
  page.reload();page.wait_for_selector('#themes button',state='attached');page.locator('[data-page=profiles]').click()
  add('undo can exceed profile limit then reload truncates',{'count_after_undo':n,'count_after_reload':page.locator('#profileCount').inner_text()})
  page.close();b.close()
finally:srv.shutdown()
print(json.dumps(results,ensure_ascii=False,indent=2))
(Path.cwd()/'qa').mkdir(exist_ok=True);(Path.cwd()/'qa'/'audit-findings.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')

