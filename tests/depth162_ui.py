from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os, json
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parent.parent
qa=root/'qa'/'depth162';qa.mkdir(parents=True,exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root/'frontend')))
Thread(target=srv.serve_forever,daemon=True).start()
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('""")',1)[0]
seed={'prefs.v2':{'scale':120,'theme':'liquid','language':'fa','font':'estedad','appearanceV2':True,'motion':True}}
sample_js="""async ({target,expect})=>{
 const frames=[];
 document.querySelector('[data-page='+target+']').click();
 const page=document.querySelector('#page-'+target);
 const snapshot=()=>{
   const els=[...page.querySelectorAll('.glass,select')].filter(e=>e.getClientRects().length);
   return {geometry:els.map(e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height]}),
   root:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],
   animations:page.getAnimations({subtree:true}).filter(a=>a.animationName==='cg162-panel-arrive').map(a=>({current:a.currentTime,duration:a.effect.getComputedTiming().duration,progress:a.effect.getComputedTiming().progress})),
   opacity:[...page.querySelectorAll('.glass')].filter(e=>e.getClientRects().length).map(e=>getComputedStyle(e).opacity)};
 };
 frames.push(snapshot());
 const active=page.getAnimations({subtree:true}).filter(a=>a.animationName==='cg162-panel-arrive');
 await new Promise(requestAnimationFrame);frames.push(snapshot());
 if(active.length){
   const started=performance.now();
   while(active.some(a=>a.playState==='running'||a.pending)&&performance.now()-started<1800){
      await new Promise(requestAnimationFrame);frames.push(snapshot());
   }
 }
 await new Promise(requestAnimationFrame); frames.push(snapshot());
 return {frames,viewport:[innerWidth,innerHeight],visible:!page.hidden,motion:document.documentElement.dataset.motion,reduce:matchMedia('(prefers-reduced-motion: reduce)').matches};
}"""
def shown_switch(page, target, animated):
 result=page.evaluate(sample_js,{'target':target,'expect':animated})
 frames=result['frames']
 assert result['visible'],result
 assert frames[0]['geometry'],result
 if animated:
  assert any(f['animations'] for f in frames[:-1]),('panel did not actually animate',target,result)
  assert any(float(o)<.995 for f in frames[:-1] for o in f['opacity']),('no visible opacity transition',target,result)
  assert all(100<=a['duration']<=300 for f in frames for a in f['animations']),result
 else:
  assert not any(f['animations'] for f in frames),('reduced-motion still animating',target,result)
 assert not frames[-1]['animations'],('entrance has not settled',target,result)
 assert all(float(o)>.995 for o in frames[-1]['opacity']),result
 reference=frames[-1]['geometry']
 for f in frames:
  assert len(f['geometry'])==len(reference),result
  assert max(abs(x-y) for g,h in zip(f['geometry'],reference) for x,y in zip(g,h))<=1.0,('layout moved',target,result)
  assert f['root'][0]<=result['viewport'][0]+1 and f['root'][1]<=result['viewport'][1]+1,('root overflow',target,result)
 return result
def select_pref(page,id,val):
 page.locator('#'+id).select_option(val)
def nav(page,target):
 page.locator('[data-page='+target+']').click()
def motion_toggle(page,on):
 nav(page,'settings')
 page.locator('#motion').set_checked(on)
 assert page.locator('html').get_attribute('data-motion')==str(on).lower()
def install_if_unlinked(page):
 # Standalone preview also works before the parent adds the production stylesheet link.
 css=root/'frontend'/'depth162.css'
 if css.exists() and not page.locator('link[href="depth162.css"]').count():
  page.add_style_tag(content=css.read_text(encoding='utf-8'))

