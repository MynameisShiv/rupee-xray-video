import cv2,numpy as np,film,talk,collections
a=film.wav('chk.wav'); O={'X':0,'A':0,'B':1,'F':1,'E':2,'C':2,'D':3}
for i in (4,6,9,10):
    n=film.LEN[i]; ST=film.ST[i]; C=film.char(film.S[i][1]); VS=film.visemes(i,n)
    v=film.A[i]; pre=film.S[i][6]
    clean=np.array([np.sqrt(np.mean(v[max(0,int((f/30-pre)*48000)):max(1,int((f/30-pre+1/30)*48000))]**2)) if 0<=f/30-pre<len(v)/48000-.034 else 0 for f in range(n)])
    mix=np.array([np.sqrt(np.mean(a[int((ST+f)*1600):int((ST+f+1)*1600)]**2)) for f in range(n)])
    o=np.array([O[x] for x in VS],float)
    def lag(d,e):
        d=np.convolve(d,np.ones(3)/3,'same'); e=np.convolve(e,np.ones(3)/3,'same')
        R={l:np.corrcoef(d[max(0,l):n+min(0,l)],e[max(0,-l):n-max(0,l)])[0,1] for l in range(-6,7)}; b=max(R,key=R.get); return b,round(R[b],2),round(R[0],2)
    # per-viseme size of the visible change against closed mouth
    x0,y0,D,_=C.p['D']; h,w=D.shape[:2]; 
    ch={k:round(float(np.abs(C.p[k][2]-C.p['A'][2]).mean()),2) if k in C.p and C.p[k][2].shape==C.p['A'][2].shape else None for k in 'BCDEF'}
    print(i,film.S[i][0],'shape-vs-voice',lag(o,clean),'shape-vs-final mix',lag(o,mix),collections.Counter(VS),ch,'pause frames closed:',round(float(np.mean(o[clean<.02*clean.max()]==0)),2) if (clean<.02*clean.max()).any() else '-')
