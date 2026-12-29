import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy

W, H, S, OUT = args()
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = .3
sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8; sc.cycles.glossy_bounces = 6
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (.002, .002, .003, 1)
# mesa de madeira envernizada (reflexo) e parede de reboco ao fundo
tbl = wood_mat('table', base=(.09, .05, .025), dark=(.03, .016, .008))
tb = tbl.node_tree.nodes['Principled BSDF']
try: tb.inputs['Coat Weight'].default_value = .6; tb.inputs['Coat Roughness'].default_value = .12
except Exception: pass
table = box('table', (4, 2.2, .08), (0, .7, -.04), tbl, bevel=.01)
wall = box('wall', (8, .1, 5), (0, 1.9, 2), noise_color_mat('plaster', (.06, .05, .04), (.12, .1, .08), scale=2, rough=.95, bump=.4, bscale=30))
# lamparina: base de latão, vidro, chama, tampa e alça (extrusões e torno)
brass = simple_mat('brass', (.75, .55, .25), rough=.32, metal=1)
glass = simple_mat('glass', (1, 1, 1), rough=.03, transmission=1, ior=1.5)
lx, ly = .18, .9
cyl('base', .12, .08, (lx, ly, .04), brass); cyl('tank', .1, .1, (lx, ly, .13), brass, r2=.07)
cyl('ring', .062, .03, (lx, ly, .195), brass)
def chim(bm):
    prof = [(.045, 0), (.07, .05), (.075, .11), (.062, .17), (.04, .22)]
    segs = 40; rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(a * 2 * math.pi / segs), r * math.sin(a * 2 * math.pi / segs), z)) for a in range(segs)])
    for i in range(len(rings) - 1):
        for a in range(segs):
            bm.faces.new((rings[i][a], rings[i][(a + 1) % segs], rings[i + 1][(a + 1) % segs], rings[i + 1][a]))
c = bm_obj('chimney', chim, (lx, ly, .21), glass)
c.modifiers.new('sol', 'SOLIDIFY').thickness = .003
for pg in c.data.polygons: pg.use_smooth = True
c.visible_shadow = False
cyl('cap', .055, .025, (lx, ly, .445), brass, r2=.04)
fl = simple_mat('flame', (1, .5, .15), rough=1, emit=60, ecolor=(1, .55, .18))
f = sphere('flame', .012, (lx, ly, .27), fl); f.scale = (1, 1, 2.6); f.visible_shadow = False
point('flameL', (lx, ly, .275), 6, (1, .55, .22), radius=.01)
def handle(bm):
    g = bmesh.ops.create_circle(bm, cap_ends=False, segments=48, radius=.085)
d = bpy.data.curves.new('h', 'CURVE'); d.dimensions = '3D'; sp = d.splines.new('BEZIER'); sp.bezier_points.add(2)
for i, (x, z) in enumerate(((-.08, .43), (0, .56), (.08, .43))):
    p = sp.bezier_points[i]; p.co = (lx + x, ly, z); p.handle_left_type = p.handle_right_type = 'AUTO'
d.bevel_depth = .003; ho = bpy.data.objects.new('handle', d); bpy.context.collection.objects.link(ho); ho.data.materials.append(brass)
# luz fria e suave de janela pela esquerda (sombras suaves) + poeira no ar
area('win', (-2.2, .2, 1.6), (lx, ly, .2), 45, size=1.4, color=(.75, .82, 1))
fog(.01, (3, 3, 1.6), (0, 1.2, .8), aniso=.5, color=(1, 1, 1))
dust_particles(45, ((lx - .5, ly - .5, .1), (lx + .5, ly + .4, .9)), seed=12, emit=.12, rmax=.005)
camera((-.08, -1.05, .36), (lx - .2, ly, .55), lens=50, dof=1.95, fstop=2.4)
finish(sc, OUT)
