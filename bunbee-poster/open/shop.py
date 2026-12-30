"""python shop.py OUTDIR WIDTH SAMPLES [four] [lit|dark ...]  -- needs the bpy wheel"""
import bpy, math, os, random, sys
from mathutils import Vector
OUT, WID, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); FOUR = 'four' in sys.argv; MODES = [m for m in sys.argv[4:] if m != 'four'] or ['lit', 'dark']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; rnd = random.Random(4)
def lin(h): return tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 if int(h[i:i+2], 16) > 10 else 0 for i in (1, 3, 5))+(1,)
def mat(name, col, rough=.5, metal=0, noise=0, scale=6, bump=0, emit=0, trans=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; c = lin(col)
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = trans; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    if noise or bump:
        g = t.nodes.new('ShaderNodeNewGeometry'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .45)
        n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .62
        t.links.new(g.outputs['Position'], mp.inputs[0]); t.links.new(mp.outputs[0], n.inputs['Vector'])
        r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .7
        r.color_ramp.elements[0].color = tuple(x*(1-noise) for x in c[:3])+(1,); r.color_ramp.elements[1].color = tuple(min(1, x*(1+noise*.5)) for x in c[:3])+(1,)
        t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Base Color'])
        if bump:
            n2 = t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = scale*5; n2.inputs['Detail'].default_value = 8
            t.links.new(mp.outputs[0], n2.inputs['Vector']); bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02
            t.links.new(n2.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
wall = mat('wall', '#f6e3dc', .9, noise=.2, scale=2.2, bump=.55)
back = mat('back', '#eeb1b9', .9, noise=.22, scale=2, bump=.45)
floor = mat('floor', '#cdbdb6', .3, noise=.25, scale=1.6, bump=.06)
pink = mat('pink', '#f08aa8', .38, coat=.4); lpink = mat('lpink', '#f8b9c8', .5); cream = mat('cream', '#fbf0e4', .35, coat=.3)
white = mat('white', '#f4efe9', .4); wood = mat('wood', '#b98050', .5, noise=.35, scale=14); soil = mat('soil', '#d8cfc4', .9)
dark = mat('dark', '#3a2a24', .4); grey = mat('grey', '#5c5558', .4); screen = mat('screen', '#cfe6ea', .2, emit=.35); steel = mat('steel', '#c9b8a8', .25, 1)
yellow = mat('yellow', '#ffcf3a', .4); green = mat('btn', '#7ac96a', .4); red = mat('red', '#ef5b6b', .4); tea = mat('tea', '#c99a6b', .15, coat=1); pearl = mat('pearl', '#2c1a14', .2)
stem = mat('stem', '#7f9a4c', .5, noise=.3, scale=10)
leaf = mat('leaf', '#4f8a35', .38, noise=.35, scale=7); leaf.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .15
led = mat('led', '#ffd6a6', emit=1); bulb = mat('bulb', '#ffe0b4', emit=1); phonescr = mat('phonescr', '#ffd9e2', .2, emit=.6)
_t = phonescr.node_tree; _i = _t.nodes.new('ShaderNodeTexImage'); _i.image = bpy.data.images.load(os.path.abspath(os.path.join(os.path.dirname(__file__), 'assets/phone.png')))
for k in ('Base Color', 'Emission Color'): _t.links.new(_i.outputs[0], _t.nodes['Principled BSDF'].inputs[k])
def add(o, m, smooth=False, bevel=0):
    o.data.materials.append(m)
    if bevel: q = o.modifiers.new('b', 'BEVEL'); q.width = bevel; q.segments = 4; q.limit_method = 'ANGLE'
    if smooth or bevel: [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    return o
def box(x0, x1, y0, y1, z0, z1, m, bevel=0, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)); o = bpy.context.object; o.scale = (x1-x0, y1-y0, z1-z0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if rot: o.rotation_euler = rot
    o = add(o, m, bevel=bevel)
    if bevel: o.modifiers.new('w', 'WEIGHTED_NORMAL')
    return o
def lathe(x, y, prof, m, seg=64):
    v = [(x+r*math.cos(a), y+r*math.sin(a), z) for r, z in prof for a in [2*math.pi*i/seg for i in range(seg)]]; n = len(prof)
    f = [(j*seg+i, j*seg+(i+1) % seg, (j+1)*seg+(i+1) % seg, (j+1)*seg+i) for j in range(n-1) for i in range(seg)]
    me = bpy.data.meshes.new('l'); me.from_pydata(v, [], f); o = bpy.data.objects.new('l', me); sc.collection.objects.link(o); add(o, m, True)
    o.modifiers.new('e', 'EDGE_SPLIT').split_angle = .7; return o
def tube(pts, rad, m):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 6; c.use_fill_caps = True
    s = c.splines.new('POLY' if len(pts) < 3 else 'NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u = True
    if len(pts) > 2: s.order_u = 3
    for p, q, r in zip(s.points, pts, rad if hasattr(rad, '__len__') else [rad]*len(pts)): p.co = (*q, 1); p.radius = r
    o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); c.materials.append(m); return o
# --- room
box(-4, .12, 0, .3, 0, 3.7, wall); box(.12, .5, -.28, .3, 0, 3.7, wall, .008); box(.5, 4, 1.15, 1.4, 0, 3.7, back)
box(-4, 4, -8, 1.4, -.1, 0, floor); box(-4, 4, -1.2, 1.4, 3.7, 3.8, wall)
box(-4, .11, -.02, 0, 0, .1, wall, .004)
# --- counter with a fluted front
CY = .1; box(.5, 2.4, CY, CY+.55, 0, 1.0, pink)
for i in range(30): lathe(.53+i*.058, CY, [(.029, .1), (.029, .985)], pink, 24)
box(.5, 2.4, CY-.08, CY+.6, 1.0, 1.055, cream, .012); box(.5, 2.4, CY-.03, CY+.0, 0, .085, cream)
ledm = [box(.5, 2.4, CY-.045, CY-.035, .085, .098, led)]
# shelves
for z in (1.72, 2.22):
    box(.62, 2.2, .9, 1.15, z, z+.035, wood, .004); ledm.append(box(.64, 2.2, 1.1, 1.13, z-.012, z-.001, led))
def bag(x, z, w, h, m): box(x-w/2, x+w/2, .95, 1.07, z, z+h, m, .006)
bag(.76, 1.755, .16, .2, lpink); bag(.95, 1.755, .13, .27, cream); bag(1.1, 1.755, .12, .15, yellow)
lathe(.78, 1.02, [(0, 2.255), (.05, 2.255), (.065, 2.36), (.055, 2.36), (.05, 2.34), (0, 2.34)], white)
for i in range(16):
    a = i*2.4; r = .05+.05*rnd.random(); tube([(.78, 1.02, 2.33), (.78+r*.6*math.cos(a), 1.02+r*.6*math.sin(a), 2.42), (.78+r*1.5*math.cos(a), 1.02+r*1.5*math.sin(a), 2.42+.07*rnd.random())], [.004, .009, .002], leaf)
for i, m in enumerate((pink, cream, lpink)): box(.93, 1.15-.02*i, .96, 1.1, 2.255+i*.035, 2.288+i*.035, m, .004)
# --- payment terminal on the counter
def terminal(x, y, z, s, yaw, tilt=38, slip=None, lcd=None):
    e = bpy.data.objects.new('t', None); sc.collection.objects.link(e); n0 = set(sc.objects)
    box(-.5, .5, -.95, .95, 0, .32, pink, .12); box(-.4, .4, .2, .72, .3, .335, dark, .03); box(-.36, .36, .24, .68, .32, .345, screen, .02)
    for r in range(4):
        for c in range(3):
            m = grey if r < 3 else (red, yellow, green)[c]; box(-.36+c*.26, -.16+c*.26, -.12-r*.19, -.0-r*.19, .3, .36, m, .03)
    # receipt curling out of the top
    v = []; N = 14
    for i in range(N+1):
        u = i/N
        if slip: v += [(sx, .78+.93*u, .2+.05*u-.22*u**3) for sx in (-.33, .33)]; continue
        v += [(-.33, .82+.28*math.sin(u*1.5)-.02, .25+.95*u), (.33, .82+.28*math.sin(u*1.5)-.02, .25+.95*u)]
    me = bpy.data.meshes.new('p'); me.from_pydata(v, [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(N)]); o = bpy.data.objects.new('p', me); sc.collection.objects.link(o); add(o, slip or white, True)
    if lcd: bpy.ops.mesh.primitive_plane_add(size=1, location=(0, .46, .348)); bpy.context.object.scale = (.7, .42, 1); add(bpy.context.object, lcd)
    uv = me.uv_layers.new()
    for l in me.loops: k = l.vertex_index; uv.data[l.index].uv = (k % 2, k//2/N)
    for o in set(sc.objects)-n0: o.parent = e
    e.location = (x, y, z); e.scale = (s,)*3; e.rotation_euler = (math.radians(tilt), 0, yaw)
if not FOUR: terminal(.86, .2, 1.155, .165, math.radians(-14))
if not FOUR: box(.72, 1.0, .14, .36, 1.055, 1.075, cream, .006)
# --- table, phone on a stand, boba
if not FOUR:
    TX, TY = -.5, -.95
    lathe(TX, TY, [(0, .715), (.33, .715), (.345, .725), (.345, .738), (.33, .75), (0, .75)], cream, 96)
    for a in (.6, 2.17, 3.74, 5.31): tube([(TX+.12*math.cos(a), TY+.12*math.sin(a), .72), (TX+.27*math.cos(a), TY+.27*math.sin(a), 0)], .016, wood)
    box(TX-.17, TX-.03, TY-.03, TY-.018, .77, 1.03, dark, .005, (math.radians(-12), 0, math.radians(12)))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(TX-.1+.0019, TY-.024-.0095, .902)); o = bpy.context.object; o.scale = (.126, .244, 1); o.rotation_euler = (math.radians(78), 0, math.radians(12)); add(o, phonescr)
    box(TX-.15, TX-.05, TY-.06, TY+.05, .75, .775, lpink, .006, (0, 0, math.radians(12)))
    bx, by = TX+.13, TY-.07
    lathe(bx, by, [(0, .755), (.034, .755), (.046, .885), (0, .885)], tea); lathe(bx, by, [(.0465, .885), (.049, .9), (.05, .905), (.04, .912), (0, .912)], white)
    for i in range(26):
        a = rnd.random()*6.28; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0075, location=(bx+.0345*math.cos(a), by+.0345*math.sin(a), .764+rnd.random()*.028), segments=12, ring_count=8); add(bpy.context.object, pearl, True)
    tube([(bx, by, .8), (bx+.012, by, 1.0)], .006, pink)
    # stools with pink cushions
    for x, y in ((-1.0, -.42), (-.12, -1.42)):
        lathe(x, y, [(0, .4), (.18, .4), (.2, .415), (.205, .445), (.19, .475), (.15, .487), (0, .49)], pink, 72); lathe(x, y, [(0, .385), (.17, .385), (.17, .4), (0, .4)], wood)
        for a in (.5, 2.07, 3.64, 5.21): tube([(x+.11*math.cos(a), y+.11*math.sin(a), .39), (x+.2*math.cos(a), y+.2*math.sin(a), 0)], .013, wood)
else:
    # front counter with one product for each business
    def pic(name, x, y, z, w, h, lean=0, yaw=0):
        m = mat(name, '#ffffff', .45); t = m.node_tree; b = t.nodes['Principled BSDF']; i = t.nodes.new('ShaderNodeTexImage')
        i.image = bpy.data.images.load(os.path.abspath(os.path.join(os.path.dirname(__file__), f'assets/{name}.png')))
        t.links.new(i.outputs[0], b.inputs['Base Color']); t.links.new(i.outputs[0], b.inputs['Emission Color']); t.links.new(i.outputs[1], b.inputs['Alpha']); pics.append(m)
        if not w: return m
        l = math.radians(lean); bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y+h/2*math.sin(l), z+h/2*math.cos(l))); o = bpy.context.object
        o.scale = (w, h, 1); o.rotation_euler = (math.pi/2-l, 0, yaw); add(o, m); return o
    pics = []; FY, FZ = -2.55, .8
    box(-1.2, 1.6, FY, FY+.62, FZ-.05, FZ, wood, .012); box(-1.2, 1.6, FY+.05, FY+.6, 0, FZ-.05, cream)
    for i in range(48): lathe(-1.1+i*.055, FY+.05, [(.0275, 0), (.0275, FZ-.052)], cream, 24)
    ledm.append(box(-1.2, 1.6, FY+.012, FY+.02, FZ-.062, FZ-.052, led))
    X4 = lambda px: .17+(px-540)/810
    pic('camera', X4(168), -2.24, FZ-.002, .315, .2606)
    pic('pan', X4(428), -2.23, FZ+.012, .275, .27, 14); box(X4(428)-.07, X4(428)+.07, -2.27, -2.17, FZ, FZ+.022, wood, .006)
    terminal(X4(630), -2.25, FZ+.118, .122, math.radians(-7), 74, pic('receipt', 0, 0, 0, 0, 0), pic('lcd', 0, 0, 0, 0, 0)); box(X4(630)-.07, X4(630)+.07, -2.31, -2.15, FZ, FZ+.012, lpink, .005)
    pic('calc-full', X4(818), -2.24, FZ-.001, .225, .2612, 12)

