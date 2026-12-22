"""Hair, brows, lashes, clothes and props for mh.person()"""
from mh import *; import mh
from human import folds, checks
def H2(p,name,n,keep,comb,L,col,r=.0045,var=.22,grav=(0,0,-.25),clump=.05,segs=6,rough=.35,grey=0,lift=.10,curl=0,gc='#b9b4ac'):
    P0,P,N=scatter0(p,n,keep); C=np.tile(hexc(col),(n,1))*(1+rng.normal(0,var,(n,1)))
    if grey: k=rng.random(n)<(grey(P0) if callable(grey) else grey); C[k]=hexc(gc)
    d=comb(P0,N); d=d-N*(d*N).sum(1)[:,None]; d=unit(unit(d)+N*(lift(P0)[:,None] if callable(lift) else lift)+rng.normal(0,.05,(n,3))+np.sin(P0*np.array([19,23,17])).sum(1)[:,None]*clump)
    LL=(L(P0) if callable(L) else np.full(n,L))*(rng.random(n)*.35+.82)
    return strands(name,P-N*.012,d,LL,np.clip(C,.002,.95),hairmat(name,rough),r=r,segs=segs,gravity=grav,curl=curl)
def brows(p,col,n=650,z=.165,arch=.022,thick=.036,x0=.105,x1=.46,L=.075,r=.0048,grey=0,drop=.045):
    u=rng.random(2*n); sx=np.r_[np.ones(n),-np.ones(n)]; ez=p.eyes[0][0][2] if 0 else .06; x=(x0+(x1-x0)*u); w=thick*np.clip(1.15-.75*u,.2,1)*np.clip(u*6+.5,0,1)
    zz=ez+z+arch*np.sin(u*3.14)+.055*(u-.35)-drop*np.clip(u-.70,0,1)*2.2+rng.uniform(-1,1,2*n)*w*.8; X=shoot(p,x*sx,zz); P,N=attach(p,X)
    d=np.c_[sx*(.55+.5*u),np.zeros(2*n),.75*(1-u)**1.5-.30*u]; d=unit(unit(d-N*(d*N).sum(1)[:,None])+N*.12); C=np.tile(hexc(col),(2*n,1))*(1+rng.normal(0,.2,(2*n,1)))
    if grey: C[rng.random(2*n)<grey]=hexc('#b9b4ac')
    strands('brow',P-N*.004,d,L*(.7+.5*rng.random(2*n)),np.clip(C,.002,.9),hairmat('browm',.5),r=r,gravity=(0,0,-.05))
def stache2(p,col,n=2200,w=.27,z=None,droop=.05,L=.13,thick=.045,grey=0,curl=0,r=.0052,gap=.012):
    lip=p.lipc; z=lip[2]+.155 if z is None else z; u=rng.random(n); sx=rng.choice([1,-1],n); X=shoot(p,sx*(gap+u*w),z-droop*u*u+rng.uniform(-1,1,n)*thick*(1-.5*u)); P,N=attach(p,X)
    d=np.c_[sx*(.45+.8*u),np.zeros(n),-.8+.6*u+curl*u*u*1.8]; d=unit(unit(d-N*(d*N).sum(1)[:,None])+N*.22); C=np.tile(hexc(col),(n,1))*(1+rng.normal(0,.2,(n,1)))
    if grey: C[rng.random(n)<grey]=hexc('#b9b4ac')
    strands('st',P-N*.004,d,L*(.75+.4*rng.random(n)),np.clip(C,.002,.9),hairmat('stm',.45),r=r,gravity=(0,0,-.10+curl*.6))
def beard(p,col,keep,n=9000,L=.03,r=.0032,grey=0):
    H2(p,'beard',n,keep,lambda P,N:np.tile([0,-.3,-1.],(len(P),1)),L,col,r=r,segs=3,clump=0,lift=.5,grey=grey,grav=(0,0,-.1))
