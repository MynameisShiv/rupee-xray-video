"""Anatomically correct people built on the MakeHuman base mesh (CC0)."""
from lib import *
import json, os, functools
MD='/home/claude/mh/makehuman/makehuman/data/'; T=MD+'targets/'
@functools.lru_cache(None)
def base():
    v=[];vt=[];F={};g=None
    for l in open(MD+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': v.append([float(x) for x in p[1:4]])
        elif p[0]=='vt': vt.append([float(x) for x in p[1:3]])
        elif p[0]=='g': g=p[1]
        elif p[0]=='f': F.setdefault(g,[]).append([tuple(int(y) for y in x.split('/')[:2]) for x in p[1:]])
    f={k:np.array([[x[0]-1 for x in q] for q in q_]) for k,q_ in F.items()}; u={k:np.array([[x[1]-1 for x in q] for q in q_]) for k,q_ in F.items()}
    return np.array(v),np.array(vt),f,u
@functools.lru_cache(None)
def tgt(n):
    I=[];D=[]
    for l in open(T+n+'.target'):
        if l[0]=='#' or not l.strip(): continue
        a=l.split(); I.append(int(a[0])); D.append([float(x) for x in a[1:4]])
    return np.array(I,int),np.array(D).reshape(-1,3)
def grp(k): return np.unique(np.concatenate([f.ravel() for n,f in base()[2].items() if n.startswith(k)]))
def shape(gender,age,race=(.6,.2,.2),muscle=.5,weight=.5,prop=0,mods={}):
    """gender 'male'/'female'; age 0..1 (0 baby, .1875 child, .5 young, 1 old)"""
    V=base()[0].copy()
    def ad(n,w):
        if abs(w)>1e-4: i,d=tgt(n); V[i]+=d*w
    ks=[0,.1875,.5,1]; nm=['baby','child','young','old']; j=min(max(np.searchsorted(ks,age)-1,0),2); u=(age-ks[j])/(ks[j+1]-ks[j]); A={nm[j]:1-u,nm[j+1]:u}
    def tri(x,n): return {f'min{n}':max(0,1-2*x),f'average{n}':1-abs(2*x-1),f'max{n}':max(0,2*x-1)}
    for a,wa in A.items():
        for r,wr in zip(('caucasian','asian','african'),race): ad(f'macrodetails/{r}-{gender}-{a}',wa*wr)
        for m,wm in tri(muscle,'muscle').items():
            for w,ww in tri(weight,'weight').items():
                if wa*wm*ww>0:
                    ad(f'macrodetails/universal-{gender}-{a}-{m}-{w}',wa*wm*ww)
                    if prop and a!='baby': ad(f'macrodetails/proportions/{gender}-{a}-{m}-{w}-idealproportions',wa*wm*ww*prop)
    for k,w in mods.items():
        d,n=k.split('/')
        if n.startswith('*'): ad(f'{d}/l{n[1:]}',w); ad(f'{d}/r{n[1:]}',w)
        else: ad(k,w)
    return V
# mouth shapes / face actions -> expression unit weights
def express(V,ex,race='caucasian'):
    for k,w in ex.items():
        for n in ([k.replace('*','left'),k.replace('*','right')] if '*' in k else [k]):
            i,d=tgt(f'expression/units/{race}/{n}'); V[i]+=d*w
    return V
@functools.lru_cache(None)
def rig():
    s=json.load(open(MD+'rigs/default.mhskel')); w=json.load(open(MD+'rigs/default_weights.mhw'))['weights']; return s,{k:np.array(x) for k,x in w.items()}
def pose(V,R):
    """R: bone -> (axis xyz degrees in world, order applied from root)"""
    s,W=rig(); B=s['bones']; J={k:V[i].mean(0) for k,i in s['joints'].items()}; G={}
    def glob(b):
        if b in G: return G[b]
        p=B[b]['parent']; M=glob(p) if p else np.eye(4)
        if b in R:
            r=np.eye(4); r[:3,:3]=np.array(Euler([math.radians(a) for a in R[b]]).to_matrix()); h=J[B[b]['head']]; t=np.eye(4); t[:3,3]=h; ti=np.eye(4); ti[:3,3]=-h; M=M@t@r@ti
        G[b]=M; return M
    out=np.zeros_like(V); tot=np.zeros(len(V)); Vh=np.c_[V,np.ones(len(V))]
    for b,a in W.items():
        if b not in B or not len(a): continue
        i=a[:,0].astype(int); w=a[:,1]; out[i]+=(Vh[i]@glob(b).T)[:,:3]*w[:,None]; tot[i]+=w
    k=tot>1e-6; out[k]/=tot[k][:,None]; out[~k]=V[~k]; return out
def zup(V): return np.c_[V[:,0],-V[:,2],V[:,1]]

# ---------------- meshes ----------------
from mathutils.bvhtree import BVHTree
def tri_nrm(v,q):
    n=np.cross(v[q[:,2]]-v[q[:,0]],v[q[:,3]]-v[q[:,1]]); N=np.zeros_like(v)
    for k in range(4): np.add.at(N,q[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def subdiv(v,q,lv=2,att=None):
    """Catmull-Clark through Blender. att: per vertex values (n,k<=4), carried along. returns v,q,att"""
    ids=np.unique(q); m=np.full(q.max()+1,-1); m[ids]=np.arange(len(ids)); C=np.zeros((len(ids),3))
    if att is not None: C[:,:att.shape[1]]=att[ids][:,:3]
    o=mesh_obj('_t',v[ids],m[q],C,None); s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=lv; s.boundary_smooth='PRESERVE_CORNERS' if hasattr(s,'boundary_smooth') else s.boundary_smooth
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=o.evaluated_get(dg).data; n=len(e.vertices); V=np.empty(n*3,np.float32); e.vertices.foreach_get('co',V); Q=np.empty(len(e.polygons)*4,np.int32); e.loops.foreach_get('vertex_index',Q); A=np.empty(n*4,np.float32); e.color_attributes['Col'].data.foreach_get('color',A)
    bpy.data.objects.remove(o); return V.reshape(-1,3).astype(float),Q.reshape(-1,4),A.reshape(-1,4)[:,:3]
def mag(n):
    i,d=tgt(n); w=np.zeros(len(base()[0])); w[i]=np.linalg.norm(d,axis=1); return w/w.max()
def lipmask():
    lo=np.maximum(mag('mouth/mouth-lowerlip-volume-incr'),0); up=mag('mouth/mouth-upperlip-volume-incr'); return np.clip(np.maximum(lo,up)*1.6-.12,0,1)
class Person: pass
def person(shapekw,ex={},P_=None,eye_r=1.0,race='caucasian',cut=-3.3,size=1.0,eye0=(0,-.80,.06)):
    """returns neutral+acting meshes in stage coordinates (eyes near eye0)"""
    p=Person(); V0=shape(**shapekw); Ve=express(V0.copy(),ex,race); _,vt,f,u=base(); R=P_ or {}
    V0,Ve=zup(pose(V0,R)),zup(pose(Ve,R)); l=V0[grp('helper-l-eye')]; l=l[l[:,0]>0] if 0 else V0[14598:14670]; r=V0[14670:14742]; c=(l.mean(0)+r.mean(0))/2
    d=np.linalg.norm(l.mean(0)-r.mean(0)); k=.60/d*size; tr=lambda V:(V-c)*k+np.array(eye0)
    V0,Ve=tr(V0),tr(Ve); p.V0,p.Ve,p.f,p.k=V0,Ve,f,k
    q=f['body']; q=q[(V0[q][:,:,2].max(1)>cut)]; att=np.c_[lipmask(),mag('head/head-scale-vert-incr'),np.zeros(len(V0))]
    p.v0,p.q,p.att=subdiv(V0,q,2,att); p.v,_,_=subdiv(Ve,q,2,att); p.n=tri_nrm(p.v,p.q); p.n0=tri_nrm(p.v0,p.q)
    p.eyes=[]
    for a,b in ((14598,14670),(14670,14742)): e=Ve[a:b]; mid=(e.max(0)+e.min(0))/2; p.eyes.append((mid,(e.max(0)-e.min(0)).mean()/2*eye_r))
    p.bvh=BVHTree.FromPolygons(p.v0.tolist(),p.q.tolist()); return p
def attach(p,X):
    """points near the neutral skin -> same skin spot on the acting face (position, normal)"""
    O=np.empty_like(X); N=np.empty_like(X)
    for i,x in enumerate(X):
        h,n,fi,_=p.bvh.find_nearest(Vector(x)); q=p.q[fi]; w=1/(np.linalg.norm(p.v0[q]-np.array(h),axis=1)+1e-5)**2; w/=w.sum(); O[i]=np.array(h)+w@(p.v[q]-p.v0[q]); N[i]=w@p.n[q]
    return O,N
def shoot(p,X,Z):
    """front projection onto the neutral face"""
    r=[p.bvh.ray_cast(Vector((x,-6,z)),Vector((0,1,0)))[0] for x,z in zip(X,Z)]; return np.array([a if a is not None else (0,0,0) for a in r],float)
def scatter0(p,n,keep):
    c=p.v0[p.q].mean(1); a=np.linalg.norm(np.cross(p.v0[p.q[:,2]]-p.v0[p.q[:,0]],p.v0[p.q[:,3]]-p.v0[p.q[:,1]]),axis=1)*np.clip(keep(c),0,1); i=rng.choice(len(c),n,p=a/a.sum()); u,w=rng.random((n,1)),rng.random((n,1)); q=p.q[i]
    bl=lambda A:(A[q[:,0]]*(1-u)+A[q[:,1]]*u)*(1-w)+(A[q[:,3]]*(1-u)+A[q[:,2]]*u)*w
    return bl(p.v0),bl(p.v),unit(bl(p.n))
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def skin(p,col='#b57a52',lip='#9c4a48',blush='#c8604c',dark='#7a4630',paint=None,lipk=.85,blk=.35,bags=.25,rough=.46):
    v=p.v0; C=np.tile(hexc(col),(len(v),1)); mix=lambda C,c,w:C*(1-w[:,None])+hexc(c)*w[:,None]; ex=p.eyes[0][0]
    g=lambda c,r:np.exp(-((((v*[1,1,1]-0)-np.array(c))/np.array(r))**2).sum(1)); av=v.copy(); av[:,0]=np.abs(av[:,0]); G=lambda c,r:np.exp(-(((av-np.array(c))/np.array(r))**2).sum(1)); y=ex[1]
    C=mix(C,blush,blk*G((.42,y,-.40),(.22,.5,.20))); C=mix(C,blush,blk*.8*G((0,y-.40,-.42),(.12,.3,.12))); C=mix(C,dark,bags*G((.27,y-.1,-.16),(.17,.4,.07))); C=mix(C,dark,.22*G((.30,y,.13),(.19,.4,.09)))
    if paint: C=paint(p,C,mix,G)
    C=mix(C,lip,lipk*sm(p.att[:,0],.15,.6)); lipz=v[p.att[:,0]>.5]; lc=lipz.mean(0)
    inside=(p.att[:,0]<2)&(np.abs(v[:,0])<.30)&(np.abs(v[:,2]-lc[2])<.24)&(v[:,1]>lc[1]+.10)&(v[:,1]<lc[1]+1.0)&(np.array([p.bvh.ray_cast(Vector((a[0],-6,a[2])),Vector((0,1,0)))[0] is not None and p.bvh.ray_cast(Vector((a[0],-6,a[2])),Vector((0,1,0)))[0][1]<a[1]-.04 for a in v]) if 1 else 0)
    C[inside]=hexc('#5a1a1c'); p.lipc=lc; p.C=np.clip(C,.002,1)
    m=mat('skinm',rough,.18,scale=.07,bump=.06,bscale=45,coat=.04); o=mesh_obj('head',p.v,p.q,p.C,m); return o
def mouthparts(p):
    for n,k,c,m in (('teeth_u','helper-upper-teeth','#efe8da',mat('teeth',.22,.1,coat=.5)),('teeth_l','helper-lower-teeth','#e6decd',None),('tongue','helper-tongue','#b5505a',mat('tong',.35,.2))):
        q=p.f[k]; v,q,_=subdiv(p.Ve,q,2); mesh_obj(n,v,q,np.tile(hexc(c),(len(v),1)),m or bpy.data.materials['teeth'])
def eyes(p,gaze=(0,-1,0),iris='#2a1509',iris2='#6e4320',size=.50,pupil=.22,sclera='#efe9e2',hl=((-.24,-.9,.26),.085)):
    for i,(c,r) in enumerate(p.eyes): s=1 if c[0]>0 else -1; eye(f'eye{i}',tuple(c),r*.985,gaze=(gaze[0]-.03*s,gaze[1],gaze[2]),iris=iris,iris2=iris2,size=size,pupil=pupil,sclera=sclera,hl=hl)
