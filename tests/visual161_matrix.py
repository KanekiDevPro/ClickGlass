from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,json
root=Path(__file__).resolve().parent.parent
qa=root/'qa'/'matrix161';qa.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('""")',1)[0]
checks=0;errors=[]
measure="""() => {
 const errs=[],visible=e=>e.getClientRects().length>0&&getComputedStyle(e).visibility!=='hidden';
 const root=document.documentElement;
 if(root.scrollWidth>innerWidth+1||root.scrollHeight>innerHeight+1||scrollY!==0)errs.push('root overflow');
 for(const e of document.querySelectorAll('button:not(.tour-card button),.location-mode-content,.mode-copy,.metrics div,.shortcut-list .row,.log-row,.theme-info,.command-label')){
  if(!visible(e)||e.clientWidth===0)continue;
  if(e.scrollWidth>e.clientWidth+2)errs.push('horizontal overflow '+(e.id||e.className||e.dataset.i18n||e.tagName)+' '+(e.scrollWidth-e.clientWidth));
 }
 const meter=document.querySelector('.meter'),rate=document.querySelector('#rateDisplay');
 if(visible(meter)){const m=meter.getBoundingClientRect(),r=rate.getBoundingClientRect();if(r.width>m.width*.71||r.height>m.height*.43)errs.push('gauge number outside safe circle');}
 for(const e of document.querySelectorAll('.location-mode-content'))if(visible(e)){const parent=e.getBoundingClientRect();for(const part of e.querySelectorAll('svg,.mode-copy')){const q=part.getBoundingClientRect();if(q.left<parent.left+1||q.right>parent.right-1||q.top<parent.top||q.bottom>parent.bottom)errs.push('location icon/copy outside card');}}
 const nav=document.querySelector('.nav'),command=document.querySelector('.command-bar');if(nav.getBoundingClientRect().top<0||command.getBoundingClientRect().bottom>innerHeight+1)errs.push('shell controls outside');
 for(const e of document.querySelectorAll('.glass.configuration,.glass.telemetry,.page-card')){if(!visible(e))continue;const i=e.querySelector('.panel-body');if(!i){errs.push('missing inset panel');continue;}const a=e.getBoundingClientRect(),b=i.getBoundingClientRect();if(innerWidth>=936&&(b.left<a.left+7||b.right>a.right-7||b.top<a.top+7||b.bottom>a.bottom-7))errs.push('scroll region touches round border');}
 return errs;
}"""
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1360,'height':1020})
  page.add_init_script(bridge)
  seed={'prefs.v2':{'scale':120,'theme':'liquid','language':'fa','font':'estedad','appearanceV2':True,'motion':False},'settings.v2':{'position':'fixed','x':100,'y':100,'pointConfirmed':True,'button':'right','rateMode':'ms','rate':48},'profiles.v2':[{'name':'Everyday desktop','values':{'rate':3}},{'name':'A long profile name to test layout and wrapping','values':{'rate':10}}]}
  page.add_init_script("localStorage.setItem('clickglass.vault.v2',"+json.dumps(json.dumps(seed))+")")
  js_errors=[];page.on('pageerror',lambda err:js_errors.append(str(err)))
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.locator('#tutorialSkip').click();page.evaluate('document.fonts.ready')
  page.evaluate("window.__testBridge.layout=[{left:-1080,top:0,right:0,bottom:1920,dpi:96},{left:0,top:0,right:3440,bottom:1440,dpi:96}]")
  def state_change(page_name,mode=None):
   page.evaluate("""([section,mode])=>{document.querySelector('[data-page='+section+']').click();if(section==='workspace'&&mode){const el=document.querySelector('input[name=position][value='+mode+']');el.checked=true;el.dispatchEvent(new Event('input',{bubbles:true}));}if(section==='settings')document.querySelector('#themeTab').click();if(section==='background'){document.querySelector('[data-page=settings]').click();document.querySelector('#backgroundTab').click();}}""",[page_name if page_name!='background' else 'settings',mode])
   if page_name=='background':page.evaluate("document.querySelector('#backgroundTab').click()")
   page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
  def check_case(key,shot=False):
   global checks
   checks+=1
   issues=page.evaluate(measure)
   if issues:
    errors.append((key,issues))
    if len(errors)<=16:page.screenshot(path=str(qa/f'error-{len(errors):02}.png'))
   if shot:page.screenshot(path=str(qa/('-'.join(key)+'.png')))
  for theme,material in [('liquid','clear'),('liquid','tinted'),('obsidian','tinted'),('arctic','tinted'),('aurora','tinted'),('crimson','tinted'),('oled','tinted')]:
   page.evaluate("""theme=>{document.querySelector('[data-page=settings]').click();document.querySelector('#themeTab').click();document.querySelector('[data-theme-key='+theme+']').click()}""",theme)
   if theme=='liquid':page.evaluate("m=>document.querySelector(m==='clear'?'#liquidClear':'#liquidTinted').click()",material)
   for scale in ('90','100','110','120'):
    for lang in ('fa','en'):
     for font in ('estedad','vazirmatn'):
      page.evaluate("""([scale,lang,font])=>{document.querySelector('[data-page=settings]').click();for(const [id,value]of [['scale',scale],['languagePref',lang],['font',font]]){const el=document.getElementById(id);el.value=value;el.dispatchEvent(new Event('change',{bubbles:true}));}}""",[scale,lang,font])
      page.evaluate('document.fonts.ready')
      for section,mode in [('workspace','cursor'),('workspace','fixed'),('workspace','sequence'),('profiles',''),('shortcuts',''),('history',''),('logs',''),('test',''),('settings',''),('background','')]:
       state_change(section,mode)
       key=[theme+'-'+material,scale,lang,font,section,mode or 'base']
       # All screens rendered in every setting combination; capture every Liquid screen and all themes at max scale.
       capture=scale=='120' and font=='estedad'
       check_case(key,capture)
   print(theme,'cumulative',checks,'issues',len(errors),flush=True)
  # Smaller windows and all scales/languages with both fonts, fixed/sequence and all pages.
  page.evaluate("""()=>{document.querySelector('[data-page=settings]').click();document.querySelector('#themeTab').click();document.querySelector('[data-theme-key=liquid]').click()}""")
  for material in ('clear','tinted'):
   page.evaluate("m=>{document.querySelector('[data-page=settings]').click();document.querySelector('#themeTab').click();document.querySelector(m==='clear'?'#liquidClear':'#liquidTinted').click()}",material)
   for width,height in ((1056,1020),(810,640),(550,520)):
    page.set_viewport_size({'width':width,'height':height})
    for scale in ('90','100','110','120'):
     for lang in ('fa','en'):
      for font in ('estedad','vazirmatn'):
       page.evaluate("""([scale,lang,font])=>{document.querySelector('[data-page=settings]').click();for(const [id,value]of [['scale',scale],['languagePref',lang],['font',font]]){const el=document.getElementById(id);el.value=value;el.dispatchEvent(new Event('change',{bubbles:true}));}}""",[scale,lang,font])
       page.evaluate('document.fonts.ready')
       for section,mode in [('workspace','cursor'),('workspace','fixed'),('workspace','sequence'),('profiles',''),('shortcuts',''),('history',''),('logs',''),('test',''),('settings',''),('background','')]:
        state_change(section,mode);check_case([material,str(width),scale,lang,font,section,mode or 'base'],scale=='120' and font=='estedad')
    print(width,'cumulative',checks,'issues',len(errors),flush=True)
  (qa/'results.json').write_text(json.dumps({'checks':checks,'errors':errors,'js_errors':js_errors},indent=2),encoding='utf-8')
  b.close()
finally:srv.shutdown()
print('Checked',checks,'rendered combinations. Geometry errors:',len(errors),'JS errors:',len(js_errors),flush=True)
if errors:print(json.dumps(errors[:20]),flush=True)
assert not errors and not js_errors
