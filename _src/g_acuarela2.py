# Acuarela de Lori y Benito pintada por código sobre sus fotos: aguadas planas, borde de pigmento, papel en las luces.
import cv2, numpy as np
from PIL import Image
cv2.setNumThreads(4)
rng = np.random.default_rng(11)
W, H = 1200, 960
def ruido(h, w, s):
    n = cv2.resize(rng.normal(0, 1, (h // s + 4, w // s + 4)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); return n / n.std()
def kuwahara(f, r):
    k = (r + 1, r + 1); mej = None
    for ax in (0, r):
        for ay in (0, r):
            m = cv2.blur(f, k, anchor=(ax, ay), borderType=cv2.BORDER_REFLECT)
            v = (cv2.blur(f * f, k, anchor=(ax, ay), borderType=cv2.BORDER_REFLECT) - m * m).sum(-1)
            if mej is None: mej, vm = m, v
            else:
                c = v < vm; mej = np.where(c[..., None], m, mej); vm = np.minimum(v, vm)
    return mej
def carga(f, alto, giro=0):
    i = Image.open(f).convert('RGBA')
    if giro: i = i.rotate(giro, Image.BICUBIC, expand=True); i = i.crop(i.getchannel('A').getbbox())
    i = i.resize((round(i.width * alto / i.height), alto), Image.LANCZOS)
    a = cv2.copyMakeBorder(np.asarray(i), 50, 50, 50, 50, cv2.BORDER_CONSTANT)
    m = a[..., 3].astype(np.float32) / 255; rgb = a[..., :3].astype(np.float32) / 255
    k = cv2.GaussianBlur(m, (0, 0), 9)[..., None] + 1e-4
    fu = cv2.GaussianBlur(rgb * m[..., None], (0, 0), 9) / k
    return np.clip(rgb * m[..., None] + fu * (1 - m[..., None]), 0, 1), m
def pinta(f, m, rampa, color, r, linea, niveles=5, suave=.5, corte=.42, pct=(2, 98), mancha=1.):
    """rampa: tintas de sombra a luz; color: cuánto del color real se conserva"""
    h, w = m.shape
    dx, dy = ruido(h, w, 16) * 1.5, ruido(h, w, 16) * 1.5
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    k = f
    for q in (r, r): k = kuwahara(k, q)
    k = cv2.remap(k, xx + dx, yy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    L = cv2.cvtColor(k, cv2.COLOR_RGB2GRAY); a, b = np.percentile(L[m > .9], pct); L = np.clip((L - a) / (b - a), 0, 1)
    # capas transparentes: escalones suaves de valor, como veladuras que secan una sobre otra
    x = L * niveles; e = np.floor(x) + np.clip((x - np.floor(x) - .5) / .34 + .5, 0, 1); V = suave * e / niveles + (1 - suave) * L; V = V.astype(np.float32)
    xs = np.linspace(0, 1, len(rampa)); P = np.stack([np.interp(V, xs, [c[j] / 255 for c in rampa]) for j in range(3)], -1).astype(np.float32)
    hs = cv2.cvtColor(k, cv2.COLOR_RGB2HSV); sat = np.clip((hs[..., 1] - corte) / .16, 0, 1) * np.clip((hs[..., 2] - .42) / .15, 0, 1)
    sat = cv2.GaussianBlur(sat, (0, 0), 1.6) * color
    P = P * (1 - sat[..., None]) + np.clip(k * 1.12 + .06, 0, 1) * sat[..., None]
    P = P.astype(np.float32); g = cv2.GaussianBlur(V, (0, 0), 1.2); bo = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
    P *= 1 - .22 * np.clip(bo * 1.6, 0, 1)[..., None]                       # el pigmento se junta en la orilla de cada aguada
    P = 1 - (1 - P) * (1 + mancha * (.10 * ruido(h, w, 60) + .06 * ruido(h, w, 18)))[..., None]   # más agua, menos agua
    G = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY); d = cv2.GaussianBlur(G, (0, 0), 1.3) - cv2.GaussianBlur(G, (0, 0), 3.4)
    lz = np.clip((-d - .010) / .05, 0, 1) * np.clip(.75 + .3 * ruido(h, w, 26), .2, 1) * linea * (m > .5)
    P = P * (1 - lz[..., None]) + np.float32([.27, .13, .11]) * lz[..., None]
    mm = np.clip((cv2.GaussianBlur(m, (0, 0), 1.8) + .05 * ruido(h, w, 12) - .5) / .2 + .5, 0, 1)
    dent = cv2.distanceTransform((mm > .5).astype(np.uint8), cv2.DIST_L2, 5)
    P *= 1 - (.30 * np.exp(-(dent / 2.6) ** 2) * (mm > .3) * np.clip(.7 + .4 * ruido(h, w, 30), .1, 1))[..., None]
    return np.clip(P, 0, 1), mm
C = np.ones((H, W, 3), np.float32); A = np.zeros((H, W), np.float32)
YY, XX = np.mgrid[:H, :W].astype(np.float32)
def sobre(c, m, S=np.s_[:, :]):
    n = m + A[S] * (1 - m); C[S] = (c * m[..., None] + C[S] * (A[S] * (1 - m))[..., None]) / np.maximum(n, 1e-4)[..., None]; A[S] = n
def agua(cx, cy, rx, ry, col, op):
    d = np.hypot((XX - cx) / rx, (YY - cy) / ry) + .15 * ruido(H, W, 170) + .06 * ruido(H, W, 48) + .018 * ruido(H, W, 12)
    m = np.clip((1 - d) / .05, 0, 1); o = np.exp(-(((1 - d) - .05) / .03) ** 2); dentro = np.clip(.62 + .2 * ruido(H, W, 120) + .10 * ruido(H, W, 34) + .5 * np.clip(d, 0, 1) ** 3, .15, 1)
    sobre(np.float32(col) / 255, np.clip(m * (op * dentro + .25 * op * o), 0, 1))
def gotas(cx, cy, r, n, col):
    for _ in range(n):
        t, d = rng.uniform(0, 6.28), r * rng.uniform(.9, 1.25); x, y, q = cx + d * np.cos(t) * 1.25, cy + d * np.sin(t), rng.uniform(2, 9)
        e = np.hypot(XX - x, YY - y) / q; sobre(np.float32(col) / 255, np.clip((1 - e) * q / 1.5 + .5, 0, 1) * (.26 + .22 * np.exp(-((e - .9) / .16) ** 2)))
def pega(P, m, x, y, base):
    h, w = m.shape; f = np.arange(h)[:, None].astype(np.float32); t = (h - 50 - f) / base + .22 * ruido(h, w, 40) + .06 * ruido(h, w, 12)
    m = m * np.clip(t * 1.5, 0, 1)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h); s = np.s_[y0 - y:y1 - y, x0 - x:x1 - x]; S = np.s_[y0:y1, x0:x1]
    sobre(np.ones((y1 - y0, x1 - x0, 3), np.float32) * np.float32([.985, .97, .94]), m[s] * .96, S)   # reserva de papel bajo la figura
    sobre(P[s], m[s], S)
OL, VI = (122, 146, 100), (150, 44, 44)
agua(720, 420, 420, 330, OL, .50); agua(330, 640, 290, 230, (188, 112, 104), .42); agua(900, 720, 220, 150, (160, 176, 128), .42)
gotas(600, 480, 400, 26, OL); gotas(520, 520, 400, 18, VI)
f, m = carga('_src/corte-benito3.png', 800, -13)
h, w = m.shape; yq, xq = np.mgrid[:h, :w]; x0 = W - w + 20
m = m * np.clip((1118 - x0 - xq + 2.5 * ruido(h, w, 60)) / 4, 0, 1) * np.clip((690 + 10 - yq + 5 * ruido(h, w, 30)) / 8, 0, 1)   # fuera chaleco y placa
hs = cv2.cvtColor(f, cv2.COLOR_RGB2HSV); nar = ((hs[..., 0] < 34) & (hs[..., 1] > .66) & (hs[..., 2] > .42) & (yq > 440)).astype(np.float32); nar = cv2.GaussianBlur(cv2.dilate(nar, np.ones((9, 9))), (0, 0), 2)[..., None]
f = f * (1 - nar) + (f.mean(-1, keepdims=True) * np.float32([1.05, .14, .15])) * nar      # pañuelo naranja -> vino de la boda
real = f.copy()
# el pelo negro se estudia con contraste local para que se lean nariz, boca y mejillas
lab = cv2.cvtColor((np.clip(f, 0, 1) ** .55 * 255).astype(np.uint8), cv2.COLOR_RGB2LAB); lab[..., 0] = cv2.createCLAHE(3.2, (7, 7)).apply(lab[..., 0])
g = cv2.bilateralFilter(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB).astype(np.float32) / 255, 11, .10, 6)
g = g * (1 - nar) + f ** .6 * nar
P, mm = pinta(g, m, [(40, 29, 35), (64, 48, 54), (98, 79, 82), (142, 119, 115), (196, 174, 160)], .95, 4, .6, 4, .35, .46, (3, 99.5), .3)
hs = cv2.cvtColor(real, cv2.COLOR_RGB2HSV); L = real.max(-1)
ojo = ((L > .36) & (hs[..., 0] > 32) & (hs[..., 0] < 75) & (hs[..., 1] > .22) & (yq > 190) & (yq < 330) & (((xq > 50 + 55) & (xq < 50 + 137)) | ((xq > 50 + 265) & (xq < 50 + 375)))).astype(np.uint8)
zona = cv2.dilate(cv2.morphologyEx(ojo, cv2.MORPH_OPEN, np.ones((5, 5))), np.ones((9, 9))); ojo = cv2.GaussianBlur((ojo * zona).astype(np.float32), (0, 0), 1.3)[..., None]
P = P * (1 - ojo) + np.clip(np.float32([.90, .69, .25]) * (.55 + .75 * L[..., None]), 0, 1) * ojo      # iris ambar
nx = np.clip((xq - 50 - 330) / 40., 0, 1)[..., None] * (yq > 480)[..., None] * nar; P = P * (1 - nx) + np.float32([.55, .10, .12]) * nx
fin = np.clip((655 - yq + 26 * ruido(h, w, 46) + 9 * ruido(h, w, 13)) / 95, 0, 1); mm = mm * fin; P = P + (1 - P) * (.45 * (1 - fin))[..., None]    # el pecho se deshace en agua
E = .84; P = cv2.resize(P.astype(np.float32), None, fx=E, fy=E, interpolation=cv2.INTER_AREA); mm = cv2.resize(mm.astype(np.float32), None, fx=E, fy=E, interpolation=cv2.INTER_AREA)
pega(P, mm, 560, 110, 1)
f, m = carga('_src/corte-lori.png', 700)
a_ = cv2.cvtColor(cv2.GaussianBlur(f, (0, 0), 2), cv2.COLOR_RGB2LAB)[..., 1]; len_ = cv2.GaussianBlur(np.clip((a_ - 9) / 6, 0, 1) * (np.mgrid[:m.shape[0], :m.shape[1]][1] < 260), (0, 0), 2).astype(np.float32)[..., None]
P, mm = pinta(f, m, [(74, 50, 48), (150, 124, 114), (208, 192, 178), (240, 231, 217), (254, 250, 242)], .9, 3, .6, 5, .4, .20)
P = P * (1 - .75 * len_) + np.float32([.86, .45, .47]) * (.55 + .6 * f.mean(-1, keepdims=True)) * .75 * len_
pega(P, mm, -20, 215, 70)
yy = ruido(H, W, 2) * .5 + ruido(H, W, 5) * .5
C = np.clip(C * (1 + .022 * yy)[..., None], 0, 1)
i = Image.fromarray((np.dstack([C, np.clip(A, 0, 1)]) * 255).astype(np.uint8), 'RGBA'); i = i.crop(i.getchannel('A').point(lambda v: 255 if v > 14 else 0).getbbox())
i.save('_src/mascotas2.webp', quality=88); v = Image.new('RGB', i.size, (251, 246, 236)); v.paste(i, (0, 0), i); v.save('_src/mascotas-ver.jpg', quality=92); print(i.size)
