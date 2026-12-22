from mh import *
S_='/tmp/claude-0/s/057370319040/scratchpad/'
sh=dict(gender='female',age=.38,race=(.7,.15,.15),muscle=.45,weight=.45,prop=.8,mods={'eyes/*-eye-scale-incr':.5})
import sys
for n,ex in (('n',{}),('o',{'mouth-open':.8,'eyebrows-*-inner-up':1,'eye-*-opened-up':.4}),('s',{'mouth-corner-puller':1,'mouth-part-later':.5}),('b',{'eye-*-closure':1})):
    reset(); p=person(sh,ex); print('k',p.k); skin(p); mouthparts(p); eyes(p); world('#8890a8',.6); area((-2.8,-4.4,2.6),(0,0,-.2),2.8,430,'#ffd9b4'); area((3.6,-3.4,.6),(0,0,-.3),3,110,'#8fa8e6'); area((2.6,2.8,3),(0,0,0),1.8,330)
    camera((0,-9.4,.1),(0,0,-.2),95); render(S_+f'm_{n}.png',w=800,h=1000,spp=16,pct=60)
