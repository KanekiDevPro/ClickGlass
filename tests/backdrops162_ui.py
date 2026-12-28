from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os, json, io
from PIL import Image, ImageDraw, ImageChops
root=Path(__file__).resolve().parent.parent
qa=root/'qa'/'backdrops162';qa.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')))
Thread(target=srv.serve_forever,daemon=True).start()
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('"""',1)[0]
im=Image.new('RGB',(640,360),(22,44,65));d=ImageDraw.Draw(im)
d.ellipse((40,20,360,340),fill=(100,120,142));d.rectangle((380,40,600,320),fill=(25,88,140))
buf=io.BytesIO();im.save(buf,format='PNG')
bridge=bridge.replace("if(name==='get_hotkey')","if(name==='pick_background')return "+json.dumps(list(buf.getvalue()))+";if(name==='set_topmost')return null;if(name==='get_hotkey')")
seed={'prefs.v2':{'scale':120,'theme':'liquid','language':'fa','font':'estedad','appearanceV2':True,'motion':False}}
vals=('theme','mist','ocean','dusk','graphite','plain')
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1360,'height':1020})
  page.add_init_script(bridge);page.add_init_script("if(!localStorage.getItem('clickglass.vault.v2'))localStorage.setItem('clickglass.vault.v2',"+json.dumps(json.dumps(seed))+")")
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.locator('#tutorialSkip').click();page.evaluate('document.fonts.ready')
  def settings():
   page.locator('[data-page=settings]').click();page.locator('#backgroundTab').click()
  settings()
  assert page.locator('#backgroundSwatches [data-backdrop-key]').count()==6,'six visual swatches missing'
  def sync(val):
   assert page.locator('#backgroundChoice').input_value()==val
   assert page.locator('#personalBackdrop').get_attribute('data-mode')==val
   assert page.locator('#personalBackdrop').is_hidden()==(val=='theme')
   chosen=page.locator('#backgroundSwatches [aria-pressed=true]')
   assert chosen.count()==(0 if val=='image' else 1)
   if val!='image':assert chosen.get_attribute('data-backdrop-key')==val
  pictures=[]
  for val in vals:
   sw=page.locator(f'[data-backdrop-key={val}]')
   sw.click();sync(val)
   preview=sw.locator('.backdrop-art')
   if val!='theme':
    assert preview.evaluate("e=>getComputedStyle(e).backgroundImage")==page.locator('#personalBackdrop').evaluate("e=>getComputedStyle(e).backgroundImage"),f'{val} pattern mismatch'
   pictures.append(Image.open(io.BytesIO(preview.screenshot())).convert('RGB').resize((96,48)))
  for i,a in enumerate(pictures):
   for j,other in enumerate(pictures[:i]):
    # Compare the luminance pattern after subtracting the mean, rather than merely different hues.
    import statistics
    av=list(a.convert('L').tobytes());bv=list(other.convert('L').tobytes())
    am=statistics.mean(av);bm=statistics.mean(bv)
    diff=statistics.mean(abs((x-am)-(y-bm)) for x,y in zip(av,bv))
    assert diff>=1.5,(vals[i],vals[j],diff)
  page.locator('#backgroundChoice').select_option('dusk');sync('dusk')
  page.screenshot(path=str(qa/'swatches-fa-120.png'))
  page.reload();page.wait_for_function("document.querySelector('#personalBackdrop').dataset.mode==='dusk'");settings();sync('dusk')
  page.locator('#pickBackground').click();page.wait_for_function("document.querySelector('#personalBackdrop').dataset.mode==='image'");sync('image')
  assert page.locator('#backgroundPreview').is_visible()
  page.locator('#backgroundFit').select_option('contain')
  page.locator('#backgroundDim').fill('70');page.locator('#backgroundDim').dispatch_event('change')
  page.locator('#backgroundBlur').fill('10');page.locator('#backgroundBlur').dispatch_event('change')
  page.reload();page.wait_for_function("document.querySelector('#personalBackdrop').dataset.mode==='image'");settings();sync('image')
  assert page.locator('#backgroundFit').input_value()=='contain'
  assert page.locator('#backgroundDim').input_value()=='70'
  assert page.locator('#backgroundBlur').input_value()=='10'
  dims=page.locator('#backgroundPane').evaluate("e=>{let p=e.closest('.panel-body');return [p.scrollHeight,p.clientHeight]}");assert dims[0]<=dims[1]+2,('full-size 120% photo controls require scroll',dims)
  page.screenshot(path=str(qa/'photo-fa-120.png'))
  page.locator('[data-backdrop-key=mist]').click();sync('mist')
  assert page.locator('#backgroundFit').is_disabled()
  page.locator('#backgroundChoice').select_option('image');sync('image')
  page.locator('#removeBackground').click();sync('theme')
  for language in ('fa','en'):
   page.locator('#languagePref').select_option(language)
   for width,height in ((1360,1020),(1000,740),(740,640)):
    page.set_viewport_size({'width':width,'height':height})
    assert page.locator('#backgroundSwatches').evaluate("""e=>[...e.querySelectorAll('button')].every(b=>{let r=b.getBoundingClientRect();return b.scrollWidth<=b.clientWidth+2&&r.width>90&&b.querySelector('.backdrop-art').getBoundingClientRect().height>=34;})"""),f'{language}/{width}: clipped swatch'
    assert page.locator('#backgroundPane').evaluate("e=>e.scrollWidth<=e.clientWidth+2"),f'{language}/{width}: horizontal overflow'
    page.locator('[data-backdrop-key=plain]').scroll_into_view_if_needed()
    page.screenshot(path=str(qa/f'swatches-{language}-{width}-120.png'))
  page.set_viewport_size({'width':1360,'height':1020})
  page.locator('#themeTab').click();page.locator('[data-theme-key=arctic]').click()
  page.locator('#backgroundTab').click();page.locator('[data-backdrop-key=mist]').click();sync('mist')
  assert page.locator('[data-backdrop-key=mist] .backdrop-art').evaluate("e=>getComputedStyle(e,'::after').backgroundColor")==page.locator('#personalBackdrop').evaluate("e=>getComputedStyle(e,'::after').backgroundColor")
  page.screenshot(path=str(qa/'swatches-arctic-en-120.png'))
  page.locator('#themeTab').click();page.locator('[data-theme-key=liquid]').click();page.locator('#liquidClear').click()
  page.locator('#backgroundTab').click();page.locator('[data-backdrop-key=ocean]').click();sync('ocean')
  page.screenshot(path=str(qa/'swatches-clear-en-120.png'))
  assert not errors,errors
  assert not page.evaluate("window.__testBridge.calls.some(x=>x[0]==='start')")
  b.close()
finally:srv.shutdown()
print('PASS six distinct shared patterns; synchronized cards and dropdown; persisted selection, photo and adjustments; RTL/LTR 120% at three viewport sizes; no click injection.')

