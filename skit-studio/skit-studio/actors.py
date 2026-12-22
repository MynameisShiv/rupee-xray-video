"""Characters as actors: any emotion, any place, several in one frame."""
import re, inspect, os
from human import *; import human as H, cast, lib
from cast import plane, bokeh, S_
from PIL import Image, ImageDraw, ImageFont
EMO={'h':{},'b':{}}
_h,_b=H.human,H.brow
def human(vis='X',blink=0,extra=None,**kw):
    r=_h(vis,blink,extra,**{**kw,**EMO['h']}); return r
def brow(col,**kw): return _b(col,**{**kw,**EMO['b']})
_src=open(os.path.join(os.path.dirname(__file__),'cast.py')).read().replace('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf','/usr/share/fonts/opentype/inter/Inter-Bold.otf')
def _cut(fn,stop,new):
    b=_src[_src.index(f'def {fn}('):]; b=b[:b.index(stop)].replace('    reset()\n','').replace(f'def {fn}(',f'def {new}('); exec(b,globals())
_cut('papa','    plane((0,5.5,0)','papa_body'); _cut('seth','    # treasure','boss_body'); _cut('owl','    plane((0,-.2,-2.12)','owl_body')
def vault():
    b=_src[_src.index('def seth('):]; b=b[b.index('    # treasure'):b.index('    world(')]; exec('def _v():\n    gold=bpy.data.materials["gold"]\n'+b,globals()); _v()
# ---------------- emotions ----------------
E={'papa':{'shock':dict(h=dict(drop=.205,tilt=-.04,low=.19,curve=-.25,size=.58,pupil=.26,bags=.7,gaze=(.04,-1,.02)),b=dict(z=.45,tilt=.12,arch=.07)),
 'sad':dict(h=dict(drop=.075,tilt=-.30,low=.15,curve=-1.0,gaze=(-.10,-1,-.30),bags=1.0),b=dict(z=.37,tilt=.18,arch=.02)),
 'happy':dict(h=dict(drop=.135,tilt=-.10,low=.085,curve=2.0,mw=1.3,cheek=.16,gaze=(-.10,-1,.02),bags=.5),b=dict(z=.41,tilt=.10,arch=.07))},
'pinky':{'scared':dict(h=dict(drop=.20,tilt=-.10,low=.215,curve=-.7,size=.66,pupil=.30),b=dict(z=.45,tilt=.13,arch=.03)),
 'cry':dict(h=dict(drop=.115,tilt=-.34,low=.17,curve=-1.5,gaze=(.02,-1,-.12)),b=dict(z=.40,tilt=.20,arch=.0)),
 'angry':dict(h=dict(drop=.125,tilt=.34,low=.17,curve=-.9,size=.68,pupil=.30),b=dict(z=.335,tilt=-.20,arch=.03,thick=.034)),
 'happy':dict(h=dict(drop=.18,tilt=-.04,low=.12,curve=2.2,mw=1.15,cheek=.16),b=dict(z=.44,tilt=.05,arch=.07))},
'boss':{'smug':dict(h={},b={}),'shock':dict(h=dict(drop=.205,tilt=-.10,low=.19,curve=-1.1,skew=0,mw=1.0,gaze=(-.30,-1,-.02),size=.50,pupil=.17,bags=.6),b=dict(z=.42,tilt=.14,arch=.06))}}
def tears(s,pts,big=1):
    T=Sculpt()
    for i,(x,z) in enumerate(pts):
        p=project(np.array([[x,-1.3,z]]),s)[0]; q=project(np.array([[x*1.05,-1.3,z-.13*big]]),s)[0]; T.add(cap(p+[0,-.005,0],q+[0,-.015,0],.022*big,.046*big),'#ffffff',.01)
    T.mesh('tear',(-.8,-1.2,-.9),(.8,-.2,.8),.008,mat('tearm',.05,.3,sssr=(.5,.8,1),color='#bfe6ff',coat=1,emit='#9fd6ff',estr=.22))
