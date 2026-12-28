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
url=f'http://127.0.0.1:{srv.server_port}/'
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None),args=['--disable-background-networking'])
  page=b.new_page(viewport={'width':1220,'height':860})
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(url);page.wait_for_selector('#tutorialDialog',state='visible')
  assert page.locator('#start').is_disabled()
  page.screenshot(path=str(root/'qa'/'Tutorial-FA.png'))
  page.locator('#tutorialLanguage').select_option('en')
  assert page.locator('#tutorialTitle').inner_text()=='Welcome to ClickGlass'
  page.locator('#tutorialNext').click()
  assert page.locator('#tourSpotlight').is_visible()
  for _ in range(10):page.locator('#tutorialNext').click()
  assert not page.locator('#tutorialDialog').is_visible()
  page.reload();page.wait_for_selector('#themes button',state='attached')
  assert not page.locator('#tutorialDialog').is_visible()
  page.locator('[data-page=profiles]').click()
  assert page.locator('#presetList button').count()==5
  page.screenshot(path=str(root/'qa'/'Presets-EN.png'))
  page.locator('[data-preset=rapid]').click();page.locator('#dialogNo').click()
  assert page.locator('#page-profiles').is_visible()
  page.locator('[data-preset=rapid]').click();page.locator('#dialogYes').click()
  assert page.locator('#rate').input_value()=='15'
  assert page.locator('#count').input_value()=='50'
  assert page.locator('#phaseText').inner_text()=='Preview only'
  page.locator('input[name=position][value=fixed]').check()
  assert not page.locator('#x').is_visible()
  assert page.locator('#pickScreen').is_visible()
  page.locator('#advancedCoords summary').click()
  assert page.locator('#x').is_visible()
  page.locator('[data-page=settings]').click()
  assert page.locator('#font option').count()==2
  assert page.evaluate("document.fonts.load('700 20px Estedad').then(x=>x.length>0)")
  assert page.evaluate("document.fonts.load('700 20px Vazirmatn').then(x=>x.length>0)")
  page.locator('#motion').uncheck()
  page.locator('#lang').click()
  page.wait_for_function("Math.abs(document.querySelector('.nav-lens').getBoundingClientRect().left-document.querySelector('.nav-item.selected').getBoundingClientRect().left)<2",timeout=2000)
  page.locator('#tutorialReplay').click();page.locator('#tutorialSkip').click()
  assert not errors,errors
  q=b.new_page(viewport={'width':800,'height':600})
  q.add_init_script("window.calls=[];window.__TAURI__={core:{invoke:async (name,args)=>{calls.push([name,args]);}}}")
  q.goto(url+'picker-en.html')
  q.mouse.click(330,230);assert q.evaluate('calls.length')==0
  q.mouse.dblclick(332,231);q.wait_for_function('calls.length===1')
  assert q.evaluate('calls[0]')==['finish_screen_pick',{'x':332,'y':231}]
  q.keyboard.press('Escape');q.wait_for_function('calls.length===2')
  assert q.evaluate('calls[1][0]')=='cancel_capture'
  b.close()
finally:srv.shutdown()
print('PASS 1.4.1: tutorial language/guided tour/skip/replay/persistence, preset preview and explicit confirmation, two embedded fonts, RTL lens alignment, advanced location panel, single vs double-click picker events, Escape.')