# --- banana plant
PX, PY = -.1, -.5
lathe(PX, PY, [(0, 0), (.17, 0), (.185, .02), (.215, .42), (.21, .435), (.195, .43), (.19, .38), (0, .38)], white, 96)
for i in range(170):
    a, r = rnd.random()*6.28, .18*math.sqrt(rnd.random()); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.011+.009*rnd.random(), location=(PX+r*math.cos(a), PY+r*math.sin(a), .385)); o = bpy.context.object; o.scale.z = .6; add(o, soil, True)
tube([(PX, PY, .36), (PX+.01, PY, .7), (PX-.005, PY, 1.02)], [.048, .036, .022], stem)
def leafm(z, az, L, up, W, droop):
    d = Vector((math.cos(az), math.sin(az), 0)); s = Vector((-math.sin(az), math.cos(az), 0)); p = Vector((PX, PY, z)); path = []; N = 40; ang = up
    for i in range(N+1): path.append((p.copy(), ang)); p += (d*math.cos(ang)+Vector((0, 0, math.sin(ang))))*L/N; ang -= droop/N*(.4+1.6*i/N)
    tube([tuple(q[0]) for q in path[::4]], [.013-.0011*i for i in range(11)], stem)
    v, f = [], []; cuts = {rnd.randrange(16, 37) for _ in range(5)}; st = 9
    for side in (-1, 1):
        for i in range(st, N):
            def row(j, k):
                u = (j-st)/(N-st); w = W*1.5*math.sin(math.pi*min(1, u*.93+.07))**.62*(1-.25*u)
                q, an = path[j]; nrm = d*-math.sin(an)+Vector((0, 0, math.cos(an))); wav = .005*math.sin(j*1.1+side)*k
                return q+s*side*w*k*.96+nrm*(.10*k*w*4*(1-k*.75)*.5+wav-.10*k*k*w)
            gap = .012 if i in cuts else 0; b0 = len(v); ks = [0, .25, .5, .75, 1]
            for k in ks: v.append(row(i, k)+ (path[i+1][0]-path[i][0])*gap*40*k*.5); v.append(row(i+1, k))
            for q in range(4): a = b0+2*q; f.append((a, a+1, a+3, a+2) if side > 0 else (a, a+2, a+3, a+1))
    me = bpy.data.meshes.new('leaf'); me.from_pydata(v, [], f); o = bpy.data.objects.new('leaf', me); sc.collection.objects.link(o); add(o, leaf, True)
    w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .0004
