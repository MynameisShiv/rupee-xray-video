from lib import *
def build(mouth='X', blink=0):
    reset()
    ER=.31; EC=(.36,-.60,.0)
    s=Sculpt()
    s.add(ell((0,0,.05),(.95,.82,.80)),'#d98a45')
    s.add(sym(ell((.42,-.35,-.2),(.42,.42,.36))),'#e8b27c',.15)            # cheeks
    s.add(sym(ell((.13,-.76,-.27),(.19,.17,.15))),'#fff3e2',.08)            # muzzle pads
    s.add(ell((0,-.66,-.45),(.2,.17,.13)),'#fff3e2',.1)
    # ears
    ear=sym(warp(cap((.55,.05,.52),(.92,.05,1.12),.36,.07),lambda P:P*np.array([1,1.0,1],np.float32)))
    s.add(ear,'#c9762f',.1)
    s.cut(sym(cap((.60,-.31,.60),(.86,-.13,.98),.20,.04)),'#f0a79a',.05)
    s.cut(sym(ell(EC,ER*1.0)),'#3a2015',.05)
    # lids (upper), droopy sad
    c=np.array(EC); 
    drop=.25-.50*blink
    lid=sym(minus(inter(ell(EC,ER*1.13),half(c+np.array([0,0,drop]),(-.42,.22,-1))),ell(EC,ER*1.01)))
    s.add(lid,'#d98a45',.03)
    W={'X':(.0,.0),'A':(0,0),'B':(.10,.035),'C':(.13,.075),'D':(.15,.12),'E':(.09,.10),'F':(.06,.06),'G':(.11,.03),'H':(.13,.07)}[mouth]
    if W[0]: s.cut(ell((0,-.80,-.41-W[1]*.4),(W[0],.2,W[1])),'#7a2a2e',.025)
    # markings
    s.paint(ell((0,-.7,-.25),(.36,.4,.30)),'#fff3e2',.12)
    s.paint(ell((0,-.8,.2),(.07,.5,.34)),'#fff3e2',.09)
    for x in (.0,.2,-.2): s.paint(cap((x,-.55,.62),(x*1.5,.1,.95),.035,.06),'#a8561d',.07)
    s.paint(sym(cap((.72,-.45,-.05),(.98,.0,.05),.03,.05)),'#a8561d',.06); s.paint(sym(cap((.70,-.45,-.22),(.95,.0,-.2),.03,.05)),'#a8561d',.06)
    s.paint(sym(cap((.20,-.75,.50),(.46,-.65,.40),.03,.02)),'#8a4315',.06)
    skin=mat('skin',.7,.15)
    s.mesh('head',(-1.3,-1.15,-1.0),(1.3,1.0,1.45),.016,skin)
    b=Sculpt()
    b.add(ell((0,.45,-1.25),(.62,.6,.8)),'#d98a45'); b.add(ell((0,.05,-1.15),(.42,.4,.55)),'#fff3e2',.15)
    b.add(sym(cap((.36,-.05,-1.1),(.38,-.62,-1.18),.17,.15)),'#d98a45',.12); b.add(sym(ell((.38,-.74,-1.14),(.19,.17,.14))),'#fff3e2',.05)
    for dx in (-.07,.07): b.cut(sym(cap((.38+dx,-.93,-1.16),(.38+dx,-.88,-1.02),.012)),'#b98f73',.03)
    b.mesh('body',(-1.1,-1.1,-2.0),(1.1,1.2,-.3),.02,skin)
    # nose
    n=Sculpt().add(inter(ell((0,-.93,-.14),(.085,.06,.06))),'#e58a86'); n.add(cap((0,-.93,-.17),(0,-.91,-.24),.012),'#a65552',.03)
    n.add(sym(chain([(0,-.905,-.24),(.05,-.90,-.285),(.12,-.86,-.285)],[.012,.012,.007])),'#8a4b40',.01)
    n.mesh('nose',(-.25,-1.1,-.4),(.25,-.7,0),.007,mat('nose',.3,.2,coat=.5))
    for i,x in enumerate((1,-1)):
        eye(f'eye{i}',(EC[0]*x,EC[1],EC[2]),ER,gaze=(-0.05*x,-1,.20),iris='#2f7f86',iris2='#8fe0cf',size=.86,pupil=.58,hl=((-.30,-.82,.52),.24))
    if W[0]:
        t=Sculpt().add(ell((0,-.74,-.47-W[1]*.7),(W[0]*.75,.12,.035)),'#e57f86'); t.mesh('tongue',(-.3,-1,-.75),(.3,-.5,-.3),.01,mat('tg',.3,.3))
    tr=mat('tear',.02,color='#dff2ff',trans=1,coat=1)
    T=Sculpt().add(cap((.40,-.905,-.29),(.43,-.90,-.40),.032,.058),'#ffffff',.03)
    T.add(sym(ell((.36,-.88,-.245),(.17,.05,.03))),'#ffffff',.04); T.mesh('tear',(-.7,-1.1,-.6),(.7,-.7,-.1),.009,tr)
    # fur
    fm=hairmat('fur',.55)
    def grow(nm,src,n,L,keep,comb,r=.0032):
        P,N=scatter(src,n,keep); _,C=S_[src].ev(P.astype(np.float32),True)
        C=np.clip(C*(1+rng.normal(0,.13,(n,1))),0.01,.92)
        d=unit(N*.55+comb(P)*.75+rng.normal(0,.13,(n,3)))
        clump=np.sin(P*23).sum(1)[:,None]*.05
        strands(nm,P-N*.005,unit(d+clump),L(P)*(rng.random(n)*.5+.75),C,fm,r=r,gravity=(0,.05,-.22))
    S_={'head':s,'body':b}
    def keep(P):
        e=sym(ell(EC,ER*1.14))(P.astype(np.float32)); m=ell((0,-.93,-.16),(.10,.1,.09))(P.astype(np.float32)); inn=sym(cap((.60,-.31,.60),(.86,-.13,.98),.19,.035))(P.astype(np.float32))
        k=(e>0)*(m>0)*(inn>.015)
        if W[0]: k=k*(ell((0,-.80,-.41-W[1]*.4),(W[0]*1.05,.2,W[1]*1.1))(P.astype(np.float32))>.005)
        return k
    def comb(P): return unit(np.c_[P[:,0]*1.3,P[:,1]*.4+.75,P[:,2]*.7-.15])
    grow('fh','head',85000,lambda P:.10+.09*np.clip(np.abs(P[:,0])-.45,0,1)*(P[:,2]<.35)+.03*(P[:,2]>.6)-.055*np.clip(1-np.abs(P[:,1]+.95)/.35,0,1),keep,comb)
    grow('fb','body',50000,lambda P:.14-.07*np.clip((-P[:,1]-.3)*2,0,1),lambda P:P[:,2]>-1.8,lambda P:unit(np.c_[P[:,0]*.4,P[:,1]*.1,-np.ones(len(P))]))
    # whiskers, ear tufts
    w=[]; 
    for sx in (1,-1):
        for i in range(6):
            a=np.array([sx*(.2+.02*(i%2)),-.86,-.24-.035*(i%3)]); d=np.array([sx*.95,-.12+.08*(i%2),.10-.13*(i%3)]); t=np.linspace(0,1,8)[:,None]
            w.append(a+d*t*.85+np.array([0,.1,-.22])*t*t)
    curve_obj('wh',np.array(w),np.tile([.9,.88,.85],(12,1)),fm,r=.006,taper=.1)
    return EC,ER
