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
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('""")',1)[0]
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1360,'height':1020})
  page.add_init_script(bridge)
  seed={'prefs.v2':{'scale':120,'theme':'liquid','language':'fa','font':'estedad','appearanceV2':True},'settings.v2':{'position':'fixed','x':100,'y':100,'pointConfirmed':True,'button':'right','rateMode':'ms','rate':48}}
  page.add_init_script("localStorage.setItem('clickglass.vault.v2',"+json.dumps(json.dumps(seed))+")")
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.locator('#tutorialSkip').click();page.evaluate('document.fonts.ready');page.wait_for_timeout(250)
  (root/'qa').mkdir(exist_ok=True)
  page.screenshot(path=str(root/'qa'/'visual16-after-120.png'))
  errors=page.evaluate("""()=>{
   const errs=[]; const meter=document.querySelector('.meter'),value=document.querySelector('#rateDisplay'),caption=document.querySelector('[data-i18n=targetRate]');
   let a=meter.getBoundingClientRect(),v=value.getBoundingClientRect(),c=caption.getBoundingClientRect();
   if(meter.contains(caption)||v.width>a.width*.70||v.height>a.height*.42)errs.push({gauge:[a.width,v.width,v.height,c.top-a.top]});
   for(const selector of ['.configuration','.telemetry']){
    const outer=document.querySelector(selector),inner=outer.querySelector('.panel-body');
    if(!inner)errs.push({panel:selector,issue:'scrollbar on rounded shell'});
    else {const o=outer.getBoundingClientRect(),i=inner.getBoundingClientRect();if(i.top-o.top<7||o.bottom-i.bottom<7||i.left-o.left<7||o.right-i.right<7)errs.push({panel:selector,issue:'insufficient inset'});}
   }
   return errs;
  }""")
  print(json.dumps(errors),flush=True)
  assert not errors,errors
  b.close()
finally:srv.shutdown()
print('PASS visible gauge and scroll insets at 120 percent.')