def lashes(o,blink,n=17,L=.062):
    ER=o['ER']; c=np.array(o['EC']); dr=o['drop']*(1-blink)-ER*.62*blink; R=ER*1.15; P=[];D=[]
    for sx in (1,-1):
        for u in np.linspace(-.80,.93,n):
            x=u*R*.97; y=-.5*R
            for _ in range(30): z=dr+o['tilt']*x+.18*y; y=-math.sqrt(max(R*R-x*x-z*z,1e-4))
            P.append([sx*(c[0]+x),c[1]+y,c[2]+z]); d=np.array([sx*(u*.9+.15),-.75,.38+.25*abs(u)-(.75 if blink else 0)]); D.append(d/np.linalg.norm(d))
    P=np.array(P); D=np.array(D); t=np.linspace(0,1,6)[None,:,None]; ln=(L*(.75+.45*np.clip(np.tile(np.linspace(-.8,.93,n),2),0,1)))[:,None,None]
    curve_obj('lash',P[:,None]+D[:,None]*t*ln+np.array([0,0,.5 if not blink else -.1])*t*t*ln*.8,np.tile(hexc('#0b0706'),(len(P),1)),hairmat('lashm',.5),r=.0075,taper=.08)
def pinky_body(vis='X',blink=0,tear=False):
    part=.10
    line=lambda P:P[:,2]-(.60-.66*np.clip(P[:,1]+.60,0,1.0)-.30*np.clip(np.abs(P[:,0]-part)-.22,0,1)+.07*np.exp(-((P[:,0]-part)/.10)**2)*-1)
    def ex(s): s.paint(lambda P:np.maximum(np.maximum(-line(P),-(P[:,2]+.25)),np.where(P[:,2]<.36,np.abs(P[:,0])-.72,-1)),'#150d0a',.05)
    s,o=human(vis,blink,extra=ex,skin='#bd8058',lip='#b5525c',blush='#cf6455',ER=.250,EC=(.300,-.585,.055),drop=.15,tilt=-.05,low=.18,cheek=.10,jaw=(.455,.48,.40),jawz=-.42,nose=.62,nosew=.70,curve=.6,mw=.85,mouth=(0,-.695,-.46),size=.74,pupil=.40,iris='#2e160a',iris2='#a3602a',ear=.80,neckr=.225,sss=.30,rough=.42,gaze=(0,-1,.03))
    BR['s']=s; brow('#140c09',**{**dict(z=.41,tilt=.03,arch=.05,thick=.026,L=.075,n=750)}); lashes(o,blink)
    def comb(P,N):
        sx=np.where(P[:,0]>part,1.,-1.); d=np.c_[sx*(.62+.0*sx),.62+.3*np.clip(-P[:,1],0,1),-.25-.35*np.clip(.6-P[:,2],0,1)]; d=d-N*(d*N).sum(1)[:,None]; return unit(unit(d)+N*.10)
    hair('hair',64000,lambda P:np.clip(line(P)*16,0,1)*(P[:,2]>-.35)*((np.abs(P[:,0])<.735)|(P[:,2]>.33)),comb,lambda P:.30-.16*(np.abs(P[:,0])>.60)*(P[:,2]<.42),'#1a0f0b',r=.0058,grav=(0,0,-.10),clump=.035,rough=.24,var=.3)
    # side braid on her right shoulder, with ribbon
    from scipy.interpolate import CubicSpline
    k=np.array([(-.40,.42,-.35),(-.62,.16,-.80),(-.66,-.26,-1.22),(-.60,-.56,-1.68),(-.56,-.66,-2.20),(-.54,-.66,-2.75)]); C=CubicSpline(np.linspace(0,1,6),k); B=Sculpt()
    for i in range(24):
        p=C(i/23); sd=1 if i%2 else -1; w=.125*(1-.25*i/23); B.add(ell(p+[sd*.055,0,0],(w*.80,w*.80,w*1.25),(0,sd*32,0)),'#1a0f0b',.012)
    B.mesh('braid',(-1.05,-1.0,-3.0),(0,.8,-.1),.013,mat('brm',.35,bump=.5,bscale=60))
    P,N=scatter('braid',17000); cx=C(np.clip((-.35-P[:,2])/2.4,0,1))[:,0]; d=unit(np.c_[-np.sign(P[:,0]-cx)*.55,0*cx,-np.ones(len(P))]); d=unit(d-N*(d*N).sum(1)[:,None]+N*.10); strands('bst',P-N*.004,d,.085*(.7+.6*rng.random(len(P))),np.clip(np.tile(hexc('#1f120d'),(len(P),1))*(1+rng.normal(0,.3,(len(P),1))),.002,.9),hairmat('brh',.28),r=.0052,segs=4,gravity=(0,0,-.05))
    e=Sculpt().add(sym(ell((.80,-.03,-.23),(.045,.045,.045))),'#ffc94a'); e.add(sym(cap((.80,-.03,-.29),(.80,-.03,-.35),.03,.062)),'#ffc94a',.01); e.mesh('jhum',(-1,-.2,-.5),(1,.2,-.1),.009,mat('eg',.25,color='#ffc94a',metal=1,emit='#ff9d1e',estr=.08))
    def ex2(b):
        b.cut(ell((0,-.42,-1.30),(.15,.22,.17)),'#e39a2d',.05)
        for z in (-1.72,-1.90,-2.08): b.add(ell((0,-.36-.02*(z<-1.8),z),(.035,.03,.035)),'#fff0cf',.006)
    torso('#eda532','kurti',w=.80,extra=ex2,fold=.028)
    g=Sculpt(); g.add(chain([(-.52,-.34,-3.0),(-.50,-.26,-2.1),(-.46,-.16,-1.50),(-.36,.16,-1.16),(0,.40,-1.08),(.36,.16,-1.16),(.46,-.16,-1.50),(.50,-.28,-2.1),(.52,-.34,-3.0)],[.13,.13,.125,.13,.13,.13,.125,.13,.13]),'#17808a'); g.noise(folds(.055,10,9)); g.mesh('dup',(-1,-.8,-3.2),(1,.8,-.8),.02,mat('dupm',.85,sheen=.5,weave=30,bump=.2))
    for n_,dz in (('kurti',.20),('dup',.17)): bpy.data.objects[n_].location.z=dz
    if tear: tears(s,[(.42,-.24),(-.38,-.20),(-.43,-.42)],1.15)
    return s