def lash2(p,L=1.0,r=.0042,n=3):
    A=[];B=[]
    for k in ('helper-l-eyelashes-1','helper-r-eyelashes-1','helper-l-eyelashes-2','helper-r-eyelashes-2'):
        c=p.eyes[0 if '-l-' in k else 1][0]
        for q in p.f[k]:
            if p.V0[q][:,2].mean()<.055: continue
            v=p.Ve[q]; e=[(0,1,3,2),(1,2,0,3)]; best=max(e,key=lambda t:abs(np.linalg.norm(v[t[1]]-c)-np.linalg.norm(v[t[0]]-c)+np.linalg.norm(v[t[3]]-c)-np.linalg.norm(v[t[2]]-c)))
            a,b,a2,b2=[v[i] for i in best]
            if np.linalg.norm(a-c)>np.linalg.norm(b-c): a,b,a2,b2=b,a,b2,a2
            for u in np.linspace(0,1,n,endpoint=False): s=a*(1-u)+a2*u; t=b*(1-u)+b2*u; A.append(s); B.append(s+(t-s)*L)
    A,B=np.array(A),np.array(B); t=np.linspace(0,1,4)[None,:,None]; curve_obj('lash',A[:,None]*(1-t)+B[:,None]*t,np.tile(hexc('#0b0706'),(len(A),1)),hairmat('lashm',.5),r=r,taper=.45)
# ---------------- clothes ----------------
def smooth(v,q,it):
    n=len(v)
    for _ in range(it):
        S=np.zeros_like(v); c=np.zeros(n)
        for k in range(4): np.add.at(S,q[:,k],v[q[:,(k+1)%4]]+v[q[:,(k+3)%4]]); np.add.at(c,q[:,k],2)
        v=np.where(c[:,None]>0,S/np.maximum(c,1)[:,None],v)
    return v
def garment(p,name,keep,off=.07,it=12,col='#7f9bb0',m=None,fold=.022,ff=6,seed=3,paint=None,thick=.02,acting=False):
    """keep(v)->mask on neutral vertices"""
    v=p.v0; k=keep(v); q=p.q[k[p.q].all(1)]; w=v+p.n0*off; w=smooth(w,q,it); ids=np.unique(q)
    n=tri_nrm(w,q); d=((w-v)*p.n0).sum(1); w=w+n*np.clip(off*.55-d,0,.2)[:,None]; w=smooth(w,q,2); w=w+n*(folds(fold,ff,seed)(w.astype(np.float32)))[:,None]
    M=np.full(len(v),-1); M[ids]=np.arange(len(ids)); C=np.tile(hexc(col),(len(ids),1))
    if paint: C=paint(w[ids],C)
    o=mesh_obj(name,w[ids],M[q],C,m or mat(name+'m',.88,sheen=.35,bump=.18,bscale=95)); s=o.modifiers.new('t','SOLIDIFY'); s.thickness=thick; s.offset=1; p.g=getattr(p,'g',{}); p.g[name]=(w,q); return o
def loops(q,mn=30):
    E=np.sort(np.concatenate([q[:,[i,(i+1)%4]] for i in range(4)]),1); u,c=np.unique(E,axis=0,return_counts=True); adj={}
    for a,b in u[c==1]: adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
    seen=set(); O=[]
    for s in list(adj):
        if s in seen: continue
        L=[s]; seen.add(s); cur=s
        while True:
            nx=[x for x in adj[cur] if x not in seen]
            if not nx: break
            cur=nx[0]; seen.add(cur); L.append(cur)
        if len(L)>=mn: O.append(L)
    return O
def ring(w,q,plane=None,n=96,a0=0,a1=360,k=7):
    """neck opening of a garment, sampled by angle (0 = front centre, going to her/his left)"""
    L=max(loops(q),key=lambda l:w[l][:,2].mean()); P=w[L]; c=P.mean(0); A=np.degrees(np.arctan2(P[:,0]-c[0],-(P[:,1]-c[1])))%360; o=np.argsort(A); A,P=A[o],P[o]; t=np.linspace(a0,a1,n,endpoint=(a1-a0)!=360)
    A=np.r_[A-360,A,A+360]; P=np.r_[P,P,P]; f=np.ones(k)/k; P=np.array([np.convolve(P[:,i],f,'same') for i in range(3)]).T; return np.array([np.interp(t,A,P[:,i]) for i in range(3)]).T
def tube(name,pts,rad,col,m=None,closed=False,vox=None):
    s=Sculpt(); P=[tuple(x) for x in pts]+([tuple(pts[0])] if closed else []); s.add(chain(P,[rad]*len(P)) if np.isscalar(rad) else chain(P,list(rad)),col); a=np.array(P); mx=np.max(rad)+.04; s.mesh(name,a.min(0)-mx,a.max(0)+mx,vox or max(np.max(rad)*.35,.008),m or mat(name+'m',.8,sheen=.3)); 
