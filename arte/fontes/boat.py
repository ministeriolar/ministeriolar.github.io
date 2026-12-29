import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy

W, H, S, OUT = int(sys.argv[-4]), int(sys.argv[-3]), int(sys.argv[-2]), sys.argv[-1]
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = -1.0
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
world_sky(sc, 1.6, -9, strength=.55, haze=0.0, air=1.3, dust=2.2)
sun('Sun', 1.6, -9, 2.6, (1, .58, .32), angle=1.2)

# mar: plano grande com reflexo (vidro/espelho rugoso) e ondas por textura de ruído (mapa de normais)
sea = plane('sea', 400, (0, 120, 0))
m, nt = mat('sea'); n = nt.nodes; L = nt.links; b = n['Principled BSDF']
b.inputs['Base Color'].default_value = (.005, .012, .02, 1); b.inputs['Metallic'].default_value = 0; b.inputs['Roughness'].default_value = .07
try: b.inputs['IOR'].default_value = 1.33
except Exception: pass
tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.6, 5, 1)
wv = n.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 1.6; wv.inputs['Detail'].default_value = 10; wv.inputs['Roughness'].default_value = .55
bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .14; bp.inputs['Distance'].default_value = .05
L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], wv.inputs[0]); L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
sea.data.materials.append(m)

# barco: casco extrudado (loft de secções) com madeira (cor, rugosidade e relevo procedurais)
wood = wood_mat('wood', base=(.075, .05, .035), dark=(.025, .018, .013))
def hull(cx, cy, length=2.6, beam=.9, depth=.38):
    secs = 14; verts = []; faces = []
    prof = [(-1, 1), (-.92, .35), (-.55, 0), (0, -.08), (.55, 0), (.92, .35), (1, 1)]
    for i in range(secs + 1):
        t = i / secs; y = (t - .5) * length
        w = beam * .5 * math.sin(math.pi * (.05 + .9 * t)) ** .6
        lift = .12 * ((2 * t - 1) ** 4)
        for px, pz in prof:
            verts.append((px * w, y, depth * pz + lift - .02))
    k = len(prof)
    for i in range(secs):
        for j in range(k - 1):
            a = i * k + j; faces.append((a, a + 1, a + k + 1, a + k))
    o = add_mesh_obj('hull', verts, faces, wood); o.location = (cx, cy, 0)
    so = o.modifiers.new('sol', 'SOLIDIFY'); so.thickness = .045
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    for pg in o.data.polygons: pg.use_smooth = True
    return o
bx, by = .55, 6.6
h = hull(bx, by); h.rotation_euler = (0, 0, math.radians(-62))
box('seat', (.85, .22, .04), (bx, by, .2), wood, bevel=.01).rotation_euler = (0, 0, math.radians(-62))
for k,(dx,dy) in enumerate(((.55,.25),(-.5,-.35))):
    oar = box('oar%d'%k, (1.6, .035, .03), (bx+dx, by+dy, .18), wood, bevel=.008); oar.rotation_euler=(0, math.radians(8), math.radians(-62+ (25 if k==0 else -20)))

# gaivotas ao longe, com desfoque de movimento
birds(5, (-2.2, 16, 4.6), (3.5, 4, 1.4), size=.34, seed=5)
ridge('r1', 420, 14, seed=2, color=(.16, .09, .07), rough=1)
ridge('r2', 300, 7, seed=9)
camera((0, 0, 1.1), (0, 40, 3.4), lens=30, dof=6.4, fstop=5.6)
sc.render.use_compositing = False
sc.render.filepath = OUT; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '16'
bpy.ops.render.render(write_still=True)
