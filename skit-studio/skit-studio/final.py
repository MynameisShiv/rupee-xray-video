import sys,os; import cast, kitten; from lib import *; import lib
from bpy_extras.object_utils import world_to_camera_view as W2
who=sys.argv[1]; jobs=sys.argv[2:]; O='/home/claude/rupee-xray-cast/out3/'+who+'/'; os.makedirs(O,exist_ok=True)
fn=kitten.kitten if who=='kitten' else getattr(cast,who); an=who in('ghost','chacha')
M={'tinda':((-.36,.36),-.95,(-.76,-.08)),'owl':((-.28,.28),-1.05,(-.70,.02))}.get(who,((-.46,.46),-.88,(-.84,-.20)))
E={'tinda':((-.66,.66),-1.0,(-.24,.44)),'owl':((-.80,.80),-.95,(-.18,.62)),'kitten':((-.80,.80),-.88,(-.40,.40)),'ghost':((-.62,.62),-.78,(-.24,.36))}.get(who,((-.56,.56),-.78,(-.16,.36)))
def border(b):
    sc=bpy.context.scene; sc.render.resolution_x=1080; sc.render.resolution_y=1920; bpy.context.view_layer.update(); P=[W2(sc,sc.camera,Vector((x,b[1],z))) for x in b[0] for z in b[2]]
    x0=math.floor(min(p.x for p in P)*1080)/1080; x1=math.ceil(max(p.x for p in P)*1080)/1080; y0=math.floor(min(p.y for p in P)*1920)/1920; y1=math.ceil(max(p.y for p in P)*1920)/1920; return (x0,x1,y0,y1)
for j in jobs:
    lib.rng.bit_generator.state=np.random.default_rng(7).bit_generator.state; lib.ANIME[0]=False
    out=O+j+('.exr' if an else '.png')
    if os.path.exists(out): continue
    vis,bl=('X',1) if j=='blink' else (('C' if who=='chacha' else 'X',0) if j=='hero' else (j,0)); fn(vis,bl)
    bd=None if j=='hero' else border(E if j=='blink' else M)
    if bd: open(O+j+'.box','w').write(' '.join(map(str,bd)))
    tmp=O+'tmp_'+j+('.exr' if an else '.png')
    if an: render_passes(tmp,spp=20,border=bd)
    else: render(tmp,spp=30 if not bd else 14,border=bd)
    os.rename(tmp,out)
