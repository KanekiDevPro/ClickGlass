from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,json,base64,io
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parent.parent;qa=root/'qa';qa.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('""")',1)[0]
bridge=bridge.replace("name==='begin_capture'||","name==='begin_shortcut_record'||name==='begin_capture'||").replace("purpose:name==='show_point'?", "purpose:name==='begin_shortcut_record'?'shortcut':name==='show_point'?").replace("if(name==='cancel_capture'||name==='stop')","if(name==='finish_shortcut_record'||name==='cancel_capture'||name==='stop')")
im=Image.new('RGB',(1920,1080),(22,44,65));draw=ImageDraw.Draw(im)
for x in range(0,1920,120):draw.rectangle((x,0,x+65,1080),fill=(35+x//30,60+x//35,92+x//35))
buf=io.BytesIO();im.save(buf,format='PNG');image=buf.getvalue()
bridge=bridge.replace("if(name==='get_hotkey')","if(name==='pick_background')return "+json.dumps(list(image))+";if(name==='hotkey')return args.key;if(name==='set_topmost')return null;if(name==='get_hotkey')")
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1360,'height':1020})
  page.add_init_script(bridge);page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{window.__copiedLog=text}}});")
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.locator('#tutorialSkip').click();page.wait_for_function("window.__testBridge.status.armed")
  page.locator('#pinToggle').click();assert page.locator('#pinToggle').get_attribute('aria-pressed')=='true'
  assert page.evaluate("window.__testBridge.calls.some(x=>x[0]==='set_topmost'&&x[1].enabled===true)")
  page.locator('[data-page=settings]').click();page.locator('#backgroundTab').click()
  page.locator('#backgroundChoice').select_option('ocean');assert page.locator('#personalBackdrop').get_attribute('data-mode')=='ocean'
  page.locator('#pickBackground').click();page.wait_for_function("document.querySelector('#personalBackdrop').dataset.mode==='image'")
  assert page.evaluate("window.__testBridge.calls.some(x=>x[0]==='pick_background')")
  assert page.evaluate("getComputedStyle(document.querySelector('#personalBackdrop')).backgroundImage.startsWith('url(')")
  page.locator('#backgroundFit').select_option('contain')
  assert page.evaluate("getComputedStyle(document.querySelector('#personalBackdrop')).backgroundSize==='contain'")
  page.locator('#backgroundDim').fill('70');page.locator('#backgroundDim').dispatch_event('change')
  assert page.locator('#dimValue').inner_text()=='70%'
  page.screenshot(path=str(qa/'visual16-custom-background.png'))
  page.reload();page.wait_for_selector('#themes button',state='attached');page.wait_for_function("document.querySelector('#personalBackdrop').dataset.mode==='image'")
  page.locator('[data-page=settings]').click();page.locator('#backgroundTab').click();page.locator('#removeBackground').click()
  assert page.locator('#personalBackdrop').is_hidden()
  page.locator('[data-page=shortcuts]').click();page.locator('#recordHotkey').click()
  page.wait_for_function("window.__testBridge.status.selecting&&!window.__testBridge.status.armed")
  page.keyboard.press('F9');page.wait_for_function("document.querySelector('#hotkeyText').textContent==='F9'")
  page.locator('#restoreHotkey').click();page.wait_for_selector('#dialog');page.locator('#dialogYes').click()
  page.wait_for_function("document.querySelector('#hotkeyText').textContent==='F6'")
  # Drive actual status polling with a controlled native bridge error. No OS input.
  page.evaluate("window.__testBridge.status.phase='failed';window.__testBridge.status.reason='targetLost';window.__testBridge.status.armed=false")
  page.locator('[data-page=logs]').click();page.locator('#logFilter').select_option('error')
  page.wait_for_function("document.querySelector('#logList').textContent.trim().length>0")
  page.locator('#copyLog').click();page.wait_for_function("window.__copiedLog&&window.__copiedLog.includes('targetLost')")
  assert not page.evaluate("window.__copiedLog.includes('handle')||window.__copiedLog.includes('pid')")
  page.screenshot(path=str(qa/'visual16-live-logs.png'))
  assert not page.evaluate("window.__testBridge.calls.some(x=>x[0]==='start')")
  assert not errors,errors
  b.close()
finally:srv.shutdown()
print('PASS: pin, local background modes/native bridge/resizing/persistence/removal, shortcut record/restore, real poll event/filter/copy; no OS clicks.')