# ---------------- props & sets ----------------
def screen_img(ok):
    p=f'/home/claude/rupee-xray-cast/film1/screen_{ok}.png'; W,Hh=540,1000; im=Image.new('RGB',(W,Hh),'#0d1420'); d=ImageDraw.Draw(im); f=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',s)
    c='#19b35a' if ok else '#e3202e'; d.rectangle([0,0,W,Hh],fill='#0f2a1b' if ok else '#2a0d12'); d.ellipse([90,190,450,550],fill=c); w='white'
    if ok: d.line([(175,375),(245,450),(370,295)],fill=w,width=44,joint='curve')
    else: d.arc([195,250,345,420],180,360,fill=w,width=30); d.line([(210,330),(210,375)],fill=w,width=30); d.line([(330,330),(330,375)],fill=w,width=30); d.rounded_rectangle([175,360,365,490],22,fill=w); d.ellipse([252,400,288,436],fill=c)
    for t,y,s in (('UNLOCKED',620,72),) if ok else (('PHONE',610,86),('LOCKED',710,86)): d.text(((W-d.textlength(t,font=f(s)))/2,y),t,font=f(s),fill=w)
    im.save(p); return p
def phone(ok,skin='#b0714a',sleeve='#7f9bb0',X=.74,Y=-1.30,Z=-1.18):
    b=Sculpt().add(box((X,Y,Z),(.31,.04,.56),.035,(-6,0,-8)),'#14161c'); b.mesh('ph',(X-.5,Y-.3,Z-.75),(X+.5,Y+.3,Z+.75),.010,mat('phm',.25,coat=.6))
    m=bpy.data.materials.new('scr'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(screen_img(ok)); nt.links.new(t.outputs[0],e.inputs[0]); e.inputs[1].default_value=1.5; nt.links.new(e.outputs[0],o.inputs[0])
    R=Euler([math.radians(a) for a in (-6,0,-8)]).to_matrix(); p=plane((0,0,0),1,m); p.scale=(.565,1.046,1); p.rotation_euler=(R@Euler((math.radians(90),0,0)).to_matrix()).to_euler(); p.location=Vector((X,Y,Z))+R@Vector((0,-.0425,0))
    h=Sculpt(); h.add(ell((X+.06,Y+.17,Z-.18),(.30,.13,.30)),skin)
    for k in range(4): z=Z+.12-.135*k; h.add(chain([(X+.24,Y+.12,z),(X+.385,Y+.01,z+.01),(X+.30,Y-.125,z+.015)],[.075,.070,.060]),skin,.03)
    h.add(chain([(X-.16,Y+.14,Z-.28),(X-.36,Y+.03,Z-.14),(X-.30,Y-.10,Z+.0)],[.085,.078,.066]),skin,.04); h.add(cap((X+.08,Y+.20,Z-.40),(X+.16,Y+.42,Z-.85),.15,.17),skin,.06)
    h.mesh('phand',(X-.7,Y-.4,Z-1.2),(X+.7,Y+.8,Z+.4),.014,mat('phs',.45,.25,bump=.1,bscale=30))
    sl=Sculpt().add(cap((X+.13,Y+.36,Z-.72),(X+.36,Y+.95,Z-1.9),.24,.30),sleeve); sl.noise(folds(.03,8,4)); sl.mesh('psl',(X-.4,Y-.1,Z-2.4),(X+1,Y+1.6,Z-.3),.02,mat('pslm',.9,sheen=.3,bump=.2,bscale=90))
def home(y=4.2,glow=1):
    plane((0,y,3.6),1,mat('w1',.9,color='#e6cf9c',bump=.15,bscale=6),(90,0,0)).scale=(26,9.6,1); plane((0,y-.01,-4.2),1,mat('w2',.6,color='#2b8583',bump=.1,bscale=6),(90,0,0)).scale=(26,7,1); plane((0,y-.03,-.72),1,mat('w3',.6,color='#8d3a2a'),(90,0,0)).scale=(26,.10,1)
    dk=mat('dk',.4,color='#2b1a12'); wh=mat('cw',.4,color='#fbf6e8')
    def disc(x,z,r,yy,m,d=.06): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=(x,yy,z),rotation=(math.radians(90),0,0),vertices=64); bpy.context.object.data.materials.append(m)
    cx,cz=1.18,2.25; disc(cx,cz,.50,y-.08,mat('cr',.3,color='#c23b22',coat=.6),.10); disc(cx,cz,.42,y-.14,wh)
    for a,l,w in ((-52,.24,.032),(0,.34,.024)): t=math.radians(a); H_=Sculpt().add(cap((cx,y-.20,cz),(cx+math.sin(t)*l,y-.20,cz+math.cos(t)*l),w),'#222222'); H_.mesh('hand_',(cx-.5,y-.3,cz-.5),(cx+.5,y-.1,cz+.5),.012,dk)
    # shelf with steel dabbas
    S=Sculpt().add(box((-1.75,y-.35,1.35),(1.0,.32,.05),.02),'#6b3f22'); S.mesh('shelf',(-2.9,y-.8,1.2),(-.6,y,1.5),.03,mat('shm2',.6)); st=mat('steel',.22,color='#d8dce0',metal=1)
    for x,r,h in ((-2.35,.24,.62),(-1.85,.20,.50),(-1.42,.17,.38),(-1.06,.14,.28)): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=(x,y-.36,1.40+h/2),vertices=48); bpy.ops.object.shade_smooth_by_angle() if hasattr(bpy.ops.object,'shade_smooth_by_angle') else None; bpy.context.object.data.materials.append(st)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.15,location=(.12,y-1.3,3.05),segments=32,ring_count=20); bpy.context.object.data.materials.append(mat('bulb',color='#000000',emit='#ffd58a',estr=14*glow)); point((.12,y-1.3,3.0),130*glow,'#ffd09a',.2)
