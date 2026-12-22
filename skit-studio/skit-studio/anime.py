"""Anime compositor: albedo x cel-shaded light + tinted shadows + ink lines + painted background."""
import OpenEXR, numpy as np, cv2, sys
from paint import kuwahara
def load(p):
    ch=OpenEXR.File(p).parts[0].channels if not hasattr(OpenEXR.File(p),'channels') else OpenEXR.File(p).channels()
    d={}
    for pt in OpenEXR.File(p,separate_channels=True).parts:
        for k,v in pt.channels.items(): d[(pt.name()+'.' if '.' not in k else '')+k]=v.pixels
    out={}
    for k,v in d.items():
        a=k.split('.'); out.setdefault(a[-2],{})[a[-1]]=v
    return out
def rgb(o,k): c=o[k]; return np.stack([c.get('R',c.get('X')),c.get('G',c.get('Y')),c.get('B',c.get('Z'))],-1).astype(np.float32)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def srgb(x): x=np.clip(x,0,1); return np.where(x<.0031308,x*12.92,1.055*x**(1/2.4)-.055).astype(np.float32)
def comp(p,shadow=(.42,.40,.62),thr=.5,expo=1.0,rim=None,seed=2,lights=1.0,hairshine=(.35,.5,.6)):
    o=load(p) if isinstance(p,str) else p; names=list(o); f=lambda s:[k for k in names if s.lower() in k.lower()][0]
    alb=rgb(o,f('Diffuse Color')); dd=rgb(o,f('Diffuse Direct'))+rgb(o,f('Diffuse Indirect'))*.6; em=rgb(o,f('Emission')); nr=rgb(o,f('Normal')); k=f('Object Index'); ix=list(o[k].values())[0]; ix=np.round(ix); z=list(o[f('Depth')].values())[0]
    h,w=ix.shape; s=w/1080; g=lambda a,r:cv2.GaussianBlur(a,(0,0),max(r*s,.3)); K=lambda a,r:kuwahara(a.astype(np.float32),max(2,int(r*s)))
    body=((alb.sum(2)>.004)).astype(np.float32); hair=(ix>500).astype(np.float32)*body; hb=g(hair,2)[...,None]
    dd=np.clip(dd,0,12); hs=(g(dd*hair[...,None],13)/np.maximum(g(hair,13),.02)[...,None]); dd=K(dd,8); dd=K(dd,5); q=g(hair,1.5)[...,None]; dd=dd*(1-q)+hs*(.75+.25*np.clip(dd/np.maximum(hs,1e-3),0,2))*q; lum=dd@np.array([.3,.55,.15],np.float32); ref=np.percentile(lum[body>0],62)*thr*2; tint=dd/np.maximum(lum[...,None],1e-3); tint=np.clip(tint,.35,1.9)
    A=srgb(alb); A=K(A,4)*(1-hb)+K(A,9)*hb; A=np.clip(A,0,1)
    t1=ss(ref*.40,ref*.56,lum)[...,None]; t2=ss(ref*1.75,ref*2.2,lum)[...,None]; amb=ss(0,ref*.4,lum)[...,None]
    sh=np.array(shadow,np.float32); soft=np.clip(lum/ref,0,1.6)[...,None]
    lit=A*(.80+.20*soft)*(1+.45*(tint-1)*lights); dark=A*sh*(.72+.36*amb)
    C=dark*(1-t1)+lit*t1; C=C+(1-C)*t2*.20*np.clip(tint,0,1.5)
    if hairshine is not None:
        st=ss(ref*1.0,ref*1.7,lum)[...,None]*hb; C=C+np.array(hairshine,np.float32)*st*.45
    e=srgb(np.clip(em,0,1)); e=K(e,5); emk=(em.max(2)>.02).astype(np.float32); bg=((body<.5)).astype(np.float32); bgk=g(bg,1.0)[...,None]
    P=np.clip(C+e*np.where(bg[...,None]>0,1,.9)*(1-0*bgk),0,1)
    # painted background: big strokes
    B=K(P,16); r=np.random.default_rng(seed); n1=g(r.normal(0,1,(h,w)).astype(np.float32),42); n1/=n1.std(); n2=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=30*s,sigmaY=5*s); n2/=n2.std(); B=B*(1+.045*n1+.022*n2)[...,None]; P=P*(1-bgk)+B*bgk
    # ink
    def ed(a,t,a2): gx=cv2.Sobel(a,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(a,cv2.CV_32F,0,1,ksize=3); m=np.sqrt(gx*gx+gy*gy); m=m if m.ndim==2 else m.max(2); return ss(t,a2,m)
    nn=K(nr*(1-hair[...,None])+0,3); I=np.maximum(ed(nn,.95,1.9)*(1-g(hair,4))*body*.75,0)
    hh=cv2.medianBlur((hair*255).astype(np.uint8),max(3,int(9*s)|1)).astype(np.float32)/255; sil=cv2.medianBlur((body*255).astype(np.uint8),max(3,int(7*s)|1)).astype(np.float32)/255
    I=np.maximum(I,ed(g(hh,1),.5,1.6)*.85); I=np.maximum(I,ed(g(sil,1),.5,1.6)); lo=np.where(hair>0,0,ix).astype(np.float32); cng=((np.abs(lo-np.roll(lo,1,0))+np.abs(lo-np.roll(lo,1,1)))>0).astype(np.float32)*(g(hair,3)<.05)*body; I=np.maximum(I,cv2.dilate(cng,np.ones((2,2)))*.8)
    al=ed(A,.55,1.3)*(1-g(hair,4))*body*.45; I=np.maximum(I,al)
    I=np.clip(g(cv2.dilate(I,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(max(1,int(3*s)),)*2)),1.0),0,1)[...,None]*.88
    ink=np.clip(P*.22+np.array([.03,.02,.05]),0,1); P=P*(1-I)+ink*I
    # bloom + paper
    br=np.clip(P-.80,0,1)*3; P=1-(1-P)*(1-np.clip(g(br,30)*.55+g(br,90)*.35,0,.8)); N=g(r.normal(0,1,(h,w)).astype(np.float32),1); N/=N.std(); P=P*(1+.012*N+.012*n2)[...,None]
    return (np.clip(P*expo,0,1)[...,::-1]*255).astype(np.uint8)
if __name__=='__main__': cv2.imwrite(sys.argv[2],comp(sys.argv[1]))
