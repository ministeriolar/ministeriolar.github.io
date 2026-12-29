import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy

W, H, S, OUT = args()
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = -1.1
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
world_sky(sc, 2.6, 8, strength=.6, air=1.2, dust=2.2)
sun('Sun', 2.6, 8, 3.0, (1, .62, .38), angle=1.2)
def hz(x, y): return .25 * fbm(x, y, 1 / 8) + .6 * math.exp(-((y - 16) / 14) ** 2) - .015 * max(0, y - 20)
gm = noise_color_mat('soil', (.02, .025, .008), (.07, .06, .02), scale=.3, rough=.9)
ground = heightfield('ground', hz, (-50, 50), (-8, 110), n=170, m=gm)
grass(ground, count=110000, length=.45, color=(.14, .1, .03), seed=2)

# porta antiga de madeira de pé no campo: batente, tábuas com frestas (extrusão + bisel), dobradiças e maçaneta de metal
wood = wood_mat('wood', base=(.11, .07, .045), dark=(.035, .022, .015))
iron = simple_mat('iron', (.05, .045, .04), rough=.45, metal=1)
dx, dy = 1.3, 14.0; dz = hz(dx, dy) - .05
box('postL', (.14, .16, 2.35), (dx - .6, dy, dz + 1.17), wood, bevel=.015)
box('postR', (.14, .16, 2.35), (dx + .6, dy, dz + 1.17), wood, bevel=.015)
box('lintel', (1.5, .18, .16), (dx, dy, dz + 2.38), wood, bevel=.015)
ang = math.radians(62)
import mathutils
piv = Vector((dx - .53, dy - .04, dz))
for k in range(5):
    pl = box('plank%d' % k, (.205, .05, 2.18), (0, 0, 0), wood, bevel=.01)
    off = Vector((.11 + k * .213, 0, 1.12)); off.rotate(mathutils.Euler((0, 0, ang)))
    pl.location = piv + off; pl.rotation_euler = (0, 0, ang)
for z in (.45, 1.8):
    cb = box('brace', (1.02, .04, .14), (0, 0, 0), wood, bevel=.008)
    off = Vector((.53, -.045, z)); off.rotate(mathutils.Euler((0, 0, ang))); cb.location = piv + off; cb.rotation_euler = (0, 0, ang)
    hg = box('hinge', (.26, .02, .05), (0, 0, 0), iron, bevel=.004)
    off = Vector((.13, -.07, z)); off.rotate(mathutils.Euler((0, 0, ang))); hg.location = piv + off; hg.rotation_euler = (0, 0, ang)
hd = sphere('handle', .035, (0, 0, 0), iron); off = Vector((.95, -.08, 1.05)); off.rotate(mathutils.Euler((0, 0, ang))); hd.location = piv + off

fog(.0014, (500, 500, 120), (0, 100, 50))
birds(5, (-4, 40, 11), (6, 6, 3), size=.5, seed=31)
dust_particles(140, ((dx - 1.2, dy - 3, dz + .2), (dx + 1.5, dy + 1, dz + 2.6)), seed=7, emit=1.4)
camera((0, 4.5, 1.1), (.15, 14, dz + 3.2), lens=36, dof=9.6, fstop=2.2)
finish(sc, OUT)
