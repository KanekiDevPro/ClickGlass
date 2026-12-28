from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os, json, io
from PIL import Image
root=Path(__file__).resolve().parent.parent
qa=root/'qa'/'controls163';qa.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')))
Thread(target=srv.serve_forever,daemon=True).start()
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('"""',1)[0]
buf=io.BytesIO();Image.new('RGB',(200,120),(60,90,120)).save(buf,format='PNG')
bridge=bridge.replace("if(name==='get_hotkey')","if(name==='pick_background')return "+json.dumps(list(buf.getvalue()))+";if(name==='get_hotkey')")
seed={'prefs.v2':{'scale':100,'theme':'liquid','language':'fa','font':'estedad','appearanceV2':True,'motion':False}}
issues=[];checks=0;errors=[]
measure="""(mode)=>{const e=id=>document.querySelector(id), r=x=>x.getBoundingClientRect(), css=x=>getComputedStyle(x), vis=x=>x.getClientRects().length>0, err=[];
const card=e(mode==='point'?'.location-config':'.background-file'), head=card.querySelector(mode==='point'?'.location-box-head':'.background-photo-head');
const title=head.firstElementChild,status=head.lastElementChild, ref=e('#start'), buttons=mode==='point'?[e('#pickScreen')]:[e('#pickBackground'),e('#removeBackground'),e('#useBackgroundPhoto')].filter(vis);
const c=r(card),h=r(head);
if(parseFloat(css(card).paddingInlineStart)<12||parseFloat(css(card).paddingInlineEnd)<12)err.push('card padding below 12px');
if(parseFloat(css(card).borderTopLeftRadius)<16)err.push('card radius does not contain the control radius');
if(r(status).top<r(title).bottom+2)err.push('status competes with title');
if(buttons.some(b=>Math.abs(parseFloat(css(b).fontSize)-parseFloat(css(document.documentElement).fontSize)*.92)>0.1))err.push('button text differs from regular control');
for(const b of buttons){const q=r(b);if(q.left<c.left+11||q.right>c.right-11||q.height+1<parseFloat(css(ref).minHeight)||b.scrollWidth>b.clientWidth+1)err.push('button geometry '+b.id);}
if(mode==='photo'){const [a,b]=buttons.map(r);if(Math.abs(a.width-b.width)>1||Math.abs(a.height-b.height)>1||Math.abs(a.top-b.top)>1)err.push('choose/remove unequal');}
if(mode==='point'){const summary=e('#advancedCoords summary');if(r(summary).height<30)err.push('advanced disclosure target too short');}
if(card.scrollWidth>card.clientWidth+2)err.push('card overflow');
return err;}"""
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1360,'height':1020})
  page.add_init_script(bridge);page.add_init_script("localStorage.setItem('clickglass.vault.v2',"+json.dumps(json.dumps(seed))+")")
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.locator('#tutorialSkip').click();page.evaluate('document.fonts.ready')
  for theme,material in [('liquid','clear'),('liquid','tinted'),('oled','tinted'),('arctic','tinted'),('obsidian','tinted'),('aurora','tinted'),('crimson','tinted')]:
   page.evaluate("""([t,m])=>{document.querySelector('[data-page=settings]').click();document.querySelector('#themeTab').click();document.querySelector('[data-theme-key='+t+']').click();if(t==='liquid')document.querySelector(m==='clear'?'#liquidClear':'#liquidTinted').click()}""",[theme,material])
   for scale in ('90','100','110','120'):
    for lang in ('fa','en'):
     for font in ('estedad','vazirmatn'):
      page.evaluate("""([s,l,f])=>{document.querySelector('[data-page=settings]').click();for(const [id,v] of [['scale',s],['languagePref',l],['font',f]]){const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}))}}""",[scale,lang,font])
      page.evaluate('document.fonts.ready')
      for width,height in ((1360,1020),(1056,820),(810,640)):
       page.set_viewport_size({'width':width,'height':height})
       for mode in ('point','photo'):
        page.evaluate("""mode=>{if(mode==='point'){document.querySelector('[data-page=workspace]').click();const x=document.querySelector('input[name=position][value=fixed]');x.checked=true;x.dispatchEvent(new Event('input',{bubbles:true}));}else{document.querySelector('[data-page=settings]').click();document.querySelector('#backgroundTab').click()}}""",mode)
        page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        result=page.evaluate(measure,mode);checks+=1
        if result:issues.append([theme,material,scale,lang,font,width,mode,result])
        if width==1360 and lang=='fa' and font=='estedad' and theme in ('liquid','oled') and material!='clear':
         page.locator('.location-config' if mode=='point' else '.background-file').screenshot(path=str(qa/f'{theme}-{scale}-{mode}.png'))
       if os.environ.get('CG_RED') and issues:break
      if os.environ.get('CG_RED') and issues:break
     if os.environ.get('CG_RED') and issues:break
    if os.environ.get('CG_RED') and issues:break
   if os.environ.get('CG_RED') and issues:break
  if not os.environ.get('CG_RED'):
   page.set_viewport_size({'width':1360,'height':1020})
   page.locator('#pickBackground').click();page.wait_for_function("document.querySelector('#personalBackdrop').dataset.mode==='image'")
   assert not page.evaluate(measure,'photo')
   page.locator('[data-backdrop-key=mist]').click()
   assert page.locator('#useBackgroundPhoto').is_visible()
   page.locator('#pickBackground').focus();page.keyboard.press('Tab');assert page.locator('#removeBackground').evaluate('e=>document.activeElement===e');page.keyboard.press('Tab');assert page.locator('#useBackgroundPhoto').evaluate('e=>document.activeElement===e')
   assert not page.evaluate(measure,'photo')
   page.locator('#useBackgroundPhoto').click();assert page.locator('#backgroundChoice').input_value()=='image'
   page.locator('#removeBackground').click();assert page.locator('#backgroundChoice').input_value()=='theme'
  assert not page.evaluate("window.__testBridge.calls.some(x=>x[0]==='start')")
  b.close()
finally:srv.shutdown()
(qa/'results.json').write_text(json.dumps({'checks':checks,'issues':issues,'js_errors':errors},indent=2),encoding='utf-8')
print('Checks:',checks,'issues:',len(issues),'JS errors:',len(errors));print(json.dumps(issues[:8]))
assert not issues and not errors
