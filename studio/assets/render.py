import sys,base64,subprocess,json,os
from playwright.sync_api import sync_playwright
mode=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium',args=['--no-sandbox']) if os.path.exists('/opt/pw-browsers/chromium') else p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920}); pg.goto('file://'+os.path.abspath('page.html')+'')
    pg.evaluate("Promise.all(['400 90px Anton','600 40px Poppins','700 60px Poppins','500 40px Poppins'].map(f=>document.fonts.load(f)))")
    if os.path.exists('durations.json'): pg.evaluate("s=>setS(s)",json.load(open('durations.json')))
    pg.evaluate("draw(0)"); tot=pg.evaluate("total()")
    if mode=='test':
        for t in map(float,sys.argv[2:]): open(f'f_{t:05.1f}.jpg','wb').write(base64.b64decode(pg.evaluate("t=>jpg(t)",t)))
    else:
        n=round(tot*30)
        f=subprocess.Popen('ffmpeg -y -loglevel error -f image2pipe -framerate 30 -c:v mjpeg -i - -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -color_range tv tmp.mp4'.split(),stdin=subprocess.PIPE)
        for k in range(0,n,10):
            for x in pg.evaluate("a=>a.map(t=>jpg(t))",[j/30 for j in range(k,min(n,k+10))]): f.stdin.write(base64.b64decode(x))
        f.stdin.close(); assert f.wait()==0; os.rename('tmp.mp4','picture.mp4')
