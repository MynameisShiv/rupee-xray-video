from human import *
S_='/tmp/claude-0/s/057370319040/scratchpad/'
def bokeh(n,cols,xr,zr,yr,rr=(.05,.15),e=(6,20)):
    for i in range(n):
        c=str(rng.choice(cols)); bpy.ops.mesh.primitive_uv_sphere_add(radius=rng.uniform(*rr),location=(rng.uniform(*xr),rng.uniform(*yr),rng.uniform(*zr))); bpy.context.object.data.materials.append(mat('bk',color='#000000',emit=c,estr=float(rng.uniform(*e))))
def plane(loc,size,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=size,location=loc,rotation=[math.radians(a) for a in rot]); bpy.context.object.data.materials.append(m); return bpy.context.object
def bricks(col1,col2,mort,scale=1.4):
    m=bpy.data.materials.new('br'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexBrick'); tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],t.inputs['Vector'])
    t.inputs['Color1'].default_value=(*hexc(col1),1); t.inputs['Color2'].default_value=(*hexc(col2),1); t.inputs['Mortar'].default_value=(*hexc(mort),1); t.inputs['Scale'].default_value=scale; nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.95
    bp=nt.nodes.new('ShaderNodeBump'); bp.invert=True; bp.inputs['Strength'].default_value=.6; nt.links.new(t.outputs[1],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); return m

def papa(vis='X',blink=0):
    reset()
    s,o=human(vis,blink,skin='#b0714a',lip='#96544a',blush='#a34a30',drop=.115,tilt=-.22,low=.14,bags=.9,cheek=.05,jaw=(.47,.50,.44),jawz=-.47,nose=1.12,nosew=1.05,curve=.35,wr=.8,gaze=(0,-1,.05),size=.66,pupil=.36,ear=1.1)
    BR['s']=s; brow('#1a1310',z=.375,tilt=.13,arch=.035,thick=.05,grey=.12,L=.11)
    line=lambda P:P[:,2]-(.62-.55*np.clip(P[:,1]+.55,0,.9)-.25*np.clip(np.abs(P[:,0])-.45,0,1))
    hair('hair',42000,lambda P:np.clip(line(P)*14,0,1)*(P[:,2]>-.02)*((np.abs(P[:,0])<.72)|(P[:,2]>.30)),lambda P,N:unit(N*.75+np.c_[P[:,0]*.5+.35,P[:,1]*.35-.15,.12+0*P[:,2]]),lambda P:.10+.13*np.clip((P[:,2]-.35)*2,0,1),'#17110e',cols=('#a39c94',.12),r=.0055,grav=(0,0,-.30),clump=.22)
    stache(s,'#1b1411',grey=.10,z=-.315,w=.27,L=.11,droop=.13)
    jaw=lambda P:np.clip((-.22-P[:,2])*5,0,1)*(P[:,2]>-.92)*(P[:,1]<.05)*(ell((0,-.75,-.47),(.27,.4,.12))(P.astype(np.float32))>0)
    hair('stub',4200,jaw,lambda P,N:N*.9+np.array([0,0,-.4]),.022,'#3a2c26',cols=('#cfc8bf',.35),r=.003,segs=3)
    def ex(b):
        b.add(sym(chain([(.34,.10,-1.17),(.30,-.16,-1.26),(.10,-.36,-1.52)],[.075,.085,.05])),'#8fabc0',.03)
        b.cut(cap((0,-.5,-1.55),(0,-.62,-3.1),.010),'#5d7587',.02)
        for z in (-1.75,-2.1): b.add(ell((.05,-.34-.06*(z<-2),z),(.04,.03,.04)),'#e8e2d4',.008)
        b.paint(box((-1.12,-.3,-2.02),(.17,.6,.17),.02,(0,8,0)),'#c9a06a',.01)
    torso('#7f9bb0',extra=ex,w=.95)
    g=Sculpt(); g.add(chain([(-.50,-.18,-1.95),(-.48,-.20,-1.45),(-.40,.12,-1.10),(0,.40,-1.0),(.40,.12,-1.10),(.48,-.20,-1.45),(.52,-.30,-2.1),(.5,-.34,-2.8)],[.14,.15,.15,.16,.15,.15,.15,.16]),'#b03028'); g.noise(folds(.05,11,5)); g.mesh('gam',(-1,-.8,-3.1),(1,.8,-.7),.02,checks('gm','#b3281f','#f1e4cf',9))
    # sweat
    w=Sculpt().add(cap((.52,-.66,.52),(.53,-.69,.45),.012,.028),'#ffffff'); w.add(cap((-.60,-.52,.12),(-.61,-.52,.04),.012,.026),'#ffffff',.01); w.mesh('sw',(-.8,-1,-.1),(.8,-.3,.7),.007,mat('swm',.03,color='#eaf6ff',trans=1,coat=1))
    plane((0,5.5,0),26,bricks('#6e5148','#836257','#4c4643',.9),(90,0,0)); bokeh(9,['#ffb35c','#ffd08a'],(-3.4,3.4),(1.6,3.4),(4.2,5),(.06,.11),(14,30))
    world('#39405e',.7); area((-2.6,-4.2,2.2),(0,0,-.2),2.8,430,'#ffd9b4'); area((3.6,-3.0,.6),(0,0,-.3),3,110,'#8fa8e6'); area((2.4,2.6,2.8),(0,0,0),1.6,330,'#ff9a55'); area((-2.8,2.4,1.6),(0,0,0),1.6,120,'#8fb0ff')
    camera((0,-9.4,.15),(0,0,-.52),72,focus=(0,-.8,0),fstop=.8)

def seth(vis='X',blink=0):
    reset()
    def ex(s):
        s.add(ell((0,-.05,-.78),(.62,.52,.30)),'#c98d68',.16); s.add(sym(ell((.40,-.40,-.52),(.26,.27,.26))),'#c98d68',.14)
    s,o=human(vis,blink,extra=ex,skin='#c98d68',lip='#a3524a',blush='#c85a48',drop=.035,tilt=.16,low=.10,cheek=.26,jaw=(.68,.60,.44),jawz=-.45,nose=1.35,nosew=1.35,curve=.9,skew=.12,mw=1.35,gaze=(.18,-1,-.02),size=.56,pupil=.28,ear=.95,neckr=.44,gold=1,bags=.35,mouth=(0,-.76,-.49),rough=.36)
    BR['s']=s; brow('#0e0b0a',z=.31,tilt=-.17,arch=.06,thick=.05,L=.10)
    line=lambda P:P[:,2]-(.60-.75*np.clip(P[:,1]+.62,0,.9)-.35*np.clip(.28-np.abs(P[:,0]),0,1)-.2*np.clip(np.abs(P[:,0])-.5,0,1))
    hair('hair',52000,lambda P:np.clip(line(P)*18,0,1)*(P[:,2]>-.2),lambda P,N:unit(N*.12+np.c_[P[:,0]*.35+.18,np.full(len(P),.95),.10-P[:,1]*.55]),.26,'#0c0a0b',r=.0055,grav=(0,0,-.18),clump=.02,rough=.22)
    stache(s,'#0d0a09',z=-.335,w=.34,droop=.0,L=.17,curl=.55,thick=.028)
    def ex2(b):
        for x in (0,): b.cut(cap((x,-1.0,-1.45),(x,-1.0,-3.1),.012),'#151b33',.03)
        b.add(torus((0,.06,-1.30),.47,.085,(14,0,0)),'#222b52',.05)
        for z in (-1.62,-1.95,-2.3): b.add(ell((.0,-.62-.12*(z<-1.8)-.08*(z<-2.2),z),(.055,.045,.055)),'#f0b020',.004)
    torso('#222b52','coat',w=1.22,belly=.42,extra=ex2,fold=.02,m=mat('coat',.55,sheen=.6,bump=.12,bscale=120))
    gold=mat('gold',.3,color='#ffc94a',metal=1,emit='#ff9d1e',estr=.10); c=Sculpt()
    t=np.linspace(-1.25,1.25,24); 
    for i,a in enumerate(t): c.add(ell((.72*math.sin(a),-.30-.45*math.cos(a),-1.42-.42*math.cos(a)),(.052,.052,.052)),'#f2a81d',.005)
    c.mesh('chain',(-1,-1.1,-2.1),(1,.4,-1.1),.012,gold)
    # hand rubbing coin
    h=Sculpt(); sk='#c98d68'; hx,hy,hz=.78,-1.22,-1.55
    h.add(ell((hx,hy,hz-.12),(.24,.17,.26)),sk)
    for i,(dx,dz,L) in enumerate(((-.17,.10,.30),(-.05,.16,.34),(.07,.14,.31),(.18,.06,.25))): h.add(chain([(hx+dx,hy-.02,hz+dz-.05),(hx+dx*1.15-.03,hy-.14,hz+dz+L*.55),(hx+dx*.8-.12,hy-.24,hz+dz+L*.72)],[.082,.075,.068]),sk,.03)
    h.add(chain([(hx-.18,hy-.05,hz-.12),(hx-.36,hy-.16,hz+.08),(hx-.33,hy-.24,hz+.26)],[.095,.085,.075]),sk,.05); h.add(cap((hx+.05,hy+.06,hz-.3),(hx+.12,hy+.2,hz-.6),.17,.18),sk,.06)
    h.mesh('hand',(.1,-1.8,-2.6),(1.5,-.5,-.8),.016,mat('hs',.4,.25,bump=.1,bscale=30))
    sl=Sculpt().add(cap((hx+.07,hy+.10,hz-.50),(hx+.34,hy+.7,hz-1.5),.33,.44),'#222b52'); sl.mesh('sl',(.3,-1.7,-3.2),(2,.6,-1.6),.022,bpy.data.materials['coat'])
    rg=Sculpt().add(torus((hx+.075,hy-.09,hz+.27),.085,.026,(35,0,0)),'#f2a81d'); rg.mesh('ring',(.5,-1.6,-1.6),(1.2,-1,-1),.008,gold); rb=Sculpt().add(ell((hx+.075,hy-.19,hz+.27),(.05,.04,.05)),'#c00020'); rb.mesh('ruby',(.6,-1.6,-1.5),(1.1,-1.2,-1.1),.006,mat('rb',.05,color='#d00a2a',coat=1))
    bpy.ops.mesh.primitive_cylinder_add(radius=.20,depth=.045,location=(hx-.27,hy-.30,hz+.52),rotation=(math.radians(66),math.radians(-24),0),vertices=64); bpy.context.object.data.materials.append(gold)
    rp=bpy.data.curves.new('rp','FONT'); rp.body='₹'; rp.font=bpy.data.fonts.load('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'); rp.size=.27; rp.extrude=.012; rp.align_x='CENTER'; rp.align_y='CENTER'
    ro=bpy.data.objects.new('rp',rp); bpy.context.collection.objects.link(ro); cn=bpy.data.objects['Cylinder']; nrm=cn.rotation_euler.to_matrix()@Vector((0,0,1)); nrm=nrm if nrm.y<0 else -nrm; ro.location=cn.location+nrm*.03; up=(Vector((0,0,1))-nrm*nrm.z).normalized(); rt=up.cross(nrm); ro.rotation_euler=Matrix((rt,up,nrm)).transposed().to_euler(); rp.materials.append(mat('rpm',.4,color='#a8620c',metal=.6))
    # treasure
    for i in range(420):
        x=rng.uniform(-4.2,4.2); y=rng.uniform(1.6,5.5); z=-2.4+1.6*math.exp(-((x)**2)/9)*(y/4)+rng.uniform(0,.35)
        bpy.ops.mesh.primitive_cylinder_add(radius=.21,depth=.05,location=(x,y,z),rotation=tuple(rng.uniform(-1.2,1.2,3)),vertices=28); bpy.context.object.data.materials.append(gold)
    plane((0,8,0),30,mat('wall',.7,color='#1d1230'),(90,0,0)); bokeh(16,['#ffcf5c','#ffb02e'],(-3.4,3.4),(.6,4),(5,7),(.03,.07),(10,26))
    world('#2a1a48',.45); area((-2.8,-4.2,2.6),(0,0,-.2),2.6,430,'#ffead0'); area((3.2,-3.4,.2),(.2,0,-.8),2.4,130,'#ffe2b8'); area((3,2.4,2.6),(0,0,0),1.6,420,'#b06cff'); area((-3,2.4,2),(0,0,0),1.6,260,'#ffb030')
    camera((0,-9.6,.0),(0,0,-.55),66,focus=(0,-.9,0),fstop=.9)

def veg_mouth(s,c,W,H,curve,lip,dark='#3a1210'):
    def wr(P): P[:,2]=P[:,2]-curve*((P[:,0]-c[0])**2)*2; return P
    s.add(warp(ell((c[0],c[1]+.02,c[2]),(W+.06,.09,H+.06)),wr),lip,.08); s.cut(warp(ell(c,(W,.26,max(H,.013))),wr),dark,.014); return wr
def tinda(vis='X',blink=0):
    reset()
    ER=.27; EC=np.array((.31,-.80,.10)); g='#9cc45a'
    s=Sculpt(); s.add(ell((0,0,-.05),(1.02,.98,.90)),g)
    def lob(P):
        a=np.arctan2(P[:,0],-P[:,1]); r=np.hypot(P[:,0],P[:,1]); f=np.clip((P[:,2]-.15)*1.6,0,1)
        return .030*np.cos(a*9)*f*np.clip(r*2,0,1)
    s.noise(lob); s.cut(ell((0,0,.98),(.34,.34,.18)),'#7fa844',.18)
    s.add(sym(ell((.55,-.66,-.24),(.2,.17,.15))),g,.14)
    for i in range(170):
        v=rng.normal(0,1,3); v/=np.linalg.norm(v); 
        if v[1]<.4: s.ops.append(('p',ell(v*np.array([1.02,.98,.90])+[0,0,-.05],float(rng.uniform(.012,.032))),.03,hexc('#cfe59a'),.8))
    s.cut(sym(ell(EC,ER)),'#4b6a22',.05)
    dr=.17*(1-blink)-ER*.62*blink; lo=.17*(1-blink)+ER*.6*blink
    s.add(sym(minus(inter(ell(EC,ER*1.13),half(EC+[0,0,dr],(-.45,.2,-1))),ell(EC,ER*1.01))),'#93ba50',.025); s.add(sym(minus(inter(ell(EC,ER*1.1),half(EC-[0,0,lo],(0,.1,1))),ell(EC,ER*1.01))),'#93ba50',.03)
    w,h=VIS[vis]; w*=.8; wr=veg_mouth(s,(0,-.95,-.36),w,h,1.6 if h<.03 else .5,'#86ac48') if h>=.03 else veg_mouth(s,(0,-.95,-.36),.15,h,-2.6*-1*-1,'#86ac48')
    s.paint(sym(ell((.58,-.78,-.20),(.15,.2,.09))),'#d98a6a',.2,.6)
    # bruise + bandage
    s.mesh('head',(-1.25,-1.2,-1.15),(1.25,1.15,1.05),.016,mat('vs',.36,.25,sssr=(.5,1,.2),scale=.12,coat=.25,bump=.12,bscale=22))
    if h>.03: q=Sculpt().add(ell((0,-.84,-.36-h*.8),(w*.6,.1,.03+h*.2)),'#d0616a'); q.mesh('tongue',(-.3,-1.1,-.7),(.3,-.6,-.2),.01,mat('tg',.35,.2))
    for i,x in enumerate((1,-1)): eye(f'eye{i}',(EC[0]*x,EC[1],EC[2]),ER,gaze=(-.05*x+.03,-1,.10),iris='#4a2c12',iris2='#b5752e',size=.74,pupil=.45,hl=((-.32,-.82,.5),.2))
    BR['s']=s; brow('#3f5a1c',z=.47,tilt=.20,arch=.02,thick=.03,x0=.14,x1=.46,L=.09)
    st=Sculpt().add(chain([(0,0,.76),(.02,-.02,1.0),(.10,-.06,1.18)],[.13,.075,.085]),'#6f7f34'); 
    for a in range(5): t=a*1.256+.3; st.add(ell((.21*math.cos(t),.21*math.sin(t),.83),(.20,.075,.03),(0,-14,math.degrees(t))),'#5d8a2e',.05)
    st.mesh('stem',(-.6,-.6,.6),(.6,.6,1.35),.012,mat('stm',.7,bump=.3,bscale=40))
    b=Sculpt().add(box((.66,-.70,.40),(.20,.035,.065),.03,(18,-28,43)),'#e9c49a'); b.add(box((.66,-.70,.40),(.065,.036,.20),.03,(18,-28,43)),'#e9c49a',.01); b.paint(ell((.66,-.72,.40),(.055,.2,.055)),'#c99c6c',.02); 
    b.mesh('band',(.3,-1.1,.05),(1.1,-.3,.75),.010,mat('bd',.8,.1,bump=.3,bscale=120))
    tr=Sculpt().add(cap((-.40,-1.075,-.20),(-.43,-1.05,-.33),.028,.055),'#ffffff'); tr.mesh('tear',(-.7,-1.3,-.6),(-.2,-.8,0),.009,mat('tear',.02,color='#dff2ff',trans=1,coat=1))
    ar=Sculpt().add(sym(chain([(.86,-.30,-.38),(.80,-.72,-.72),(.30,-1.02,-.72)],[.085,.075,.08])),'#86ac48'); ar.add(sym(ell((.20,-1.06,-.70),(.12,.10,.10))),'#93ba50',.05); ar.add(sym(cap((.33,-.2,-.8),(.36,-.32,-1.32),.10,.09)),'#86ac48',.03); ar.add(sym(ell((.38,-.46,-1.38),(.17,.26,.10))),'#6f9638',.04)
    ar.mesh('arms',(-1.2,-1.4,-1.6),(1.2,.3,-.1),.016,bpy.data.materials['vs'])
    # bullies
    def bully(x,y,z,r,col,shape,eyec,stem):
        B=Sculpt(); 
        if shape=='tom': B.add(ell((x,y,z),(r*1.1,r,r*.92)),col); 
        else: B.add(cap((x,y,z-.45),(x+.12,y,z+.75),r*.82,r*.50),col)
        ey=[np.array((x+dx,y-r*.80,z+.22+(.25 if shape!='tom' else 0))) for dx in (-.27,.27)]
        for e_ in ey: B.cut(ell(e_,.22),col,.03)
        for k,e_ in enumerate(ey): B.add(minus(inter(ell(e_,.25),half(e_+[0,0,.03],(.45*(1 if k else -1),.2,-1))),ell(e_,.222)),col,.03)
        def w2(P): P[:,2]=P[:,2]-.9*((P[:,0]-x)**2); return P
        mz=z-.22+(.2 if shape!='tom' else 0); B.cut(warp(inter(ell((x,y-r*.95,mz),(.36,.4,.24)),half((0,0,mz+.06),(0,0,1))),w2),'#3a0d10',.03)
        B.mesh('b'+shape,(x-1.4,y-1.4,z-1.6),(x+1.4,y+1.3,z+1.6),.028,mat('b'+shape,.18,.15,coat=.7))
        T=Sculpt().add(warp(inter(ell((x,y-r*.93,mz),(.33,.18,.2)),half((0,0,mz-.05),(0,0,-1))),w2),'#fff7e8',.01); T.mesh('t'+shape,(x-.5,y-1.5,mz-.4),(x+.5,y,mz+.6),.016,mat('bt',.3))
        for k,e_ in enumerate(ey): eye('be'+shape+str(k),tuple(e_),.215,gaze=(-x*.22,-1,-.28),iris=eyec,iris2=eyec,size=.52,pupil=.3)
        G=Sculpt(); tz=z+(r*.86 if shape=='tom' else 1.12); tx=x+(.14 if shape!='tom' else 0)
        for a in range(6): t=a*1.047; G.add(ell((tx+.24*math.cos(t),y+.24*math.sin(t),tz),(.28,.09,.04),(0,16,math.degrees(t))),'#3f7a2a',.05)
        G.add(cap((tx,y,tz),(tx+.05,y,tz+.32),.06,.05),'#3f7a2a',.05); G.mesh('g'+shape,(tx-.7,y-.7,tz-.3),(tx+.7,y+.7,tz+.5),.02,mat('gg',.6))
    bully(-1.30,2.3,.55,.86,'#d8281c','tom','#3a1a08',0); bully(1.34,2.6,.55,.80,'#4a1f6e','bai','#3a1a08',0)
    # sack table
    plane((0,2,-1.47),14,checks('jute','#b08d57','#8d6c3e',34)); 
    for x,y,c,r in ((-3.1,4.4,'#e07a1c',.5),(-2.4,5.2,'#e07a1c',.5),(3.1,4.6,'#d9b93a',.5),(2.5,5.4,'#6fa53a',.55),(0,5.6,'#d8281c',.5),(-.9,6,'#e07a1c',.5),(1,6.2,'#6fa53a',.5)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=(x,y,-1),segments=32,ring_count=20); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(mat('v',.4,color=c))
    plane((0,11,2),40,mat('bg',.9,color='#c98f55'),(90,0,0)); 
    for i in range(16): plane((-6+i*.8,6.2,4.1),1,mat('aw',.9,color='#e8452c' if i%2 else '#fff1d6'),(62,0,0)).scale=(.8,3.2,1)
    for x in (-3.6,3.6): curve_obj('pole',np.array([[[x,6,-2],[x,6,1.5],[x,6,5]]],float),np.ones((1,3)),mat('po',.7,color='#7a4a22'),r=.12,taper=1)
    world('#ffe9cc',.55); area((-3,-4,4),(0,0,0),2.6,430,'#fff0d8'); area((3.4,-2.4,.6),(0,0,-.2),3,90,'#bcd4ff'); area((1.5,4.6,5),(0,1,0),3,700,'#ffd08a')
    camera((0,-9.4,.55),(0,0,.16),71,focus=(0,-.95,0),fstop=.55)

def owl(vis='X',blink=0):
    reset()
    ER=.33; EC=np.array((.36,-.66,.22)); br='#7a4e2c'
    s=Sculpt(); s.add(ell((0,.05,.12),(.95,.82,.82)),br); s.add(ell((0,.18,-1.35),(1.05,.85,1.25)),br,.25)
    s.add(sym(cap((.50,-.10,.72),(.80,-.18,1.18),.20,.03)),'#5a3519',.14)
    s.add(sym(ell(tuple(EC+[.03,.10,-.02]),(.47,.24,.46))),'#e9c998',.10)
    s.cut(sym(ell(EC,ER)),'#3a2412',.04)
    dr=.25*(1-blink)-ER*.6*blink
    s.add(sym(minus(inter(ell(EC,ER*1.12),half(EC+[0,0,dr],(.06,.2,-1))),ell(EC,ER*1.01))),'#8d5b33',.03)
    s.paint(ell((0,-.75,-1.25),(.66,.6,.75)),'#f0dcb6',.16)
    for r_ in range(6):
        for c_ in range(-3,4): s.paint(ell((c_*.19+(.095 if r_%2 else 0),-.75,-.78-r_*.19),(.045,.5,.055)),'#8d5b33',.05)
    s.paint(ell((0,-.6,.72),(.10,.6,.38)),'#e9c998',.12)
    s.mesh('head',(-1.4,-1.2,-2.7),(1.4,1.3,1.4),.02,mat('os',.8,.1))
    fm=hairmat('fe',.6)
    def grow(n,L,keep,comb,r):
        P,N=scatter('head',n,keep); _,C=s.ev(P.astype(np.float32),True); C=np.clip(C*(1+rng.normal(0,.16,(n,1))),.004,.9)
        cell=np.floor(P*np.array([7,7,8])+np.array([.5,0,0])*(np.floor(P[:,2:]*8)%2)); jit=np.sin(cell@np.array([12.9,78.2,37.7]))[:,None]*.35
        strands('f',P-N*.01,unit(N*(.40+.12*jit)+comb(P)+rng.normal(0,.05,(n,3))),L(P)*(.8+.4*rng.random(n)),C*(1+.25*jit),fm,r=r,gravity=(0,.03,-.3),segs=4,taper=.5)
    ek=sym(ell(EC,ER*1.13)); bk=ell((0,-1.0,-.10),(.17,.3,.24))
    disc=lambda P:(sym(ell(tuple(EC+[.03,.10,-.02]),(.47,.30,.46)))(P.astype(np.float32))<.03)
    def comb(P):
        Q=P.copy(); sx=np.sign(Q[:,0]); rad=np.c_[Q[:,0]-sx*EC[0],np.full(len(P),.1),Q[:,2]-EC[2]]; d=unit(rad); dn=np.c_[P[:,0]*.25,P[:,1]*.1,-np.ones(len(P))]
        up=np.c_[P[:,0]*.9,.4+0*P[:,1],.8+0*P[:,0]]; tuft=(P[:,2]>.62)[:,None]; w=disc(P)[:,None]; return unit(np.where(w,d,np.where(tuft,up,dn)))
    keep=lambda P:(ek(P.astype(np.float32))>0)*(bk(P.astype(np.float32))>0)
    grow(95000,lambda P:np.where(disc(P),.09,.15),keep,comb,.0055)
    # beak
    h=VIS[vis][1]; h=0 if h<.02 else h*1.75
    bm=mat('beak',.3,.2,coat=.5); b=Sculpt().add(chain([(0,-.86,.06),(0,-1.08,-.06),(0,-1.10,-.25)],[.13,.115,.025]),'#eaa02c'); b.mesh('beak',(-.3,-1.4,-.4),(.3,-.6,.3),.009,bm)
    lb=Sculpt().add(chain([(0,-.84,-.12-h*.4),(0,-.98,-.17-h*.9),(0,-1.02,-.22-h*1.25)],[.105,.08,.03]),'#d1841c'); lb.mesh('beak2',(-.3,-1.3,-.6),(.3,-.6,.1),.009,bm)
    if h: i=Sculpt().add(ell((0,-.90,-.13-h*.4),(.085,.12,.03+h*.45)),'#7a1f22'); i.mesh('mi',(-.3,-1.2,-.5),(.3,-.6,.1),.01,mat('mi',.5))
    for i,x in enumerate((1,-1)): eye(f'eye{i}',(EC[0]*x,EC[1],EC[2]),ER,gaze=(-.10*x,-1,-.02),iris='#c96a0a',iris2='#ffc93c',size=.80,pupil=.40,hl=((-.32,-.82,.5),.18))
    # glasses
    gm=mat('gl',.2,color='#16120f',coat=1); g=Sculpt()
    g.add(sym(torus((EC[0]+.02,-1.02,EC[2]),.40,.038,(84,0,8))),'#16120f'); g.add(cap((-.08,-1.08,.27),(.08,-1.08,.27),.034),'#16120f',.04); g.add(sym(cap((.80,-.93,.27),(1.02,.0,.32),.032)),'#16120f',.03); g.mesh('gls',(-1.2,-1.3,-.4),(1.2,.2,.8),.012,gm)
    # tie + collar
    t=Sculpt().add(ell((0,-.93,-.72),(.11,.09,.09)),'#c41f2b'); t.add(inter(box((0,-.98,-1.18),(.17,.035,.42),.03,(-4,0,0)),half((0,0,-1.45),(0,0,-1))),'#c41f2b',.03); 
    for z in (-.95,-1.12,-1.29,-1.46): t.paint(box((0,-1,z),(.3,.4,.022),.01,(0,28,0)),'#ffd34d',.01)
    t.mesh('tie',(-.4,-1.4,-1.8),(.4,-.6,-.5),.010,mat('tm',.5,sheen=.5,weave=40,bump=.1))
    c=Sculpt().add(sym(box((.24,-.84,-.70),(.24,.03,.10),.02,(20,20,-22))),'#fbf8f0'); c.mesh('col',(-.7,-1.2,-1.1),(.7,-.5,-.4),.012,mat('cm',.8))
    # wing + magnifier
    w=Sculpt().add(chain([(.92,-.1,-1.0),(1.02,-.72,-1.38),(.86,-1.12,-1.02)],[.24,.20,.15]),br); 
    for k in range(3): w.add(cap((.88,-1.08,-1.03),(.70+.10*k,-1.30,-.93+.05*k),.075,.05),'#6b4325',.04)
    w.mesh('wing',(.4,-1.6,-1.8),(1.5,.4,-.5),.018,bpy.data.materials['os']); P,N=scatter('wing',16000); C=np.tile(hexc(br),(16000,1))*(1+rng.normal(0,.2,(16000,1))); strands('wf',P-N*.01,unit(N*.35+np.c_[P[:,0]*0+.1,P[:,0]*0+.3,-np.ones(16000)]),.10,np.clip(C,.004,.9),fm,r=.005,gravity=(0,0,-.2),segs=4,taper=.5)
    m=Sculpt().add(cap((.80,-1.28,-1.25),(.70,-1.34,-.72),.05,.045),'#4a2a14'); m.mesh('mh',(.4,-1.6,-1.6),(1.1,-1,-.5),.010,mat('mhm',.3,coat=.8)); r_=Sculpt().add(torus((.635,-1.38,-.36),.30,.036,(84,0,6)),'#e0a030'); r_.mesh('mr',(.2,-1.7,-.8),(1.1,-1.1,.1),.010,mat('mrm',.25,color='#ffc64a',metal=1))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(.635,-1.38,-.36),segments=48,ring_count=32); L_=bpy.context.object; L_.scale=(.29,.035,.29); L_.rotation_euler=(math.radians(-6),0,math.radians(6)); bpy.ops.object.shade_smooth(); L_.data.materials.append(mat('lens',0,color='#e8f6ff',trans=1,spec=.8))
    plane((0,-.2,-2.12),9,mat('desk',.35,color='#5a3018',bump=.2,bscale=5,coat=.4))
    for i,(c,a,w_) in enumerate((('#a3262e',4,1.0),('#1f4a5e',-5,.92),('#c98a2a',3,.84))):
        B_=Sculpt().add(box((-1.12,-1.0,-2.0+i*.21),(.52*w_,.40,.095),.02,(0,0,a)),c); B_.paint(box((-1.05,-1.0,-2.0+i*.21),(.52*w_,.44,.066),.01,(0,0,a)),'#f3ead6',.006); B_.mesh('bk',(-1.9,-1.6,-2.2),(-.4,-.4,-1.3),.014,mat('bkm',.6))
    # evidence board
    plane((0,4.2,.6),14,mat('cork',.95,color='#6a4526',bump=.5,bscale=60),(90,0,0)); pins=[]
    for x,z,a,c in ((-1.75,2.25,-8,'#f4ead2'),(-.35,2.6,5,'#f7f2e4'),(1.35,2.3,-4,'#f4ead2'),(-2.0,.75,6,'#f7f2e4'),(1.95,.9,9,'#f4ead2'),(-1.9,-.8,-5,'#f4ead2'),(2.0,-.6,-7,'#f7f2e4')):
        plane((x,4.12,z),1.0,mat('pp',.9,color=c),(90,0,0)).rotation_euler[1]=math.radians(a); pins.append((x,4.0,z+.38)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.055,location=(x,4.02,z+.38)); bpy.context.object.data.materials.append(mat('pin',.2,color='#e0202a',coat=1))
        bars=Sculpt(); 
        for k in range(3): bars.add(box((x-.25+.25*k,4.09,z-.25+.07*(k+1)*(1 if a>0 else 1)),(.07,.012,.07*(k+1)),.005),'#b3242c' if k==2 else '#3b4a66',.001)
        bars.mesh('ba',(x-.5,4.0,z-.5),(x+.5,4.2,z+.4),.02,mat('bm',.8))
    cr=[(pins[i],pins[j]) for i,j in ((0,1),(1,2),(0,3),(2,4),(3,5),(4,6),(1,4),(3,2))]; t_=np.linspace(0,1,8)[:,None]; curve_obj('str',np.array([np.array(a)*(1-t_)+np.array(b)*t_-np.array([0,0,.12])*np.sin(t_*3.14) for a,b in cr]),np.tile(hexc('#e0202a'),(8,1)),mat('red',.6,color='#e0202a'),r=.014,taper=1)
    world('#26304a',.55); area((-2.8,-4,3.2),(0,0,-.2),2.4,430,'#ffe2b8'); area((3.4,-2.6,.4),(0,0,-.4),3,90,'#8fb4ff'); area((2.2,2.6,3.2),(0,0,0),1.6,330,'#ffc47a'); area((-2.6,2.4,2),(0,0,0),1.5,200,'#7fa8ff'); point((0,2.8,3.4),160,'#ffd9a0',.4)
    camera((0,-9.8,.35),(0,0,-.42),66,focus=(0,-1.0,.1),fstop=1.0)

