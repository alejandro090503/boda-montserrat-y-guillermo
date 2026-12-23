# Camafeo con su foto juntos y sticker de su dibujo.
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
# foto de gabinete: su foto completa sobre cartoncillo vino con filete dorado
f = Image.open('_src/orig/f5.jpg').convert('RGB').crop((4, 0, 1175, 1150)).resize((570, 560), Image.LANCZOS)
K = 3; W, H = 640, 712; o = Image.new('RGBA', (W * K, H * K)); d = ImageDraw.Draw(o)
def caja(m, r, **k): d.rounded_rectangle([m * K, m * K, (W - m) * K - 1, (H - m) * K - 1], r * K, **k)
caja(2, 26, fill=(255, 253, 248, 255)); caja(16, 15, fill=(116, 1, 1, 255)); caja(24, 9, outline=(214, 178, 104, 255), width=2 * K)
o = o.resize((W, H), Image.LANCZOS); o.paste(f, (35, 35)); d = ImageDraw.Draw(o); d.rectangle([33, 33, 606, 596], outline=(232, 204, 140, 255), width=2)
g = Image.open('assets/gm.webp').convert('RGBA'); g = g.crop(g.getchannel('A').getbbox()); g.thumbnail((110, 72), Image.LANCZOS)
c = Image.new('RGBA', g.size, (240, 214, 154, 255)); c.putalpha(g.getchannel('A')); o.alpha_composite(c, ((W - g.width) // 2, 604)); o.save('assets/sticker-juntos.webp', quality=88)
p = Image.open('assets/pareja-tinta.webp').convert('RGBA'); print('dibujo', p.size); p = p.crop(p.getchannel('A').getbbox()); p.thumbnail((520, 620), Image.LANCZOS)
w, h = p.width + 90, p.height + 90; a = np.zeros((h, w), np.uint8); al = np.asarray(p.getchannel('A')); a[45:45 + p.height, 45:45 + p.width] = al
def el(n): return cv2.getStructuringElement(2, (n, n))
g = np.pad((a > 60).astype(np.uint8) * 255, 60); g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, el(61)); g = cv2.dilate(g, el(45))[60:-60, 60:-60]
g = np.clip((cv2.GaussianBlur(g, (0, 0), 5).astype(float) - 110) / 36 * 255, 0, 255).astype(np.uint8)
s = Image.fromarray(np.dstack([np.full((h, w), v, np.uint8) for v in (255, 253, 248)] + [g])); s.alpha_composite(p, (45, 45)); s.save('assets/sticker-dibujo.webp', quality=90)
v = Image.new('RGB', (1100, 680), (96, 118, 74)); v.paste(o, (0, 10), o); s.thumbnail((480, 660)); v.paste(s, (610, 10), s); v.save('_src/st2.jpg')
