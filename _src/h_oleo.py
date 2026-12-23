# Fondos al óleo, pintados por código con la paleta y la pincelada del cuadro de la portada.
# python _src/h_oleo.py cortina|jardin|cielo [prueba]
import sys, os, time, numpy as np, cv2
from PIL import Image
cv2.setNumThreads(2)
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W, H = 1000, 1780
Y, X = np.mgrid[:H, :W].astype(np.float32); U, V = X / W, Y / W
hx = lambda s: np.float32([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255
def s(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rampa(t, cs):
    xs = np.linspace(0, 1, len(cs)); cs = [hx(c) for c in cs]; return np.stack([np.interp(t, xs, [c[k] for c in cs]) for k in range(3)], -1).astype(np.float32)
class Ruido:
    def __init__(z, k): z.r = np.random.default_rng(k)
    def __call__(z, nx, ny=None, oct=4):
        o = np.zeros((H, W), np.float32); a = 1; ny = ny or nx
        for _ in range(oct):
            o += a * cv2.resize(z.r.normal(0, 1, (int(ny * H / W) + 3, int(nx) + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); a *= .5; nx *= 2; ny *= 2
        return o / o.std()
def sellos(L, A, rng, n=10):
    """huellas de pincel: cerdas a lo largo, punta deshilachada; devuelve alfa y relieve en 24 giros"""
    out = []; R = int(np.hypot(L, A) / 2) + 3; yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    for g in range(24):
        t = np.pi * g / 24; u, v = xx * np.cos(t) + yy * np.sin(t), -xx * np.sin(t) + yy * np.cos(t); f = []
        for _ in range(n):
            c = np.convolve(rng.normal(0, 1, 64), [.25, .5, .25], 'same'); p = np.interp(v / A * 40 + 32 + 0 * u, np.arange(64), c); q = np.interp(v / A * 40 + 32, np.arange(64), rng.uniform(.72, 1.05, 64))
            v2 = v + A * .10 * np.sin(u / L * 3 + rng.uniform(0, 6))
            m = np.clip((A / 2 - np.abs(v2)) / 1.2 + .5, 0, 1) * np.clip((L / 2 * q - np.abs(u)) / max(1.5, L * .10) + .3, 0, 1)
            m = m * np.clip(1.0 + .22 * p - .35 * np.clip(u / L + .5, 0, 1), .15, 1); f.append((m, (.6 + .4 * p) * m))
        out.append(f)
    return out, R
def pinta(T, ang, capas, rng, detalle=None, jit=.035):
    """capas: (largo, ancho, cobertura, opacidad). T: boceto; ang: dirección de la pincelada; detalle: dónde insistir con pincel fino"""
    C = cv2.GaussianBlur(T, (0, 0), 9) * .8; Z = np.zeros((H, W), np.float32); C = C.copy()
    for L, A, cob, op, fino in capas:
        S, R = sellos(L, A, rng); n = int(W * H / (L * A) * cob); B = cv2.GaussianBlur(T, (0, 0), max(.6, A * .22))
        px, py = rng.integers(0, W, n), rng.integers(0, H, n)
        if fino and detalle is not None: k = rng.random(n) < detalle[py, px]; px, py = px[k], py[k]; n = len(px)
        t = ((ang[py, px] + rng.normal(0, .16, n)) % np.pi / np.pi * 24).round().astype(int) % 24
        col = B[py, px] * (1 + rng.normal(0, jit * 1.6, (n, 1))) + rng.normal(0, jit * .32, (n, 3)); e = rng.integers(0, 10, n)
        for x, y, g, c, q in zip(px, py, t, col.astype(np.float32), e):
            m, z = S[g][q]; x0, y0, x1, y1 = max(x - R, 0), max(y - R, 0), min(x + R + 1, W), min(y + R + 1, H)
            a = slice(y0 - y + R, y1 - y + R), slice(x0 - x + R, x1 - x + R); w = slice(y0, y1), slice(x0, x1); mm = m[a] * op
            C[w] += (c - C[w]) * mm[..., None]; Z[w] += (z[a] * min(1, A / 14) - Z[w]) * mm
    return C, Z
def barniz(C, Z, rng, R, cra=.5, vin=.55):
    """relieve de la pasta, trama del lienzo, craquelado fino, pátina cálida y orillas quemadas"""
    z = cv2.GaussianBlur(Z, (0, 0), .7); luz = np.clip(-(cv2.Sobel(z, cv2.CV_32F, 1, 0) + cv2.Sobel(z, cv2.CV_32F, 0, 1)) * .10, -.16, .2)
    C = C * (1 + luz)[..., None] + np.clip(luz, 0, 1)[..., None] * .10
    tr = np.sin(X * 2.1 + .6 * R(40, oct=1)) * .5 + np.sin(Y * 2.1 + .6 * R(40, oct=1)) * .5; C = C * (1 + .022 * tr)[..., None]
    C = C * (1 + .05 * R(5, oct=5))[..., None] * np.float32([1.03, 1., .93])
    d = np.minimum(np.minimum(X, W - 1 - X) / W, np.minimum(Y, H - 1 - Y) / W); return np.clip(C * (1 - vin * (1 - s(-.04, .36, d + .03 * R(4, oct=3))))[..., None], 0, 1)
def guarda(C, n, q=80):
    i = Image.fromarray((C * 255).astype(np.uint8)); i.save(f'assets/oleo-{n}.webp', quality=q, method=6); print(n, os.path.getsize(f'assets/oleo-{n}.webp') // 1024, 'KB')

def cortina():
    rng = np.random.default_rng(21); R = Ruido(21)
    # terciopelo recogido arriba a la derecha: los pliegues nacen del nudo y caen abriéndose
    ax, ay = 1.12, -.34; dx, dy = U - ax, V - ay; th = np.arctan2(-dx, dy); r = np.hypot(dx, dy)
    q = th * 15 + .55 * R(2.2, 1.4, 2) + .16 * np.sin(r * 5 + 3 * th) ; q2 = q * 2.37 + 1.1 * R(2, 1.2, 2)
    pl = np.abs(np.sin(q)) ** .75 * .72 + np.abs(np.sin(q2)) * .28 * s(.2, 1.2, r)
    gx = cv2.Sobel(cv2.GaussianBlur(pl.astype(np.float32), (0, 0), 4), cv2.CV_32F, 1, 0, ksize=5) ; gx /= np.abs(gx).max()
    L = .16 + .42 * pl ** 1.5 - 1.2 * gx * .55 + .05 * R(5, 3, 3); L *= .62 + .38 * s(1.9, .2, V) ; L *= .72 + .4 * np.exp(-((U - .3) ** 2 + (V - .5) ** 2) / .5)
    T = rampa(np.clip(L, 0, 1), ['#0d0304', '#2a0708', '#4e0c0d', '#74140f', '#983023', '#b9573a'])
    ang = np.arctan2(cv2.Sobel(cv2.GaussianBlur(th.astype(np.float32), (0, 0), 3), cv2.CV_32F, 1, 0), -cv2.Sobel(cv2.GaussianBlur(th.astype(np.float32), (0, 0), 3), cv2.CV_32F, 0, 1))
    # galón dorado con flores en la orilla de la tela
    c0 = .845 + .05 * np.sin(q * 0 + r * 7) ; gal = np.exp(-((th - c0 * .98 - .012 * np.sin(r * 46)) * r / .020) ** 2) * 0
    C, Z = pinta(np.clip(T, 0, 1), ang, [(120, 34, 3, .8, 0), (80, 18, 3, .75, 0), (46, 9, 2.6, .7, 0), (26, 5, 1.6, .6, 0)], rng)
    guarda(barniz(C, Z, rng, R, .45, .5), 'cortina')

def cielo():
    rng = np.random.default_rng(8); R = Ruido(8)
    mx, my, mr = .735, .30, .058; d = np.hypot(U - mx, V - my); wx, wy = .035 * R(4, 6, 5), .022 * R(5, 8, 5)
    def nubes(nx, ny, cob, k):
        # cúmulos: ruido plegado (bordes redondos), luz propia según hacia dónde queda la luna
        q = sum(.55 ** o * (1 - 1.5 * np.abs(cv2.resize(rng.normal(0, .55, (int(ny * 2 ** o * H / W) + 3, int(nx * 2 ** o) + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC))) for o in range(6)) / 2.0
        q = cv2.remap(q.astype(np.float32), X + k * wx * W, Y + k * wy * W, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); den = s(.30, .74, q + cob)
        e = 26 / np.maximum(d, .12); lx, ly = (mx - U) * e, (my - V) * e; g = cv2.GaussianBlur(q, (0, 0), 3); lz = g - cv2.remap(g, X + lx, Y + ly, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        return den.astype(np.float32), np.clip(.5 + 2.6 * lz, 0, 1)
    T = rampa(np.clip(V / 1.78 + .04 * R(3, 6, 4), 0, 1), ['#0f161e', '#1a2735', '#263a52', '#2f4460', '#454a5c', '#64503f', '#2a2018'])
    cer_ = np.exp(-d / .30)
    for nx, ny, cob, op in ((2.0, 4.6, -.17 + .17 * np.exp(-((V - .42) / .16) ** 2) + .14 * np.exp(-((V - 1.12) / .16) ** 2), .75), (2.8, 6.5, -.29 + .24 * np.exp(-((V - .62) / .10) ** 2) - .3 * np.exp(-(d / .09) ** 2), .9)):
        den, lz = nubes(nx, ny, cob, 1.2); t = np.clip(.08 + .42 * lz + .50 * cer_ + .12 * s(.9, 1.35, V), 0, 1)
        c = rampa(t, ['#222832', '#3b414c', '#5f5a53', '#8d7a5c', '#bfa576', '#ead6a2']); den = den * op; T = T * (1 - den[..., None]) + c * den[..., None]
    T += (np.exp(-np.clip(d - mr, 0, 9) / .09) * .20)[..., None] * np.float32([1, .84, .52])
    luna = s(mr + .003, mr - .004, d) * (1 - .55 * den * s(my + .005, my + .05, V)); lt = rampa(np.clip(.74 + .12 * R(14, oct=3) - 2.6 * (U - mx) - 1.5 * (V - my), 0, 1), ['#a88a55', '#d9bd80', '#f0dca6', '#fbeecb']); T = T * (1 - luna[..., None]) + lt * luna[..., None]
    # ciudad y cipreses al fondo
    sil = np.zeros((H, W), np.float32); hor = 1.52 + .02 * np.sin(U * 9) + .012 * R(9, oct=3)
    def torre(x, w, y): return s(.002, -.002, np.abs(U - x) - w) * (V > y)
    def cup(x, w, y): return (np.hypot((U - x) / w, (V - y) / (w * 1.05)) < 1) | ((np.abs(U - x) < w * .06) & (V > y - w * 1.6) & (V < y))
    lej = np.maximum.reduce([torre(.17, .030, 1.27), torre(.17, .036, 1.35), cup(.17, .031, 1.275).astype(np.float32), cup(.33, .075, 1.45).astype(np.float32), torre(.33, .078, 1.45), torre(.45, .02, 1.40), cup(.45, .021, 1.40).astype(np.float32), torre(.60, .05, 1.47), torre(.24, .05, 1.44)])
    lej = cv2.GaussianBlur(np.maximum(lej, s(-.004, .004, V - hor)), (0, 0), 1.6); lc = rampa(np.clip(.50 + .16 * R(26, 20, 4) - 1.5 * (V - 1.36) + .12 * R(5, 3, 2), 0, 1), ['#17120f', '#2b2119', '#46362a', '#665038'])
    T = T * (1 - .80 * lej[..., None]) + lc * .80 * lej[..., None]
    cer = np.zeros((H, W), np.float32)
    for x, w, y in ((.035, .030, 1.22), (.095, .022, 1.33), (.80, .030, 1.30), (.875, .040, 1.12), (.96, .036, 1.22)):
        t = np.clip((V - y) / (1.78 - y), 0, 1); cer = np.maximum(cer, s(.006, -.006, np.abs(U - x + .004 * R(30, 30, 2)) - w * np.sqrt(t) * (1.25 - .5 * t)) * s(0, .03, t))
    cer = np.maximum(cer, s(-.01, .03, V - 1.63 + .02 * R(12, oct=3))); T = T * (1 - cer[..., None]) + rampa(np.clip(.4 + .22 * R(30, 14, 3), 0, 1), ['#0b0d08', '#1c2112', '#343a1e']) * cer[..., None]
    ang = .55 * R(5, 8, 3) + .10; ang = np.where(cer > .4, 1.5 + .3 * R(20, oct=2), np.where(lej > .5, 1.57, ang)); gi = np.arctan2(V - my, U - mx) + np.pi / 2; k = s(.10, .07, d); ang = ang * (1 - k) + gi * k
    det = np.clip(s(.16, .09, d) + (V > 1.2) * .9 + .02, 0, 1)
    C, Z = pinta(np.clip(T, 0, 1), ang.astype(np.float32), [(80, 34, 3, .8, 0), (42, 17, 4, .78, 0), (24, 9, 3, .7, 0), (16, 5, 4, .75, 1), (10, 3, 3, .7, 1)], rng, det, .055)
    guarda(barniz(C, Z, rng, R, .5, .42), 'cielo')

def rosa(P, cx, cy, r, tono, rng, giro):
    """rosa antigua: pétalos en capas, de fuera hacia el corazón"""
    os_, md, lz = tono; yy, xx = np.mgrid[-int(r * 1.5):int(r * 1.5) + 1, -int(r * 1.5):int(r * 1.5) + 1].astype(np.float32); x0, y0 = int(cx) - int(r * 1.5), int(cy) - int(r * 1.5)
    c = np.zeros(xx.shape + (3,), np.float32); al = np.zeros(xx.shape, np.float32)
    for k, (d, n, t) in enumerate(((.62, 7, .60), (.46, 6, .52), (.30, 5, .44), (.17, 4, .32), (.05, 3, .22))):
        for j in rng.permutation(n):
            a = giro + 6.283 * j / n + k * .7 + rng.normal(0, .30); dd = d * rng.uniform(.8, 1.15); px, py = dd * r * np.cos(a) - k * r * .02, dd * r * np.sin(a) * .84 - k * r * .035
            u, v = (xx - px) * np.cos(a) + (yy - py) * np.sin(a), -(xx - px) * np.sin(a) + (yy - py) * np.cos(a); R_ = t * r * rng.uniform(.82, 1.2)
            q = np.hypot(u / R_, v / (R_ * 1.12)) + .06 * np.sin(np.arctan2(v, u) * 5 + j); m = np.clip((1 - q) * R_ / 1.6 + .5, 0, 1)
            sh = np.clip(.50 + .55 * u / R_ - .28 * (xx + yy) / (r * 1.5) - .04 * k, 0, 1); fi = np.exp(-((q - .90) / .08) ** 2) * np.clip(.65 - .5 * (np.cos(a) + np.sin(a)), 0, 1) * .6
            t_ = np.clip(sh * .8 + fi, 0, 1)[..., None]; col = np.where(t_ < .5, os_ + (md - os_) * t_ * 2, md + (lz - md) * (t_ * 2 - 1)); som = np.clip((1.16 - q) / .2, 0, 1) * (1 - m) * .35 * (al > .3)
            c = c * (1 - som[..., None]); c = c * (1 - m[..., None]) + col * m[..., None]; al = np.maximum(al, m)
    c = c * np.clip(1.06 - .34 * (xx + 1.25 * yy) / r - .25 * np.hypot(xx, yy) ** 2 / r ** 2, .28, 1.2)[..., None]   # la luz de la luna entra por arriba a la izquierda
    q = r * .07; m1, m2 = cv2.resize(rng.normal(0, q, (7, 7)).astype(np.float32), xx.shape[::-1], interpolation=cv2.INTER_CUBIC), cv2.resize(rng.normal(0, q, (7, 7)).astype(np.float32), xx.shape[::-1], interpolation=cv2.INTER_CUBIC)
    gx, gy = np.meshgrid(np.arange(xx.shape[1], dtype=np.float32), np.arange(xx.shape[0], dtype=np.float32)); c = cv2.remap(c * al[..., None], gx + m1, gy + m2, cv2.INTER_LINEAR); al = cv2.remap(al, gx + m1, gy + m2, cv2.INTER_LINEAR); c = c / np.maximum(al, .02)[..., None]
    a0, b0, a1, b1 = max(y0, 0), max(x0, 0), min(y0 + xx.shape[0], H), min(x0 + xx.shape[1], W)
    if a0 >= a1 or b0 >= b1: return
    w = slice(a0, a1), slice(b0, b1); z = slice(a0 - y0, a1 - y0), slice(b0 - x0, b1 - x0); P[w] = P[w] * (1 - al[z][..., None]) + c[z] * al[z][..., None]
def hoja(P, cx, cy, L, a, col, rng):
    n = int(L * .75) + 2; x0, y0, x1, y1 = max(int(cx) - n, 0), max(int(cy) - n, 0), min(int(cx) + n, W), min(int(cy) + n, H)
    if x0 >= x1 or y0 >= y1: return
    xx, yy = X[y0:y1, x0:x1] - cx, Y[y0:y1, x0:x1] - cy; u, v = xx * np.cos(a) + yy * np.sin(a), -xx * np.sin(a) + yy * np.cos(a); t = u / L + .5; v = v + L * .10 * np.sin(t * 3)
    b = L * .29 * np.clip(np.sin(np.pi * np.clip(t, 0, 1) ** .8), 0, 1); m = np.clip(b - np.abs(v) + .4, 0, 1) * (t > 0) * (t < 1)
    k = np.where(v < 0, 1.18, .72) * (1 - .10 * np.abs(np.sin(t * 22 + np.sign(v) * v * .3))) + .5 * np.exp(-(v / 1.1) ** 2); P[y0:y1, x0:x1] = P[y0:y1, x0:x1] * (1 - m[..., None]) + (col * k[..., None]) * m[..., None]
def jardin():
    rng = np.random.default_rng(5); R = Ruido(5); f = R(4, 4, 5)
    lz = np.exp(-(((U - .5) / .42) ** 2 + ((V - .72) / .62) ** 2)); T = rampa(np.clip(.22 + .30 * lz + .12 * f, 0, 1), ['#0b0c06', '#1b2010', '#2f3719', '#454f26', '#626a38'])
    masa = np.clip(1.25 - 1.15 * np.minimum(np.minimum(U, 1 - U) / .30, np.minimum(V, 1.78 - V) / .42) + .16 * R(5, oct=3), 0, 1)   # el follaje cierra en las orillas, el centro respira
    ho = [hx(c) for c in ('#11150a', '#1b210f', '#2a3217', '#3b4520', '#525a2c', '#6e6c3a')]
    for k, (n, l0) in enumerate(((1500, 78), (1700, 64), (1500, 54), (900, 46))):
        px, py = rng.integers(0, W, n), rng.integers(0, H, n); pr = masa[py, px] * (1, .85, .6, .42)[k] - .06; gru = R(7, oct=2)[py, px]
        for x, y, p, gg in zip(px, py, pr, gru):
            if rng.random() < p and (k < 2 or gg > -.1): hoja(T, x, y, l0 * rng.uniform(.7, 1.25), rng.uniform(0, 6.28), ho[min(5, max(0, k + int(rng.integers(0, 3)) - (1 if y > H * .6 else 0)))] * rng.uniform(.8, 1.15) * np.clip(1 + .22 * gg, .55, 1.4), rng)
        T = T * (1 - .16 * (k < 3)) ; T = cv2.GaussianBlur(T, (0, 0), (3.5, 2.2, 1.2, .8)[k])   # lo lejano se hunde y se desenfoca
    ro = [tuple(hx(c) for c in t) for t in (('#5a1f1c', '#c07868', '#f2cdb4'), ('#4a0f10', '#93302a', '#d47a62'), ('#6a4a2c', '#d2b088', '#fbeed2'), ('#6b3a1c', '#cc9150', '#f2d79a'))]
    F = [(75, 1575, 92, 0), (225, 1672, 104, 2), (70, 1722, 80, 1), (372, 1742, 66, 0), (142, 1455, 54, 1), (318, 1590, 42, 3), (28, 1440, 40, 2), (940, 1640, 88, 1), (838, 1728, 72, 0), (962, 1520, 52, 2), (725, 1765, 44, 2), (905, 80, 86, 0), (775, 45, 56, 2), (965, 205, 56, 1), (850, 185, 38, 3), (690, 25, 34, 1), (42, 62, 52, 1), (142, 30, 38, 0)]
    for x, y, r, t in F:
        for _ in range(9): a = rng.uniform(0, 6.28); hoja(T, x + r * 1.05 * np.cos(a), y + r * 1.05 * np.sin(a), r * rng.uniform(.8, 1.15), a, ho[int(rng.integers(2, 6))], rng)
        rosa(T, x, y, r * .92, ro[t], rng, rng.uniform(0, 6))
    g = cv2.GaussianBlur(cv2.cvtColor(np.clip(T, 0, 1), cv2.COLOR_RGB2GRAY), (0, 0), 3); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    b = lambda q: cv2.GaussianBlur(q, (0, 0), 5); ang = .5 * np.arctan2(2 * b(gx * gy), b(gx * gx) - b(gy * gy)) + np.pi / 2
    C, Z = pinta(np.clip(T, 0, 1), ang, [(90, 30, 2.5, .8, 0), (44, 15, 3, .8, 0), (26, 9, 4, .72, 0), (17, 5, 4, .62, 1)], rng, np.clip(masa * 1.3 + .12, 0, 1))
    guarda(np.clip(barniz(C, Z, rng, R, .4, .38) * np.float32([1.22, 1.16, 1.12]), 0, 1), 'jardin')
t = time.time(); {'cortina': cortina, 'jardin': jardin, 'cielo': cielo}[sys.argv[1]](); print(round(time.time() - t), 's')
