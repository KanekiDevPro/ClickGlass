from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import os,json
root=Path(__file__).resolve().parent.parent
qa=root/'qa'/'picker161';qa.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('"""',1)[0]
seed={'prefs.v2':{'scale':120,'theme':'liquid','language':'fa','font':'estedad','appearanceV2':True,'motion':False},'settings.v2':{'position':'sequence','points':[{'x':100,'y':100,'kind':'single','repeats':1},{'x':200,'y':200,'kind':'double','interval':500,'repeats':2},{'x':1920,'y':100,'kind':'inherit','repeats':1}]}}
checks=0;issues=[]
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1360,'height':1020})
  page.add_init_script(bridge);page.add_init_script("if(!localStorage.getItem('clickglass.vault.v2'))localStorage.setItem('clickglass.vault.v2',"+json.dumps(json.dumps(seed))+")")
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.locator('#tutorialSkip').click()
  for theme,material in [('liquid','clear'),('liquid','tinted'),('obsidian','tinted'),('arctic','tinted'),('aurora','tinted'),('crimson','tinted'),('oled','tinted')]:
   page.locator('[data-page=settings]').click();page.locator('#themeTab').click();page.locator('[data-theme-key='+theme+']').click()
   if theme=='liquid':page.locator('#liquidClear' if material=='clear' else '#liquidTinted').click()
   for scale in ('90','100','110','120'):
    for lang in ('en','fa'):
     for font in ('estedad','vazirmatn'):
      page.locator('[data-page=settings]').click()
      for id,val in [('scale',scale),('languagePref',lang),('font',font)]:page.locator('#'+id).select_option(val)
      page.locator('[data-page=logs]').click()
      e=page.locator('#logFilter');e.select_option('all');e.click()
      assert e.evaluate("e=>e.matches(':open')&&getComputedStyle(e).appearance==='base-select'")
      assert e.evaluate("e=>parseFloat(getComputedStyle(e,'::picker(select)').borderTopLeftRadius)")>=10
      if scale=='120' and font=='estedad':page.screenshot(path=str(qa/f'{theme}-{material}-{lang}.png'))
      page.keyboard.press('End');page.keyboard.press('Enter')
      assert e.input_value()=='error'
      checks+=1
   print(theme,material,checks,flush=True)
  for width,height in ((1360,1020),(1056,1020),(810,640),(550,520)):
   page.set_viewport_size({'width':width,'height':height})
   for scale in ('90','100','110','120'):
    for lang in ('fa','en'):
     for font in ('estedad','vazirmatn'):
      page.locator('[data-page=settings]').click()
      page.evaluate("""([scale,lang,font])=>{for(const [id,val]of [['scale',scale],['languagePref',lang],['font',font]]){const e=document.getElementById(id);e.value=val;e.dispatchEvent(new Event('change',{bubbles:true}));}}""",[scale,lang,font])
      page.locator('[data-page=workspace]').click()
      page.evaluate("document.querySelector('input[name=position][value=sequence]').checked=true;document.querySelector('input[name=position][value=sequence]').dispatchEvent(new Event('input',{bubbles:true}))")
      assert page.locator('#pointList li:not(.hint)').count()==3
      bad=page.evaluate("""()=>[...document.querySelectorAll('#pointList li:not(.hint)')].flatMap(row=>{const r=row.getBoundingClientRect(),info=row.querySelector('.point-info').getBoundingClientRect(),buttons=[...row.querySelectorAll('button')].map(b=>b.getBoundingClientRect());return buttons.some((b,i)=>b.left<r.left||b.right>r.right||b.top<info.bottom+3||b.bottom>r.bottom||buttons.some((c,j)=>i!==j&&Math.min(b.right,c.right)>Math.max(b.left,c.left)+1))?[r.width]:[];})""")
      if bad:issues.append([width,scale,lang,font,bad])
      if scale=='120' and font=='estedad' and width>=1056:
       page.locator('#pointList').scroll_into_view_if_needed();page.screenshot(path=str(qa/f'points-{width}-{lang}.png'))
      checks+=1
  assert not issues,issues
  assert not errors,errors
  assert not page.evaluate("window.__testBridge.calls.some(x=>x[0]==='start')")
  b.close()
finally:srv.shutdown()
print('PASS',checks,'open picker keyboard and populated point-list layout combinations.')

