"""Mini sculpting studio on top of Blender: SDF modelling -> mesh, fur/hair strands, eyes, lights, render."""
import bpy, numpy as np, math, sys, time
from skimage.measure import marching_cubes
from mathutils import Vector, Euler, Matrix
rng = np.random.default_rng(7)

# ---------------- SDF primitives (P: Nx3) ----------------
def _loc(P, c, rot):
    Q = P - np.asarray(c, np.float32)
    if rot is not None:
        M = np.array(Euler([math.radians(a) for a in rot]).to_matrix(), np.float32)
        Q = Q @ M
    return Q
def ell(c, r, rot=None):
    r = np.asarray((r,)*3 if np.isscalar(r) else r, np.float32)
    def f(P):
        Q = _loc(P, c, rot)
        k0 = np.linalg.norm(Q/r, axis=1); k1 = np.linalg.norm(Q/(r*r), axis=1)
        return k0*(k0-1)/np.maximum(k1, 1e-6)
    return f
def cap(a, b, ra, rb=None):
    a = np.asarray(a, np.float32); b = np.asarray(b, np.float32); rb = ra if rb is None else rb
    def f(P):
        ba = b-a; t = np.clip(((P-a)@ba)/(ba@ba), 0, 1)
        return np.linalg.norm(P-a-t[:, None]*ba, axis=1)-(ra+(rb-ra)*t)
    return f
def chain(pts, rs):
    fs = [cap(pts[i], pts[i+1], rs[i], rs[i+1]) for i in range(len(pts)-1)]
    return lambda P: np.min([f(P) for f in fs], axis=0)
def box(c, h, r=0.05, rot=None):
    h = np.asarray(h, np.float32)
    def f(P):
        q = np.abs(_loc(P, c, rot))-(h-r)
        return np.linalg.norm(np.maximum(q, 0), axis=1)+np.minimum(q.max(1), 0)-r
    return f
def torus(c, R, r, rot=None, sq=(1, 1, 1)):
    def f(P):
        Q = _loc(P, c, rot)/np.asarray(sq, np.float32)
        return (np.hypot(np.hypot(Q[:, 0], Q[:, 1])-R, Q[:, 2])-r)*min(sq)
    return f
def sym(f):
    def g(P):
        Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return f(Q)
    return g
def inter(*fs): return lambda P: np.max([f(P) for f in fs], axis=0)
def minus(a, b): return lambda P: np.maximum(a(P), -b(P))
def half(p, n):  # inside where (x-p).n < 0
    n = np.asarray(n, np.float32); n = n/np.linalg.norm(n); p = np.asarray(p, np.float32)
    return lambda P: (P-p)@n
def warp(f, w): return lambda P: f(w(P.copy()))
def hexc(h):
    h = h.lstrip('#'); c = np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)

class Sculpt:
    def __init__(s): s.ops = []
    def add(s, f, col, k=0.08): s.ops.append(('u', f, k, hexc(col))); return s
    def cut(s, f, col, k=0.03): s.ops.append(('s', f, k, hexc(col))); return s
    def paint(s, f, col, soft=0.05, amt=1.0): s.ops.append(('p', f, soft, hexc(col), amt)); return s
    def noise(s, fn): s.ops.append(('n', fn)); return s
    def ev(s, P, color=False):
        d = None; C = None
        for o in s.ops:
            if o[0] == 'n': d = d+o[1](P); continue
            if o[0] == 'p':
                if color:
                    w = (np.clip(.5-o[1](P)/o[2], 0, 1)*o[4])[:, None]; w = w*w*(3-2*w) if o[4] == 1 else w
                    C = C*(1-w)+o[3]*w
                continue
            e = o[1](P); k = max(o[2], 1e-4)
            if d is None:
                d = e
                if color: C = np.tile(o[3], (len(P), 1))
                continue
            if o[0] == 'u':
                h = np.clip(.5+.5*(d-e)/k, 0, 1); d = d*(1-h)+e*h-k*h*(1-h)
            else:
                h = np.clip(.5-.5*(d+e)/k, 0, 1); d = d*(1-h)-e*h+k*h*(1-h)
            if color: C = C*(1-h[:, None])+o[3]*h[:, None]
        return (d, C) if color else d
    def mesh(s, name, lo, hi, vox, mat, smooth=0):
        lo = np.array(lo, float); hi = np.array(hi, float); n = np.ceil((hi-lo)/vox).astype(int)+1
        ax = [lo[i]+np.arange(n[i])*vox for i in range(3)]
        # coarse pass to skip empty space
        V = np.empty(n, np.float32)
        yz = np.stack(np.meshgrid(ax[1], ax[2], indexing='ij'), -1).reshape(-1, 2).astype(np.float32)
        st = 6
        for i in range(0, n[0], st):
            xs = ax[0][i:i+st]
            P = np.empty((len(xs)*len(yz), 3), np.float32); P[:, 0] = np.repeat(xs, len(yz)); P[:, 1:] = np.tile(yz, (len(xs), 1))
            V[i:i+st] = s.ev(P).reshape(len(xs), n[1], n[2])
        v, f, nr, _ = marching_cubes(V, 0, spacing=(vox,)*3); v = v+lo
        e = vox*.5; vv = v.astype(np.float32)
        for _ in range(2):  # project onto surface
            g = np.stack([s.ev(vv+np.eye(3, dtype=np.float32)[i]*e)-s.ev(vv-np.eye(3, dtype=np.float32)[i]*e) for i in range(3)], 1)/(2*e)
            gl = np.maximum(np.linalg.norm(g, axis=1, keepdims=True), .3)
            vv = vv-np.clip(s.ev(vv)[:, None]/gl, -vox, vox)*(g/gl)
        nrm = g/np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
        _, C = s.ev(vv, True)
        ob = mesh_obj(name, vv, f[:, ::-1], C, mat); ob['n'] = 0
        ob_data[name] = (vv, nrm, f)
        return ob
