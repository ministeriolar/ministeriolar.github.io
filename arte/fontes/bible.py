import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy
ANG = float(sys.argv[-5]) if len(sys.argv) > 5 and sys.argv[-5].lstrip('-').isdigit() else -150

W, H, S, OUT = args()
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = -.4
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Color'].default_value = (.003, .003, .004, 1)
tbl = wood_mat('table', base=(.1, .06, .03), dark=(.035, .02, .01))
try:
    tb = tbl.node_tree.nodes['Principled BSDF']; tb.inputs['Coat Weight'].default_value = .4; tb.inputs['Coat Roughness'].default_value = .2
except Exception: pass
box('table', (4, 3, .08), (0, .8, -.04), tbl, bevel=.01)
box('wall', (8, .1, 5), (0, 2.4, 2), noise_color_mat('plaster', (.05, .045, .04), (.1, .09, .075), scale=2, rough=.95, bump=.4, bscale=30))
# Bíblia aberta: páginas curvas (superfície), linhas de texto (textura), capa de couro com relevo
paper, pnt = mat('paper'); n = pnt.nodes; L = pnt.links; b = n['Principled BSDF']
try: b.inputs['Subsurface Weight'].default_value = .2
except Exception: pass
b.inputs['Roughness'].default_value = .75
tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
wv = n.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 90; wv.inputs['Distortion'].default_value = 0
L.new(tc.outputs['Object'], wv.inputs[0])
lines = n.new('ShaderNodeMath'); lines.operation = 'GREATER_THAN'; lines.inputs[1].default_value = .82; L.new(wv.outputs['Fac'], lines.inputs[0])
no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 260; m2 = n.new('ShaderNodeMath'); m2.operation = 'GREATER_THAN'; m2.inputs[1].default_value = .42
L.new(tc.outputs['Object'], no.inputs[0]); L.new(no.outputs['Fac'], m2.inputs[0])
ink = n.new('ShaderNodeMath'); ink.operation = 'MULTIPLY'; L.new(lines.outputs[0], ink.inputs[0]); L.new(m2.outputs[0], ink.inputs[1])
# margens sem texto
ax = n.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'; L.new(sep.outputs['X'], ax.inputs[0])
inb = n.new('ShaderNodeMapRange'); inb.inputs['From Min'].default_value = .03; inb.inputs['From Max'].default_value = .035; L.new(ax.outputs[0], inb.inputs[0])
outb = n.new('ShaderNodeMapRange'); outb.inputs['From Min'].default_value = .2; outb.inputs['From Max'].default_value = .195; L.new(ax.outputs[0], outb.inputs[0])
ay = n.new('ShaderNodeMath'); ay.operation = 'ABSOLUTE'; L.new(sep.outputs['Y'], ay.inputs[0])
yb = n.new('ShaderNodeMapRange'); yb.inputs['From Min'].default_value = .135; yb.inputs['From Max'].default_value = .13; L.new(ay.outputs[0], yb.inputs[0])
k1 = n.new('ShaderNodeMath'); k1.operation = 'MULTIPLY'; L.new(inb.outputs[0], k1.inputs[0]); L.new(outb.outputs[0], k1.inputs[1])
k2 = n.new('ShaderNodeMath'); k2.operation = 'MULTIPLY'; L.new(k1.outputs[0], k2.inputs[0]); L.new(yb.outputs[0], k2.inputs[1])
k3 = n.new('ShaderNodeMath'); k3.operation = 'MULTIPLY'; L.new(k2.outputs[0], k3.inputs[0]); L.new(ink.outputs[0], k3.inputs[1])
mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (.78, .72, .6, 1); mx.inputs['B'].default_value = (.08, .07, .06, 1)
L.new(k3.outputs[0], mx.inputs['Factor']); L.new(mx.outputs['Result'], b.inputs['Base Color'])
def pages(bm):
    nx, ny = 60, 30; vs = {}
    for side in (-1, 1):
        for i in range(nx + 1):
            for j in range(ny + 1):
                u = i / nx; x = side * (.005 + .215 * u); y = (j / ny - .5) * .3
                z = .03 + .018 * math.sin(math.pi * min(1, u * 1.1)) ** .6 - .022 * (1 - u) ** 8
                vs[(side, i, j)] = bm.verts.new((x, y, z))
        for i in range(nx):
            for j in range(ny):
                q = [vs[(side, i, j)], vs[(side, i + 1, j)], vs[(side, i + 1, j + 1)], vs[(side, i, j + 1)]]
                bm.faces.new(q if side > 0 else q[::-1])
bx, by = .05, .75
pg = bm_obj('pages', pages, (bx, by, .0), paper)
for p in pg.data.polygons: p.use_smooth = True
blockm = simple_mat('edge', (.7, .62, .48), rough=.8)
for side in (-1, 1):
    blk = box('block', (.21, .29, .03), (bx + side * .112, by, .017), blockm, bevel=.004)
leather = noise_color_mat('leather', (.03, .008, .006), (.08, .02, .015), scale=8, rough=.5, bump=.5, bscale=180)
box('cover', (.46, .31, .008), (bx, by, .002), leather, bevel=.003)
gold = simple_mat('ribbon', (.45, .05, .04), rough=.6)
rb = box('ribbon', (.008, .2, .002), (bx + .02, by - .2, .004), gold); rb.rotation_euler = (0, 0, .15)
# sol entrando por uma janela (feixe volumétrico), poeira no feixe, sombras suaves
s = sun('Sun', 52, ANG, 9.0, (1, .76, .5), angle=.5)
# parede lateral com uma janela (o sol entra só pela abertura)
wx = -1.0; wm_ = simple_mat('wallL', (.05, .045, .04), rough=.95)
for (y, z, sy, sz) in ((.8, 2.4, 3, 1.6), (.8, .25, 3, .5), (-.35, 1.05, .7, 1.1), (1.75, 1.05, 1.1, 1.1)):
    box('wl', (.06, sy, sz), (wx, y, z), wm_)
box('ceil', (4, 4, .06), (.9, .8, 2.3), wm_)
box('mullion', (.06, .04, 1.1), (wx, .6, 1.05), wm_); box('transom', (.06, .8, .04), (wx, .6, 1.1), wm_)
fog(.2, (3, 2.6, 2.2), (0, .9, 1.0), aniso=.6, color=(1, 1, 1))
dust_particles(80, ((bx - .4, by - .4, .08), (bx + .4, by + .3, .7)), seed=13, emit=.25, rmax=.004)
camera((bx + .15, by - 1.25, .78), (bx - .05, by + .3, .35), lens=50, dof=1.42, fstop=2.8)
finish(sc, OUT)
