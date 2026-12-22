import numpy as np, wave, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
from film import S, A, ST, F, SR, D, R, chunks
rng=np.random.default_rng(4); T=ST/F; N=int(T[-1]*SR)+SR
def buf(): return np.zeros(N,np.float32)
def flt(x,a,b=None,k='band'): return sosfilt(butter(2,[a,b] if b else a,k,fs=SR,output='sos'),x)
def add(B,x,t,g=1): i=int(t*SR); 
def put(B,x,t,g=1.):
    i=int(t*SR); 
    if i<0 or i>=N: return
    j=min(N,i+len(x)); B[i:j]+=x[:j-i]*g
M=lambda n:440*2**((n-69)/12)
def piano(n,d=2.6,v=1):
    t=np.arange(int(d*SR))/SR; f=M(n); x=sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t)*np.exp(-t*(1.3+.75*k))*(.9**k)/k**1.25 for k in range(1,9)); x+=flt(rng.normal(0,1,len(t)),400,2500)*np.exp(-t*90)*.10; a=int(.004*SR); x[:a]*=np.linspace(0,1,a); x[-2000:]*=np.linspace(1,0,2000); return x.astype(np.float32)*v*.32
def strings(ns,d,v=1,at=.5,rl=.6):
    t=np.arange(int(d*SR))/SR; x=0
    for n in ns:
        for det in (-.06,.05): f=M(n+det); x=x+sum(np.sin(2*np.pi*f*k*t+rng.random()*6+.12*np.sin(2*np.pi*5.1*t))/k for k in range(1,7))
    x=flt(x,2200,k='low'); e=np.minimum(1,t/at)*np.minimum(1,(d-t)/rl); return (x*e*.045*v).astype(np.float32)
def bass(n,d=.5,v=1): t=np.arange(int(d*SR))/SR; f=M(n); return ((np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t))*np.exp(-t*3.5)*np.minimum(1,t/.006)*.34*v).astype(np.float32)
def kick(): t=np.arange(int(.32*SR))/SR; return (np.sin(2*np.pi*(48*t+70*(1-np.exp(-t*38))/38))*np.exp(-t*11)*.75).astype(np.float32)
def dhol(hi): t=np.arange(int(.22*SR))/SR; f=330 if hi else 170; return ((np.sin(2*np.pi*(f*t+f*.35*(1-np.exp(-t*50))/50))*np.exp(-t*(26 if hi else 17))+flt(rng.normal(0,1,len(t)),1500,6000)*np.exp(-t*70)*.25)*.34).astype(np.float32)
def clap(): t=np.arange(int(.2*SR))/SR; return (flt(rng.normal(0,1,len(t)),900,5000)*np.exp(-t*26)*.42).astype(np.float32)
def shaker(): t=np.arange(int(.07*SR))/SR; return (flt(rng.normal(0,1,len(t)),6000,14000)*np.exp(-t*60)*.16).astype(np.float32)
def bell(n,d=1.4,v=1): t=np.arange(int(d*SR))/SR; f=M(n); return (sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*q) for a,r,q in ((1,1,3),(.5,2.76,5),(.3,5.4,8)))*.16*v).astype(np.float32)
def whoosh(d=.5): t=np.arange(int(d*SR))/SR; x=rng.normal(0,1,len(t)); return (flt(x,500,5000)*np.sin(np.pi*t/d)**2*.34).astype(np.float32)
def boom(): t=np.arange(int(1.6*SR))/SR; return ((np.sin(2*np.pi*(38*t+60*(1-np.exp(-t*9))/9))*np.exp(-t*2.8)+flt(rng.normal(0,1,len(t)),60,900)*np.exp(-t*9)*.5)*.8).astype(np.float32)
def clunk(): t=np.arange(int(.35*SR))/SR; x=0*t; 
def lock():
    t=np.arange(int(.4*SR))/SR; x=flt(rng.normal(0,1,len(t)),1200,6000)*np.exp(-t*70)+.9*np.sin(2*np.pi*620*t)*np.exp(-t*45)+.6*np.sin(2*np.pi*1730*t)*np.exp(-t*60); y=np.r_[x,np.zeros(4800)]; y[4300:4300+len(t)]+=x[:len(y)-4300]*1.1; return (y*.5).astype(np.float32)
def tik(h): t=np.arange(int(.05*SR))/SR; return (np.sin(2*np.pi*(2100 if h else 1500)*t)*np.exp(-t*130)*.35).astype(np.float32)
m,p,fx=buf(),buf(),buf()
# 0-3: sorrow (A minor), thinning out to one lonely note
seq=[(57,64,72),(53,60,69),(55,62,71),(52,59,68)]; mel=[76,72,69,71]
t=0.; k=0
while t<T[3]-.3:
    c=seq[k%4]
    for j,n in enumerate((c[0]-12,c[1],c[2],c[1])): put(p,piano(n,2.4,.8 if j else 1),t+j*.42)
    put(p,piano(mel[k%4],2.8,.75),t+.84); t+=1.68; k+=1