for z, az, L, up, W, dr in ((.98, 2.75, .95, 1.2, .1, 1.5), (1.0, .25, .8, 1.15, .1, 1.7), (.95, 3.6, .8, .85, .1, 1.5), (.96, 5.4, .75, .9, .1, 1.7), (1.02, 1.7, .9, 1.42, .1, .8), (.86, 4.4, .72, .75, .095, 1.6), (.84, 2.95, .72, .55, .09, 1.4), (.8, 6.1, .55, .6, .085, 1.5), (1.02, 4.0, .85, 1.35, .1, 1.1)): leafm(z, az, L, up, W, dr)
# pendant lamp
tube([(-.56, -.75, 3.7), (-.56, -.75, 2.72)], .005, dark)
lathe(-.56, -.75, [(.02, 2.73), (.03, 2.72), (.035, 2.68), (.1, 2.63), (.16, 2.52), (.165, 2.5), (.158, 2.5), (.09, 2.62), (0, 2.66)], pink, 72)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.055, location=(-.56, -.75, 2.545), segments=32, ring_count=16); add(bpy.context.object, bulb, True)
# --- light
def light(kind, loc, rot, e, col, **k):
    l = bpy.data.lights.new('L', kind); l.energy = e; l.color = lin(col)[:3]; [setattr(l, a, b) for a, b in k.items()]
    o = bpy.data.objects.new('L', l); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o); return l