def night(fog,sky1,sky2,moon=None,seed=3,trees=True):
    r=np.random.default_rng(seed); m=bpy.data.materials.new('sky'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); ra=nt.nodes.new('ShaderNodeValToRGB'); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=6; ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.35
    L=nt.links.new; L(tc.outputs['UV'],sp.inputs[0]); L(tc.outputs['UV'],no.inputs['Vector']); L(no.outputs[0],ad.inputs[0]); L(sp.outputs[1],ad.inputs[2]); L(ad.outputs[0],ra.inputs[0]); el=ra.color_ramp.elements; el[0].position=.42; el[0].color=(*hexc(fog),1); el[1].position=.92; el[1].color=(*hexc(sky2),1); x=el.new(.62); x.color=(*hexc(sky1),1); L(ra.outputs[0],e.inputs[0]); L(e.outputs[0],o.inputs[0]); plane((0,14,1),22,m,(90,0,0))
    if moon:
        x,z,R,c=moon; bpy.ops.mesh.primitive_circle_add(radius=R,location=(x,13.5,z),rotation=(math.radians(90),0,0),fill_type='NGON',vertices=96); bpy.context.object.data.materials.append(mat('moon',color='#000000',emit=c,estr=.92))
        bpy.ops.mesh.primitive_circle_add(radius=R*1.35,location=(x,13.7,z),rotation=(math.radians(90),0,0),fill_type='NGON',vertices=96); bpy.context.object.data.materials.append(mat('halo',color='#000000',emit=sky1,estr=1.25))
    fogc=hexc(fog)
    def col(k,base): return hexc(base)*(1-k)+fogc*k
    def emi(c,s=1):
        m=bpy.data.materials.new('e'); m.use_nodes=True; m.node_tree.nodes.clear(); o=m.node_tree.nodes.new('ShaderNodeOutputMaterial'); e=m.node_tree.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; m.node_tree.links.new(e.outputs[0],o.inputs[0]); return m
    if trees:
        for y,k,xs in ((11,.62,(-4.2,-1.2,3.6)),(8.5,.34,(-3.7,3.1)),(6.4,.08,(3.35,-3.5))):
            mm=emi(col(k,'#070d12')); T=[]
            for x in xs:
                T.append((np.array([[x,y,-3],[x+.15,y,0],[x-.1,y,2.2],[x+.3*np.sign(-x),y,5]]),.42))
                for j in range(7):
                    a=r.uniform(-1.3,1.3); z0=r.uniform(1.4,3.4); L1=r.uniform(1.4,3.4); p0=np.array([x,y,z0]); T.append((np.array([p0,p0+[math.sin(a)*L1*.5,0,.6],p0+[math.sin(a)*L1,0,.75+r.uniform(-.3,.5)],p0+[math.sin(a)*L1*1.4,0,.5]]),r.uniform(.07,.17)))
                for j in range(15):
                    xx=x+r.uniform(-2.3,2.3); zz=r.uniform(2.4,4); T.append((np.array([[xx,y,zz+1],[xx+.05,y,zz],[xx-.04,y,zz-r.uniform(.6,2.2)],[xx,y,zz-r.uniform(2.3,3.6)]]),r.uniform(.012,.03)))
            
            from scipy.interpolate import CubicSpline
            for P,rr in T: curve_obj('tr',CubicSpline(np.linspace(0,1,len(P)),P)(np.linspace(0,1,40))[None],np.ones((1,3)),mm,r=rr*(1.5 if rr>.3 else 1.25),taper=.62 if rr>.3 else .12)
    return emi,col
