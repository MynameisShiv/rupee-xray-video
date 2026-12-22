import sys,os; from actors import *; import lib
from bpy_extras.object_utils import world_to_camera_view as W2
who=sys.argv[1]; jobs=sys.argv[2:]; O='/home/claude/rupee-xray-cast/out3/f1_'+who+'/'; os.makedirs(O,exist_ok=True)
SP={'papa':'papa','pinky':'pinky','angry':'pinky','sad':'pinky','happy':'papa','duo':'owl'}[who]; OT={'sad':'papa','happy':'pinky','duo':'boss'}.get(who)
MB={'papa':((-.50,.50),(-.95,-.55),(-.92,-.18)),'pinky':((-.48,.48),(-.95,-.55),(-.92,-.18)),'owl':((-.30,.30),(-1.2,-.85),(-.70,.04))}
EB={'papa':((-.60,.60),(-.95,-.45),(-.18,.40)),'pinky':((-.66,.66),(-1.0,-.45),(-.28,.42)),'owl':((-.80,.80),(-1.1,-.6),(-.18,.64)),'boss':((-.60,.60),(-.95,-.45),(-.18,.40))}
def border(a,b):
    sc=bpy.context.scene; sc.render.resolution_x=1080; sc.render.resolution_y=1920; bpy.context.view_layer.update(); P=[W2(sc,sc.camera,ACT[a]@Vector((x,y,z))) for x in b[0] for y in b[1] for z in b[2]]
    c=lambda v:min(max(v,0),1); return (c(math.floor(min(p.x for p in P)*1080)/1080),c(math.ceil(max(p.x for p in P)*1080)/1080),c(math.floor(min(p.y for p in P)*1920)/1920),c(math.ceil(max(p.y for p in P)*1920)/1920))
for j in jobs:
    out=O+j+'.png'
    if os.path.exists(out): continue
    lib.rng.bit_generator.state=np.random.default_rng(7).bit_generator.state; k={}
    if j=='blink': k=dict(b=1)
    elif j=='blink2': k=dict(b2=1)
    elif j=='smug': k=dict(alt='smug')
    elif j!='hero': k=dict(v=j)
    SHOTS[who](**k); bd=None
    if j!='hero': bd=border(SP,MB[SP]) if j in 'XABCDEF' else border(SP,EB[SP]) if j=='blink' else border(OT,EB[OT]) if j=='blink2' else border('boss',((-1.0,1.0),(-1.0,.3),(-1.0,1.25)))
    if bd: open(O+j+'.box','w').write(' '.join(map(str,bd)))
    render(O+'tmp_'+j+'.png',spp=22 if not bd else 14,border=bd); os.rename(O+'tmp_'+j+'.png',out)