# ---------------- staging ----------------
ACT={}
def table(z=-2.32,col='#7a4526',y0=-2.7,y1=.1):
    t=Sculpt().add(box((0,(y0+y1)/2,z-.10),(4.2,(y1-y0)/2,.10),.05),col); t.mesh('table',(-4.3,y0-.1,z-.3),(4.3,y1+.1,z+.1),.035,mat('tblm',.32,color=col,bump=.25,bscale=4,coat=.5)); plane((0,y0+.25,z-1.6),1,mat('tblf',.6,color=col),(90,0,0)).scale=(9,3,1)
def act(who,emo=None,vis='X',blink=0,loc=(0,0,0),rot=0,lean=0,scale=1,prop=None,**k):
    before=set(bpy.data.objects); EMO.clear(); EMO.update(h={},b={}); EMO.update(E.get(who,{}).get(emo,{}))
    fn={'papa':papa_body,'boss':boss_body,'owl':owl_body,'pinky':pinky_body}[who]; fn(vis,blink,**k)
    if who=='papa' and emo=='happy': tears(BR['s'],[(-.42,-.10)],1.0)
    if who=='boss' and emo=='shock': tears(BR['s'],[(-.36,.62),(.50,.50),(.10,.72)],1.25)
    if prop: prop()
    e=bpy.data.objects.new('grp_'+who,None); bpy.context.collection.objects.link(e)
    for o in set(bpy.data.objects)-before-{e}:
        if o.parent is None: o.parent=e
        o.name=who+'_'+o.name
    e.location=loc; e.rotation_euler=(0,math.radians(lean),math.radians(rot)); e.scale=(scale,)*3; bpy.context.view_layer.update(); ACT[who]=e.matrix_world.copy()
