from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
import os
root=Path(__file__).resolve().parent.parent
qa=root/'qa';qa.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root/'frontend')));Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'
try:
 with sync_playwright() as p:
  brave=Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
  browser=p.chromium.launch(headless=True,executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
  for lang in ('fa','en'):
   for width,height in ((1360,1020),(810,640),(550,520)):
    page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url);page.wait_for_selector('#tutorialDialog',state='visible')
    assert page.locator('#tutorialVisual').count()==0,'Decorative star must not be present'
    page.locator('#tutorialLanguage').select_option(lang)
    assert page.locator('#tutorialNext').inner_text() in ['شروع آموزش','Start tutorial']
    assert page.locator('#start').is_disabled()
    page.locator('#tutorialNext').click()
    expected=[('.field.speed','workspace'),('.field.duo','workspace'),('.location-modes','workspace'),('.field:has(legend[data-i18n=runLimit])','workspace'),('.command-buttons','workspace'),('#presetList','profiles'),('.shortcut-list','shortcuts'),('#page-history .page-card','history'),('.test-card','test'),('#page-settings .page-card','settings')]
    for i,(target,section) in enumerate(expected):
     assert page.locator(f'#page-{section}').is_visible(),(i,section)
     assert page.locator('#tourSpotlight').is_visible(),i
     assert page.locator('#tutorialDialog').get_attribute('data-target')==target,(i,target)
     assert page.locator('#start').is_disabled()
     rect=page.locator('#tourSpotlight').bounding_box();card=page.locator('#tutorialCard').bounding_box()
     assert rect and rect['width']>0 and rect['height']>0,(i,rect)
     assert card and card['x']>=-1 and card['y']>=-1 and card['x']+card['width']<=width+1 and card['y']+card['height']<=height+1,(i,card,width,height)
     if width==1360 and lang=='fa' and i in (0,2,4,5,9):page.screenshot(path=str(qa/f'Tour-FA-{i+1}.png'))
     if i==2:
      page.locator('#tutorialBack').click();assert page.locator('#tutorialDialog').get_attribute('data-target')==expected[1][0]
      page.locator('#tutorialNext').click()
     page.locator('#tutorialNext').click()
    assert not page.locator('#tutorialDialog').is_visible()
    assert page.locator('#page-workspace').is_visible()
    page.reload();page.wait_for_selector('#themes button',state='attached');assert not page.locator('#tutorialDialog').is_visible()
    page.locator('[data-page=settings]').click();page.locator('#tutorialReplay').click();page.locator('#tutorialNext').click();page.locator('#tutorialSkip').click()
    assert not page.locator('#tutorialDialog').is_visible()
    assert not errors,errors
    page.close()
  browser.close()
finally:srv.shutdown()
print('PASS guided tour: 6 viewport/language pairs × 10 real target steps, next/back/skip/replay, no click starts, card bounds and native-like spotlight.')

