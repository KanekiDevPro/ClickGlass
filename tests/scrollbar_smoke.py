"""Regression: the glass tab indicator must not create transient scrollbars."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import os

root = Path(__file__).resolve().parent.parent
class H(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass

server = ThreadingHTTPServer(('127.0.0.1', 0), partial(H, directory=str(root/'frontend')))
Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as p:
        brave = Path(r'C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe')
        browser = p.chromium.launch(headless=True, executable_path=os.environ.get('CLICKGLASS_TEST_BROWSER') or (str(brave) if brave.exists() else None))
        page = browser.new_page(viewport={'width': 1360, 'height': 1020})
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        page.locator('#tutorialSkip').click()
        page.evaluate('document.fonts.ready')
        cases = 0
        for lang in ('fa', 'en'):
            if page.locator('html').get_attribute('lang') != lang:
                page.locator('#lang').click()
            for source, destination in [('workspace','settings'),('profiles','settings'),('shortcuts','settings'),('history','settings'),('test','settings'),('settings','workspace')]:
                page.locator(f'[data-page={source}]').click()
                page.wait_for_timeout(450)
                measured = page.evaluate("""async destination => {
                    const nav = document.querySelector('.nav');
                    const base = nav.getBoundingClientRect().height;
                    const start = performance.now();
                    const maxima = {x:0, y:0, heightDelta:0, root:0};
                    document.querySelector('[data-page='+destination+']').click();
                    await new Promise(resolve => {
                        const tick = () => {
                            maxima.x = Math.max(maxima.x, nav.scrollWidth-nav.clientWidth);
                            maxima.y = Math.max(maxima.y, nav.scrollHeight-nav.clientHeight);
                            maxima.heightDelta = Math.max(maxima.heightDelta, Math.abs(nav.getBoundingClientRect().height-base));
                            maxima.root = Math.max(maxima.root, window.scrollY, document.documentElement.scrollHeight-innerHeight);
                            if (performance.now()-start < 650) requestAnimationFrame(tick); else resolve();
                        };
                        requestAnimationFrame(tick);
                    });
                    return maxima;
                }""", destination)
                assert all(v <= 1 for v in measured.values()), (lang,source,destination,measured)
                cases += 1
        # Smaller physical/DPI viewport must retain vertical access to content.
        page.set_viewport_size({'width':810,'height':640})
        page.locator('[data-page=settings]').click()
        for theme in ('obsidian','liquid','arctic','aurora','crimson','oled'):
            page.locator(f'[data-theme-key={theme}]').click()
            result = page.evaluate("""() => {
                const el = document.querySelector('#page-settings');
                const native = getComputedStyle(el,'::-webkit-scrollbar');
                const thumb = getComputedStyle(el,'::-webkit-scrollbar-thumb');
                const button = getComputedStyle(el,'::-webkit-scrollbar-button');
                el.scrollTop = 150;
                return {width:native.width,radius:thumb.borderRadius,button:button.display,scrolled:el.scrollTop,root:window.scrollY};
            }""")
            assert result['width']=='10px' and result['radius']=='20px' and result['button']=='none', (theme,result)
            assert result['scrolled']>0 and result['root']==0, (theme,result)
        browser.close()
        print(f'PASS {cases} animated tab transitions, six theme scrollbars and local scrolling.')
finally:
    server.shutdown()
