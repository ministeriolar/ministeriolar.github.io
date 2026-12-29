import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy

W, H, S, OUT = args()
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = -.9
world_sky(sc, 1.2, 10, strength=.6, air=1.6, dust=1.4)
sun('Sun', 1.2, 10, 2.4, (1, .6, .4), angle=1.0)
# lago espelhado ao amanhecer, com píer de tábuas (extrusão, madeira) avançando na água
lake = plane('lake', 600, (0, 200, 0)); m, nt = mat('lake'); n = nt.nodes; L = nt.links; b = n['Principled BSDF']
b.inputs['Base Color'].default_value = (.004, .008, .012, 1); b.inputs['Roughness'].default_value = .015
tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.4, 3, 1)
no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.5; no.inputs['Detail'].default_value = 8
bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .04
L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], no.inputs[0]); L.new(no.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
lake.data.materials.append(m)
wood = wood_mat('wood', base=(.09, .065, .045), dark=(.03, .022, .016))
random.seed(3)
for k in range(46):
    y = 1 + k * .2
    pl = box('plank%d' % k, (1.6, .18, .05), (0, y, .55 + random.uniform(-.006, .006)), wood, bevel=.008)
    pl.rotation_euler = (0, random.uniform(-.01, .01), random.uniform(-.012, .012))
for k in range(8):
    y = 1.2 + k * 1.2
    for x in (-.74, .74):
        cyl('pile', .07, 1.8, (x, y, -.3), wood)
for x in (-.82, .82):
    box('beam', (.08, 9.4, .14), (x, 5.6, .46), wood, bevel=.01)
ridge('r1', 500, 30, seed=7, color=(.1, .06, .06), rough=1)
ridge('r2', 340, 14, seed=12, color=(.03, .025, .03), rough=1)
fog(.0016, (900, 900, 40), (0, 300, 15), aniso=.6)
birds(4, (3, 60, 12), (8, 6, 3), size=.6, seed=61)
camera((0, -1.2, 1.55), (0, 30, 4.2), lens=30, dof=6, fstop=5.6)
finish(sc, OUT)
