from lib import *
VIS={'X':(.20,.010),'A':(.18,.006),'B':(.20,.045),'C':(.21,.085),'D':(.21,.135),'E':(.135,.115),'F':(.08,.065),'G':(.19,.035),'H':(.20,.09)}
D=dict(skin='#a86a43',lip='#8a4a3a',blush='#b5583c',ER=.205,EC=(.275,-.60,.10),drop=.10,tilt=0.0,low=.13,jaw=(.52,.52,.42),jawz=-.45,cheek=.12,nose=1.0,nosew=1.0,
       mouth=(0,-.70,-.47),curve=.5,mw=1.0,bags=0,iris='#3a2010',iris2='#8a5a2c',size=.60,pupil=.30,gaze=(0,-1,.02),glow=0,ear=1.0,neckr=.27,sss=.25,vox=.014,wr=0,skew=0,sclera='#f3eee6',hl=((-.33,-.82,.47),.15),rough=.48,neck=True)
def human(vis='X',blink=0,extra=None,_base=False,**kw):
    o={**D,**kw}; ER=o['ER']; EC=np.array(o['EC']); sk=o['skin']; s=Sculpt()
    s.add(ell((0,.05,.22),(.76,.80,.80)),sk); s.add(ell((0,-.12,o['jawz']),o['jaw']),sk,.32)
    s.add(sym(ell((.40,-.42,-.22),(.20+o['cheek']*.6,.20+o['cheek'],.19+o['cheek']*.5))),sk,.18)
    s.add(sym(ell((.27,-.63,.33),(.24,.12,.09))),sk,.14)
    n=o['nose']; nw=o['nosew']
    s.add(cap((0,-.70,.16),(0,-.90*(.93+.07*n),-.13),.055,.085*n),sk,.10); s.add(ell((0,-.88,-.15),(.115*nw,.115*n,.10*n)),sk,.05); s.add(sym(ell((.105*nw,-.82,-.17),(.07*nw,.085,.065))),sk,.04)
    s.cut(sym(ell((.055*nw,-.87,-.245),(.032*nw,.05,.03))),'#4a2418',.03)
    e=o['ear']
    s.add(sym(ell((.80,.08,.02),(.09,.17*e,.24*e),(0,12,-25))),sk,.06); s.cut(sym(ell((.875,-.02,.03),(.045,.09*e,.15*e),(0,12,-25))),'#8a4a30' if o['sss']>0 else sk,.05)
    if o['neck']: s.add(cap((0,.10,-.5),(0,.16,-1.5),o['neckr'],o['neckr']*1.1),sk,.12)
    s.cut(sym(ell(EC,ER*1.0)),'#5a2c1c',.04)
    dr=o['drop']*(1-blink)-ER*.62*blink; lo=o['low']*(1-blink)+ER*.60*blink
    s.add(sym(minus(inter(ell(EC,ER*1.15),half(EC+[0,0,dr],(o['tilt'],.18,-1))),ell(EC,ER*1.015))),sk,.022)
    s.add(sym(minus(inter(ell(EC,ER*1.12),half(EC-[0,0,lo],(0,.12,1))),ell(EC,ER*1.015))),sk,.03)
    if o['bags']: s.add(sym(ell(EC+[0,-.10,-ER*1.02],(.15,.07,.045))),sk,.05); s.paint(sym(ell(EC+[0,-.12,-ER*1.02],(.18,.1,.06))),'#5f3426',.10,.55*o['bags'])
    # mouth
    w,h=VIS[vis]; w*=o['mw']; m=o['mouth']; cv=o['curve']; sq=o['skew']
    def wr(P): P[:,2]=P[:,2]-cv*(P[:,0]**2)*2-sq*P[:,0]; return P
    s.add(warp(ell((m[0],m[1]+.03,m[2]),(w+.10,.13,h+.10)),wr),sk,.10)
    s.add(warp(ell((m[0],m[1]-.055,m[2]+h+.018),(w*.92,.055,.034)),wr),o['lip'],.03); s.add(warp(ell((m[0],m[1]-.05,m[2]-h-.028),(w*.80,.06,.042)),wr),o['lip'],.03)
    s.cut(warp(ell((m[0],m[1]-.02,m[2]),(w,.30,max(h,.012))),wr),'#3a1210',.012)
    s.paint(sym(ell((.42,-.58,-.18),(.17,.2,.12))),o['blush'],.22,.5); s.paint(ell((0,-.93,-.15),(.12,.09,.09)),o['blush'],.12,.4)
    if o['wr']:  # wrinkles
        for z in (.52,.62,.72): s.cut(warp(cap((-.33,-.80+(z-.5)*.45,z),(.33,-.80+(z-.5)*.45,z),.012),lambda P:P-np.c_[P[:,0]*0,-(P[:,0]**2)*.55,.03*np.cos(P[:,0]*9)].astype(np.float32)),sk,.05*o['wr'])
        s.cut(sym(chain([(.17,-.80,-.17),(.29,-.70,-.30),(.33,-.62,-.47)],[.012,.016,.008])),sk,.06*o['wr'])
        for a in (-.05,.03,.10): s.cut(sym(cap((.50,-.55,.10+a*.6),(.62,-.40,.10+a*1.7),.007,.004)),sk,.03)
    if extra: extra(s)
    skm=mat('skin',o['rough'],o['sss'],scale=.09,bump=.10,bscale=30,coat=.05)
    s.mesh('head',(-1.05,-1.12,-1.4),(1.05,1.0,1.15),o['vox'],skm)
    if _base: return
    if vis!='X' or blink:
        human('X',0,extra,True,**kw); bpy.data.objects.remove(bpy.data.objects[-1] if False else [q for q in bpy.data.objects if q.name.startswith('head.')][0])
    for i,x in enumerate((1,-1)):
        g=o['gaze']; eye(f'eye{i}',(EC[0]*x,EC[1],EC[2]),ER,gaze=(g[0]-.04*x,g[1],g[2]),iris=o['iris'],iris2=o['iris2'],size=o['size'],pupil=o['pupil'],glow=o['glow'],sclera=o['sclera'],hl=o['hl'])
    if h>.03:
        t=Sculpt().add(warp(inter(ell((0,m[1]+.10,m[2]+h*.55),(w*.92,.09,max(h*.42,.03))),half((0,0,0),(0,1,0))),wr),'#f4eee0',.01)
        if o.get('gold'): t.paint(ell((-w*.42,m[1],m[2]+h*.5),(.035,.3,.2)),'#f0a800',.004)
        t.mesh('teeth',(-.4,-1,-.9),(.4,-.3,-.1),.008,mat('teeth',.25,.1,coat=.5))
        q=Sculpt().add(warp(ell((0,m[1]+.09,m[2]-h*(.1 if vis=='H' else .75)),(w*.62,.12,.035+h*.2)),wr),'#c4545a'); q.mesh('tongue',(-.4,-1,-.9),(.4,-.3,-.1),.01,mat('tong',.35,.2))
    return s,o