def ghost(vis='X',blink=0):
    reset(); ANIME[0]=True
    s,o=human(vis,blink,extra=lambda s:s.paint(sym(ell((.30,-.75,.05),(.31,.3,.31))),'#7d7396',.18,.6),ER=.245,EC=(.30,-.57,.05),skin='#dfe3e4',lip='#8e2436',blush='#c3bfcc',drop=.125,tilt=.10,low=.17,bags=.0,cheek=-.02,jaw=(.42,.46,.40),jawz=-.44,nose=.55,nosew=.55,curve=1.0,mw=.92,mouth=(0,-.70,-.47),gaze=(0,-1,.04),size=.78,pupil=.17,iris='#1f8f98',iris2='#b8fff0',glow=.22,sclera='#aebfc6',ear=.3,neckr=.20,sss=.05,rough=.7,vox=.014,hl=((-.33,-.82,.47),.06))
    s2=Sculpt().add(ell((0,-.79,.42),(.050,.05,.050)),'#c4101c'); s2.mesh('bindi',(-.2,-1,.2),(.2,-.6,.6),.008,mat('bi',.6,color='#c4101c'))
    BR['s']=s; brow('#0c0f12',z=.385,tilt=.03,arch=.05,thick=.016,L=.06,n=600)
    # long falling hair
    P,N=scatter('head',15000,lambda P:np.clip((P[:,2]-(.62-.75*np.clip(P[:,1]+.55,0,.9)))*14,0,1)*(P[:,2]>-.1)); n=len(P); sx=np.where(P[:,0]>.03,1.,-1.); u=rng.random(n)
    side=np.c_[sx*(.70+.34*rng.random(n)),-.62+1.15*rng.random(n),np.full(n,-.15)]; 
    over=(sx<0)&(P[:,1]<-.05)&(rng.random(n)<.30); side[over]=np.c_[-.30-.42*rng.random(over.sum()),np.full(over.sum(),-.99)+.12*rng.random(over.sum()),np.full(over.sum(),.12)]
    mid=P+N*.07+np.c_[sx*.24,np.zeros(n),-.10+0*sx]; mid[over]=P[over]+N[over]*.14+np.array([-.04,-.22,-.06]); lo=side+np.c_[sx*.05+rng.normal(0,.05,n),-.02+0*u,-1.0-0*u]; en=lo+np.c_[sx*.05+rng.normal(0,.09,n),-.10+.1*rng.normal(0,1,n),-.9-.8*u]
    ctrl=np.stack([P-N*.05,mid,side,lo,en],1); t=np.linspace(0,1,16); 
    from scipy.interpolate import CubicSpline
    H=CubicSpline(np.linspace(0,1,5),ctrl,axis=1,bc_type='natural')(t); H+=.02*np.sin(H[:,:,2:3]*9+np.floor(P[:,None,:1]*9))*t[None,:,None]
    curve_obj('hair',H,np.tile(hexc('#0b0f16'),(n,1))*(1+rng.normal(0,.3,(n,1))),hairmat('gh',.35),r=.0085,taper=.4)
    def ex(b):
        b.add(chain([(.62,-.05,-1.36),(.25,-.42,-1.85),(-.35,-.52,-2.5),(-.9,-.45,-3.2)],[.10,.13,.16,.2]),'#e6ebe6',.10); b.paint(chain([(.74,-.20,-1.46),(.40,-.62,-1.97),(-.17,-.74,-2.62),(-.7,-.7,-3.3)],[.10]*4),'#a01522',.03)
    torso('#e6ebe6','saree',w=.80,extra=ex,fold=.10); bpy.data.objects['saree'].location.z=.24
    emi,col=night('#5f8f92','#2f5d6c','#0b1a2b',moon=(1.35,4.2,2.0,'#f6f0cf'))
    for i in range(26): bpy.ops.mesh.primitive_uv_sphere_add(radius=rng.uniform(.014,.035),location=(rng.uniform(-2.3,2.3),rng.uniform(1.2,5),rng.uniform(-2.2,3))); bpy.context.object.data.materials.append(emi(hexc('#d9ffb0'),4))
    world('#3a5468',.7); area((2.6,-4.4,2.2),(0,0,-.2),1.6,300,'#d9ecf4'); area((-2.4,-3.6,-1.6),(0,0,-.3),2.0,60,'#9fe0dc'); area((1.8,3,3.6),(0,0,0),1.8,520,'#fff3c4'); area((-2.6,2.6,2),(0,0,0),1.5,160,'#6fd0d8')
    camera((0,-9.6,-.15),(0,0,-.42),68)
