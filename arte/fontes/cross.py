import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy
from mathutils import noise

W, H, S, OUT = int(sys.argv[-4]), int(sys.argv[-3]), int(sys.argv[-2]), sys.argv[-1]
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = -.9
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
world_sky(sc, 4.0, 13, strength=.6, air=1.4, dust=3.0)
sun('Sun', 4.0, 13, 3.0, (1, .6, .35), angle=1.0)

# colina: malha deslocada por ruído (relevo)
N = 160; SZ = 120
def hz(x, y):
    d = math.sqrt(x * x + (y - 14) ** 2)
    hill = 3.4 * math.exp(-(d / 13) ** 2)
    return hill + .35 * noise.fractal(Vector((x / 9, y / 9, 0)), .6, 2, 5) - .02 * max(0, y - 14)
def build_ground(bm):
    vs = []
    for j in range(N + 1):
        for i in range(N + 1):
            x = (i / N - .5) * SZ; y = (j / N) * SZ - 10
            vs.append(bm.verts.new((x, y, hz(x, y))))
    for j in range(N):
        for i in range(N):
            a = j * (N + 1) + i
            bm.faces.new((vs[a], vs[a + 1], vs[a + N + 2], vs[a + N + 1]))
gm, gnt = mat('grass'); n = gnt.nodes; L = gnt.links; b = n['Principled BSDF']
tc = n.new('ShaderNodeTexCoord'); no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .4; no.inputs['Detail'].default_value = 6
rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (.025, .03, .008, 1); rp.color_ramp.elements[1].color = (.09, .075, .02, 1)
L.new(tc.outputs['Object'], no.inputs[0]); L.new(no.outputs['Fac'], rp.inputs[0]); L.new(rp.outputs[0], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = .85
ground = bm_obj('ground', build_ground, m=gm)
for pg in ground.data.polygons: pg.use_smooth = True

# grama: sistema de partículas de cabelo (fios reais)
ps = ground.modifiers.new('grass', 'PARTICLE_SYSTEM').particle_system
st = ps.settings; st.type = 'HAIR'; st.count = 70000; st.hair_length = .3
st.use_advanced_hair = True; st.brownian_factor = .03; st.factor_random = .35
st.child_type = 'INTERPOLATED'; st.child_percent = 18; st.rendered_child_count = 18; st.child_radius = .12; st.child_length = .8
st.root_radius = .06 if hasattr(st, 'root_radius') else 1
try:
    st.radius_scale = .006; st.root_radius = 1; st.tip_radius = 0
except Exception: pass
hm, hnt = mat('hair'); hb = hnt.nodes['Principled BSDF']
hb.inputs['Base Color'].default_value = (.12, .09, .025, 1); hb.inputs['Roughness'].default_value = .6
try: hb.inputs['Subsurface Weight'].default_value = .3
except Exception: pass
ground.data.materials.append(hm); st.material = 2

# cruz de madeira: vigas extrudadas com bisel, madeira com relevo e rugosidade procedurais
wood = wood_mat('wood', base=(.06, .04, .028), dark=(.02, .014, .01))
cz = hz(0, 14)
v = box('cross_v', (.22, .2, 4.4), (0, 14, cz + 2.1), wood, bevel=.02)
h = box('cross_h', (2.2, .2, .22), (0, 13.88, cz + 3.15), wood, bevel=.02)
for o in (v, h): o.rotation_euler = (0, math.radians(1.5), math.radians(4))



birds(6, (-6, 34, 12), (6, 6, 3), size=.55, seed=11)
# poeira/pólen iluminados pelo sol
dust_particles(160, ((-2.5, 8, cz - .2), (2.5, 13, cz + 2.5)), seed=3, emit=1.5)

fog = box('fog', (500, 500, 120), (0, 100, 50))
fm, fnt = mat('fog'); fnt.nodes.remove(fnt.nodes['Principled BSDF'])
vol = fnt.nodes.new('ShaderNodeVolumePrincipled'); vol.inputs['Density'].default_value = .0012; vol.inputs['Anisotropy'].default_value = .7
fnt.links.new(vol.outputs[0], fnt.nodes['Material Output'].inputs['Volume']); fog.data.materials.append(fm)
camera((1.2, -6, 1.15), (-1.9, 14, cz + 5.6), lens=38, dof=20, fstop=2.2)
sc.render.filepath = OUT; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '16'
bpy.ops.render.render(write_still=True)
