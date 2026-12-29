import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy

W, H, S, OUT = args()
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = -1.6
world_sky(sc, 3.0, -6, strength=.6, air=1.2, dust=2.4)
sun('Sun', 3.0, -6, 3.2, (1, .66, .4), angle=1.2)
def hz(x, y): return .3 * fbm(x, y, 1 / 12) - .01 * max(0, y - 30)
gm = noise_color_mat('soil', (.04, .03, .015), (.09, .07, .035), scale=.4, rough=.95)
ground = heightfield('ground', hz, (-40, 40), (-4, 120), n=160, m=gm)
# espiga de trigo: haste + cabeça de grãos (extrudados) + barbas finas
wm = simple_mat('wheat', (.5, .4, .22), rough=.55, sss=.15)
def build_ear(bm):
    for i in range(16):
        t = i / 15; z = .62 + t * .14; side = 1 if i % 2 else -1
        g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.009)
        for v in g['verts']:
            v.co = Vector((v.co.x * 1.0 + side * .008, v.co.y * .7, v.co.z * 1.8 + z))
        # barba (aresta)
        a = bmesh.ops.create_cone(bm, cap_ends=False, segments=3, radius1=.0008, radius2=0, depth=.08)
        from mathutils import Matrix
        M = Matrix.Translation((side * .02, 0, z + .04)) @ Matrix.Rotation(side * .5, 4, 'Y')
        bmesh.ops.transform(bm, matrix=M, verts=a['verts'])
    s = bmesh.ops.create_cone(bm, cap_ends=False, segments=5, radius1=.003, radius2=.002, depth=.64)
    bmesh.ops.translate(bm, verts=s['verts'], vec=(0, 0, .32))
# campo perto: espigas reais copiadas numa malha só; campo longe: fios dourados (partículas de cabelo)
import bmesh as _bm
proto = _bm.new(); build_ear(proto)
pv = [v.co.copy() for v in proto.verts]; pf = [[v.index for v in f.verts] for f in proto.faces]
for e in proto.edges: pass
proto.free()
random.seed(8)
def build_field(bm):
    for k in range(3600):
        r = 9 * math.sqrt(random.random()) ** 1.2; a = random.uniform(math.radians(40), math.radians(140))
        x = r * math.cos(a) * 1.6; y = r * math.sin(a) - .2
        if y < .3: continue
        sc_ = random.uniform(.7, 1.2); rot = random.uniform(0, 6.28); lean = random.uniform(-.28, .28); lean2 = random.uniform(-.22, .22)
        from mathutils import Matrix
        M = Matrix.Translation((x, y, hz(x, y) - random.uniform(0, .15))) @ Matrix.Rotation(lean, 4, 'X') @ Matrix.Rotation(lean2, 4, 'Y') @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(sc_, 4)
        base = len(bm.verts)
        vs = [bm.verts.new(M @ c) for c in pv]
        for f in pf:
            try: bm.faces.new([vs[i] for i in f])
            except Exception: pass
field = bm_obj('field', build_field, m=wm)
for pg in field.data.polygons: pg.use_smooth = True
farg = heightfield('farg', lambda x, y: hz(x, y) - .02, (-40, 40), (5.5, 120), n=120, m=gm)
far = grass(farg, count=160000, length=.85, color=(.45, .36, .2), children=10, radius=.01, seed=6)
fog(.0018, (500, 500, 120), (0, 100, 50))
birds(5, (-4, 30, 7), (6, 6, 2), size=.4, seed=51)
dust_particles(90, ((-2, 1.2, .5), (2, 5, 2.2)), seed=9, emit=.5)
camera((0, -1.0, .82), (-.8, 20, 3.0), lens=50, dof=2.0, fstop=2.8)
finish(sc, OUT)
