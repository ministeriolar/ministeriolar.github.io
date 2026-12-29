import sys, numpy as np
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
warm = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
im = Image.open(src)
a = np.asarray(im).astype(np.float32)
a = a / (65535.0 if a.max() > 255 else 255.0)
a = a[..., :3]
H, W = a.shape[:2]
# bloom: brilho acima do limiar, desfocado em 3 escalas
lum = a @ np.array([.2126, .7152, .0722], np.float32)
hi = np.clip((lum - .8) / .2, 0, 1)[..., None] * a
def blur(x, r):
    img = Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8))
    return np.asarray(img.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
b = blur(hi, W * .01) * .5 + blur(hi, W * .035) * .35 + blur(hi, W * .09) * .3
a = 1 - (1 - a) * (1 - b * .6)  # screen
# correção de cor: sombras levemente frias, luzes quentes (split toning) + curva em S suave
lum = (a @ np.array([.2126, .7152, .0722], np.float32))[..., None]
sh = np.array([.92, 1.0, 1.08], np.float32); hl = np.array([1.0 + .06 * warm, 1.0 + .01 * warm, 1.0 - .07 * warm], np.float32)
a = a * (sh * (1 - lum) + hl * lum)
a = np.clip(a, 0, 1)
a = a + (a - a * a) * (a - .5) * .9  # S-curve leve
lum = (a @ np.array([.2126, .7152, .0722], np.float32))[..., None]
a = lum + (a - lum) * 1.08  # saturação
# aberração cromática leve nas bordas
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
cx, cy = W / 2, H / 2
r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2)
sh_px = 1.2 * W / 1080
def shift(ch, s):
    img = Image.fromarray((np.clip(ch, 0, 1) * 65535).astype(np.uint16).astype(np.int32), mode='I')
    z = img.resize((int(W * (1 + s / W * 2)), int(H * (1 + s / W * 2))), Image.BILINEAR)
    ox, oy = (z.width - W) // 2, (z.height - H) // 2
    return np.asarray(z.crop((ox, oy, ox + W, oy + H))).astype(np.float32) / 65535
m = np.clip((r - .55) / .6, 0, 1)
a[..., 0] = a[..., 0] * (1 - m) + shift(a[..., 0], sh_px) * m
a[..., 1] = a[..., 1] * (1 - m) + shift(a[..., 1], sh_px / 2) * m
# vinheta
a = a * (1 - .32 * np.clip(r - .35, 0, 1) ** 1.6)[..., None]
# grão de filme
rng = np.random.default_rng(7)
g = rng.normal(0, 1, (H, W)).astype(np.float32)
g = np.asarray(Image.fromarray(((g * 40) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6))).astype(np.float32) / 255 - .5
lum = (a @ np.array([.2126, .7152, .0722], np.float32))
a = a + (g * .05 * (1 - np.abs(lum - .5) * 1.2))[..., None]
out = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
if out.size != (1080, 1920): out = out.resize((1080, 1920), Image.LANCZOS)
out.save(dst, quality=86, optimize=True, progressive=True)
