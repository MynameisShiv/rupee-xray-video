"""Turns a render into a hand-painted 2D frame: brush-shaped smoothing, soft cel tones, ink lines, paper."""
import cv2, numpy as np, sys
def kuwahara(img,r,q=9,sect=8):
    h,w=img.shape[:2]; y,x=np.mgrid[-r:r+1,-r:r+1].astype(np.float32); g=np.exp(-(x*x+y*y)/(2*(r*.5)**2)); a=np.arctan2(y,x); num=0; den=0
    I2=img*img
    for k in range(sect):
        d=np.abs((a-2*np.pi*k/sect+np.pi)%(2*np.pi)-np.pi); m=g*np.clip(1-d/(2*np.pi/sect),0,1)*((x*x+y*y)<=r*r); m[r,r]=g[r,r]/sect; m/=m.sum()
        mu=cv2.filter2D(img,-1,m); v=np.maximum(cv2.filter2D(I2,-1,m)-mu*mu,0).sum(2); wt=1/(1+(v*600)**(q/2)); num=num+mu*wt[...,None]; den=den+wt
    return num/den[...,None]
def paint(img,seed=1):
    I=img.astype(np.float32)/255; h,w=I.shape[:2]; s=w/1080
    a=kuwahara(I,max(2,int(9*s))); fine=kuwahara(I,max(2,int(4*s)))
    G=cv2.cvtColor(I,cv2.COLOR_BGR2GRAY); det=cv2.GaussianBlur(np.abs(G-cv2.GaussianBlur(G,(0,0),5*s)),(0,0),5*s); m=np.clip(det*16-.25,0,1)[...,None]; P=a*(1-m)+fine*m
    lab=cv2.cvtColor(P,cv2.COLOR_BGR2LAB); L=lab[...,0]/100; n=8; x=L*n; f=np.floor(x); t=x-f; t=np.clip((t-.5)*2.1+.5,0,1); Lq=(f+t*t*(3-2*t))/n; lab[...,0]=np.clip((L*.45+Lq*.55)*1.06+.015,0,1)*100; lab[...,1:]*=1.16; P=np.clip(cv2.cvtColor(lab,cv2.COLOR_LAB2BGR),0,1)
    g=cv2.cvtColor(np.clip(fine,0,1),cv2.COLOR_BGR2GRAY); g=np.sqrt(g+.01); e=cv2.GaussianBlur(g,(0,0),1.3*s)-.985*cv2.GaussianBlur(g,(0,0),2.6*s); ink=np.clip(-(e-.004)*34,0,1)*.62; ink=cv2.GaussianBlur(ink,(0,0),.6*s)[...,None]; P=P*(1-ink)+np.array([.10,.07,.09],np.float32)*ink
    r=np.random.default_rng(seed); N=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),1.1*s); N/=N.std(); S=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype(np.float32),(0,0),sigmaX=26*s,sigmaY=3*s); S/=S.std()
    P=P*(1+.018*N+.022*S)[...,None]; return (np.clip(P,0,1)*255).astype(np.uint8)
if __name__=='__main__': cv2.imwrite(sys.argv[2],paint(cv2.imread(sys.argv[1])))