def loft(name,rows,col,m=None,thick=.02,closed=False,lv=2):
    R=np.array(rows); a,b=R.shape[:2]; q=[(i*b+j,i*b+(j+1)%b,(i+1)*b+(j+1)%b,(i+1)*b+j) for i in range(a-1) for j in range(b if closed else b-1)]
    o=mesh_obj(name,R.reshape(-1,3),np.array(q),np.tile(hexc(col),(a*b,1)),m or mat(name+'m',.85,sheen=.3,bump=.15,bscale=95)); s=o.modifiers.new('t','SOLIDIFY'); s.thickness=thick; s.offset=0; s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=lv; return o
def shirt_collar(p,g,plane,col,m=None,open_=26,h=.17,fall=.20,pt=.12):
    w,q=p.g[g]; r=ring(w,q,plane,60,a0=open_,a1=360-open_); t=np.linspace(-1,1,60); c=r.mean(0); o=unit((r-c)*[1,1,0]); e=np.abs(t)**6
    up=np.array([0,0,1.]); rows=[r-up*.03, r+up*h*.55*(1-.2*e[:,None])+o*.01, r+up*h*(1-.25*e[:,None])+o*.035, r+up*(h*.72-.02*e[:,None])+o*.085, r+up*(h-fall-pt*e[:,None]*.9)+o*(.115+.05*e[:,None])]
    loft('collar_'+g,rows,col,m,.022)
def buttons(p,g,zs,x=0,col='#f4efe2',r=.028):
    w,q=p.g[g]; bv=BVHTree.FromPolygons(w.tolist(),q.tolist()); S=Sculpt(); P=[]
    for z in zs:
        h,n,_,_=bv.ray_cast(Vector((x,-6,z)),Vector((0,1,0)))
        if h: P.append(h); S.add(ell(tuple(h-Vector((0,.022,0))),(r,r*.6,r)),col,.002)
    if P: P=np.array(P); S.mesh('btn_'+g,P.min(0)-.08,P.max(0)+.08,.008,mat('btnm',.3,coat=.4))
def on(p,g,x,z,out=.0):
    w,q=p.g[g]; bv=BVHTree.FromPolygons(w.tolist(),q.tolist()); h,n,_,_=bv.ray_cast(Vector((x,-6,z)),Vector((0,1,0))); return np.array(h)-np.array([0,out,0]) if h else None
