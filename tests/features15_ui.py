from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import os,json
root=Path(__file__).resolve().parent.parent
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('""")',1)[0]
bridge=bridge.replace("if(name==='get_hotkey')","if(name==='export_backup')return true;if(name==='import_backup')return JSON.stringify({version:1,kind:'clickglass-profile',profile:{name:'Imported',values:{rate:5}}});if(name==='get_hotkey')")
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=browser.new_page(viewport={'width':1360,'height':1020})
  page.add_init_script(bridge);errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.locator('#tutorialSkip').click();page.wait_for_function("window.__testBridge.status.armed")
  assert 'CPS' in page.locator('#commandHint').inner_text()
  page.locator('input[name=position][value=sequence]').check()
  page.locator('#advancedCoords summary').click();page.locator('#x').fill('100');page.locator('#y').fill('200');page.locator('#addPoint').click()
  page.locator('#pointList li').first.locator('button').nth(2).click()
  page.wait_for_selector('#pointEditFields')
  assert not page.evaluate('window.__testBridge.status.armed')
  page.locator('#pointKind').select_option('long');page.locator('#pointInterval').fill('10');page.locator('#dialogYes').click()
  assert page.locator('#dialog').is_visible() and page.locator('#pointEditError').inner_text()
  page.locator('#pointInterval').fill('400');page.locator('#pointRepeats').fill('3');page.locator('#dialogYes').click()
  page.wait_for_selector('#dialog',state='hidden');page.wait_for_function('window.__testBridge.status.armed')
  opts=page.evaluate("window.__testBridge.calls.filter(x=>x[0]==='apply_config'&&x[1].config).at(-1)[1].config.sequence_steps[0]")
  assert opts=={'kind':'long','interval_ms':400,'repeats':3},opts
  page.locator('[data-page=profiles]').click();page.locator('#profileName').fill('Sequence');page.locator('#saveProfile').click();page.wait_for_selector('#profileList .list-item')
  page.locator('#profileList .list-item').first.locator('button').nth(3).click()
  page.wait_for_function("window.__testBridge.calls.some(x=>x[0]==='export_backup')")
  payload=page.evaluate("JSON.parse(window.__testBridge.calls.filter(x=>x[0]==='export_backup').at(-1)[1].payload)")
  assert payload['kind']=='clickglass-profile' and payload['profile']['values']['points'][0]['repeats']==3
  page.locator('#importProfile').click();page.wait_for_selector('#dialog');page.locator('#dialogYes').click()
  page.wait_for_function("document.querySelector('#profileCount').textContent==='2'")
  assert page.locator('#profileList .list-item').count()==2
  page.locator('[data-page=settings]').click();page.locator('.about-card summary').click();page.locator('#copyDiagnostic').click()
  assert 'ClickGlass 1.6.4' in page.locator('#diagnosticPreview').input_value()
  assert 'handle' not in page.locator('#diagnosticPreview').input_value()
  assert not page.evaluate("window.__testBridge.calls.some(x=>x[0]==='start')")
  assert not errs,errs
  browser.close()
finally:srv.shutdown()
print('PASS run summary, per-point editor validation, single profile export/import, About and diagnostics; no OS input.')
