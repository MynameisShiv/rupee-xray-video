"""The human cast. build(name, mood, viseme, blink)"""
from dress import *
ARM={'upperarm01.L':(0,0,-30),'upperarm01.R':(0,0,30)}
MOOD={'neutral':{},'warm':{'mouth-corner-puller':.38,'eyebrows-*-up':.1},'happy':{'mouth-corner-puller':.85,'eye-*-slit':.25,'eyebrows-*-up':.25},'sad':{'mouth-depression':.9,'eyebrows-*-inner-up':1.1,'eye-*-slit':.25},'angry':{'eyebrows-*-down':1.7,'eye-*-slit':.25,'mouth-depression':.7,'mouth-compression':.4,'nose-compression':.6},
 'shock':{'eyebrows-*-up':.9,'eyebrows-*-inner-up':.5,'eye-*-opened-up':.9},'worry':{'eyebrows-*-inner-up':1.0,'mouth-depression':.35,'eye-*-opened-up':.25},'smug':{'mouth-corner-puller':.6,'eye-*-slit':.45,'eyebrows-left-up':.6,'eyebrows-right-down':.4}}
OPEN={'X':{},'A':{'mouth-compression':.3},'B':{'mouth-open':.10,'mouth-part-later':.35},'C':{'mouth-open':.30},'D':{'mouth-open':.55},'E':{'mouth-open':.30,'mouth-pursing':.45},'F':{'mouth-open':.10,'mouth-pursing':.9}}
def mk(name,mood,vis,blink,mods={},cut=-3.5,arm=ARM,**k):
    ex={}
    for d in (MOOD[mood],OPEN[vis]):
        for a,w in d.items(): ex[a]=ex.get(a,0)+w
    if blink: ex={a:w for a,w in ex.items() if not a.startswith('eye-')}; ex['eye-*-closure']=1
    return person(dict(prop=.6,mods={'eyes/*-eye-scale-incr':1.15,**mods},**k),ex,arm,cut=cut)
def body(z0=-1.0): return lambda v:(v[:,2]<z0)
top=lambda zb,zf,vx=.0:(lambda x,y:zb+(zf-zb)*np.clip((.45-y)/1.0,0,1)+vx*np.abs(x))
def cloth(p,name,plane,**k): return garment(p,name,lambda v:v[:,2]<plane(v[:,0],v[:,1]),**k)
def scalp(front=.62,side=.50,temple=.20,back=-.45,pk=0):
    """>0 where hair grows. coordinates: eyes z=.06, crown ~1.05"""
    def f(P):
        x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]; line=front-pk*np.exp(-(x/.12)**2)+.05*np.exp(-((x-.38)/.12)**2)-(front-temple)*sm(x,.42,.62); line=line+.012*np.sin(P[:,0]*31)+.010*np.sin(P[:,0]*67+1); line=np.where(y>-.35,line-(line-back)*sm(y,-.35,.18),line)
        ear=(np.abs(P[:,0])>.60)&(np.hypot((y-.05)/.26,(z+.03)/.30)<1); return np.clip((z-line)*11-.25,0,1)*(~ear)
    return f
