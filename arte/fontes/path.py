import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy

W, H, S, OUT = args()
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = -1.25
world_sky(sc, 7, 24, strength=.6, air=1.1, dust=1.8)
sun('Sun', 7, 24, 3.2, (1, .72, .48), angle=1.5)
# estrada de terra serpenteando até o horizonte, com cerca de madeira e névoa da manhã
def cx(y): return 1.8 * math.sin(y / 18) - .6
def hz(x, y):
    base = .5 * fbm(x, y, 1 / 14) + 1.2 * math.sin(x / 15) * min(1, y / 40)
    d = abs(x - cx(y)); rut = -.08 * math.exp(-(d / 1.1) ** 2)
    return base + rut
# solo com mistura terra/grama pela distância até a estrada
gm, gnt = mat('ground'); n = gnt.nodes; L = gnt.links; b = n['Principled BSDF']
b.inputs['Roughness'].default_value = .92
ground = heightfield('ground', hz, (-40, 40), (-6, 160), n=200, m=gm)
# atributo de cor por vértice: perto da estrada = terra
me = ground.data; col = me.color_attributes.new('road', 'FLOAT_COLOR', 'POINT')
for i, v in enumerate(me.vertices):
    d = abs(v.co.x - cx(v.co.y)); w = math.exp(-(d / 1.0) ** 4); col.data[i].color = (w, w, w, 1)
attr = n.new('ShaderNodeAttribute'); attr.attribute_name = 'road'
tc = n.new('ShaderNodeTexCoord'); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 3; no.inputs['Detail'].default_value = 10
L.new(tc.outputs['Object'], no.inputs[0])
soil = n.new('ShaderNodeValToRGB'); soil.color_ramp.elements[0].color = (.09, .065, .045, 1); soil.color_ramp.elements[1].color = (.2, .15, .1, 1); L.new(no.outputs['Fac'], soil.inputs[0])
mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = (.03, .04, .012, 1)
L.new(attr.outputs['Fac'], mix.inputs['Factor']); L.new(soil.outputs[0], mix.inputs['B']); L.new(mix.outputs['Result'], b.inputs['Base Color'])
bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; L.new(no.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
# grama só fora da estrada: grupo de vértices como densidade
vg = ground.vertex_groups.new(name='grass')
for i, v in enumerate(me.vertices):
    d = abs(v.co.x - cx(v.co.y)); vg.add([i], 1 - math.exp(-(d / 1.3) ** 4), 'REPLACE')
ps = grass(ground, count=140000, length=.38, color=(.11, .1, .03), seed=4)
ps.vertex_group_density = 'grass'
# cerca de madeira acompanhando a estrada
wood = wood_mat('wood', base=(.08, .06, .045), dark=(.03, .022, .016))
for k in range(26):
    y = 2 + k * 3.2; x = cx(y) + 1.9; z = hz(x, y)
    p = box('post%d' % k, (.1, .1, 1.1), (x, y, z + .45), wood, bevel=.012); p.rotation_euler = (random.uniform(-.05, .05), random.uniform(-.05, .05), random.uniform(-.2, .2))
    if k < 25:
        y2 = y + 3.2; x2 = cx(y2) + 1.9; z2 = hz(x2, y2)
        for hh in (.55, .9):
            a = Vector((x, y, z + hh)); c = Vector((x2, y2, z2 + hh)); d = c - a
            r = box('rail', (.05, d.length, .04), tuple((a + c) / 2), wood, bevel=.006); r.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
fog(.0022, (300, 300, 30), (0, 120, 10), aniso=.75)
birds(4, (2, 50, 12), (6, 6, 3), size=.55, seed=41)
camera((cx(-3) - .2, -3, 1.6), (cx(40) + .5, 40, 4.6), lens=32, dof=12, fstop=4)
finish(sc, OUT)