def hair(name,n,keep,comb,L,col,r=.0045,src='head',var=.25,grav=(0,0,-.25),clump=.06,segs=6,rough=.4,cols=None,curl=0):
    P,N=scatter(src,n,keep); C=np.tile(hexc(col),(n,1))*(1+rng.normal(0,var,(n,1)))
    if cols: k=rng.random(n)<cols[1]; C[k]=hexc(cols[0])
    c=np.sin(P*np.array([19,23,17])).sum(1)[:,None]*clump
    d=unit(comb(P,N)+rng.normal(0,.07,(n,3))+c); LL=(L(P) if callable(L) else np.full(n,L))*(rng.random(n)*.4+.8)
    return strands(name,P-N*.012,d,LL,np.clip(C,.002,.95),hairmat(name,rough),r=r,segs=segs,gravity=grav,curl=curl)
def brow(col,n=900,z=.36,arch=.05,tilt=0,thick=.045,x0=.10,x1=.44,L=.10,r=.006,grey=0,y=0):
    """tilt>0: inner end raised (sad)"""
    u=rng.random(n*2); sx=np.r_[np.ones(n),-np.ones(n)]; v=rng.normal(0,1,n*2)*.5
    x=x0+(x1-x0)*u; zz=z+arch*np.sin(u*3.14)+tilt*(.5-u)+v*thick*(1-.55*u)
    P=np.c_[x*sx,np.full(n*2,-1.2),zz].astype(np.float32); s=BR['s']
    for _ in range(40): P[:,1]+=np.clip(s.ev(P),0,.1)*.9
    d=np.c_[sx*(.8+.2*u),-.25+.2*u,.45*(1-u)-.25*u-tilt*.8]; C=np.tile(hexc(col),(n*2,1))*(1+rng.normal(0,.2,(n*2,1)))
    if grey: C[rng.random(n*2)<grey]=hexc('#b9b4ac')
    strands('brow',P,unit(d+rng.normal(0,.1,(n*2,3))),L*(.7+.5*rng.random(n*2)),np.clip(C,.002,.9),hairmat('browm',.5),r=r,gravity=(0,.05,-.1))
