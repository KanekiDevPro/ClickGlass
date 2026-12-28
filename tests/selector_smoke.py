from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os
root=Path(__file__).resolve().parent.parent
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1408,'height':1026})
  # Controlled bridge exercises frontend state without OS clicks.
  page.add_init_script("""(() => {
    let status={phase:'idle',actions:0,physical_clicks:0,elapsed_ms:0,remaining_ms:0,remaining_actions:null,reason:'',safety:true,armed:false,revision:0,session_id:0,session_config:null,in_action:false,selecting:false};
    let pick={serial:0,active:false,purpose:'',value:null,error:null,remaining_ms:0,live:null};
    window.__testBridge={get status(){return status},get pick(){return pick},calls:[],layout:[{left:-1920,top:0,right:0,bottom:1080,dpi:96},{left:0,top:0,right:2560,bottom:1440,dpi:144}],finish(value,error=null){pick={...pick,active:false,value,error};status={...status,selecting:false,armed:false,revision:status.revision+1}}};
    window.__TAURI__={core:{invoke:async(name,args={})=>{
      window.__testBridge.calls.push([name,args]);
      if(name==='status')return {...status};
      if(name==='get_hotkey')return 'F6';
      if(name==='capture_available')return true;
      if(name==='screen_layout')return window.__testBridge.layout;
      if(name==='latest_capture')return {...pick};
      if(name==='apply_config'){if(status.selecting)throw 'selecting';status={...status,revision:args.revision,armed:!!args.config};return;}
      if(name==='begin_capture'||name==='show_point'||name==='begin_screen_pick'){if(status.selecting)throw 'selecting';status={...status,selecting:true,armed:false,revision:status.revision+1};pick={serial:pick.serial+1,active:true,purpose:name==='show_point'?'preview':name==='begin_screen_pick'?'screen':args.purpose,value:null,error:null,remaining_ms:30000,live:{x:155,y:240}};return pick.serial;}
      if(name==='cancel_capture'||name==='stop'){window.__testBridge.finish(null,'captureCancelled');return;}
      if(name==='start'){if(status.selecting||!status.armed)throw 'selecting';return;}
      return null;
    }}};
  })()""")
  page.goto(f'http://127.0.0.1:{srv.server_port}/')
  page.wait_for_selector('#tutorialDialog',state='visible')
  assert not page.evaluate('window.__testBridge.status.armed')
  assert page.locator('#start').is_disabled()
  page.locator('#tutorialSkip').click()
  page.wait_for_selector('#locationMap',state='attached',timeout=3000)
  page.wait_for_function("window.__testBridge.status.armed")
  page.locator('[data-page=profiles]').click()
  page.locator('[data-preset=daily]').click();page.wait_for_selector('#dialog',state='visible')
  assert not page.evaluate('window.__testBridge.status.armed')
  assert page.locator('#start').is_disabled()
  page.locator('#dialogNo').click();page.wait_for_function('window.__testBridge.status.armed')
  page.locator('[data-page=workspace]').click()
  page.locator('input[name=position][value=fixed]').check();page.locator('#advancedCoords summary').click()
  page.wait_for_function("document.querySelector('#start').disabled")
  page.locator('#pickScreen').click()
  page.wait_for_function("window.__testBridge.status.selecting")
  assert page.locator('#start').is_disabled()
  assert page.locator('#captureBanner').is_visible()
  assert page.evaluate("window.__testBridge.calls.some(x=>x[0]==='begin_screen_pick')")
  page.evaluate("window.__testBridge.finish({x:-200,y:230,target:{handle:55,pid:42,title:'Test receiver'}})")
  page.wait_for_function("document.querySelector('#x').value==='-200' && !document.querySelector('#captureBanner').hidden===false && window.__testBridge.status.armed")
  assert page.locator('#y').input_value()=='230'
  page.locator('#lockWindow').check()
  page.locator('#selectWindow').click()
  page.wait_for_function("window.__testBridge.status.selecting")
  page.evaluate("window.__testBridge.finish({x:100,y:100,target:{handle:55,pid:42,title:'Test receiver'}})")
  page.wait_for_function("window.__testBridge.status.armed")
  assert page.locator('#x').input_value()=='-200','Selecting a window must not change point coordinates'
  page.locator('#lockWindow').uncheck()
  page.locator('input[name=position][value=sequence]').check()
  page.locator('#x').fill('100');page.locator('#y').fill('110');page.locator('#addPoint').click()
  page.locator('#x').fill('300');page.locator('#y').fill('310');page.locator('#addPoint').click()
  assert page.locator('#pointList li').count()==2
  page.locator('#pointList li').nth(1).locator('button').first.click()
  assert '300' in page.locator('#pointList li').first.inner_text()
  page.locator('#capture').click();page.wait_for_function("window.__testBridge.status.selecting")
  page.locator('#cancelCapture').click();page.wait_for_function("!window.__testBridge.status.selecting")
  page.wait_for_selector('#captureBanner',state='hidden')
  assert page.locator('#pointList li').count()==2,'Cancelled selection must not add a point'
  page.evaluate("window.__testBridge.layout=[{left:0,top:0,right:1000,bottom:900,dpi:120}]")
  page.wait_for_function("document.querySelector('#start').disabled",timeout=5000)
  assert page.locator('#confirmSequence').is_visible()
  assert not page.evaluate("window.__testBridge.calls.some(x=>x[0]==='start')")
  b.close()
finally:srv.shutdown()
print('PASS selector UI: explicit capture/cancel, no starts while selecting, window target does not overwrite point, ordering, topology revalidation.')