ob_data = {}

def mesh_obj(name, v, f, C, mat):
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    f = np.asarray(f, np.int32); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, f.shape[1], dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    if C is not None:
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    if mat: me.materials.append(mat)
    return ob

# ---------------- materials ----------------
def _set(b, **k):
    for n, v in k.items():
        n = n.replace('_', ' ')
        if n in b.inputs: b.inputs[n].default_value = v
def mat(name, rough=.5, sss=0, sssr=(1, .35, .2), scale=.08, coat=0, sheen=0, bump=0, bscale=40, color=None, metal=0, emit=None, estr=0, trans=0, spec=.5, weave=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    if color: b.inputs['Base Color'].default_value = (*hexc(color), 1)
    else:
        a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
    _set(b, Roughness=rough, Subsurface_Weight=sss, Subsurface_Radius=sssr, Subsurface_Scale=scale, Coat_Weight=coat, Coat_Roughness=.1,
         Sheen_Weight=sheen, Metallic=metal, Transmission_Weight=trans, Specular_IOR_Level=spec)
    if emit: b.inputs['Emission Color'].default_value = (*hexc(emit), 1); b.inputs['Emission Strength'].default_value = estr
    if bump or weave:
        tc = nt.nodes.new('ShaderNodeTexCoord'); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .02
        if weave:
            w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = weave; w.inputs['Distortion'].default_value = 2; w.bands_direction = 'DIAGONAL'
            nt.links.new(tc.outputs['Object'], w.inputs['Vector']); h = w.outputs[1]; bp.inputs['Strength'].default_value = bump or .15
        else:
            t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bscale; t.inputs['Detail'].default_value = 5
            nt.links.new(tc.outputs['Object'], t.inputs['Vector']); h = t.outputs[0]; bp.inputs['Strength'].default_value = bump
        nt.links.new(h, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
def hairmat(name, rough=.45, attr=True, color='#222222', strength=.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); nt.links.new(h.outputs[0], o.inputs[0])
    h.parametrization = 'COLOR'; h.inputs['Roughness'].default_value = rough; h.inputs['Radial Roughness'].default_value = .5
    if attr:
        a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; a.attribute_type = 'GEOMETRY'; nt.links.new(a.outputs[0], h.inputs['Color'])
    else: h.inputs['Color'].default_value = (*hexc(color), 1)
    return m

def eye(name, c, r, gaze=(0, -1, 0), iris='#6b3f1d', iris2='#c98a3c', size=.62, pupil=.34, sclera='#f6f3ee', hl=((-.35, -.8, .5), .14), slit=0, glow=0):
    """glossy eye: size/pupil are sin(angle) radii"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=r, location=c); ob = bpy.context.object; ob.name = name
    bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new; N = nt.nodes.new
    tc = N('ShaderNodeTexCoord'); nz = N('ShaderNodeVectorMath'); nz.operation = 'NORMALIZE'; L(tc.outputs['Object'], nz.inputs[0])
    def dist(d, sx=1):
        d = Vector(d).normalized(); s = N('ShaderNodeVectorMath'); s.operation = 'SUBTRACT'; L(nz.outputs[0], s.inputs[0]); s.inputs[1].default_value = d
        mu = N('ShaderNodeVectorMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = (sx, 1, 1); L(s.outputs[0], mu.inputs[0])
        l = N('ShaderNodeVectorMath'); l.operation = 'LENGTH'; L(mu.outputs[0], l.inputs[0]); return l.outputs['Value']
    D = dist(gaze); ra = N('ShaderNodeValToRGB'); L(D, ra.inputs[0]); e = ra.color_ramp.elements; e[0].position = 0; e[0].color = (*hexc(iris2), 1); e[1].position = 1; e[1].color = (*hexc(sclera), 1)
    for p, col in ((pupil*1.05, iris2), (size*.72, iris), (size*.93, '#1a0f08'), (size*1.0, '#1a0f08'), (size*1.06, sclera)):
        x = e.new(min(p, .99)); x.color = (*hexc(col), 1)
    P = dist(gaze, 2.6 if slit else 1); pr = N('ShaderNodeValToRGB'); L(P, pr.inputs[0]); pr.color_ramp.elements[0].position = pupil*.93; pr.color_ramp.elements[1].position = pupil
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L(ra.outputs[0], mx.inputs[6]); L(pr.outputs[0], mx.inputs[7])
    L(mx.outputs[2], b.inputs['Base Color'])
    H = dist(hl[0]); hr = N('ShaderNodeValToRGB'); L(H, hr.inputs[0]); hr.color_ramp.elements[0].position = hl[1]*.85; hr.color_ramp.elements[0].color = (1, 1, 1, 1); hr.color_ramp.elements[1].position = hl[1]; hr.color_ramp.elements[1].color = (0, 0, 0, 1)
    d2 = Vector(hl[0]).normalized(); d2 = Vector((-d2.x*.8, d2.y, -d2.z*.7)); H2 = dist(d2); h2 = N('ShaderNodeValToRGB'); L(H2, h2.inputs[0]); h2.color_ramp.elements[0].position = hl[1]*.4; h2.color_ramp.elements[0].color = (.5, .5, .5, 1); h2.color_ramp.elements[1].position = hl[1]*.55; h2.color_ramp.elements[1].color = (0, 0, 0, 1)
    ad = N('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs[0].default_value = 1; L(hr.outputs[0], ad.inputs[6]); L(h2.outputs[0], ad.inputs[7])
    last = ad.outputs[2]
    if glow:
        g = N('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'ADD'; g.inputs[0].default_value = glow; L(last, g.inputs[6]); L(mx.outputs[2], g.inputs[7]); last = g.outputs[2]
    L(last, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.6
    _set(b, Roughness=.12, Coat_Weight=1, Coat_Roughness=.02, Subsurface_Weight=0)
    ob.data.materials.append(m); return ob

# ---------------- strands ----------------
def strands(name, roots, dirs, length, C, mat, r=.004, segs=5, gravity=(0, 0, -.3), curl=0, taper=.15):
    n = len(roots); h = bpy.data.hair_curves.new(name); h.add_curves([segs]*n)
    t = np.linspace(0, 1, segs)[None, :, None]; L = np.broadcast_to(np.asarray(length, float).reshape(-1, 1, 1) if not np.isscalar(length) else length, (n, 1, 1))
    g = np.asarray(gravity, float)
    if g.ndim == 1: g = g[None, None, :]
    else: g = g[:, None, :]
    P = roots[:, None, :]+(dirs[:, None, :]*t+g*t*t)*L
    if curl: ph = rng.random((n, 1))*6.28; P[:, :, 0] += curl*np.sin(t[:, :, 0]*7+ph)*t[:, :, 0]; P[:, :, 1] += curl*np.cos(t[:, :, 0]*7+ph)*t[:, :, 0]
    curves_fill(h, P, C, r, taper)
    ob = bpy.data.objects.new(name, h); bpy.context.collection.objects.link(ob); h.materials.append(mat); return ob
def curves_fill(h, P, C, r, taper=.15):
    n, segs = P.shape[:2]
    h.points.foreach_set('position', P.astype(np.float32).ravel())
    ra = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT')
    ra.data.foreach_set('value', np.tile(r*(1-(1-taper)*np.linspace(0, 1, segs)), n).astype(np.float32))
    ca = h.attributes.new('Col', 'FLOAT_COLOR', 'CURVE'); ca.data.foreach_set('color', np.c_[C, np.ones(n)].astype(np.float32).ravel())
def curve_obj(name, P, C, mat, r=.004, taper=.15):
    h = bpy.data.hair_curves.new(name); h.add_curves([P.shape[1]]*len(P)); curves_fill(h, P, C, r, taper)
    ob = bpy.data.objects.new(name, h); bpy.context.collection.objects.link(ob); h.materials.append(mat); return ob
def scatter(name, n, keep=None):
    v, nr, f = ob_data[name]; a = v[f[:, 0]]; b = v[f[:, 1]]; c = v[f[:, 2]]
    ar = np.linalg.norm(np.cross(b-a, c-a), axis=1); 
    if keep is not None: ar = ar*np.clip(keep((a+b+c)/3), 0, 1)
    i = rng.choice(len(f), n, p=ar/ar.sum()); u = rng.random((n, 2)); m = u.sum(1) > 1; u[m] = 1-u[m]
    w = np.c_[1-u.sum(1), u]
    P = a[i]*w[:, :1]+b[i]*w[:, 1:2]+c[i]*w[:, 2:]; N_ = nr[f[i, 0]]*w[:, :1]+nr[f[i, 1]]*w[:, 1:2]+nr[f[i, 2]]*w[:, 2:]
    return P, N_/np.linalg.norm(N_, axis=1, keepdims=True)
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)

# ---------------- scene ----------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); ob_data.clear()
    if 'cycles' not in bpy.context.preferences.addons: bpy.ops.preferences.addon_enable(module='cycles')
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
def world(col, s=1):
    b = bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*hexc(col), 1); b.inputs[1].default_value = s
def aim(ob, t): ob.rotation_euler = (Vector(t)-ob.location).to_track_quat('-Z', 'Y').to_euler()
def area(loc, target, size, power, col='#ffffff'):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'DISK'; l.size = size; l.energy = power; l.color = hexc(col)
    o = bpy.data.objects.new('a', l); o.location = loc; bpy.context.collection.objects.link(o); aim(o, target); return o
def point(loc, power, col='#ffffff', r=.1):
    l = bpy.data.lights.new('p', 'POINT'); l.shadow_soft_size = r; l.energy = power; l.color = hexc(col)
    o = bpy.data.objects.new('p', l); o.location = loc; bpy.context.collection.objects.link(o); return o
def camera(loc, target, lens=70, focus=None, fstop=2.0):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; o = bpy.data.objects.new('c', c); o.location = loc; bpy.context.collection.objects.link(o); aim(o, target)
    bpy.context.scene.camera = o
    if focus: c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus)-Vector(loc)).length; c.dof.aperture_fstop = fstop
    return o
def render(path, w=1080, h=1920, spp=64, pct=100, border=None, look='AgX - Medium High Contrast', exposure=0, transparent=False):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = pct
    c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 6; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 4
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = look
    except Exception as e: print(e)
    s.view_settings.exposure = exposure; r.film_transparent = transparent; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    r.use_border = bool(border); r.use_crop_to_border = bool(border)
    if border: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = border
    r.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); print('rendered', path, round(time.time()-t, 1), 's', flush=True)

# ---------------- anime mode ----------------
ANIME=[False]
_hm=hairmat
def hairmat(name,rough=.45,attr=True,color='#222222',strength=.3):
    if not ANIME[0]: return _hm(name,rough,attr,color,strength)
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(d.outputs[0],o.inputs[0]); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='Col'; nt.links.new(a.outputs[0],d.inputs[0]); return m
def render_passes(path,w=1080,h=1920,spp=24,pct=100,border=None):
    s=bpy.context.scene; v=bpy.context.view_layer
    v.use_pass_diffuse_color=v.use_pass_diffuse_direct=v.use_pass_diffuse_indirect=v.use_pass_normal=v.use_pass_z=v.use_pass_emit=v.use_pass_object_index=v.use_pass_glossy_direct=True
    for i,o in enumerate(o for o in bpy.data.objects if o.type in('MESH','CURVES')): o.pass_index=(i+1)+(500 if o.type=='CURVES' else 0)
    bpy.data.cameras[0].dof.use_dof=False
    r=s.render; r.engine='CYCLES'; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=pct; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=False; c.use_denoising=False; c.max_bounces=3
    r.use_border=bool(border); r.use_crop_to_border=bool(border)
    if border: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=border
    r.image_settings.media_type='MULTI_LAYER_IMAGE' if hasattr(r.image_settings,'media_type') else None; r.image_settings.file_format='OPEN_EXR_MULTILAYER'; r.image_settings.color_depth='32'
    r.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); print('rendered',path,round(time.time()-t,1),'s',flush=True)
