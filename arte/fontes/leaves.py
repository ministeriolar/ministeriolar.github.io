import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy
from mathutils import Matrix

W, H, S, OUT = args()
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = -1.6
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (.02, .025, .035, 1)
# parede de reboco (cor, rugosidade e relevo procedurais) com sombra de folhas, prateleira de madeira com vaso de barro
wall = box('wall', (6, .1, 6), (0, 1.0, 2.5), noise_color_mat('plaster', (.42, .34, .26), (.55, .45, .35), scale=1.5, rough=.92, bump=.35, bscale=40))
floor = box('floor', (6, 4, .05), (0, -1, -.02), wood_mat('floor', base=(.12, .07, .04), dark=(.05, .03, .015)))
wood = wood_mat('shelf', base=(.1, .065, .04), dark=(.035, .02, .012))
box('shelf', (1.1, .22, .04), (.55, .84, 1.05), wood, bevel=.006)
clay = noise_color_mat('clay', (.25, .11, .06), (.35, .17, .09), scale=6, rough=.7, bump=.15, bscale=80)
def vase(bm):
    prof = [(.0, 0), (.06, 0), (.085, .05), (.09, .12), (.065, .2), (.035, .25), (.04, .28)]
    segs = 48; rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(a * 2 * math.pi / segs), r * math.sin(a * 2 * math.pi / segs), z)) for a in range(segs)])
    for i in range(len(rings) - 1):
        for a in range(segs):
            bm.faces.new((rings[i][a], rings[i][(a + 1) % segs], rings[i + 1][(a + 1) % segs], rings[i + 1][a]))
v = bm_obj('vase', vase, (.8, .83, 1.07), clay)
for p in v.data.polygons: p.use_smooth = True
# galho seco no vaso
stem = simple_mat('stem', (.08, .06, .04), rough=.8)
d = bpy.data.curves.new('st', 'CURVE'); d.dimensions = '3D'; sp = d.splines.new('BEZIER'); sp.bezier_points.add(2)
for i, p in enumerate(((.8, .83, 1.3), (.74, .82, 1.6), (.62, .8, 1.85))):
    sp.bezier_points[i].co = p; sp.bezier_points[i].handle_left_type = sp.bezier_points[i].handle_right_type = 'AUTO'
d.bevel_depth = .004; so = bpy.data.objects.new('stem', d); bpy.context.collection.objects.link(so); so.data.materials.append(stem)
# folhas fora do quadro entre o sol e a parede (geram a sombra)
leafm = simple_mat('leaf', (.05, .08, .02), rough=.6)
random.seed(9)
def leaves(bm):
    for a, dvec in ((Vector((-1.6, -1.0, 4.0)), Vector((1, 0, -.15))), (Vector((-.4, -.9, 4.3)), Vector((1, .1, -.35))), (Vector((.1, -1.1, 3.4)), Vector((.6, 0, -.8))), (Vector((-2.0, -.8, 3.2)), Vector((1, 0, .25)))):
        dvec = dvec.normalized()
        tw = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=.012, radius2=.004, depth=1.5)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(a + dvec * .75) @ dvec.to_track_quat('Z', 'Y').to_matrix().to_4x4(), verts=tw['verts'])
        for k in range(160):
            t = random.uniform(0, 1.4); c = a + dvec * t + Vector((random.gauss(0, .16), random.gauss(0, .06), random.gauss(0, .16)))
            g = bmesh.ops.create_circle(bm, cap_ends=True, segments=10, radius=random.uniform(.05, .09))
            for vv in g['verts']: vv.co.x *= .38
            M = Matrix.Translation(c) @ Matrix.Rotation(random.uniform(-.6, .6), 4, 'X') @ Matrix.Rotation(random.uniform(0, 6.28), 4, 'Y')
            bmesh.ops.transform(bm, matrix=M, verts=g['verts'])
lv = bm_obj('leaves', leaves, m=leafm); lv.visible_camera = False
sun('Sun', 24, -112, 7.0, (1, .78, .55), angle=.9)
dust_particles(60, ((0, .2, .8), (1.4, .9, 2.2)), seed=4, emit=.15, rmax=.004)
camera((.3, -2.6, 1.6), (.45, 1, 1.95), lens=45, dof=3.45, fstop=2.8)
finish(sc, OUT)
