import cv2,numpy as np,film,talk
a=film.wav('chk.wav'); c=cv2.VideoCapture('../out/Papa_Ka_Phone_Lock_Final.mp4'); fr=[]
bad=0; prev=None
B={}
for i,s in enumerate(film.S):
    x0,x1,y0,y1=talk.bx(s[1],'D'); n=film.LEN[i]; o=[]; T=[]
    for f in range(n):
        k,g=c.read(); assert k
        t=f/30; u=f/max(n-1,1); z=s[3]+(s[4]-s[3])*(film.ease(t/.35) if i==4 else u); z+=.05*np.exp(-t*11) if i not in(3,4,9) else 0; fx,fy=s[5]; dy=0
        if i==8 and t>film.chunks(i)[1]: z=1.34+.05*(t-film.chunks(i)[1]); fx,fy=760,740
        pan={0:-70,6:105}.get(i,0); m=lambda x,y:(int((x-fx)*z+fx),int((y-fy)*z+fy+pan))
        X0,Y0=m(x0,y0); X1,Y1=m(x1,y1); r=g[max(Y0,0):Y1,max(X0,0):X1]
        o.append(cv2.resize(r,(96,64),interpolation=cv2.INTER_AREA).astype(float).mean(2) if r.size else np.zeros((64,96))); T.append(f)
    o=np.array(o); ST=film.ST[i]; env=np.array([np.sqrt(np.mean(a[int((ST+f)*1600):int((ST+f+1)*1600)]**2)) for f in range(n)])
    # mouth openness = distance from the closed-mouth look of that scene
    q=np.argsort(env)[:max(4,n//10)]; d=np.abs(o-np.median(o[q],0)).mean((1,2))
    sm=lambda v:np.convolve(v,np.ones(3)/3,'same'); d=sm(d); e=sm(env); d-=np.convolve(d,np.ones(31)/31,'same'); e-=np.convolve(e,np.ones(31)/31,'same')
    R={l:np.corrcoef(d[max(0,l):n+min(0,l)],e[max(0,-l):n-max(0,l)])[0,1] for l in range(-6,7)}
    b=max(R,key=R.get); print(i,s[0],'best lag',b,'frames corr %.2f'%R[b],'| at 0: %.2f'%R[0])
