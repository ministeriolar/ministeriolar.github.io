import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy
from mathutils import Matrix

W, H, S, OUT = args()
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = -1.15
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
world_sky(sc, 5.5, -18, strength=.6, air=1.3, dust=2.6)
sun('Sun', 5.5, -18, 3.0, (1, .66, .4), angle=1.4)

def hz(x, y):
    d = math.sqrt((x - 3) ** 2 + (y - 26) ** 2)
    return 5.5 * math.exp(-(d / 20) ** 2) + .4 * fbm(x, y, 1 / 10) - .03 * max(0, y - 30)
gm = noise_color_mat('soil', (.02, .025, .008), (.07, .06, .02), scale=.3, rough=.9)
ground = heightfield('ground', hz, (-60, 60), (-10, 120), n=170, m=gm)
grass(ground, count=80000, length=.32, color=(.13, .1, .03), seed=1)

# árvore: tronco e galhos recursivos (cones extrudados) + copa de folhagem deformada por ruído
bark = noise_color_mat('bark', (.02, .015, .01), (.06, .045, .03), scale=4, rough=.95, bump=.6, bscale=60)
leaf = simple_mat('leaf', (.05, .07, .015), rough=.7, sss=.25)
random.seed(4)
tx, ty = 3.6, 26.0; tz = hz(tx, ty) - .2
def build_tree(bm):
    def seg(p0, p1, r0, r1):
        d = p1 - p0; L = d.length
        geom = bmesh.ops.create_cone(bm, cap_ends=False, segments=10, radius1=r0, radius2=r1, depth=L)
        q = d.to_track_quat('Z', 'Y'); M = Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=M, verts=geom['verts'])
    tips = []
    def grow(p, d, L, r, depth):
        e = p + d * L; seg(p, e, r, r * .68)
        if depth == 0 or L < .35: tips.append(e); return
        for k in range(3 if depth > 1 else 2):
            a = random.uniform(0, 2 * math.pi); t = random.uniform(.45, .8)
            nd = (d * (1 - t) + Vector((math.cos(a), math.sin(a) * .5, random.uniform(.05, .45))) * t).normalized()
            grow(e, nd, L * random.uniform(.62, .78), r * .62, depth - 1)
    grow(Vector((tx, ty, tz)), Vector((0, 0, 1)), 2.6, .42, 6)
    return tips
tips = []
def b(bm): tips.extend(build_tree(bm))
trunk = bm_obj('tree', b, m=bark)
for pg in trunk.data.polygons: pg.use_smooth = True
def blob(bm, c, r):
    g = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
    for v in g['verts']:
        n = v.co.normalized(); off = 1 + .45 * fbm(v.co.x * 1.7 + c.x, v.co.y * 1.7 + c.y + v.co.z, 1, 4)
        v.co = c + v.co * off
def bf(bm):
    for t in tips:
        for k in range(22):
            o = Vector((random.gauss(0, .38), random.gauss(0, .3), random.gauss(.15, .2)))
            g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=random.uniform(.09, .2))
            for v in g['verts']: v.co = t + o + v.co * Vector((1, 1, .7))
canopy = bm_obj('canopy', bf, m=leaf)
for pg in canopy.data.polygons: pg.use_smooth = True

fog(.0012, (500, 500, 120), (0, 100, 50))
birds(5, (-6, 46, 16), (6, 6, 3), size=.6, seed=21)
camera((-2.0, -6, 1.3), (-.5, 26, hz(3, 26) + 10.8), lens=36, dof=28, fstop=2.4)
finish(sc, OUT)
