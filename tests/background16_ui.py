"""Headless browser integration for the local wallpaper service; no native input."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import os, json

root = Path(__file__).resolve().parent.parent
csp = json.loads((root / 'src-tauri' / 'tauri.conf.json').read_text(encoding='utf-8-sig'))['app']['security']['csp']
class Quiet(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Content-Security-Policy',csp)
        super().end_headers()
    def log_message(self, *args):
        pass
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(root / "frontend")))
Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as p:
        brave = Path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
        browser = p.chromium.launch(headless=True, executable_path=os.environ.get("CLICKGLASS_TEST_BROWSER") or (str(brave) if brave.exists() else None))
        page = browser.new_page()
        page.goto(f"http://127.0.0.1:{server.server_port}/model.js")
        result = page.evaluate("""async () => {
          const {prepareBackground,saveBackground,loadBackground,clearBackground,BACKGROUND_LIMITS} = await import('/background.js');
          const canvas = document.createElement('canvas');
          canvas.width = 2400;canvas.height=1600;
          const ctx=canvas.getContext('2d');
          const gradient=ctx.createLinearGradient(0,0,2400,1600);
          gradient.addColorStop(0,'#2f78bc');gradient.addColorStop(1,'#52234f');
          ctx.fillStyle=gradient;ctx.fillRect(0,0,2400,1600);
          const results=[];
          for (const type of ['image/png','image/jpeg','image/webp']) {
            const blob=await new Promise(resolve=>canvas.toBlob(resolve,type,0.9));
            if(blob.type!==type) throw Error('fixture browser does not support '+type);
            const input=type==='image/jpeg'?Array.from(new Uint8Array(await blob.arrayBuffer())):blob;
            const item=await prepareBackground(input);
            if(item.width!==1620||item.height!==1080) throw Error('unexpected normalized dimensions '+JSON.stringify(item));
            if(!item.dataUrl.startsWith('data:image/jpeg;base64,')||item.dataUrl.length>BACKGROUND_LIMITS.outputChars) throw Error('unsafe output');
            const binary=Uint8Array.from(atob(item.dataUrl.split(',')[1]),x=>x.charCodeAt(0));
            const bitmap=await createImageBitmap(new Blob([binary],{type:'image/jpeg'}));
            if(bitmap.width!==item.width||bitmap.height!==item.height) throw Error('JPEG decode mismatch');
            bitmap.close();
            saveBackground(item);
            if(JSON.stringify(loadBackground())!==JSON.stringify(item)) throw Error('storage round trip');
            results.push({input:type, width:item.width,height:item.height,size:item.dataUrl.length});
          }
          const corrupt=new Uint8Array([255,216,255,192,0,11,8,0,50,0,50,1,1,17,0,255,217]);
          let failed=false;try{await prepareBackground(corrupt)}catch(err){failed=err.message==='backgroundDecode'}
          if(!failed) throw Error('corrupt JPEG was not rejected');
          clearBackground();
          if(loadBackground()!==null) throw Error('clear did not remove the custom background');
          return results;
        }""")
        print("PASS actual PNG/JPEG/WebP decode, resize, JPEG re-encode, storage round-trip, and corrupt-image rejection:", result)
        browser.close()
finally:
    server.shutdown()