def lights(key=430,fill=110,warm='#ffd9b4',cool='#8fa8e6',rim='#ffb57a',k=1.0,amb=('#39405e',.7),tx=0):
    world(*amb); area((tx-2.8*k,-4.4*k,2.6*k),(tx,0,-.2),2.8*k,key*k*k,warm); area((tx+3.6*k,-3.4*k,.6*k),(tx,0,-.3),3*k,fill*k*k,cool); area((tx+2.6*k,2.8,3.0),(tx,0,0),1.8,330*k,rim); area((tx-3.0*k,2.6,2.2),(tx,0,0),1.8,190*k,'#8fb0ff')
# ---------------- shots ----------------
def sh_papa(v='X',b=0,**_): reset(); act('papa','shock',v,b,prop=lambda:phone(False)); home(); lights(); camera((0,-9.4,.15),(.08,0,-.52),70,focus=(0,-.9,-.2),fstop=1.6)
def _pk(emo,v,b,cam): reset(); act('pinky',emo,v,b); home(); lights(warm='#ffe0c0'); camera(*cam,focus=(0,-.8,0),fstop=1.2)
def sh_pinky(v='X',b=0,**_): _pk('scared',v,b,((-.5,-9.3,.10),(.0,0,-.48),74))
def sh_angry(v='X',b=0,**_): _pk('angry',v,b,((.4,-9.0,-.35),(0,0,-.42),76))
def sh_sad(v='X',b=0,b2=0,**_):
    reset(); act('papa','sad','X',b2,loc=(.88,.55,.10),rot=-13,lean=0,prop=lambda:phone(False)); act('pinky','cry',v,b,loc=(-.80,-.25,-.30),rot=10,scale=.94,tear=True); home(glow=.45); table(); lights(300,130,'#d9dcf0','#6f8ce0','#8fb0ff',1.25,('#2a3558',.8)); camera((0,-12.6,.2),(.06,0,-.42),70,focus=(0,-.8,0),fstop=1.4)
def sh_happy(v='X',b=0,b2=0,**_):
    reset(); act('papa','happy',v,b,loc=(.84,.45,.10),rot=-13,lean=-4,prop=lambda:phone(True)); act('pinky','happy','X',b2,loc=(-.72,-.20,-.28),rot=12,lean=6,scale=.94); home(glow=1.5); table(); lights(520,170,'#ffdba8','#ffd0a0','#ffb060',1.25,('#6b5a48',.8)); camera((.06,-12.0,.15),(.13,0,-.40),70,focus=(0,-.8,0),fstop=1.4)
def sh_duo(v='X',b=0,b2=0,alt=None,**_):
    reset(); act('boss',alt or 'shock','X',b2,loc=(.86,.55,.12),rot=-14,scale=.98); vault(); table(-2.30,'#4a1f16',y1=.35); act('owl',None,v,b,loc=(-.96,-.35,-.42),rot=16,scale=.80); lights(400,130,'#ffead0','#ffe2b8','#b06cff',1.25,('#2a1a48',.5)); camera((0,-12.8,.1),(.02,0,-.50),70,focus=(0,-.8,0),fstop=1.6)
SHOTS={'papa':sh_papa,'pinky':sh_pinky,'angry':sh_angry,'sad':sh_sad,'happy':sh_happy,'duo':sh_duo}
if __name__=='__main__':
    for n in sys.argv[1:]:
        lib.rng.bit_generator.state=np.random.default_rng(7).bit_generator.state; SHOTS[n](); render(S_+'f_'+n+'.png',spp=12,pct=32)
