import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy

W, H, S, OUT = args()
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = -1.0
world_sky(sc, 2.4, -12, strength=.6, air=1.4, dust=2.0)
sun('Sun', 2.4, -12, 3.0, (1, .62, .4), angle=1.0)
# areia com ondulações e pegadas afundadas (relevo real na malha) seguindo até o mar
random.seed(5)
steps = []
for k in range(26):
    y = .6 + k * .62; x = .35 * math.sin(y / 5) + (.12 if k % 2 else -.12)
    steps.append((x, y, (k % 2)))
def foot(px, py, x, y, right):
    dx, dy = x - px, y - py
    v = math.exp(-((dx / .05) ** 2 + ((dy - .04) / .09) ** 2)) + .8 * math.exp(-((dx / .045) ** 2 + ((dy + .1) / .05) ** 2))
    return -.045 * v
def hz(x, y):
    h = .005 * math.sin(x * 9 + y * 2.5 + 2 * fbm(x, y, .5)) + .05 * fbm(x, y, .15) - .05 * max(0, y - 12.5)
    for (sx, sy, r) in steps:
        if abs(x - sx) < .2 and abs(y - sy) < .25: h += foot(0, 0, x - sx, y - sy, r)
    return h
sand, snt = mat('sand'); n = snt.nodes; L = snt.links; b = n['Principled BSDF']
tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
wet = n.new('ShaderNodeMapRange'); wet.inputs['From Min'].default_value = 11; wet.inputs['From Max'].default_value = 13.8; L.new(sep.outputs['Y'], wet.inputs[0])
cmix = n.new('ShaderNodeMix'); cmix.data_type = 'RGBA'; cmix.inputs['A'].default_value = (.32, .24, .16, 1); cmix.inputs['B'].default_value = (.09, .07, .05, 1)
L.new(wet.outputs[0], cmix.inputs['Factor']); L.new(cmix.outputs['Result'], b.inputs['Base Color'])
rmix = n.new('ShaderNodeMapRange'); rmix.inputs['To Min'].default_value = .85; rmix.inputs['To Max'].default_value = .06; L.new(sep.outputs['Y'], rmix.inputs[0])
rmix.inputs['From Min'].default_value = 11; rmix.inputs['From Max'].default_value = 13.8; L.new(rmix.outputs[0], b.inputs['Roughness'])
gr = n.new('ShaderNodeTexNoise'); gr.inputs['Scale'].default_value = 600; bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25
L.new(tc.outputs['Object'], gr.inputs[0]); L.new(gr.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
heightfield('sand', hz, (-6, 6), (-2, 20), n=420, m=sand)
far = heightfield('sandfar', lambda x, y: .05 * fbm(x, y, .15) - .05 * max(0, y - 12.5), (-80, 80), (-2, 20), n=60, m=sand)
far.location.z = -.02
# mar: espelho com ondas suaves e linha de espuma
sea = plane('sea', 600, (0, 315, -.06)); m, nt = mat('sea'); nn = nt.nodes; LL = nt.links; bb = nn['Principled BSDF']
bb.inputs['Base Color'].default_value = (.006, .012, .016, 1); bb.inputs['Roughness'].default_value = .12
t2 = nn.new('ShaderNodeTexCoord'); mp = nn.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.3, 2.5, 1)
wv = nn.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 3; wv.inputs['Detail'].default_value = 10
b2 = nn.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .35
LL.new(t2.outputs['Object'], mp.inputs[0]); LL.new(mp.outputs[0], wv.inputs[0]); LL.new(wv.outputs['Fac'], b2.inputs['Height']); LL.new(b2.outputs[0], bb.inputs['Normal'])
sea.data.materials.append(m)
foam = simple_mat('foam', (.8, .78, .72), rough=.6)
def foam_line(bm):
    nx = 300
    for i in range(nx):
        x0 = -40 + 80 * i / nx; x1 = -40 + 80 * (i + 1) / nx
        y0 = 14.1 + .3 * fbm(x0, 0, .3); y1 = 14.1 + .3 * fbm(x1, 0, .3); w0 = .05 + .06 * max(0, fbm(x0, 3, 1.3)); w1 = .05 + .06 * max(0, fbm(x1, 3, 1.3))
        vs = [bm.verts.new((x0, y0, -.035)), bm.verts.new((x1, y1, -.035)), bm.verts.new((x1, y1 + w1, -.035)), bm.verts.new((x0, y0 + w0, -.035))]
        bm.faces.new(vs)
bm_obj('foam', foam_line, m=foam)
birds(5, (-3, 40, 9), (6, 6, 2.5), size=.5, seed=71)
fog(.0012, (900, 900, 40), (0, 300, 15), aniso=.6)
camera((.15, -1.4, 2.6), (-.3, 16, 2.2), lens=32, dof=5, fstop=4)
finish(sc, OUT)
