from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from PIL import Image
import io,os,json
root=Path(__file__).resolve().parent.parent
qa=root/'qa'/'select162';qa.mkdir(parents=True,exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('"""',1)[0]
seed={'prefs.v2':{'scale':120,'theme':'liquid','language':'fa','font':'estedad','appearanceV2':True,'motion':False},'settings.v2':{'rateMode':'ms','rate':48}}
marker='select{color:#00ff00!important}select::picker-icon{background-color:#ff00ff!important;border-color:#ff00ff!important;mask:none!important;-webkit-mask:none!important}'
def pixels(image,test):
 rgb=image.convert('RGB');w,h=rgb.size
 points=[(x,y) for y in range(h) for x in range(w) if test(*rgb.getpixel((x,y)))]
 if not points:return None
 xx,yy=zip(*points);return ((min(xx)+max(xx))/2,(min(yy)+max(yy))/2,len(points))
def analyze(img,dir,dpr):
 w,h=img.size
 arrow=pixels(img,lambda r,g,b:r>=100 and b>=100 and r>g*1.4 and b>g*1.4 and abs(r-b)<90)
 label=pixels(img,lambda r,g,b:g>=95 and g>r*1.4 and g>b*1.4)
 issues=[]
 if not arrow:issues.append('missing arrow marker')
 else:
  gap=abs(arrow[1]-(h-1)/2)/dpr
  if gap>2.5:issues.append('arrow centered delta %.2f CSS px'%gap)
  expected=(arrow[0] < w/2 if dir=='rtl' else arrow[0]>w/2)
  if not expected:issues.append('wrong logical side')
 if not label:issues.append('missing label marker')
 else:
  gap=abs(label[1]-(h-1)/2)/dpr
  if gap>4.0:issues.append('label centered delta %.2f CSS px'%gap)
 return issues,arrow,label
tests=0;issues=[];errors=[];max_arrow=0.0;max_label=0.0
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  for dpr in (1,1.5):
   page=b.new_page(viewport={'width':1360,'height':1020},device_scale_factor=dpr)
   page.add_init_script(bridge);page.add_init_script("if(!localStorage.getItem('clickglass.vault.v2'))localStorage.setItem('clickglass.vault.v2',"+json.dumps(json.dumps(seed))+")")
   page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(f'http://127.0.0.1:{srv.server_port}/');page.locator('#tutorialSkip').click();page.evaluate('document.fonts.ready')
   page.add_style_tag(content=marker)
   def shot(id,theme,scale,lang,font,width):
    global tests,max_arrow,max_label
    e=page.locator('#'+id);e.scroll_into_view_if_needed();data=e.screenshot(animations='disabled')
    img=Image.open(io.BytesIO(data));pdir=page.evaluate('document.documentElement.dir')
    bad,a,l=analyze(img,pdir,dpr);tests+=1
    if a:max_arrow=max(max_arrow,abs(a[1]-(img.height-1)/2)/dpr)
    if l:max_label=max(max_label,abs(l[1]-(img.height-1)/2)/dpr)
    if bad:
     record={'id':id,'theme':theme,'scale':scale,'lang':lang,'font':font,'dpr':dpr,'width':width,'size':img.size,'arrow':a,'label':l,'issues':bad}
     issues.append(record)
     if len(issues)<=12:img.save(qa/f'bad-{len(issues)}.png')
     if os.environ.get('CLICKGLASS_RED')=='1':
      print(json.dumps(record),flush=True)
      print(e.evaluate("e=>({display:getComputedStyle(e).display,alignItems:getComputedStyle(e).alignItems,appearance:getComputedStyle(e).appearance,pickerAlign:getComputedStyle(e,'::picker-icon').alignSelf,pickerMargin:getComputedStyle(e,'::picker-icon').marginBlockStart})"),flush=True)
      raise AssertionError('repro: real pixel center mismatch')
   # Cover every theme + both liquid materials; verify all commonly used selectors at each scale, language and font.
   cases=[('liquid','clear'),('liquid','tinted'),('obsidian','tinted'),('arctic','tinted'),('aurora','tinted'),('crimson','tinted'),('oled','tinted')]
   if dpr>1:cases=[('liquid','clear'),('arctic','tinted')]
   for theme,material in cases:
    page.evaluate("""([th,m])=>{document.querySelector('[data-page=settings]').click();document.querySelector('#themeTab').click();document.querySelector('[data-theme-key='+th+']').click();if(th==='liquid')document.querySelector(m==='clear'?'#liquidClear':'#liquidTinted').click()}""",[theme,material])
    for scale in ('90','100','110','120'):
     for lang in ('fa','en'):
      for font in ('estedad','vazirmatn'):
       page.evaluate("""([s,l,f])=>{document.querySelector('[data-page=settings]').click();document.querySelector('#themeTab').click();for(const [id,v] of [['scale',s],['languagePref',l],['font',f]]){const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));}}""",[scale,lang,font])
       page.evaluate('document.fonts.ready')
       for id in ('scale','font','languagePref'):shot(id,theme,scale,lang,font,1360)
       page.evaluate("document.querySelector('#backgroundTab').click()")
       shot('backgroundChoice',theme,scale,lang,font,1360)
       if page.locator('#backgroundFit').is_visible():shot('backgroundFit',theme,scale,lang,font,1360)
       page.evaluate("document.querySelector('[data-page=workspace]').click()")
       shot('rateMode',theme,scale,lang,font,1360)
       page.evaluate("document.querySelector('[data-page=logs]').click()")
       shot('logFilter',theme,scale,lang,font,1360)
    print('DPR',dpr,theme,material,'checks',tests,'issues',len(issues),flush=True)
   # Narrow and physically scaled viewports, all scales and both scripts.
   for width,height in ((1056,1020),(810,640),(550,520)):
    page.set_viewport_size({'width':width,'height':height})
    for scale in ('90','100','110','120'):
     for lang in ('fa','en'):
      page.evaluate("""([s,l])=>{document.querySelector('[data-page=settings]').click();document.querySelector('#themeTab').click();for(const [id,v] of [['scale',s],['languagePref',l]]){const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));}}""",[scale,lang])
      shot('scale','narrow',scale,lang,'estedad',width)
      page.evaluate("document.querySelector('#backgroundTab').click()")
      shot('backgroundChoice','narrow',scale,lang,'estedad',width)
      page.evaluate("document.querySelector('[data-page=workspace]').click()")
      shot('rateMode','narrow',scale,lang,'estedad',width)
   page.close()
  b.close()
finally:srv.shutdown()
(qa/'results.json').write_text(json.dumps({'checks':tests,'issues':issues,'js_errors':errors,'max_arrow_css_px':max_arrow,'max_label_ink_css_px':max_label},indent=2),encoding='utf-8')
print('Pixel center checks',tests,'issues',len(issues),'JS',len(errors),'max arrow',max_arrow,'max label ink',max_label,flush=True)
if issues:print(json.dumps(issues[:12]),flush=True)
assert not issues and not errors