def under(p,C,mix,G,f,col,k=.85): return mix(C,col,k*np.clip(f(p.v0),0,1))
def tangent(sx=.6,sy=.6,sz=-.3,part=0): return lambda P,N:np.c_[np.where(P[:,0]>part,1.,-1.)*sx,np.full(len(P),sy),np.full(len(P),sz)]
def papa(mood='neutral',vis='X',blink=0):
    p=mk('papa',mood,vis,blink,gender='male',age=.64,race=(.6,.15,.25),muscle=.4,weight=.36,mods={'nose/nose-scale-horiz-incr':.2,'cheek/*-cheek-volume-decr':.25,'ears/*-ear-scale-incr':.2})
    f=scalp(.72,temple=.30,pk=-.04); bd=lambda P:np.clip((-.38-P[:,2])*7,0,1)*(P[:,2]>-.98)*(P[:,1]<-.05)*(np.abs(P[:,0])<.62)
    skin(p,'#9a6440','#84483c','#b0573f',paint=lambda p,C,m,G:m(under(p,C,m,G,f,'#1c1410'),'#5a4a40',.28*bd(p.v0)*(p.att[:,0]<.3)),bags=.45); mouthparts(p); eyes(p); lash2(p,.6); brows(p,'#17100c',thick=.044,grey=.12); stache2(p,'#17100c',grey=.18,L=.14,w=.29,n=2800); beard(p,'#2a211c',lambda P:bd(P)*(np.abs(P[:,2]-p.lipc[2])>.12),6000,.018,grey=.4)
    H2(p,'hair',42000,f,lambda P,N:np.c_[(-.25+1.0*sm(P[:,0],-.55,-.32)),.25+.3*sm(P[:,1],-.5,.3),-.15-.8*(np.abs(P[:,0])>.5)],lambda P:.10+.15*sm(P[:,2],.45,.8),'#15100d',grey=lambda P:.08+.4*sm(-P[:,2],-.45,.0),lift=.35,grav=(0,0,-.2))
    pl=top(-1.02,-1.50); cloth(p,'shirt',pl,col='#7d9cb4',off=.075); shirt_collar(p,'shirt',pl,'#89a7be'); buttons(p,'shirt',(-1.80,-2.15,-2.5))
    g=checks('gam','#f3ece0','#c22f35',22); K=[(-.60,-.62,-3.2),(-.56,-.66,-2.4),(-.48,-.56,-1.75),(-.40,-.16,-1.18),(-.28,.30,-1.02),(0,.46,-.98),(.28,.30,-1.02),(.40,-.16,-1.18),(.48,-.56,-1.75),(.56,-.66,-2.2),(.58,-.66,-2.55)]; drape(p,'shirt',K,.17,g); return p