def chacha(vis='C',blink=0):
    reset(); ANIME[0]=True
    s,o=human(vis,blink,skin='#a9683f',lip='#7a4034',blush='#b8503a',drop=.20,tilt=-.12,low=.175,bags=.8,cheek=.06,jaw=(.46,.50,.42),jawz=-.45,nose=1.25,nosew=1.15,curve=.1,mw=.85,wr=1.1,gaze=(-.16,-1,.03),size=.50,pupil=.20,ear=1.15,sss=.08,rough=.65)
    BR['s']=s; brow('#e8e3da',z=.42,tilt=.11,arch=.05,thick=.05,L=.13)
    stache(s,'#efeae0',z=-.315,w=.36,L=.21,droop=.10,n=3600)
    m=o['mouth']; jaw=lambda P:np.clip((-.20-P[:,2]-.25*np.clip(.42-np.abs(P[:,0]),0,1)*(P[:,1]<-.4))*8,0,1)*(P[:,2]>-.92)*(P[:,1]<.12)*(ell((0,-.75,-.46),(.24,.4,.17))(P.astype(np.float32))>0)
    hair('beard',15000,jaw,lambda P,N:unit(N*.45+np.c_[P[:,0]*.1,-.18+0*P[:,1],-.95+0*P[:,2]]),lambda P:.24+.30*np.clip((-P[:,2]-.35)*2,0,1),'#ece7dd',var=.10,r=.0055,grav=(0,0,-.2),clump=.16)
    t=Sculpt(); 
    for i,(z,R,rr,rx,ry) in enumerate(((.56,.74,.19,-13,8),(.74,.70,.20,-9,-9),(.93,.58,.20,-12,7),(1.09,.40,.20,-8,-5))): t.add(torus((0,.06,z),R,rr,(rx,ry,0)),'#c8502a',.035)
    t.add(ell((0,.08,1.08),(.45,.45,.28)),'#c8502a',.1); t.noise(folds(.045,10,4)); t.paint(torus((0,.06,.56),.74,.10,(-13,8,0),(1,1,.5)),'#e8a33a',.05); t.mesh('turban',(-1.2,-1.15,.2),(1.2,1.25,1.55),.018,mat('tu',.95,sheen=.4,bump=.3,bscale=70))
    def ex(b):
        b.add(chain([(-.72,.10,-1.18),(-.62,-.30,-1.45),(-.10,-.58,-1.85),(.55,-.50,-2.25),(1.1,-.2,-2.5)],[.17,.19,.21,.22,.25]),'#6a5a46',.09); b.add(chain([(.72,.10,-1.18),(.62,-.28,-1.5),(.45,-.42,-2.0)],[.17,.18,.2]),'#6a5a46',.09)
    torso('#6a5a46','shawl',w=.98,extra=ex,fold=.075,m=mat('shm',.95,sheen=.5,weave=26,bump=.25))
    # lantern + hand
    X,Y,Z=.86,-1.25,-1.45; me=mat('iron',.45,color='#4a4038',metal=.7); l=Sculpt()
    l.add(box((X,Y,Z-.42),(.25,.25,.05),.04),'#333333'); l.add(cap((X,Y,Z-.42),(X,Y,Z-.32),.20,.16),'#333333',.03); l.add(cap((X,Y,Z+.36),(X,Y,Z+.50),.23,.09),'#333333',.03); l.add(ell((X,Y,Z+.56),(.09,.09,.07)),'#333333',.03)
    for sx in (-1,1): l.add(cap((X+sx*.25,Y,Z-.40),(X+sx*.25,Y,Z+.38),.025),'#333333',.02)
    l.add(chain([(X-.25,Y,Z+.36),(X-.20,Y,Z+.68),(X,Y,Z+.80),(X+.20,Y,Z+.68),(X+.25,Y,Z+.36)],[.018]*5),'#333333',.01); l.mesh('lan',(X-.4,Y-.4,Z-.6),(X+.4,Y+.4,Z+.95),.012,me)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(X,Y,Z),segments=40,ring_count=24); g=bpy.context.object; g.scale=(.185,.185,.33); bpy.ops.object.shade_smooth(); g.data.materials.append(mat('glass',.1,color='#ffb347',emit='#ff9a2e',estr=2.6))
    fl=Sculpt().add(cap((X,Y-.17,Z-.16),(X,Y-.17,Z+.10),.075,.012),'#fff4c0'); fl.mesh('fl',(X-.2,Y-.4,Z-.4),(X+.2,Y+.1,Z+.3),.01,mat('flm',color='#000000',emit='#fff0a8',estr=9))
    h=Sculpt(); sk='#a9683f'; h.add(ell((X+.02,Y+.02,Z+.93),(.19,.15,.14)),sk)
    for k in range(4): h.add(chain([(X-.14+.095*k,Y-.02,Z+.97),(X-.15+.10*k,Y-.17,Z+.90),(X-.14+.10*k,Y-.13,Z+.77)],[.066,.062,.055]),sk,.025)
    h.add(cap((X+.08,Y+.08,Z+.93),(X+.42,Y+.45,Z+.45),.13,.16),sk,.08); h.mesh('hand',(X-.5,Y-.5,Z+.2),(X+.9,Y+.9,Z+1.3),.014,mat('hm',.65,.08,bump=.15,bscale=30))
    sl=Sculpt().add(cap((X+.33,Y+.36,Z+.56),(X+.62,Y+.95,Z-.9),.25,.42),'#6a5a46'); sl.noise(folds(.05,8,2)); sl.mesh('sl',(X-.2,Y-.2,Z-1.8),(X+1.4,Y+1.7,Z+1),.022,bpy.data.materials['shm'])
    emi,col=night('#3f5d78','#22405f','#0a1326',moon=(-1.7,4.6,.62,'#f3ead0'),seed=8)
    for x,y,w_,k in ((-2.7,9.5,1.3,.42),(.9,10.5,1.1,.55)):
        H=Sculpt().add(box((x,y,-1.6),(w_*.8,.3,.9),.03),'#000000'); mm=emi(col(k,'#0b1018')); H.add(warp(box((x,y,-.35),(w_*1.15,.3,.55),.05),lambda P,x=x:np.c_[x+(P[:,0]-x)*(1+np.clip(P[:,2]+.9,0,2)*.9),P[:,1],P[:,2]].astype(np.float32)),'#000000',.02); H.mesh('hut',(x-2,y-.6,-2.8),(x+2,y+.6,.6),.05,mm); plane((x+.2,y-.42,-1.5),.34,emi(hexc('#ff9f3a'),1.6),(90,0,0))
    world('#2a4468',.75); point((X-.12,Y-.42,Z+.12),85,'#ff9a3c',.18); area((-2.2,-4.6,1.4),(0,0,0),2.6,120,'#a9c4e8'); area((1.3,-3.6,-2.0),(0,0,-.1),1.2,150,'#ffa24a'); area((-2.4,3,3.2),(0,0,0),1.7,420,'#a8c8ff')
    camera((0,-9.6,.0),(0,0,-.40),66)

def main():
    import cast
    who=sys.argv[1]; getattr(cast,who)(*sys.argv[2:3]); render_passes(S_+who+'.exr',spp=24,pct=50) if who in('ghost','chacha') else render(S_+who+'.png',spp=24,pct=40)
if __name__=='__main__': main()