try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=browser.new_page(viewport={'width':1360,'height':1020}, reduced_motion='no-preference')
  page.add_init_script(bridge)
  page.add_init_script("if(!localStorage.getItem('clickglass.vault.v2'))localStorage.setItem('clickglass.vault.v2',"+json.dumps(json.dumps(seed))+")")
  errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
  page.goto(f'http://127.0.0.1:{srv.server_port}/')
  page.locator('#tutorialSkip').click()
  page.evaluate('document.fonts.ready')
  install_if_unlinked(page)
  page.wait_for_timeout(300)
  if not (root/'frontend'/'depth162.css').exists():page.screenshot(path=str(qa/'baseline-workspace.png'))
  # Baseline must fail this explicit rendered animation assertion.
  shown_switch(page,'settings',True)
  checks=0
  for theme,material in [('liquid','clear'),('liquid','tinted'),('obsidian','tinted'),('arctic','tinted'),('aurora','tinted'),('crimson','tinted'),('oled','tinted')]:
   nav(page,'settings')
   page.locator('#themeTab').click()
   page.locator('[data-theme-key='+theme+']').click()
   if theme=='liquid': page.locator('#liquidClear' if material=='clear' else '#liquidTinted').click()
   for lang,scale in [('fa','120'),('en','90')]:
    nav(page,'settings');select_pref(page,'languagePref',lang);select_pref(page,'scale',scale)
    shown_switch(page,'workspace',True);checks+=1
    # Static, composited rim and edge hierarchy on all materials, not just Liquid.
    panel=page.locator('#page-workspace .glass').first
    assert panel.evaluate("e=>getComputedStyle(e).boxShadow.includes('inset')")
    if lang=='fa':
     page.screenshot(path=str(qa/f'workspace-{theme}-{material}-120.png'))
    shown_switch(page,'logs',True);checks+=1
   print(theme,material,checks,flush=True)
  for width,height in [(1056,1020),(810,640),(550,520)]:
   page.set_viewport_size({'width':width,'height':height})
   nav(page,'settings');select_pref(page,'languagePref','fa');select_pref(page,'scale','120')
   # Narrow windows retain native panel scroll; no document overflow.
   shown_switch(page,'logs',True);checks+=1
   shown_switch(page,'settings',True);checks+=1
  page.set_viewport_size({'width':1360,'height':1020})
  nav(page,'settings');select_pref(page,'scale','120');select_pref(page,'languagePref','fa')
  page.locator('[data-theme-key=liquid]').click();page.locator('#liquidClear').click()
  # Interaction feedback: real pointer move and down, inspect transitions and fixed hit box.
  primary=page.locator('#start')
  nav(page,'workspace')
  page.wait_for_timeout(350)
  button=page.locator('#ratePlus')
  assert button.is_enabled()
  page.wait_for_timeout(200)
  before=button.bounding_box()
  page.mouse.move(before['x']+before['width']/2,before['y']+before['height']/2)
  page.wait_for_timeout(35)
  transition=button.evaluate("e=>getComputedStyle(e).transitionProperty")
  assert 'box-shadow' in transition,transition
  hover_shadow=button.evaluate("e=>getComputedStyle(e).boxShadow")
  page.mouse.down();page.wait_for_timeout(90)
  press_shadow=button.evaluate("e=>getComputedStyle(e).boxShadow")
  assert press_shadow!=hover_shadow,('no press response',hover_shadow,press_shadow)
  page.mouse.move(5,5);page.mouse.up() # release away from button; no rate change
  after=button.bounding_box()
  assert all(abs(before[k]-after[k])<=.5 for k in ('x','y','width','height'))
  page.wait_for_timeout(300)
  # Capture deterministic frames of an actual CSS animation; separate live timing above.
  nav(page,'logs');page.wait_for_timeout(300)
  page.evaluate("""()=>{document.querySelector('[data-page=workspace]').click();for(const a of document.querySelector('#page-workspace').getAnimations({subtree:true}))if(a.animationName==='cg162-panel-arrive'){a.pause();a.currentTime=0}}""")
  for i,ms in enumerate([0,60,140,220]):
   page.evaluate("""ms=>{for(const a of document.querySelector('#page-workspace').getAnimations({subtree:true}))if(a.animationName==='cg162-panel-arrive')a.currentTime=ms}""",ms)
   page.screenshot(path=str(qa/f'frame-{i}.png'),animations='allow')
  page.evaluate("""()=>{for(const a of document.querySelector('#page-workspace').getAnimations({subtree:true}))if(a.animationName==='cg162-panel-arrive')a.finish()}""")
  motion_toggle(page,False)
  shown_switch(page,'logs',False);checks+=1
  shown_switch(page,'workspace',False);checks+=1
  motion_toggle(page,True)
  page.emulate_media(reduced_motion='reduce')
  shown_switch(page,'logs',False);checks+=1
  shown_switch(page,'workspace',False);checks+=1
  page.screenshot(path=str(qa/'reduced-motion-workspace.png'))
  assert not errors,errors
  assert not page.evaluate("window.__testBridge.calls.some(x=>x[0]==='start')")
  browser.close()
finally:
 srv.shutdown()

# Contact sheet: one full-width, high-resolution before/middle/settled filmstrip.
images=[('Start / 0 ms',qa/'frame-0.png'),('60 ms',qa/'frame-1.png'),('140 ms',qa/'frame-2.png'),('Settled / 220 ms',qa/'frame-3.png')]
w=680;h=510;band=32;gap=14
sheet=Image.new('RGB',(2*w+3*gap,2*(h+band)+3*gap),'#111827')
draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',16)
for n,(label,path) in enumerate(images):
 x=gap+(n%2)*(w+gap);y=gap+(n//2)*(h+band+gap)
 im=Image.open(path).convert('RGB');im.thumbnail((w,h));sheet.paste(im,(x,y))
 draw.text((x,y+h+6),label,fill='#e8eef9',font=font)
sheet.save(qa/'motion-filmstrip.jpg',quality=92)
print('PASS',checks,'page-settle geometry and reduced-motion cases; six themes / both Liquid materials; actual hover/press feedback; no OS clicks.')