put(m,strings([45,52,57],T[2],.8,1.5,1.0),0); put(m,strings([41,48,53,56],T[3]-T[2]+.2,1.15,.3,.3),T[2])     # Boss: darker
for q in np.arange(T[1],T[2],.5): put(fx,tik(int(q*2)%2),q,.8)
for q,n in ((.15,76),(1.05,74),(1.95,72),(2.95,69)): put(p,piano(n,3.2,1.0),T[3]+q)
put(m,strings([57,64],T[4]-T[3]-.1,.75,1.2,.25),T[3]+.1)
# 4: hope arrives
put(fx,whoosh(.55),T[4]-.40); put(fx,boom(),T[4]); 
bpm=104; b=60/bpm
def groove(t0,t1,chords,v=1,claps=True):
    i=0; t=t0
    while t<t1-.05:
        s=i%8; c=chords[(i//8)%len(chords)]
        if s in(0,3,6): put(m,kick(),t,v)
        if claps and s in(2,6): put(m,clap(),t,.8*v)
        put(m,shaker(),t,(1 if s%2 else .6)*v)
        if s in(1,3,4,7): put(m,dhol(s in(3,7)),t,.75*v)
        if s in(0,3,6): put(m,bass(c[0]-12,.42),t,v)
        put(p,piano(c[(0,2,1,3,2,1,3,2)[s]%len(c)]+12,.9,.42*v),t); t+=b/2; i+=1
C=[(45,52,57,60),(41,48,53,57),(48,55,60,64),(43,50,55,59)]
groove(T[4],T[5]+1.75,C,1.0); k5=T[5]+S[5][6]+len(A[5])/SR*.62
put(fx,boom(),k5,.9); put(m,strings([44,50,53,59],1.0,1.3,.02,.5),k5)          # Boss realises
groove(T[6],T[7],C,.62,False); put(m,strings([57,60,64],T[7]-T[6],.7),T[6]); c6=chunks(6)
for q in (c6[1],c6[2]): put(fx,bell(81),T[6]+q,.9)
put(m,strings([45,52,57,59],T[8]-T[7],1.2,.4,.1),T[7]); 
for j,q in enumerate(np.arange(T[7],T[8]-.05,b/2)): put(m,kick(),q,.30+.05*j)
c8=chunks(8); groove(T[8],T[9]-.1,C[2:]+C[:2],1.0); k0=T[8]+c8[0]+.9; k1=T[8]+c8[1]+1.0
for j in range(11): put(fx,bell(72+j,.5),k0+(k1-k0)*j/10,.55)
put(fx,bell(88,1.6),k1+.02,1.1); put(fx,bell(91,1.6),k1+.12,1.0)
# 9: warmth (C major)
put(m,strings([48,55,60,64,67],T[10]-T[9]+.4,.8,.35,.6),T[9]); put(fx,bell(84,2.0),T[9]+.05,.7)
for q,n in ((.0,60),(.35,64),(.7,67),(1.05,72),(1.75,76),(2.45,79),(3.1,76)): put(p,piano(n,3.0,.95),T[9]+q)
groove(T[10],T[11]-.55,[(48,55,60,64),(43,50,55,59)],.85); put(fx,whoosh(.4),T[10]+.15,.8); put(p,piano(72,2.5),T[11]-.6); put(p,piano(48,2.5),T[11]-.6)
lk=S[0][6]+len(A[0])/SR*.72; put(fx,lock(),lk,1.1)
for i in (1,2,7,8): put(fx,whoosh(.26),T[i]-.13,.45)
ir=rng.normal(0,1,int(1.8*SR))*np.exp(-np.linspace(0,8,int(1.8*SR))); ir/=np.sqrt((ir**2).sum()); rv=lambda x,w:x+fftconvolve(x,ir)[:N]*w
p=rv(p,.38); m=rv(m,.12); bed=(p*.95+m*.85)
v=buf(); 
for i,a in enumerate(A): a=a/np.sqrt(np.mean(a[np.abs(a)>.02]**2))*.15; put(v,a,T[i]+S[i][6])
e=np.sqrt(np.convolve(v*v,np.ones(4800)/4800,'same')); duck=1-.56*np.clip(np.convolve(e/.07,np.ones(7200)/7200,'same'),0,1)
bed=bed/np.sqrt(np.mean(bed**2))*.043; mix=np.tanh((v+bed*duck+fx*.24)*1.1)
n=int(T[-1]*SR); fo=np.ones(n); fo[-int(.35*SR):]=np.linspace(1,0,int(.35*SR)); mix=mix[:n]*fo
with wave.open(D+'mix.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32000).astype(np.int16).tobytes())
def db(x): return 20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
for i in range(len(S)):
    a,b_=int((T[i]+S[i][6])*SR),int(T[i+1]*SR-S[i][7]*SR); print(i,'voice over music dB:',round(db(v[a:b_])-db((bed*duck)[a:b_]),1),'peak',round(np.abs(mix[a:b_]).max(),2))
