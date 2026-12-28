from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from PIL import Image,ImageDraw,ImageFont
import io,os,json
root=Path(__file__).resolve().parent.parent
qa=root/'qa'/'select162';qa.mkdir(exist_ok=True,parents=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
bridge=(root/'tests/selector_smoke.py').read_text(encoding='utf-8').split('page.add_init_script("""',1)[1].split('"""',1)[0]
img=Image.new('RGB',(200,120),(40,80,100));buf=io.BytesIO();img.save(buf,format='PNG')
bridge=bridge.replace("if(name==='get_hotkey')","if(name==='pick_background')return "+json.dumps(list(buf.getvalue()))+";if(name==='get_hotkey')")
seed={'prefs.v2':{'scale':120,'theme':'liquid','language':'fa','font':'estedad','appearanceV2':True,'motion':False},'settings.v2':{'rateMode':'ms','rate':48,'position':'sequence','points':[{'x':100,'y':100}]}}
marker='select{color:#00ff00!important}select::picker-icon{background-color:#ff00ff!important;border-color:#ff00ff!important;mask:none!important;-webkit-mask:none!important}'
def center(image,test):
 rgb=image.convert('RGB');w,h=rgb.size;ys=[y for y in range(h) for x in range(w) if test(*rgb.getpixel((x,y)))]
 assert ys,'marker not present'
 return abs((min(ys)+max(ys))/2-(h-1)/2)
count=0;imgs=[]
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  b=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  page=b.new_page(viewport={'width':1360,'height':1020})
  page.add_init_script(bridge);page.add_init_script("if(!localStorage.getItem('clickglass.vault.v2'))localStorage.setItem('clickglass.vault.v2',"+json.dumps(json.dumps(seed))+")")
  page.goto(f'http://127.0.0.1:{srv.server_port}/');page.locator('#tutorialSkip').click()
  def verify(e,name,save):
   global count
   e.scroll_into_view_if_needed()
   if save:imgs.append((name,Image.open(io.BytesIO(e.screenshot(animations='disabled'))).convert('RGB')))
   style=page.add_style_tag(content=marker)
   im=Image.open(io.BytesIO(e.screenshot(animations='disabled')))
   delta=center(im,lambda r,g,b:r>100 and b>100 and r>g*1.4 and b>g*1.4 and abs(r-b)<90)
   label=center(im,lambda r,g,b:g>=95 and g>r*1.4 and g>b*1.4)
   assert delta<=2.5 and label<=3.0,(name,delta,label)
   style.evaluate('e=>e.remove()');count+=1
  for scale in ('90','100','110','120'):
   for lang in ('fa','en'):
    page.evaluate("""([s,l])=>{document.querySelector('[data-page=settings]').click();document.querySelector('#themeTab').click();for(const [id,v] of [['scale',s],['languagePref',l]]){const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));}}""",[scale,lang])
    e=page.locator('#scale');verify(e,f'{lang} {scale}% - closed',True)
    e=page.locator('#scale');e.click();assert e.evaluate("e=>e.matches(':open')")
    verify(e,f'{lang} {scale}% - open',False);page.keyboard.press('Escape')
    page.locator('#tutorialReplay').click();page.wait_for_selector('#tutorialLanguage',state='visible')
    verify(page.locator('#tutorialLanguage'),f'{lang} {scale}% tutorial',False);page.locator('#tutorialSkip').click()
    page.locator('[data-page=workspace]').click()
    page.evaluate("document.querySelector('input[name=position][value=sequence]').checked=true;document.querySelector('input[name=position][value=sequence]').dispatchEvent(new Event('input',{bubbles:true}))")
    page.locator('#pointList li button').nth(2).click();page.wait_for_selector('#pointKind',state='visible')
    verify(page.locator('#pointKind'),f'{lang} {scale}% point type',False);page.locator('#dialogNo').click()
    e=page.locator('#rateMode');verify(e,f'{lang} {scale}% rate',True)
    page.locator('[data-page=settings]').click();page.locator('#backgroundTab').click()
    if page.locator('#backgroundChoice').input_value()!='image':
     page.locator('#pickBackground').click();page.wait_for_function("document.querySelector('#personalBackdrop').dataset.mode==='image'")
    verify(page.locator('#backgroundFit'),f'{lang} {scale}% custom photo fit',False)
  b.close()
finally:srv.shutdown()
w=400;h=85;canvas=Image.new('RGB',(4*w+5*10,4*h+5*10+40),'#121b29');d=ImageDraw.Draw(canvas)
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',12);title=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',18)
d.text((12,8),'ClickGlass 1.6.2 - actual closed controls, both scripts and every interface scale',font=title,fill='#e4edf8')
for i,(name,img) in enumerate(imgs):
 x=10+(i%4)*(w+10);y=40+(i//4)*(h+10)+10
 d.text((x+4,y),name,font=font,fill='#cddbeb');canvas.paste(img,(x+(w-img.width)//2,y+22))
canvas.save(root.parent/'ClickGlass-1.6.2-Control-QA.png')
print('PASS',count,'additional closed/open and dialog pixel checks; actual unmodified control screenshots saved.')

