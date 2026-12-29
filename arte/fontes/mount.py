import sys, math, random
sys.path.insert(0, '/tmp/edit/blend')
from scenes import *
import bpy

W, H, S, OUT = args()
sc = reset(); res(sc, W, H, S)
sc.view_settings.exposure = -.7
world_sky(sc, 3.5, 6, strength=.6, air=1.3, dust=1.6)
sun('Sun', 3.5, 6, 3.2, (1, .66, .44), angle=1.0)
# serras em camadas (relevo por ruído fractal com cristas) e névoa baixa nos vales ao nascer do sol
def ridged(x, y, s):
    v = 0; a = 1; f = s
    for o in range(6):
        nval = 1 - abs(fbm(x * f, y * f, 1, 1)); v += a * nval * nval; a *= .5; f *= 2.1
    return v
rock = noise_color_mat('rock', (.02, .022, .02), (.07, .065, .055), scale=.08, rough=.9, bump=.4, bscale=2)
for k, (y0, amp, seed) in enumerate(((170, 14, 1), (320, 30, 2), (560, 52, 3))):
    def hz(x, y, y0=y0, amp=amp, seed=seed):
        return amp * ridged(x + seed * 100, y, 1 / 160) * math.exp(-((y - y0) / 60) ** 2) - 6
    heightfield('m%d' % k, hz, (-700, 700), (y0 - 120, y0 + 120), n=220, m=rock)
# cume onde está a câmera (primeiro plano escuro) com grama
near = heightfield('near', lambda x, y: 2.2 - .002 * (y + 10) ** 2 + .6 * fbm(x, y, 1 / 8), (-40, 40), (-10, 30), n=140, m=noise_color_mat('soil', (.02, .022, .01), (.05, .045, .02), scale=.3))
grass(near, count=60000, length=.35, color=(.1, .09, .03), seed=8)
# mar de névoa nos vales
mist = box('mist', (1600, 700, 40), (0, 320, 4))
mm, mnt = mat('mist'); nn = mnt.nodes; LL = mnt.links; nn.remove(nn['Principled BSDF'])
tc = nn.new('ShaderNodeTexCoord'); sep = nn.new('ShaderNodeSeparateXYZ'); LL.new(tc.outputs['Object'], sep.inputs[0])
fall = nn.new('ShaderNodeMapRange'); fall.inputs['From Min'].default_value = -6; fall.inputs['From Max'].default_value = 20; fall.inputs['To Min'].default_value = .05; fall.inputs['To Max'].default_value = 0
LL.new(sep.outputs['Z'], fall.inputs[0])
no = nn.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .006; no.inputs['Detail'].default_value = 6; LL.new(tc.outputs['Object'], no.inputs[0])
mul = nn.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; LL.new(fall.outputs[0], mul.inputs[0])
nr = nn.new('ShaderNodeMapRange'); nr.inputs['From Min'].default_value = .35; nr.inputs['From Max'].default_value = .65; LL.new(no.outputs['Fac'], nr.inputs[0]); LL.new(nr.outputs[0], mul.inputs[1])
vol = nn.new('ShaderNodeVolumePrincipled'); vol.inputs['Color'].default_value = (1, .95, .9, 1); vol.inputs['Anisotropy'].default_value = .5
LL.new(mul.outputs[0], vol.inputs['Density']); LL.new(vol.outputs[0], nn['Material Output'].inputs['Volume']); mist.data.materials.append(mm)
fog(.0006, (14000, 14000, 700), (0, 6000, 300), aniso=.6)
birds(5, (-20, 120, 40), (30, 20, 10), size=2.2, seed=81)
camera((0, -8, 4.0), (0, 200, 14), lens=40, dof=150, fstop=11)
finish(sc, OUT)