def project(P,s):
    P=P.astype(np.float32)
    for _ in range(40): P[:,1]+=np.clip(s.ev(P),-.05,.1)*.9
    return P
def stache(s,col,n=2600,w=.30,z=-.33,droop=.10,L=.17,curl=0,grey=0,thick=.045,r=.0055):
    u=rng.random(n); sx=rng.choice([1,-1],n); P=np.c_[sx*u*w,np.full(n,-1.2),z-droop*u*u+rng.normal(0,1,n)*thick*(1-.6*u)]; P=project(P,s)
    d=np.c_[sx*(.45+.6*u),np.full(n,-.32),-.75+.45*u+curl*u*u*1.6]; C=np.tile(hexc(col),(n,1))*(1+rng.normal(0,.2,(n,1)))
    if grey: C[rng.random(n)<grey]=hexc('#c5c0b8')
    strands('st',P,unit(d+rng.normal(0,.06,(n,3))),L*(.7+.5*rng.random(n)),np.clip(C,.002,.9),hairmat('stm',.45),r=r,gravity=(0,0,-.15+curl))
def checks(name,c1,c2,scale=9,rough=.9):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); outs=[]
    for d in ('X','Z'):
        w=N('ShaderNodeTexWave'); w.wave_type='BANDS'; w.bands_direction=d; w.inputs['Scale'].default_value=scale/3; w.inputs['Distortion'].default_value=1.2; w.inputs['Detail Scale'].default_value=.6
        L(tc.outputs['Object'],w.inputs['Vector']); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.55; r.color_ramp.elements[1].position=.62; L(w.outputs[1],r.inputs[0]); outs.append(r.outputs[0])
    a=N('ShaderNodeMath'); a.operation='ADD'; L(outs[0],a.inputs[0]); L(outs[1],a.inputs[1]); h=N('ShaderNodeMath'); h.operation='MULTIPLY'; h.inputs[1].default_value=.5; L(a.outputs[0],h.inputs[0])
    mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(h.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(*hexc(c1),1); mx.inputs[7].default_value=(*hexc(c2),1); L(mx.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=.4
    t=N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=60; L(tc.outputs['Object'],t.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.02; L(t.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    return m
def folds(a,f,seed=0):
    r=np.random.default_rng(seed); D_=r.normal(0,1,(4,3))*f; ph=r.random(4)*6
    return lambda P: sum(np.sin(P@D_[i].astype(np.float32)+ph[i]) for i in range(4))*a/4
def torso(col,name='shirt',w=1.0,m=None,vox=.022,belly=0,extra=None,fold=.035):
    b=Sculpt(); b.add(ell((0,.25,-2.15),(.98*w,.52+belly,.95)),col); b.add(sym(cap((.35*w,.2,-1.42),(.93*w,.25,-1.72),.27,.31)),col,.22); b.add(sym(cap((.98*w,.25,-1.75),(1.18*w,.12,-3.0),.30,.26)),col,.12)
    b.add(ell((0,.2,-3.1),(.97*w,.52+belly,.9)),col,.2)
    b.noise(folds(fold,6,3))
    if extra: extra(b)
    b.cut(cap((0,.08,-.9),(0,.12,-1.45),.36),col,.03)
    b.mesh(name,(-1.75*w,-1.3,-3.2),(1.75*w,1.1,-1.0),vox,m or mat(name,.9,sheen=.3,bump=.2,bscale=90)); return b
BR={}
