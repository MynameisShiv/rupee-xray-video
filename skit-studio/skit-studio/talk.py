import cv2, numpy as np, json, os, sys, subprocess, wave
from PIL import Image, ImageDraw, ImageFont
import anime
R='/home/claude/rupee-xray-cast/'; O=R+'out3/'; W,H,F=1080,1920,30; SR=48000
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; FM='/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
INFO={'kitten':('CHUTKI','Jise sab chhod gaye','Sabne ise dekha, par ruka koi nahi.'),'papa':('RAGHU PAPA','Mehnati, thake hue, par haare nahi','Meri chappal toot gayi toh kya hua beta, teri fees toh time pe bhar di na.'),
'tinda':('TINKU TINDA','Poori mandi ka mazaak','Sab bolte hain, tinda kisi ko pasand nahi. Ek din dekhna, yahi tinda hero banega.'),'chacha':('LALTEN CHACHA','Gaon ka raat ka chowkidar','Raat baarah baje ke baad, us bargad ke paas koi naam pukaare, toh peechhe mat mudna.'),
'ghost':('SAFED SAAYA','Bargad ke neeche rehti hai','Maine toh bas, tumhara naam pukaara tha.'),'seth':('LOBHI BOSS','Har offer mein ek jaal','Zero percent byaaj, beta! Baaki sab chhote aksharon mein likha hai.'),'owl':('ULLU SIR','Jo jaal pakadta hai','Aur woh chhote akshar maine padh liye. Ullu main hoon, tum mat banna.')}
FACE={'kitten':(540,860),'papa':(540,760),'tinda':(540,1000),'chacha':(540,780),'ghost':(540,800),'seth':(560,760),'owl':(540,760)}
AN=('ghost','chacha'); GR={'ghost':dict(shadow=(.46,.42,.68)),'chacha':dict(shadow=(.42,.38,.60),hairshine=(.25,.22,.18))}
def bx(who,j):
    a=list(map(float,open(f'{O}{who}/{j}.box').read().split())); x0=round(a[0]*W); x1=round(a[1]*W); y0=H-round(a[3]*H); y1=H-round(a[2]*H); return x0,x1,y0,y1
def look(who,j):
    """full frame for state j (hero / viseme / blink)"""
    if who not in AN: return cv2.imread(f'{O}{who}/{j}.png')
    c=f'{O}{who}/{j}_comp.png'
    if not os.path.exists(c):
        if j=='hero': im=anime.comp(f'{O}{who}/hero.exr',**GR[who])
        else:
            h=anime.load(f'{O}{who}/hero.exr'); p=anime.load(f'{O}{who}/{j}.exr'); x0,x1,y0,y1=bx(who,j)
            for k in h:
                for q in h[k]:
                    if k in p and q in p[k]:
                        a=np.array(h[k][q]); b=np.array(p[k][q]); a[y0:y0+b.shape[0],x0:x0+b.shape[1]]=b; h[k][q]=a
            im=anime.comp(h,**GR[who])[y0:y1,x0:x1]
        cv2.imwrite(c,im)
    return cv2.imread(c)
class Char:
    def __init__(s,who):
        s.who=who; s.hero=look(who,'hero').astype(np.float32); s.p={}
        for j in 'X A B C D E F G H blink'.split():
            if not os.path.exists(f'{O}{who}/{j}.box'): continue
            x0,x1,y0,y1=bx(who,j); im=look(who,j).astype(np.float32); im=im[:y1-y0,:x1-x0]; h,w=im.shape[:2]
            yy=np.minimum(np.arange(h),np.arange(h)[::-1]); xx=np.minimum(np.arange(w),np.arange(w)[::-1]); m=np.clip(np.minimum.outer(yy,xx)/22,0,1); m=np.minimum(np.clip(yy/22,0,1)[:,None],np.clip(xx/22,0,1)[None]); s.p[j]=(x0,y0,im,(m*m*(3-2*m))[...,None].astype(np.float32))
    def frame(s,v,bl):
        f=s.hero.copy()
        v={'H':'C','G':'B'}.get(v,v)
        for j,a in ((v,1),('blink',bl)):
            if a and j in s.p: x,y,im,m=s.p[j]; m=m*a; h,w=im.shape[:2]; f[y:y+h,x:x+w]=f[y:y+h,x:x+w]*(1-m)+im*m
        return f