def kitten(vis='X',blink=0): build(vis,blink); scene()
def scene():
    cb=mat('card',.85,bump=.25,bscale=14)
    bx=Sculpt().add(box((0,-.62,-1.72),(1.5,.05,.5),.02),'#a87848',.01).add(box((0,1.5,-1.4),(1.5,.05,.7),.02),'#94683c',.01).add(sym(box((1.48,.45,-1.6),(.05,1.08,.6),.02)),'#9c6e40',.01)
    bx.add(sym(box((1.72,.4,-1.13),(.3,1.0,.03),.02,(0,28,0))),'#b98a56',.01).add(box((0,-.95,-1.40),(1.4,.34,.03),.02,(48,0,0)),'#b98a56',.01)
    bx.mesh('box',(-2.2,-1.5,-2.4),(2.2,1.7,-.5),.024,cb)
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-2.2)); g=bpy.context.object; g.data.materials.append(mat('wet',.16,color='#1c2430',bump=.35,bscale=1.6))
    # bokeh city lights
    for i in range(80):
        x=rng.uniform(-7,7); z=rng.uniform(-1.2,6); y=rng.uniform(9,15); c=rng.choice(['#ffb35c','#ff8a3d','#ffd9a0','#6fb6ff','#ff6a5a'])
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rng.uniform(.05,.13),location=(x,y,z)); bpy.context.object.data.materials.append(mat('bk',color='#000000',emit=c,estr=float(rng.uniform(8,26))))
    # rain
    n=420; P=np.c_[rng.uniform(-4,4,n),rng.uniform(-2.2,6,n),rng.uniform(-2,5,n)]; t=np.linspace(0,1,3)[None,:,None]; ln=rng.uniform(.12,.4,(n,1,1))
    if 0: rm=mat('rain',.1,color='#bcd4ea',emit='#9fc4e8',estr=.35); curve_obj('rain',P[:,None]+np.array([.08,0,-1])*t*ln,np.ones((n,3)),rm,r=.0035,taper=.6)
    world('#1b2a44',.55)
    area((-3.2,-4.2,3.6),(0,0,-.1),2.6,330,'#ffd2a1'); area((3.6,-2.6,1.0),(0,0,-.2),3,70,'#7fa6e0'); area((1.6,3.2,3.6),(0,0,0),1.8,420,'#9cc2ff'); area((-2.6,2.8,2.2),(0,0,.2),1.4,220,'#ffb066')
    camera((0,-9.6,.55),(0,0,-.30),70,focus=(0,-.85,0),fstop=.9)
if __name__=='__main__':
    t=time.time(); build(sys.argv[1] if len(sys.argv)>1 else 'X'); scene(); print('built',time.time()-t)
    render('/tmp/claude-0/s/057370319040/scratchpad/kitten.png',spp=32,pct=45)
