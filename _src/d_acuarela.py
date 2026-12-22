# Acuarela de respaldo de Lori y Benito a partir de sus propias fotos (sin IA).
import cv2, numpy as np
from PIL import Image
rng = np.random.default_rng(7)
W, H = 1080, 900

def ruido(h, w, s):
    n = cv2.resize(rng.normal(0, 1, (h // s + 3, w // s + 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    return n / n.std()

def carga(f, alto, flip=False):
    i = Image.open(f).convert('RGBA')
    i = i.resize((int(i.width * alto / i.height), alto), Image.LANCZOS)
    a = np.asarray(i)
    return a[:, ::-1].copy() if flip else a.copy()

def acuarela(a, claro=1.0, lapiz=.5, tono=(1, 1, 1)):
    p = 40
    a = cv2.copyMakeBorder(a, p, p, p, p, cv2.BORDER_CONSTANT)
    m = a[..., 3].astype(np.float32) / 255
    rgb = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2BGR)
    # extiende el color hacia fuera para que el borde no traiga negro
    k = cv2.GaussianBlur(m, (0, 0), 6)[..., None] + 1e-4
    fu = cv2.GaussianBlur(rgb.astype(np.float32) * m[..., None], (0, 0), 6) / k
    b = np.clip(rgb * m[..., None] + fu * (1 - m[..., None]), 0, 255).astype(np.uint8)
    for _ in range(3): b = cv2.bilateralFilter(b, 9, 38, 9)
    b = cv2.edgePreservingFilter(b, flags=1, sigma_s=22, sigma_r=.28)
    f = b.astype(np.float32) / 255
    # levanta sombras: la acuarela no tiene negros
    f = f ** claro
    f = (.13 + f * .87) * np.float32([[tono]])
    h, w = m.shape
    # manchas de pigmento y borde oscuro donde se seca el agua
    f *= 1 + .05 * ruido(h, w, 46)[..., None] + .025 * ruido(h, w, 11)[..., None]
    L = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    q = np.floor(cv2.GaussianBlur(L, (0, 0), 2) * 6) / 6
    e = np.hypot(cv2.Sobel(q, cv2.CV_32F, 1, 0), cv2.Sobel(q, cv2.CV_32F, 0, 1))
    f *= 1 - .16 * np.clip(cv2.GaussianBlur(e, (0, 0), .9), 0, 1)[..., None]
    # trazo de lápiz sepia
    g0 = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32)
    d = cv2.GaussianBlur(g0, (0, 0), 1.1) - cv2.GaussianBlur(g0, (0, 0), 2.6)
    lz = np.clip(-d / 9, 0, 1) * m
    f = f * (1 - lapiz * lz[..., None]) + np.float32([[[.16, .12, .22]]]) * lapiz * lz[..., None]
    # contorno irregular
    mm = np.clip((cv2.GaussianBlur(m, (0, 0), 2.2) + .10 * ruido(h, w, 14) - .42) / .18, 0, 1)
    bo = np.clip(mm - cv2.erode(cv2.GaussianBlur(mm, (0, 0), 1.6), np.ones((3, 3))), 0, 1)
    f *= 1 - .28 * bo[..., None]
    return np.clip(f, 0, 1), mm

C = np.ones((H, W, 3), np.float32)
A = np.zeros((H, W), np.float32)

def lavado(cx, cy, rx, ry, col, op, gr):
    """mancha de agua detrás de las mascotas"""
    global C, A
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    d = np.hypot((xx - cx) / rx, (yy - cy) / ry) + .12 * ruido(H, W, gr) + .035 * ruido(H, W, 22)
    m = np.clip((1 - d) / .13, 0, 1)
    borde = np.exp(-((1 - d - .05) / .035) ** 2)
    m = m * (op * (.72 + .13 * ruido(H, W, 70)) + .22 * borde * op)
    m = np.clip(m, 0, 1)
    c = np.float32(col[::-1]) / 255
    n = m + A * (1 - m)
    C = (c * m[..., None] + C * (A * (1 - m))[..., None]) / np.maximum(n, 1e-4)[..., None]
    A = n

def pega(f, m, x, y, base=0):
    global C, A
    h, w = m.shape
    if base:  # la parte baja se disuelve en agua
        g = np.clip((h - 40 - np.arange(h)) / base, 0, 1)[:, None] + .16 * ruido(h, w, 30) * (np.arange(h)[:, None] > h - 60 - base)
        m = m * np.clip(g, 0, 1)
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    f = f[y0 - y:y1 - y, x0 - x:x1 - x]; m = m[y0 - y:y1 - y, x0 - x:x1 - x]
    S = np.s_[y0:y1, x0:x1]
    n = m + A[S] * (1 - m)
    C[S] = (f * m[..., None] + C[S] * (A[S] * (1 - m))[..., None]) / np.maximum(n, 1e-4)[..., None]
    A[S] = n

lavado(590, 430, 400, 320, (150, 170, 132), .62, 150)
lavado(330, 560, 270, 240, (196, 128, 118), .50, 130)
b, mb = acuarela(carga('_src/corte-benito2.png', 640), .74)
l, ml = acuarela(carga('_src/corte-lori.png', 600), .5, .22, (.98, 1.02, 1.05))
pega(b, mb, W - mb.shape[1] + 10, 60, 130)
pega(l, ml, 30, 210)
gr = 1 + .018 * ruido(H, W, 3)[..., None]
out = np.dstack([np.clip(C * gr, 0, 1)[..., ::-1], np.clip(A, 0, 1)])
i = Image.fromarray((out * 255).astype(np.uint8), 'RGBA')
i = i.crop(i.getchannel('A').point(lambda v: 255 if v > 14 else 0).getbbox())
i.save('assets/mascotas.webp', quality=88)
v = Image.new('RGB', i.size, (251, 246, 236)); v.paste(i, (0, 0), i); v.save('_src/mascotas-ver.jpg'); print(i.size)
