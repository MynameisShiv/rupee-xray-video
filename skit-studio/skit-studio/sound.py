import numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
from talk import wav, SR, PRE, POST, R, F
rng=np.random.default_rng(3)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def fade(x,a=.25): n=int(a*SR); x=x.copy(); w=np.linspace(0,1,n); x[:n]*=w; x[-n:]*=w[::-1]; return x
def pad(n,fr,a=.05):
    t=np.arange(n)/SR; return a*sum(np.sin(2*np.pi*f*t+i)*(1+.3*np.sin(2*np.pi*(.13+.05*i)*t+i))/(1+i*.4) for i,f in enumerate(fr))/2
def reverb(x,sec=1.6,mix=.35): n=int(sec*SR); ir=rng.normal(0,1,n)*np.exp(-np.linspace(0,7,n)); ir/=np.sqrt((ir**2).sum()); return x*(1-mix*.4)+fftconvolve(np.r_[x],ir)[:len(x)]*mix
def bed(who,n):
    w=rng.normal(0,1,n); t=np.arange(n)/SR
    if who=='kitten': return fade(bp(w,700,7000)*.030+bp(rng.normal(0,1,n),80,350)*.03+pad(n,(220,261.6,329.6),.035))
    if who=='papa': return fade(pad(n,(196,246.9,293.7,392),.05))
    if who=='tinda': return fade(pad(n,(174.6,220,261.6,349.2),.045))
    if who in('chacha','ghost'):
        cr=np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*27*t)>0)*(np.sin(2*np.pi*1.3*t)>.1)*.009; return fade(cr+pad(n,(55,58.3,82.4),.11)+bp(w,150,500)*.02*(1+.8*np.sin(2*np.pi*.21*t)))
    if who=='seth': return fade(pad(n,(98,103.8,146.8),.07))
    return fade(pad(n,(220,277.2,329.6),.045))
def track(who,dur):
    n=int(round(dur*SR)); v=wav(who); v=v/np.sqrt(np.mean(v[np.abs(v)>.02]**2))*.13; x=np.zeros(n); o=int(PRE*SR); x[o:o+len(v)]=v[:n-o]
    if who=='ghost': x=reverb(x,2.2,.55)
    if who=='chacha': x=reverb(x,1.0,.16)
    return np.tanh((x+bed(who,n))*1.25)/1.1
def save(p,x):
    with wave.open(p,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32000).astype(np.int16).tobytes())