def glasses(p,col='#1a1512',rx=.225,rz=.19,r=.016,metal=0,z=0):
    m=mat('glm',.25,color=col,metal=metal,coat=.6); S=Sculpt(); e=[p.eyes[0][0],p.eyes[1][0]]; y=min(a[1]-b for a,b in p.eyes)-.10; f=1.0
    for c in e:
        t=np.linspace(0,2*np.pi,41); sq=lambda a:np.sign(a)*np.abs(a)**.8; S.add(chain([(c[0]+rx*sq(math.cos(a)),y+.05*(abs(c[0]+rx*sq(math.cos(a)))/.5)**2,c[2]-.02+z+rz*sq(math.sin(a))) for a in t],[r]*41),col,.005)
    a=abs(e[0][0])-rx; S.add(chain([(-a,y,.10+z),(0,y-.03,.13+z),(a,y,.10+z)],[r]*3),col,.01)
    ear=p.v0[(np.abs(p.v0[:,2]-.10)<.05)&(np.abs(p.v0[:,1]+.35)<.06)][:,0].max()+.05; X=abs(e[0][0])+rx; S.add(sym(chain([(X-.01,y+.09,.10+z),(ear-.05,y+.45,.11+z),(ear-.02,.0,.12)],[r]*3)),col,.01); S.mesh('glasses',(-1,y-.12,-.4),(1,.2,.45),.009,m)
    g=bpy.data.materials.new('lens'); g.use_nodes=True; nt=g.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); mx=nt.nodes.new('ShaderNodeMixShader'); t1=nt.nodes.new('ShaderNodeBsdfTransparent'); gl=nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.03; mx.inputs[0].default_value=.06; nt.links.new(t1.outputs[0],mx.inputs[1]); nt.links.new(gl.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
    for c in e: bpy.ops.mesh.primitive_circle_add(vertices=48,radius=1,fill_type='NGON',location=(c[0],y+.02,c[2]-.02+z),rotation=(math.radians(90),0,0)); bpy.context.object.scale=(rx,rz,1); bpy.context.object.data.materials.append(g)
def bindi(p,z=.30,r=.024,col='#b3122a'):
    X=shoot(p,np.array([0.]),np.array([.06+z])); P,N=attach(p,X); S=Sculpt().add(ell(tuple(P[0]+N[0]*.004),(r,.010,r)),col); S.mesh('bindi',P[0]-.06,P[0]+.06,.004,mat('bim',.4))
def jhumka(p,col='#ffc94a',drop=.10):
    for s in (1,-1):
        v=p.v0; k=(v[:,0]*s>0)&(np.abs(v[:,1]-.0)<.9)&(v[:,2]<.0)&(v[:,2]>-.55); w=v[k]; ear=w[np.abs(w[:,0])>np.abs(w[:,0]).max()-.10]; e=ear[ear[:,2].argmin()]; S=Sculpt().add(ell((e[0]+.01*s,e[1]-.02,e[2]+.02),.026),col); S.add(cap((e[0]+.01*s,e[1]-.02,e[2]-.03),(e[0]+.01*s,e[1]-.02,e[2]-drop),.018,.052),col,.01); S.mesh('jh',e-[.1,.12,.22],e+[.1,.1,.1],.007,mat('eg',.25,color=col,metal=1,emit='#ff9d1e',estr=.05))
from scipy.interpolate import CubicSpline
def braid(k,n=24,w0=.115,col='#1a0f0b'):
    k=np.array(k); C=CubicSpline(np.linspace(0,1,len(k)),k); B=Sculpt()
    for i in range(n): p=C(i/(n-1)); s=1 if i%2 else -1; w=w0*(1-.25*i/n); B.add(ell(p+[s*.05,0,0],(w*.8,w*.8,w*1.25),(0,s*32,0)),col,.012)
    lo,hi=k.min(0)-.25,k.max(0)+.25; B.mesh('braid',lo,hi,.013,mat('brm',.35,bump=.5,bscale=60)); P,N=scatter('braid',17000); t=np.linspace(0,1,200); cx=C(t); j=np.abs(P[:,2][:,None]-cx[:,2][None]).argmin(1); d=unit(np.c_[-np.sign(P[:,0]-cx[j,0])*.55,0*P[:,0],-np.ones(len(P))]); d=unit(d-N*(d*N).sum(1)[:,None]+N*.1)
    strands('bst',P-N*.004,d,.085*(.7+.6*rng.random(len(P))),np.clip(np.tile(hexc(col),(len(P),1))*(1+rng.normal(0,.3,(len(P),1))),.002,.9),hairmat('brh',.28),r=.005,segs=4,gravity=(0,0,-.05))

def edge(p,g,r,col,sel=None):
    w,q=p.g[g]; m=mat('edge_'+g,.45,color=col,metal=.3,sheen=.2)
    for L in loops(q):
        P=w[L]; n=len(P); I=np.arange(-4,n+4)%n; P=np.array([np.convolve(P[I,i],np.ones(9)/9,'valid') for i in range(3)]).T
        if sel: P=P[sel(P)]
        else: P=np.r_[P,P[:1]]
        if len(P)>5: curve_obj('edge',P[None],np.tile(hexc(col),(1,1)),m,r=r,taper=1.0)
def hood(p,col,m,trim,xf=.84,y0=-.30,top=1.24,side=.02,down=-1.35,flare=.95,back=1.30):
    a=np.linspace(-1,1,61); th=a*1.0; R=[]
    def E(u):
        s=abs(u); g=np.sign(u)
        if s<.62: t=s/.62*math.pi/2; return np.array([g*xf*math.sin(t)**.9,y0,side+(top-side)*math.cos(t)**.85])
        k=(s-.62)/.38; return np.array([g*(xf+(flare-xf)*k**2),y0-.12*k-.10*k*k,side+(down-side)*k])
    F=np.array([E(u) for u in a])
    for t in np.linspace(0,1,24)*math.pi/2:
        c=max(math.cos(t),1e-3)**.55*(1+.16*math.sin(2*t)); r=F.copy(); r[:,0]*=c; k=r[:,2]>side; r[k,2]=side+(r[k,2]-side)*c; r[:,1]=y0+(F[:,1]-y0)*c+(back+.10*(F[:,2]<-.4))*math.sin(t); r+=np.c_[.02*np.sin(a*23+t*3),.018*np.sin(a*19+t*5),0*a]; R.append(r)
    loft('hood',R,col,m,.025); curve_obj('hoode',np.array(R[0])[None],np.tile(hexc(trim),(1,1)),mat('hoodm2',.5,color=trim,sheen=.2),r=.034,taper=1.0)