def drape(p,g,K,w,m,col='#ffffff',thick=.05,n=70,k=9,seed=2):
    """strip of cloth lying over the garment"""
    v,q=p.g[g]; bv=BVHTree.FromPolygons(v.tolist(),q.tolist()); C=CubicSpline(np.linspace(0,1,len(K)),np.array(K)); R=[]; r=np.random.default_rng(seed); a,b=r.random(2)*6
    for t in np.linspace(0,1,n):
        c=C(t); T_=C(t,1); T_/=np.linalg.norm(T_); h,nn,_,_=bv.find_nearest(Vector(c)); nn=np.array(nn); s=np.cross(T_,nn); s/=np.linalg.norm(s); row=[]
        for i,u in enumerate(np.linspace(-1,1,k)):
            x=c+s*u*w*(1+.10*math.sin(t*9+a)); h,n2,_,_=bv.find_nearest(Vector(x)); n2=np.array(n2); h=np.array(h); d=(x-h)@n2; x=h+n2*max(min(d,.10),0)*.3+n2*(.045+.028*math.sin(u*7+b+2.2*math.sin(t*5))) if d<.45 else x; row.append(x)
        R.append(row)
    R=np.array(R)
    for _ in range(3): R[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4
    return loft('drape_'+g+str(seed),R,col,m,thick)
def pinky(mood='neutral',vis='X',blink=0):
    p=mk('pinky',mood,vis,blink,gender='female',age=.37,race=(.75,.15,.10),muscle=.4,weight=.42,mods={'eyes/*-eye-scale-incr':1.35,'nose/nose-scale-horiz-decr':.3,'mouth/mouth-scale-horiz-decr':.1,'head/head-oval':.4})
    f=scalp(.57,temple=.10,back=-.40); part=.05
    skin(p,'#b97e55','#b0545a','#cf6a5a',paint=lambda p,C,m,G:under(p,C,m,G,f,'#17100d'),bags=.12); mouthparts(p); eyes(p,size=.54,pupil=.24); lash2(p,1.0,r=.005,n=4); brows(p,'#1a110d',thick=.026,arch=.030,n=520)
    H2(p,'hair',62000,lambda P:f(P)*(np.abs(P[:,0]-part)>.002),lambda P,N:np.c_[np.where(P[:,0]>part,1.,-1.)*(.02+.98*sm(np.abs(P[:,0]-part),.02,.20))*(.8-.3*sm(P[:,1],-.4,.5)),.55+.5*sm(P[:,1],-.6,.2),-.25-.5*sm(-P[:,2],-.7,.2)],lambda P:.30-.10*(np.abs(P[:,0])>.55),'#1a0f0b',lift=.08,rough=.24,grav=(0,0,-.08),clump=.02,r=.005)
    braid([(-.30,.75,-.25),(-.52,.52,-.75),(-.62,-.02,-1.18),(-.56,-.62,-1.62),(-.52,-.88,-2.15),(-.50,-.90,-2.8)]); jhumka(p)
    pl=top(-1.0,-1.62); cloth(p,'kurti',pl,col='#e9a233',off=.10,it=40); tube('pipe',ring(*p.g['kurti'],pl),.026,'#c4541f',closed=True)
    drape(p,'kurti',[(.62,-.62,-3.2),(.60,-.70,-2.4),(.52,-.60,-1.75),(.42,-.15,-1.20),(.30,.32,-1.05),(0,.48,-1.0),(-.30,.32,-1.05),(-.42,-.15,-1.20),(-.52,-.60,-1.75),(-.60,-.70,-2.4),(-.62,-.62,-3.2)],.19,mat('dupm',.8,sheen=.5,bump=.2,bscale=80,color='#14808a')); return p
def boss(mood='neutral',vis='X',blink=0):
    p=mk('boss',mood,vis,blink,gender='male',age=.68,race=(.85,.10,.05),muscle=.45,weight=.98,mods={'neck/neck-double-incr':.6,'head/head-fat-incr':.45,'nose/nose-volume-incr':.3,'eyes/*-eye-scale-incr':.9})
    f0=scalp(1.4,temple=.10); f=lambda P:np.clip((.50-P[:,2])*9,0,1)*np.clip((P[:,2]+.42)*9,0,1)*sm(P[:,1],-.25,.0)*(~((np.abs(P[:,0])>.60)&(np.hypot((P[:,1]-.05)/.26,(P[:,2]+.03)/.30)<1)))
    skin(p,'#c08a62','#9c5248','#cc6350',paint=lambda p,C,m,G:under(p,C,m,G,f,'#231a16',.7),bags=.3,rough=.36); mouthparts(p); eyes(p,gaze=(.05,-1,0)); lash2(p,.6); brows(p,'#17100c',thick=.050,n=900,arch=.030); stache2(p,'#120c09',L=.20,w=.26,curl=.5,n=3200,thick=.045)
    H2(p,'hair',26000,f,lambda P,N:np.c_[0*P[:,0],.8+0*P[:,0],-.7+0*P[:,0]],.13,'#17110e',grey=.22,lift=.2)
    pl=top(-1.0,-1.28); cloth(p,'coat',pl,col='#242b4d',off=.09,m=mat('coatm',.6,sheen=.4,bump=.12,bscale=100)); r=ring(*p.g['coat'],pl,72); c=unit((r-r.mean(0))*[1,1,0]); loft('band',[r-[0,0,.05]+c*.01,r+[0,0,.08]+c*.02,r+[0,0,.19]+c*.012],'#2b3360',closed=True); buttons(p,'coat',(-1.55,-1.9,-2.25,-2.6),col='#e8b23c',r=.04)
    v=[on(p,'coat',x,-1.62-.62*(1-(x/.55)**2),.045) for x in np.linspace(-.55,.55,40)]; S=Sculpt()
    for a,b in zip(v[:-1],v[1:]): S.add(cap(tuple(a),tuple(b),.030),'#f0b52e',.002)
    S.mesh('chain',(-.7,-2.6,-2.5),(.7,-.2,-1.3),.012,mat('gold',.22,metal=1)); return p
def mummy(mood='neutral',vis='X',blink=0):
    p=mk('mummy',mood,vis,blink,gender='female',age=.58,race=(.75,.1,.15),muscle=.4,weight=.62,mods={'head/head-round':.4,'nose/nose-scale-horiz-incr':.1})
    f=scalp(.57,temple=.10,back=-.40)
    skin(p,'#ad754e','#a8484e','#c6604e',paint=lambda p,C,m,G:under(p,C,m,G,f,'#17100d'),bags=.25); mouthparts(p); eyes(p); lash2(p,.9,r=.005,n=4); brows(p,'#1a110d',thick=.030,arch=.030); bindi(p)
    H2(p,'hair',62000,lambda P:f(P)*(np.abs(P[:,0])>.002),lambda P,N:np.c_[np.where(P[:,0]>0,1.,-1.)*(.12+.88*sm(np.abs(P[:,0]-0),.0,.16))*(.8-.3*sm(P[:,1],-.4,.5)),.6+.5*sm(P[:,1],-.6,.2),-.2-.4*sm(-P[:,2],-.7,.2)],.28,'#1a100c',lift=.08,rough=.26,grav=(0,0,-.08),clump=.02,r=.005,grey=.03)
    b=Sculpt().add(ell((0,1.05,-.15),(.34,.26,.32)),'#1a100c'); b.mesh('bun',(-.5,.6,-.6),(.5,1.5,.3),.02,mat('bunm',.35,bump=.6,bscale=30)); jhumka(p)
    pl=top(-1.05,-1.55); cloth(p,'blouse',pl,col='#1f6f5c',off=.05,it=20); tube('pipe',ring(*p.g['blouse'],pl),.020,'#e3b445',closed=True)
    pal=lambda v:(v[:,2]<np.where(v[:,0]>-.05,-1.10+.0*v[:,0],-1.75+1.05*(v[:,0]+.05)*1.0)-.35*(v[:,1]<-.2)*(v[:,0]>-.05)*np.clip((.45-v[:,0])*1.6,0,1))&(v[:,0]>-1.02+0*v[:,2])&(np.abs(v[:,0])<1.02)
    garment(p,'saree',pal,off=.13,it=30,col='#c2255c',fold=.035,ff=9,paint=lambda w,C:C); edge(p,'saree',.035,'#e9b93d'); return p
def chhotu(mood='neutral',vis='X',blink=0):
    p=mk('chhotu',mood,vis,blink,gender='male',age=.19,race=(.7,.15,.15),muscle=.4,weight=.5,mods={'eyes/*-eye-scale-incr':1.25,'ears/*-ear-wing-incr':.35})
    f=scalp(.60,temple=.18)
    skin(p,'#a96f49','#a45450','#cb6552',paint=lambda p,C,m,G:under(p,C,m,G,f,'#17100d'),bags=.08); mouthparts(p); eyes(p,size=.56,pupil=.25); lash2(p,.9); brows(p,'#1a110d',thick=.030,n=560)
    H2(p,'hair',46000,f,lambda P,N:np.c_[(-.2+.85*sm(P[:,0],-.55,-.30)),-.45+1.2*sm(P[:,1],-.45,.35),-.05-.7*(np.abs(P[:,0])>.48)-.5*sm(P[:,1],.2,.7)],lambda P:.17+.13*sm(P[:,2],.5,.9),'#1a110d',lift=.26,clump=.05,grav=(0,0,-.30))
    pl=top(-1.02,-1.25); cloth(p,'tee',pl,col='#d8412f',off=.09,it=25); tube('rib',ring(*p.g['tee'],pl),.045,'#f0d9a8',closed=True); return p
def dadi(mood='neutral',vis='X',blink=0):
    p=mk('dadi',mood,vis,blink,gender='female',age=.93,race=(.8,.1,.1),muscle=.35,weight=.5,mods={'eyes/*-eye-scale-incr':1.0,'mouth/mouth-laugh-lines-in':.6,'eyes/*-eye-bag-incr':.6})
    f=scalp(.60,temple=.12,back=-.40)
    skin(p,'#b07b55','#9c5450','#bf6350',paint=lambda p,C,m,G:under(p,C,m,G,f,'#8d8780',.8),bags=.4); mouthparts(p); eyes(p); lash2(p,.5); brows(p,'#a9a39b',thick=.028,n=450)
    H2(p,'hair',52000,lambda P:f(P)*(np.abs(P[:,0])>.002),lambda P,N:np.c_[np.where(P[:,0]>0,1.,-1.)*(.12+.88*sm(np.abs(P[:,0]),.0,.16))*.8,.6+.4*sm(P[:,1],-.6,.2),-.2-.4*sm(-P[:,2],-.7,.2)],.26,'#d5d0c8',lift=.08,rough=.4,grav=(0,0,-.08),clump=.02,r=.005,var=.1); glasses(p,'#3a2417')
    pl=top(-1.05,-1.45); cloth(p,'blouse',pl,col='#6a5a9c',off=.05,it=20)
    pal=lambda v:(v[:,2]<np.where(v[:,0]>-.05,-1.10,-1.75+1.05*(v[:,0]+.05))-.35*(v[:,1]<-.2)*(v[:,0]>-.05)*np.clip((.45-v[:,0])*1.6,0,1))&(np.abs(v[:,0])<1.02)
    garment(p,'saree',pal,off=.13,it=30,col='#ece6da',fold=.035,ff=9); edge(p,'saree',.030,'#7a3f98'); hood(p,'#ece6da',bpy.data.materials['sareem'],'#7a3f98'); return p
def rocky(mood='neutral',vis='X',blink=0):
    p=mk('rocky',mood,vis,blink,gender='male',age=.46,race=(.75,.1,.15),muscle=.7,weight=.45,mods={'chin/chin-width-incr':.2,'nose/nose-scale-horiz-incr':.1})
    f=scalp(.64,temple=.22); bd=lambda P:np.clip((-.42-P[:,2]+.35*sm(np.abs(P[:,0]),.35,.6))*9,0,1)*(P[:,2]>-1.0)*(P[:,1]<-.02)*(np.abs(P[:,0])<.64)*np.clip((np.hypot(P[:,0]/.30,(P[:,2]+.55)/.13)-1)*3,0,1)
    skin(p,'#a87049','#935048','#c0604c',paint=lambda p,C,m,G:m(under(p,C,m,G,f,'#17100d'),'#3a2a22',.55*bd(p.v0)),bags=.15); mouthparts(p); eyes(p); lash2(p,.7); brows(p,'#140d0a',thick=.042,n=850)
    beard(p,'#1a120e',bd,15000,.045); stache2(p,'#1a120e',L=.07,w=.25,thick=.03,n=1300)
    fade=lambda P:sm(P[:,2]-.25*np.abs(P[:,0]),.38,.72); H2(p,'hair',50000,f,lambda P,N:np.c_[.35+0*P[:,0],.55+.5*sm(P[:,1],-.5,.3),.35-1.1*(1-fade(P))],lambda P:.05+.34*fade(P)*(1-.4*sm(P[:,1],-.2,.6)),'#17100c',lift=lambda P:.25+.75*fade(P)*sm(-P[:,1],-.1,.6),grav=(0,.35,-.25),clump=.06)
    pl=top(-.98,-1.30); cloth(p,'hood',pl,col='#2f3440',off=.12,it=35,fold=.035); tube('hd',ring(*p.g['hood'],pl)+[0,.02,.03],.115,'#373d4a',closed=True); 
    for s in (1,-1): a=on(p,'hood',.14*s,-1.45,.05); P=[on(p,'hood',.14*s+.01*s*i,-1.45-.12*i,.04) for i in range(6)]; tube(f'cord{s}',P,.018,'#e8e2d6')
    return p
def vicky(mood='neutral',vis='X',blink=0):
    p=mk('vicky',mood,vis,blink,gender='male',age=.50,race=(.85,.1,.05),muscle=.4,weight=.42,mods={'head/head-invertedtriangular':.4,'nose/nose-hump-incr':.4,'chin/chin-prominent-incr':.2,'eyes/*-eye-scale-incr':.9})
    f=scalp(.68,temple=.28,pk=.10); go=lambda P:np.clip((-.72-P[:,2])*12,0,1)*(np.abs(P[:,0])<.17)*(P[:,1]<-.4)
    skin(p,'#bd8a64','#97514a','#c2634f',paint=lambda p,C,m,G:m(under(p,C,m,G,f,'#17100d'),'#3a2a22',.4*go(p.v0)),bags=.35); mouthparts(p); eyes(p,gaze=(.10,-1,0)); lash2(p,.6); brows(p,'#140d0a',thick=.034,arch=.035)
    beard(p,'#140d0a',go,2600,.035); stache2(p,'#140d0a',L=.07,w=.24,thick=.018,n=900)
    H2(p,'hair',56000,f,lambda P,N:np.c_[.12*P[:,0],1+0*P[:,0],.05-.5*(np.abs(P[:,0])>.5)-.8*sm(P[:,1],.3,.8)],.34,'#0f0b09',lift=.07,rough=.16,clump=.015,grav=(0,0,-.05),r=.005)
    pl=top(-1.02,-1.52); cloth(p,'shirt',pl,col='#6b1f3a',off=.07); shirt_collar(p,'shirt',pl,'#7a2543'); buttons(p,'shirt',(-1.8,-2.15,-2.5),col='#d9b25a')
    ear=p.v0[np.abs(p.v0[:,2]-.0)<.08][:,0].max(); S=Sculpt(); t=np.linspace(-1.45,1.45,24); top_=p.v0[:,2].max()+.10; S.add(chain([((ear+.10)*math.sin(a),.05,-.02+(top_+.02)*max(math.cos(a),0)) for a in np.linspace(-1.57,1.57,30)],[.036]*30),'#22252c'); S.add(sym(ell((ear+.06,.03,-.04),(.085,.20,.22))),'#22252c',.02); S.add(chain([(-(ear+.08),-.06,-.16),(-.72,-.55,-.48),(-.50,-.98,-.62),(-.27,-1.18,-.64)],[.018]*4),'#22252c',.01); S.add(ell((-.23,-1.20,-.64),(.075,.05,.05)),'#111317',.01); S.mesh('headset',(-1.1,-1.35,-.85),(1.1,.4,1.35),.014,mat('hsm',.35,coat=.4)); return p
def neha(mood='neutral',vis='X',blink=0):
    p=mk('neha',mood,vis,blink,gender='female',age=.50,race=(.8,.15,.05),muscle=.45,weight=.45,mods={'cheek/*-cheek-bones-incr':.3,'head/head-oval':.3})
    f=scalp(.57,temple=.10,back=-.40); part=-.14
    skin(p,'#c08d68','#ab3f4c','#cc6858',paint=lambda p,C,m,G:under(p,C,m,G,f,'#1a110d'),bags=.12); mouthparts(p); eyes(p,iris='#2f190b'); lash2(p,1.05,r=.005,n=4); brows(p,'#20140e',thick=.028,arch=.0305)
    H2(p,'hair',64000,lambda P:f(P)*(np.abs(P[:,0]-part)>.002),lambda P,N:np.c_[np.where(P[:,0]>part,1.,-1.)*(.02+.98*sm(np.abs(P[:,0]-part),.02,.20))*(.75),.42+.5*sm(P[:,1],-.6,.2),-.15-.5*sm(-P[:,2],-.7,.2)],.34,'#241510',lift=.10,rough=.24,grav=(0,0,-.10),clump=.02,r=.005)
    # long straight fall behind the ears
    n=16000; a=rng.uniform(-1,1,n); s=np.sign(a); x=.60*s*np.abs(a)**.35; y=.18+.35*rng.random(n)*(1)+.25*(1-np.abs(x)/.6); P0=np.c_[x,y,.15+.35*rng.random(n)]; t=np.linspace(0,1,9)[None,:,None]; en=np.c_[x*1.12+rng.normal(0,.03,n),y-.25*(np.abs(x)>.4)-.05,-1.45-.35*rng.random(n)]; mid=np.c_[x*1.28,y+.02,-.55+0*x]; Q=(1-t)**2*P0[:,None]+2*t*(1-t)*mid[:,None]+t*t*en[:,None]; Q[...,0]+=.02*np.sin(Q[...,2]*6+a[:,None]*20)
    curve_obj('fall',Q,np.clip(np.tile(hexc('#241510'),(n,1))*(1+rng.normal(0,.3,(n,1))),.002,.9),hairmat('fallm',.24),r=.0062,taper=.4)
    pl=top(-1.02,-1.45); cloth(p,'inner',pl,col='#f3eee4',off=.05,it=15); pv=lambda x,y:np.where(y<.0,-1.02-1.7*np.clip(1-np.abs(x)/.42,0,1),-1.02+0*x); cloth(p,'blazer',pv,col='#27566b',off=.115,it=22,m=mat('blm',.7,sheen=.3,bump=.12,bscale=110)); edge(p,'blazer',.030,'#1d4354'); return p
CAST=dict(papa=papa,pinky=pinky,boss=boss,mummy=mummy,chhotu=chhotu,dadi=dadi,rocky=rocky,vicky=vicky,neha=neha)
BG=dict(papa='#8b7a5a',pinky='#2f7f7c',boss='#4a2f63',mummy='#b8763a',chhotu='#4f7fae',dadi='#8c6a7c',rocky='#a05a3a',vicky='#26304a',neha='#7f8f9c')
def portrait(who,path,mood='neutral',vis='X',blink=0,w=800,h=1000,spp=24,pct=100):
    reset(); mh.rng.bit_generator.state=np.random.default_rng(7).bit_generator.state; CAST[who](mood,vis,blink)
    c=BG[who]; bpy.ops.mesh.primitive_plane_add(size=1,location=(0,5,0),rotation=(math.radians(90),0,0)); o=bpy.context.object; o.scale=(30,30,1); o.data.materials.append(mat('bg',.9,color=c)); world('#59607a',.6)
    area((-2.8,-4.4,2.6),(0,0,-.2),2.8,420,'#ffdcb8'); area((3.6,-3.4,.6),(0,0,-.3),3,130,'#a8b8ea'); area((2.6,2.8,3),(0,0,0),1.8,380,'#ffc890'); area((-3,2.6,2.2),(0,0,0),1.8,220,'#9fb8ff'); area((0,2.5,1),(0,5,0),2,120,'#ffe6c4')
    camera((0,-10.2,.05),(0,0,-.34),88,focus=(0,-.85,0),fstop=2.2); render(path,w=w,h=h,spp=spp,pct=pct)
if __name__=='__main__':
    S_='/tmp/claude-0/s/057370319040/scratchpad/'; mood,pct=sys.argv[1],int(sys.argv[2])
    import traceback
    for n in sys.argv[3:]:
        try: portrait(n,S_+f'c_{n}_{mood}.png',mood,pct=pct,spp=12)
        except Exception: traceback.print_exc()
