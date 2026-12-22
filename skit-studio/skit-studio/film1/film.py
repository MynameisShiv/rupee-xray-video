import sys; sys.path.insert(0,'/home/claude/rupee-xray-cast/studio')
import cv2, numpy as np, json, os, subprocess, wave, math
from PIL import Image, ImageDraw, ImageFont
import talk
R='/home/claude/rupee-xray-cast/'; O=R+'out3/'; D=R+'film1/'; W,H,F,SR=1080,1920,30,48000
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; FM='/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
fb=lambda s:ImageFont.truetype(FB,s); fm=lambda s:ImageFont.truetype(FM,s)
YL=(255,196,40,255); WH=(255,255,255,255); RED=(235,52,56,255); GR=(38,190,102,255)
NAME={'papa':('RAGHU PAPA',(120,160,190)),'pinky':('PINKY',(237,165,50)),'boss':('LOBHI BOSS',(190,60,60)),'ullu':('ULLU SIR',(70,150,90))}
# line, speaker, render folder, face centre, zoom from/to, focus of zoom, lead, tail, captions
S=[('papa','f1_papa',(500,720),1.0,1.07,(520,760),.10,.18,['Yaar, EMI sirf *5 din late* hui,','aur mera *phone lock* kar diya!']),
('pinky','f1_pinky',(540,760),1.0,1.08,(540,780),.05,.15,['Papa, exam form ka *OTP* usi phone pe aayega...','aur aaj *last date* hai!']),
('boss','seth',(560,760),1.0,1.07,(560,800),.05,.18,['Pehle *paise do,* phir phone khulega.','Form *tumhari problem* hai.']),
('pinky','f1_sad',(290,930),1.0,1.07,(400,900),.25,.55,['Rehne do Papa... main *agle saal* bhar dungi.']),
('ullu','owl',(540,760),1.16,1.05,(540,760),.14,.12,['Agle saal nahi, *aaj hi* bharegi!']),
('ullu','f1_duo',(250,930),1.0,1.05,(540,900),.05,.40,['Boss, ye phone lock karke *tum khud phans gaye.*']),
('ullu','owl',(540,760),1.0,1.04,(540,900),.08,.20,['*1 January* se RBI ka rule hai:','*30 din se pehle* phone par rok nahi,','aur *SMS kabhi band nahi.*']),
('pinky','f1_angry',(530,760),1.0,1.10,(530,760),.05,.18,['Aur jo *10 ghante* Papa ka phone band raha, uska kya?']),
('ullu','f1_duo',(250,930),1.0,1.04,(540,900),.05,.35,['Galat lock ke har ghante ke *₹250.*','10 ghante ke *₹2,500,* Boss dega!']),
('papa','f1_happy',(740,800),1.0,1.07,(560,860),.25,.50,['Form bhar de beta... *tera saal bach gaya.*']),
('ullu','owl',(540,760),1.0,1.06,(540,800),.05,.75,['Ye Reel us dost ko *bhejo,*','jiske ghar mein *phone EMI par* hai.'])]
def wav(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
def tight():
    for i in range(len(S)):
        k=.34 if i in(3,9) else .17
        subprocess.run(f"ffmpeg -loglevel error -y -i {D}{i}.wav -af silenceremove=stop_periods=-1:stop_duration={k}:stop_threshold=-38dB:stop_silence={k} -ar 48000 -ac 1 -c:a pcm_s16le {D}t{i}.wav",shell=True,check=True)
        subprocess.run(f"{R}tools/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb -q -r phonetic -f json --extendedShapes GHX -o {D}t{i}.json {D}t{i}.wav",shell=True,check=True)
if not os.path.exists(D+'t10.json'): tight()
A=[wav(f'{D}t{i}.wav') for i in range(len(S))]; LEN=[int(round((s[6]+len(a)/SR+s[7])*F)) for s,a in zip(S,A)]; ST=np.r_[0,np.cumsum(LEN)]
def visemes(i,n):
    a=A[i]; pre=S[i][6]; cues=json.load(open(f'{D}t{i}.json'))['mouthCues']; e=np.array([np.sqrt(np.mean(a[k:k+1440]**2)) for k in range(0,len(a),480)]); e/=np.percentile(e,95); out=[]
    for f in range(n):
        q=f/F-pre+.02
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
    for f in range(1,n-1):
        if out[f]!=out[f-1] and out[f]!=out[f+1]: out[f]=out[f-1]
    return out
class Char:
    def __init__(s,who):
        s.hero=cv2.imread(f'{O}{who}/hero.png').astype(np.float32); s.p={}
        for b in os.listdir(O+who):
            if not b.endswith('.box'): continue
            j=b[:-4]; x0,x1,y0,y1=talk.bx(who,j); im=cv2.imread(f'{O}{who}/{j}.png').astype(np.float32)[:y1-y0,:x1-x0]; h,w=im.shape[:2]
            yy=np.minimum(np.arange(h),np.arange(h)[::-1]); xx=np.minimum(np.arange(w),np.arange(w)[::-1])
            if x0==0: xx=np.maximum(xx,np.where(np.arange(w)<w/2,99,0))
            if x1>=W: xx=np.maximum(xx,np.where(np.arange(w)>w/2,99,0))
            m=np.minimum(np.clip(yy/18,0,1)[:,None],np.clip(xx/18,0,1)[None]); s.p[j]=(x0,y0,im,(m*m*(3-2*m))[...,None].astype(np.float32))
    def frame(s,L):
        f=s.hero.copy()
        for j,a in L:
            if a>0 and j in s.p: x,y,im,m=s.p[j]; m=m*a; h,w=im.shape[:2]; f[y:y+h,x:x+w]=f[y:y+h,x:x+w]*(1-m)+im*m
        return f
_c={}
def char(w):
    if w not in _c:
        if len(_c)>2: _c.pop(next(iter(_c)))
        _c[w]=Char(w)
    return _c[w]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VG=1-np.clip(((xx-540)/900)**2+((yy-900)/1500)**2,0,1)[...,None]*.42
def move(f,face,z,foc,t,e,sh=(0,0),r=1):
    cx,cy=face; a=np.exp(-(((xx-cx)/(400*r))**2+((yy-cy+40)/(500*r))**2)**1.5); dx=a*(5*np.sin(t*1.9)+2*np.sin(t*4.1)); dy=a*(4*np.sin(t*2.5+1)-10*e)
    fx,fy=foc; return cv2.remap(f,((xx-fx)/z+fx-dx-sh[0]).astype(np.float32),((yy-fy)/z+fy-dy-sh[1]).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
class Layer:
    def __init__(s): s.im=Image.new('RGBA',(W,H)); s.d=ImageDraw.Draw(s.im); s.sh=Image.new('L',(W,H)); s.sd=ImageDraw.Draw(s.sh)
    def done(s,blur=8,k=.8):
        o=np.array(s.im).astype(np.float32); a=cv2.GaussianBlur(np.array(s.sh).astype(np.float32),(0,0),blur)/255*k; al=o[...,3:]/255; ys=np.where((al[...,0].max(1)>0)|(a.max(1)>.01))[0]; y0,y1=ys.min(),ys.max()+1
        return y0,y1,a[y0:y1,:,None],o[y0:y1,:,2::-1],al[y0:y1]
def cap(text,who,fs=62,yb=1548):
    L=Layer(); f=fb(fs); words=[]; hl=False
    for w in text.split():
        if w.startswith('*'): hl=True
        words.append((w.replace('*',''),hl)); 
        if w.endswith('*'): hl=False
    rows=[[]]; sp=L.d.textlength(' ',font=f)
    for w in words:
        if rows[-1] and sum(L.d.textlength(x[0],font=f)+sp for x in rows[-1])+L.d.textlength(w[0],font=f)>(960 if fs<60 else 880): rows.append([])
        rows[-1].append(w)
    if len(rows)==2:  # balance the two lines
        w_=[L.d.textlength(w[0],font=f)+sp for w in words]; k=min(range(1,len(words)),key=lambda k:max(sum(w_[:k]),sum(w_[k:]))); rows=[words[:k],words[k:]]
    y=yb-80*len(rows); nm,c=NAME[who]; g=fb(32); tw=L.d.textlength(nm,font=g); L.sd.rounded_rectangle([540-tw/2-24,y-66,540+tw/2+24,y-14],26,fill=255); L.d.rounded_rectangle([540-tw/2-24,y-66,540+tw/2+24,y-14],26,fill=c+(255,)); L.d.text((540,y-40),nm,font=g,fill=WH,anchor='mm')
    for r in rows:
        x=540-(sum(L.d.textlength(w[0],font=f) for w in r)+sp*(len(r)-1))/2
        for w,h in r: L.sd.text((x,y+4),w,font=f,fill=255,stroke_width=12); L.d.text((x,y),w,font=f,fill=YL if h else WH,stroke_width=5,stroke_fill=(16,12,14,255)); x+=L.d.textlength(w,font=f)+sp
        y+=80
    return L.done()
def card(y0,y1,rows,acc=YL):
    L=Layer(); L.sd.rounded_rectangle([80,y0+8,1000,y1+8],36,fill=255); L.d.rounded_rectangle([80,y0,1000,y1],36,fill=(20,18,26,240)); L.d.rounded_rectangle([80,y0,96,y1],8,fill=acc)
    for t,f,y,c in rows: L.d.text((540,y),t,font=f,fill=c,anchor='mm')
    return L
def tick(L,x,y,ok):
    if ok: L.d.line([(x-16,y),(x-4,y+14),(x+20,y-16)],fill=GR,width=10,joint='curve')
    else: L.d.line([(x-15,y-15),(x+15,y+15)],fill=RED,width=10); L.d.line([(x-15,y+15),(x+15,y-15)],fill=RED,width=10)
def q_title():
    L=Layer(); t='Kya aisa karna legal hai?'; f=fb(58); w=L.d.textlength(t,font=f); L.sd.rounded_rectangle([540-w/2-40,168,540+w/2+40,278],30,fill=255); L.d.rounded_rectangle([540-w/2-40,160,540+w/2+40,270],30,fill=(214,34,46,255)); L.d.text((540,214),t,font=f,fill=WH,anchor='mm'); return L.done()
def rule(n):
    L=card(150,[262,372,482,540][n],[('RBI ka rule  ·  1 Jan 2027 se',fb(46),206,YL)])
    for k,(t,ok) in enumerate((('30 din se pehle phone lock',False),('SMS, incoming call, SOS chalu',True))):
        if n>k: y=316+110*k; tick(L,170,y,ok); L.d.text((222,y),t,font=fb(44),fill=WH,anchor='lm')
    if n>=3: L.d.text((540,506),'Sirf us phone par, jo usi loan se kharida ho',font=fm(30),fill=(205,205,212,255),anchor='mm')
    return L.done()
def meter(k):
    L=card(150,440,[('10 ghante × ₹250',fb(46),210,WH),(f'₹{int(round(2500*k/10)*1):,}' if k<20 else '₹2,500',fb(120),322,YL),('hamara hisaab, udaharan ke liye',fm(28),412,(205,205,212,255))],GR); return L.done()
def cta():
    L=card(150,300,[('Phone EMI wale dost ko bhejo',fb(46),225,WH)],YL); return L.done()
def note(t):
    L=Layer(); L.sd.text((540,1610),t,font=fm(28),fill=255,anchor='mm',stroke_width=6); L.d.text((540,1610),t,font=fm(28),fill=(225,225,230,255),anchor='mm'); return L.done()
def put(f,l,a=1,dy=0,s=1):
    if a<=0: return f
    y0,y1,sh,o,al=l; y0+=int(dy); y1+=int(dy); f[y0:y1]=f[y0:y1]*(1-sh*a); f[y0:y1]=f[y0:y1]*(1-al*a)+o*al*a; return f
ease=lambda x:1-(1-min(max(x,0),1))**3
def chunks(i):
    c=S[i][8]; a=S[i][6]; d=len(A[i])/SR; w=np.array([len(x.replace('*',''))+4 for x in c],float); b=np.r_[0,np.cumsum(w)/w.sum()]*d+a
    # snap chunk borders to the nearest quiet spot in the voice
    x=A[i]; e=np.array([np.sqrt(np.mean(x[k:k+2400]**2)) for k in range(0,len(x),480)])
    for k in range(1,len(c)):
        m=int((b[k]-a)*100); lo=max(0,m-70); hi=min(len(e),m+70); b[k]=a+(lo+int(np.argmin(np.convolve(e,np.ones(9)/9,'same')[lo:hi])))/100+.06
    return b
def render(i,out=None,only=None):
    who,fo,face,z0,z1,foc,pre,post,caps=S[i]; n=LEN[i]; C=char(fo); VS=visemes(i,n); cb=chunks(i); cl=[cap(c,who,*((58,1612) if i==0 else (58,) if i==7 else ())) for c in caps]; a=A[i]
    env=np.array([np.sqrt(np.mean(a[int((f/F-pre)*SR):int((f/F-pre+.05)*SR)]**2)) if 0<=f/F-pre<len(a)/SR-.05 else 0 for f in range(n)]); env=np.convolve(env,np.ones(7)/7,'same'); env/=max(env.max(),1e-6)
    ov={0:[q_title()],6:[rule(k) for k in range(4)],10:[cta()]}.get(i); src=note('Source: RBI directions, 6 Aug 2026  ·  Kahani kalpanik hai') if i in(6,8,10) else None
    mt=[meter(k) for k in range(0,11)] if i==8 else None
    if only is None:
        tmp=out[:-4]+'_t.mp4'; p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-video_track_timescale','15360',tmp],stdin=subprocess.PIPE)
    for f in (range(n) if only is None else only):
        t=f/F; u=f/max(n-1,1); L=[(VS[f],1)]; bl=lambda t0:{0:1,1:1,2:1,3:1}.get(int(round((t-t0)*F)),0)
        L.append(('blink',max(bl(.9+(i%3)*.35),bl(3.3),bl(5.8)))); L.append(('blink2',max(bl(1.7),bl(4.2)))); r=1; sh=(0,0)
        if i==5: k=pre+len(a)/SR*.62; L.append(('smug',float(np.clip(1-(t-k)/.10,0,1)))); sh=(0,0) if t<k else (9*math.exp(-(t-k)*9)*math.sin((t-k)*75),0)
        if i==0: k=pre+len(a)/SR*.72; sh=(0,0) if t<k else (14*math.exp(-(t-k)*7)*math.sin((t-k)*70),0)
        z=z0+(z1-z0)*(ease(t/.35) if i==4 else u); z+=.05*math.exp(-t*11) if i not in(3,4,9) else 0; fc=foc; g=C.frame(L)
        if i==8 and t>cb[1]: z=1.34+.05*(t-cb[1]); fc=(760,740); face=(760,760); sh=(4*math.sin(t*46),0)   # punch-in on Boss, trembling
        pan={0:-70,6:105}.get(i,0); sh=(sh[0],sh[1]+pan)
        g=move(g,face,z,fc,t,env[f] if not(i==8 and t>cb[1]) else 0,sh,.8 if 'sad' in fo or 'happy' in fo or 'duo' in fo else 1)*VG
        if i==4: g=g+255*.9*math.exp(-t*9)
        if i==1: g=g*(1-.10*(math.sin(t*2*math.pi)>.93))
        if ov and i==0: g=put(g,ov[0],ease((t-.05)/.2)*(1-ease((t-(n/F-.15))/.12)))
        if i==6:
            k=sum(t>=x for x in (cb[1],cb[2],cb[2]+1.0)); T=(.1,cb[1],cb[2],cb[2]+1.0)[k]; g=put(g,ov[k],ease((t-.1)/.2) if k==0 else 1)
        if i==8:
            k0=cb[0]+.9; k=int(np.clip((t-k0)/(cb[1]+1.0-k0),0,1)*10+1e-6); g=put(g,mt[k],ease((t-.35)/.2))
        if i==10: g=put(g,ov[0],ease((t-.3)/.2),dy=-6*abs(math.sin(t*3)))
        if src: g=put(g,src,ease((t-.2)/.2))
        for k in range(len(caps)):
            if cb[k]-.04<=t and (t<cb[k+1]-.04 or k==len(caps)-1): q=t-cb[k]+.04; g=put(g,cl[k],ease((q+.04)/.13),dy=16*(1-ease((q+.04)/.13)))
        if i==0 and f==0: pass
        if i==9: g=g*np.array([.97,1.0,1.03],np.float32)
        if i==len(S)-1: g=g*min(1,(n-f)/6)
        g=np.clip(g,0,255).astype(np.uint8)
        if only is None: p.stdin.write(g.tobytes())
        else: cv2.imwrite(out%f,g)
    if only is None: p.stdin.close(); assert p.wait()==0; os.rename(tmp,out)
if __name__=='__main__':
    for i,s in enumerate(S): print(i,s[0],round(ST[i]/F,2),'-',round(ST[i+1]/F,2),[round(x,2) for x in chunks(i)])
    print('total',ST[-1]/F)
