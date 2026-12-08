import numpy as np,wave,json,os
S=json.load(open("durations.json")) if os.path.exists("durations.json") else [6,6.5,6.5,12,8.5,5.5]
sr=44100;T=sum(S);n=int(T*sr);m=np.zeros(n);rng=np.random.default_rng(2)
def add(t,x,g):
    i=int(t*sr);x=x[:max(0,n-i)];m[i:i+len(x)]+=g*x
def tone(f,d,dec,h=(1,.3,.1)):
    t=np.arange(int(d*sr))/sr;return sum(a*np.sin(2*np.pi*f*(k+1)*t) for k,a in enumerate(h))*np.exp(-t*dec)*np.minimum(1,t/.006)
bt=60/96;roots=[110,87.31,130.81,98];k=0;t=0
while t<T-1:
    r=roots[(k//8)%4]
    if k%2==0: add(t,tone(r/2,bt*1.6,3.2),.30)
    add(t,tone(r*[2,3,4,3,2.4,3,4,6][k%8],.8,6),.085)
    x=rng.standard_normal(int(.05*sr));add(t+bt/2,np.diff(x,prepend=0)*np.exp(-np.arange(len(x))/sr*90),.025)
    if k%4==0:
        q=np.arange(int(.25*sr))/sr;add(t,np.sin(2*np.pi*(45*q+6*(1-np.exp(-q*30))))*np.exp(-q*14),.45)
    t+=bt;k+=1
a=0
for i,s in enumerate(S):
    d=.55;q=np.arange(int(d*sr))/sr;w=rng.standard_normal(len(q));w=np.convolve(w,np.ones(12)/12,'same');add(max(0,a-.1),w*np.sin(np.pi*q/d)**2,.35)
    a+=s
a0=[0]+list(np.cumsum(S))
for s,e in [(.15,1.5),(a0[1]+.2,a0[1]+.2+S[1]*.62),(a0[2]+S[2]*.5,a0[2]+S[2]*.5+1.25)]:
    for x in np.arange(s,e,.07): add(x,tone(1500,.03,120,(1,)),.05)
for h in [1.65,a0[1]+.2+S[1]*.62,a0[2]+S[2]*.5+1.3,a0[3]+5.0,a0[3]+S[3]*.6,a0[4]+S[4]*.6,a0[5]+S[5]*.6]:
    add(h,tone(880,1,5),.12);add(h+.07,tone(1318.5,1,5),.12)
f=np.minimum(1,np.minimum(np.arange(n)/sr/.05,(n-np.arange(n))/sr/1.0));m*=f;m=np.tanh(m/np.abs(m).max()*1.2)*.7
w=wave.open('music.wav','wb');w.setparams((1,2,sr,0,'NONE',''));w.writeframes((m*32767).astype('<i2').tobytes())