dirv = Vector((.72, 1.25, -.72)); sun = light('SUN', (0, 0, 5), dirv.to_track_quat('-Z', 'Y').to_euler(), 5, '#ffe6c8', angle=.012)
# window frame far off camera-left casts paned light on the plaster
o0 = Vector((-.75, 0, 1.75))-dirv*2.6
fr = [(-3, -.75, -3, 3), (.72, 3, -3, 3), (-3, 3, -3, -.95), (-3, 3, 1.05, 3), (-.03, .03, -3, 3), (-3, 3, .02, .08)]
for a, b, c, d in fr: box(o0.x+a, o0.x+b, o0.y, o0.y+.03, o0.z+c, o0.z+d, white).visible_camera = False
fill = light('AREA', (-1.5, -5.5, 3), (math.radians(65), 0, math.radians(-12)), 60, '#fff1e2', size=3)
key = light('POINT', (-.56, -.75, 2.42), (0, 0, 0), 14, '#ffe0bd', shadow_soft_size=.06); warm = light('AREA', (1.0, .7, 2.9), (0, 0, 0), 9, '#ffe0c4', size=.6)
front = light('AREA', (.1, -3.6, 2.5), (math.radians(42), 0, 0), 0, '#fff4ea', size=1.2)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (.17, -5.6, 1.5); co.rotation_euler = (math.radians(90.5), 0, math.radians(0)); cam.sensor_fit = 'VERTICAL'; cam.angle_y = math.radians(39.5); cam.dof.use_dof = True; cam.dof.focus_distance = 3.33 if FOUR else 5.0; cam.dof.aperture_fstop = 2 if FOUR else 3.2
r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 7; c.sample_clamp_indirect = 6
r.resolution_x = WID; r.resolution_y = WID*16//9; r.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
E = lambda m, s: setattr(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', s)
for md in MODES:
    on = md == 'lit'
    bg.inputs[0].default_value = lin('#fff3ee' if on else '#8f9bd0'); bg.inputs[1].default_value = .55 if on else .34
    sun.energy = 4.6 if on else 0; fill.energy = 95 if on else 22; fill.color = lin('#fff6f0' if on else '#8b9be0')[:3]; key.energy = 14 if on else 0; warm.energy = 14 if on else 0
    if FOUR: front.energy = 16 if on else 1.2; [E(m, .22 if on else .02) for m in pics]
    E(led, 14 if on else 0); E(bulb, 12 if on else 0); E(screen, .5 if on else .0); E(phonescr, .7 if on else .35)
    r.filepath = f'{OUT}/shop{"4" if FOUR else ""}-{md}.png'; bpy.ops.render.render(write_still=True)