rng=np.random.default_rng(5)
RD=np.c_[rng.uniform(-100,W+200,170),rng.uniform(0,H+300,170),rng.uniform(.5,1,170)]
def rain(f,t,n=170):
    L=np.zeros((H,W),np.float32)
    for x,y,d in RD[:n]:
        yy=(y+t*2600*d)%(H+300)-150; xx=x-(yy*.06); cv2.line(L,(int(xx),int(yy)),(int(xx-7*d),int(yy+95*d)),float(.34*d*d),max(1,int(3*d)),cv2.LINE_AA)
    return f+cv2.GaussianBlur(L,(0,0),.9)[...,None]*np.array([255,228,200],np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def move(f,who,t,dur,e):
    cx,cy=FACE[who]; z=1.012+.055*(t/dur); a=np.exp(-(((xx-cx)/420)**2+((yy-cy+40)/520)**2)**1.5)
    dx=a*(5*np.sin(t*1.7)+2.2*np.sin(t*3.9)); dy=a*(4*np.sin(t*2.3+1)-9*e)
    return cv2.remap(f,((xx-cx)/z+cx-dx).astype(np.float32),((yy-cy)/z+cy-dy).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def overlay(who):
    n,tag,cap=INFO[who]; im=Image.new('RGBA',(W,H)); sh=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); s=ImageDraw.Draw(sh); f1=ImageFont.truetype(FB,72); f2=ImageFont.truetype(FM,38); f3=ImageFont.truetype(FB,56)
    def tx(y,t,f,c):
        x=(W-d.textlength(t,font=f))/2; s.text((x,y+4),t,font=f,fill=(0,0,0,255),stroke_width=9,stroke_fill=(0,0,0,255)); d.text((x,y),t,font=f,fill=c,stroke_width=3,stroke_fill=(15,12,12,255))
    tx(150,n,f1,(255,196,40,255)); tx(240,tag,f2,(255,255,255,255))
    L=[]; cur=''
    for w in cap.split():
        if d.textlength((cur+' '+w).strip(),font=f3)>880: L.append(cur); cur=w
        else: cur=(cur+' '+w).strip()
    L.append(cur); y=1530-76*len(L)
    for l in L: tx(y,l,f3,(255,255,255,255)); y+=76
    a=np.array(sh).astype(np.float32); a=cv2.GaussianBlur(a[...,3],(0,0),9)/255*.75; o=np.array(im).astype(np.float32); return a[...,None],o[...,2::-1],o[...,3:]/255
def wav(who):
    with wave.open(f'{R}audio3/{who}.wav') as w: return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
PRE,POST=.35,.65
def visemes(who,n):
    """mouth per frame: loudness of the voice sets how open it is, Rhubarb's cue picks the shape"""
    a=wav(who); cues=json.load(open(f'{R}audio3/{who}.json'))['mouthCues']; hop=SR//100; e=np.array([np.sqrt(np.mean(a[i:i+int(.03*SR)]**2)) for i in range(0,len(a),hop)]); e/=np.percentile(e,95); out=[]
    for i in range(n):
        q=i/F-PRE+.02
        if q<0 or q>=len(a)/SR: out.append('X'); continue
        l=e[min(int(q*100)+1,len(e)-1)]; v='B'
        for c in cues:
            if c['start']<=q<c['end']: v=c['value']
        v={'H':'C','G':'B'}.get(v,v); r=v in 'EF'
        if l<.10: v='A'
        elif l<.30: v='F' if r else ('A' if v in 'AX' else 'B')
        elif l<.62: v=('F' if v=='F' else 'E') if r else ('B' if v in 'AXB' else 'C')
        else: v='E' if r else ('C' if v in 'AXB' else 'D')
        out.append(v)
    for i in range(1,n-1):  # no one-frame flickers
        if out[i]!=out[i-1] and out[i]!=out[i+1]: out[i]=out[i-1]
    return out
def scene(who,out,only=None):
    a=wav(who); cues=json.load(open(f'{R}audio3/{who}.json'))['mouthCues']; dur=PRE+len(a)/SR+POST+(.5 if who in('ghost','kitten') else 0); n=int(round(dur*F))
    if only is None and os.path.exists(out): return n/F
    C=Char(who); sA,oC,oA=overlay(who)
    VS=visemes(who,n)
    env=np.array([np.sqrt(np.mean(a[max(0,int((i/F-PRE)*SR)):max(1,int((i/F-PRE+.05)*SR))]**2)) if 0<i/F-PRE<len(a)/SR-.05 else 0 for i in range(n)]); env=np.convolve(env,np.ones(7)/7,'same'); env/=max(env.max(),1e-6)
    bt=[1.0+k*2.7 for k in range(5)]
    if only is None:
        tmp=out[:-4]+'_t.mp4'; p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
    for i in (range(n) if only is None else only):
        t=i/F; v=VS[min(i,n-1)]
        if who=='kitten': v='hero'
        b=max([0]+[{0:.5,1:1,2:1,3:1,4:.5}.get(int(round((t-x)*F)),0) for x in bt]); f=C.frame(v,b); f=move(f,who,t,dur,env[min(i,n-1)])
        if who=='kitten': f=rain(f,t)
        if who in('ghost',): f=f*(1+.05*np.sin(t*9)*np.sin(t*3.1))
        k=min(1,t/.2,(dur-t)/.12); f=f*(1-sA)*1+0; f=f*(1-oA)+oC*oA; f=np.clip(f*max(k,0),0,255).astype(np.uint8)
        if only is None: p.stdin.write(f.tobytes())
        else: cv2.imwrite(out%i,f)
    if only is None: p.stdin.close(); assert p.wait()==0; os.rename(tmp,out)
    return n/F
