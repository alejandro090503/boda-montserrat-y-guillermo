# Dama, caballero y disco de vinil al óleo, por código, con el pincel de h_oleo.py.   python _src/l_figuras_oleo.py dama|caballero|disco
import sys, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
Q = sys.argv[1]; TAM = {'disco': (480, 480)}.get(Q, (900, 1364))
src = open('_src/h_oleo.py', encoding='utf-8').read().replace('W, H = 1000, 1780', 'W, H = %d, %d' % TAM).replace('os.chdir(', '(lambda *_: 0)(')
exec(src[:src.index('t = time.time(); {')])
rng = np.random.default_rng(4); R = Ruido(4); K = 0.9 * .88; OX, OY = W / 2 - 500 * K, H / 2 - 748 * K; SX, DY = 1., 0.; X0, Y0 = X, Y   # medidas en un lienzo de 1000; SX ensancha el cuerpo, DY baja la cabeza
bl = lambda q, k: cv2.GaussianBlur(q.astype(np.float32), (0, 0), k)
def curva(p, cerrada=True):
    p = np.float32(p); p = np.stack([(500 + (p[:, 0] - 500) * SX) * K + OX, (p[:, 1] + DY) * K + OY], 1); n = len(p); o = []
    for i in range(n if cerrada else n - 1):
        g = (lambda j: p[j % n]) if cerrada else (lambda j: p[min(max(j, 0), n - 1)]); a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        for t in np.linspace(0, 1, 14, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.float32(o)
def masc(p): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(curva(p) * 16)], 255, cv2.LINE_AA, 4); return m.astype(np.float32) / 255
def tubo(p):  # brazos y dedos: puntos (x, y, radio)
    p = np.float32(p); m = np.zeros((H, W), np.uint8); xs = curva(p[:, :2], False); rs = np.interp(np.linspace(0, 1, len(xs)), np.linspace(0, 1, len(p)), p[:, 2]) * K * (SX + 1) / 2
    for (x, y), r in zip(xs, rs): cv2.circle(m, (int(x * 16), int(y * 16)), int(r * 16), 255, -1, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255
def eli(cx, cy, a, b, g=0): g = np.radians(g); t = np.linspace(0, 2 * np.pi, 16, endpoint=False); return masc([(cx + a * np.cos(q) * np.cos(g) - b * np.sin(q) * np.sin(g), cy + a * np.cos(q) * np.sin(g) + b * np.sin(q) * np.cos(g)) for q in t])
def luz(m, vol, rel=0, base=0):
    d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5); v = vol * K; h = bl(v * np.sqrt(np.clip(1 - (1 - np.minimum(d / v, 1)) ** 2, 0, 1)), max(1.2, v * .10)) + rel
    gx, gy = cv2.Sobel(np.float32(h), cv2.CV_32F, 1, 0) / 8, cv2.Sobel(np.float32(h), cv2.CV_32F, 0, 1) / 8; return np.clip((.62 * gx + .50 * gy + .58) / np.sqrt(1 + gx * gx + gy * gy) * .92 + base, 0, 1)
def pon(T, m, cs, vol, rel=0, base=0, sombra=.45, sd=9):
    s_ = bl(np.roll(np.roll(m, int(sd * .8), 1), sd, 0), sd * .8) * sombra; T = T * (1 - s_ * (1 - m) * T.max(-1).clip(0, 1) ** 0)[..., None]
    c = rampa(luz(m, vol, rel, base), cs); return T * (1 - m[..., None]) + c * m[..., None]
def mancha(T, m, c, a): m = np.clip(m * a, 0, 1)[..., None]; return T * (1 - m) + hx(c) * m
def fondo(cl, cx=.40, cy=.34):
    d = np.hypot((U - cx - .08) / .62, (V - cy) / .72); f = R(3, 4, 5); t = np.clip(.78 * np.exp(-d * 1.25) + .07 * f, 0, 1); T = rampa(t, cl)
    global X, Y
    pi = s(1.335, 1.40, V + .008 * R(6, 6, 3)); T = T * (1 - pi[..., None]) + rampa(np.clip(.42 + .12 * R(10, 24, 3) - .5 * np.abs(U - .45), 0, 1), ['#120a06', '#2c1a0f', '#573a20', '#8a6237']) * pi[..., None]
    caja = lambda x0, x1, y0, y1: s(x0 - .004, x0 + .004, U) * s(x1 + .004, x1 - .004, U) * s(y0 - .004, y0 + .004, V) * s(y1 + .004, y1 - .004, V)
    PI = ['#1d130a', '#4a3318', '#83602f', '#b48b4c', '#dcbd80']; u = (U - .165) / .085
    T = pon(T, caja(.08, .25, -.1, 1.25), PI, 60, 3.2 * np.sin(np.arcsin(np.clip(u, -1, 1)) * 8) + 1.2 * R(12, 12, 3), -.12, .5, 14)
    for a_, b_, c_, d_ in ((.065, .265, 1.21, 1.25), (.05, .28, 1.25, 1.275), (.03, .30, 1.275, 1.40)): T = pon(T, caja(a_, b_, c_, d_), PI, 16, R(12, 12, 3), -.08, .5, 8)
    b_ = .80 - .10 * np.cos(V * 2.6) + .012 * np.sin(V * 17); m = s(b_ - .004, b_ + .004, U) * s(1.30, 1.28, V + .02 * np.sin(U * 40)); q = (U - b_) * (46 - 14 * V) + 1.2 * R(2, 1.5, 2)
    T = pon(T, m, ['#0d0304', '#2a0708', '#560e0e', '#7f1a14', '#a63a28'], 40, bl((np.sin(q) + .4 * np.sin(q * 2.1)) * 11, 3), -.14, .6, 16)
    ro_ = [tuple(hx(c) for c in t) for t in (('#5a1f1c', '#c07868', '#f2cdb4'), ('#6a4a2c', '#d2b088', '#fbeed2'), ('#6b3a1c', '#cc9150', '#f2d79a'))]; hj = [hx(c) for c in ('#1b210f', '#2a3217', '#3b4520', '#525a2c')]; T = np.float32(T)
    for x, y, r_, t in ((.17, 1.17, 44, 0), (.27, 1.24, 50, 1), (.20, 1.30, 46, 2), (.33, 1.33, 40, 0), (.10, 1.23, 36, 1), (.74, 1.33, 42, 0), (.83, 1.27, 46, 1), (.80, 1.36, 36, 2)):
        for _ in range(9): g = rng.uniform(0, 6.28); hoja(T, x * W + r_ * 1.1 * np.cos(g), y * W + r_ * 1.1 * np.sin(g), r_ * rng.uniform(.9, 1.4), g, hj[int(rng.integers(0, 4))], rng)
        rosa(T, x * W, y * W, r_ * .85, ro_[t], rng, rng.uniform(0, 6))
    X, Y = X0 - OX, Y0 - OY; return T
PIEL = ['#4a2114', '#8a4a30', '#c4835c', '#e6b78e', '#f8dcb8']
def cara(T, cx, cy, e, hombre=False):
    """rasgos sueltos, de pintura: cuencas, cejas, nariz en sombra, labios y rubor. e: escala"""
    k = lambda x, y, a, b, g=0: eli(cx + x * e, cy + y * e, a * e, b * e, g)
    T = mancha(T, bl(k(30, 10, 22, 52), 9), '#7a3c26', .42)
    for x in (-23, 14): T = mancha(T, bl(k(x, -8, 13, 8), 3), '#7a4029', .55)
    tr = lambda p, z=.8: bl(tubo([(cx + x * e, cy + y * e, w * e) for x, y, w in p]), z)
    for g in (-1, 1): c_ = -23 if g < 0 else 15; T = mancha(T, tr([(c_ + 12 * g, -17, 1), (c_ + 3 * g, -21.5, 1.9 if hombre else 1.3), (c_ - 11 * g, -19, 1.8 if hombre else 1.2)]), '#2a140c', .8 if hombre else .7)
    for x in (-23, 15):
        if hombre: T = mancha(T, bl(k(x, -7.5, 7, 2.6), .8), '#e6cdb0', .5); T = mancha(T, bl(k(x - 1.5, -7.5, 3.2, 3), .8), '#1c0f0a', .9); T = mancha(T, tr([(x - 9, -7.5, .9), (x, -11, 1.3), (x + 9, -7.5, .9)]), '#1c0f0a', .75)
        else: T = mancha(T, bl(k(x, -9.5, 9, 5), 1.6), '#edc09a', .75); T = mancha(T, tr([(x - 9.5, -7, .9), (x, -3.2, 1.5), (x + 9.5, -7, .9)]), '#1c0f0a', .85)
    T = mancha(T, bl(k(0, 6, 4, 15, 6), 2.2), '#8e4d33', .55); T = mancha(T, bl(k(-7, 5, 2.6, 13, 4), 1.6), '#fbe6c8', .7); T = mancha(T, bl(k(-4, 19, 8, 3), 1.6), '#7c3b27', .6)
    T = mancha(T, bl(k(-32, 14, 10, 9), 5), '#d9705a', .30 if hombre else .55); T = mancha(T, bl(k(20, 14, 10, 9), 5), '#b9553f', .25 if hombre else .45)
    lb = ('#8a4838', '#b06a55') if hombre else ('#8e1f22', '#c94a46')
    T = mancha(T, tr([(-16, 32, 1.4), (-9, 31.5, 2.6), (-4, 32.5, 2.4), (1, 31.5, 2.6), (8, 32, 1.4)]), lb[0], .8); T = mancha(T, tr([(-13, 34, 1.3), (-4, 36.5, 3), (5, 34, 1.3)], 1), lb[1], .8); T = mancha(T, tr([(-18, 31, .8), (-4, 34.3, .8), (10, 31, .8)]), '#4a1512', .6)
    return mancha(T, bl(k(-5, 45, 10, 3), 2.5), '#8a4a30', .5)
def pelo(T, m, cs, foco, n=9):
    a = np.arctan2(Y - foco[1] * K, X - foco[0] * K); r = np.hypot(Y - foco[1] * K, X - foco[0] * K); return pon(T, m, cs, 26, 2.2 * np.sin(a * n + r * .05 + .8 * R(8, oct=2)), -.02, .5, 5)
def acaba(T, fig, fino, n):
    global X, Y; X, Y = X0, Y0; fig = cv2.dilate(np.float32(fig), np.ones((13, 13)))
    T = np.clip(T, 0, 1); g = bl(cv2.cvtColor(np.float32(T), cv2.COLOR_RGB2GRAY), 1.6); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1); b = lambda q: bl(q, 4)
    ang = .5 * np.arctan2(2 * b(gx * gy), b(gx * gx) - b(gy * gy)) + np.pi / 2; fo = bl(fig, 2) < .25; ang = np.where(fo, .7 + .5 * R(4, oct=2), ang); ang = np.where(fo & (U < .262) & (V < 1.2) & (U > .07), np.pi / 2 + .04 * R(9, oct=2), ang)
    C, Z = pinta(T, ang, [(84, 30, 3, .8, 0), (40, 14, 3.5, .8, 0), (22, 8, 6, .8, 1), (13, 4.5, 9, .8, 1)], rng, np.clip(bl(fig, 3) * 1.3, .25, 1), .03)
    C2, Z2 = pinta(T, ang, [(9, 3.4, 9, .85, 0)], rng, None, .022); f = np.clip(bl(fino, 4), 0, 1)[..., None]; C = C * (1 - f) + (C2 * .55 + T * .45) * f
    C = barniz(C, Z * (1 - .6 * f[..., 0]), rng, R, 0, .38); i = Image.fromarray((np.clip(C * 1.06, 0, 1) * 255).astype(np.uint8)); i.save(f'_src/{n}-oleo.png'); i.resize((540, 818), Image.LANCZOS).save(f'assets/{n}-oleo.webp', quality=86, method=6); print(n, os.path.getsize(f'assets/{n}-oleo.webp') // 1024, 'KB')

def dama():
    global DY
    T = fondo(['#120c08', '#2f2013', '#5c4326', '#93713f', '#c9a566']); AZ = ['#060a16', '#101d3a', '#20386a', '#3f62a0', '#86a6d2', '#dce8f4']; PE = ['#140a06', '#2f180d', '#5a3118', '#9a6231', '#d8a45e']
    T = mancha(T, bl(eli(560, 1425, 330, 34), 18), '#0b0604', .75)
    # falda de satén: pliegues que nacen en la cintura
    fa = masc([(446, 662), (500, 676), (556, 662), (590, 760), (640, 930), (700, 1120), (770, 1290), (850, 1400), (800, 1436), (640, 1448), (480, 1444), (320, 1440), (215, 1412), (262, 1290), (320, 1110), (372, 930), (412, 770)])
    a = np.arctan2(X - 500 * K, Y - 520 * K); r = np.hypot(X - 500 * K, Y - 520 * K); q = a * 25 + .9 * R(3, 2, 2) ; pl = (.62 * np.sin(q * .62) + .34 * np.sin(q * 1.35 + 1.5 * R(3, 1.6, 2)) + .10 * np.sin(q * 3.1)) * r * .062
    T = pon(T, fa, AZ, 110, bl(pl, 3), -.15, .5, 14)
    DY = 24; T = pelo(T, eli(545, 262, 46, 42), PE, (520, 270)); T = pelo(T, eli(508, 285, 62, 62), PE, (560, 280)); DY = 0
    cu = masc([(474, 360), (477, 412), (458, 440), (420, 456), (390, 478), (392, 540), (500, 590), (608, 540), (610, 478), (580, 456), (540, 440), (525, 412), (530, 360)])
    br = np.maximum(tubo([(408, 486, 25), (392, 560, 24), (388, 634, 20), (424, 698, 16), (478, 740, 11)]), tubo([(592, 486, 25), (608, 560, 24), (612, 634, 20), (578, 698, 16), (528, 742, 11)]))
    T = pon(T, np.maximum(cu, br), PIEL, 27, 0, .03, .5, 9)
    T = mancha(T, bl(eli(512, 412, 26, 16), 7), '#6e3520', .55); T = mancha(T, bl(tubo([(440, 462, 2.5), (490, 472, 3)]), 3), '#a8623f', .45); T = mancha(T, bl(tubo([(514, 472, 3), (562, 462, 2.5)]), 3), '#8e4d33', .45)
    co = masc([(410, 512), (440, 502), (474, 516), (502, 530), (530, 516), (564, 502), (594, 512), (580, 580), (562, 640), (560, 672), (500, 684), (442, 672), (440, 640), (424, 580)]); T = pon(T, co, AZ, 60, 1.6 * np.sin((X - 500 * K) * .16 + .012 * (Y - 600 * K)) + 5 * np.exp(-(((X - 455 * K) / 34) ** 2 + ((Y - 552 * K) / 34) ** 2)) * 3 + 14 * np.exp(-(((X - 548 * K) / 34) ** 2 + ((Y - 552 * K) / 34) ** 2)), -.08, .4)
    for p in ([(374, 522, 17), (400, 528, 22), (448, 532, 20), (500, 550, 15)], [(500, 550, 15), (552, 532, 20), (600, 528, 22), (626, 522, 17)]): T = pon(T, tubo(p), AZ, 20, 1.4 * np.sin(X * .22 + Y * .3), .02, .5, 6)
    T = pon(T, tubo([(444, 668, 8), (500, 680, 9), (558, 668, 8)]), ['#4a2c0c', '#8d6426', '#d2a24e', '#fbe7ae'], 9, 0, .05, .4, 4)
    for p in ([(470, 740, 11), (500, 756, 12), (524, 764, 8)], [(536, 742, 11), (508, 762, 11), (486, 772, 7)]): T = pon(T, tubo(p), PIEL, 11, 0, .04, .4, 4)
    for x, y, r_, c in ((482, 726, 17, 1), (516, 718, 19, 0), (500, 744, 16, 0), (540, 736, 13, 1)): T = pon(T, eli(x, y, r_, r_), (['#5a1f1c', '#a85a4c', '#e2a892', '#fbe2d0'], ['#6b3a1c', '#b8793c', '#ecc37c', '#fdf0cc'])[c], r_, 1.8 * np.sin(np.hypot(X - x * K, Y - y * K) * .75 + 2 * np.arctan2(Y - y * K, X - x * K)), .04, .4, 4)
    DY = 24
    ro = masc([(460, 300), (468, 262), (500, 246), (534, 262), (546, 300), (540, 340), (520, 370), (500, 379), (482, 370), (464, 340)]); T = pon(T, ro, PIEL, 46, 0, .05, .5, 6); T = cara(T, 499, 316, .92)
    T = pelo(T, masc([(456, 318), (450, 270), (476, 232), (520, 226), (556, 252), (560, 300), (548, 340), (542, 300), (528, 268), (500, 258), (478, 272), (464, 296)]), PE, (540, 330), 12)
    for x, y in ((470, 246), (496, 232), (524, 234), (546, 250)): T = pon(T, eli(x, y, 9, 8), ['#7a3a30', '#d08e78', '#f6d7c2', '#fff4e4'], 8, 0, .06, .3, 3)
    for x in (460, 543): T = mancha(T, bl(eli(x, 346, 3.6, 6.5), .8), '#f3d58c', .95)
    DY = 0
    for t in np.linspace(-1, 1, 13): T = mancha(T, bl(eli(500 + 38 * t, 438 + 22 * (1 - t * t), 3.4, 3.4), .6), '#f6e3b0', .9)
    acaba(T, np.maximum.reduce([fa, co, cu, ro, eli(515, 280, 80, 80), eli(500, 640, 150, 180)]), eli(503, 336, 66, 84), 'dama')

def caballero():
    global SX, DY
    T = fondo(['#120c08', '#2f2013', '#5c4326', '#93713f', '#c9a566'], .38, .30); NE = ['#040405', '#0a0b0e', '#14161b', '#23272f', '#414853', '#7d858f']; PE = ['#0d0705', '#22120a', '#432513', '#7a4a26', '#b98148']; BL = ['#5b554c', '#a39a8a', '#dcd3c0', '#f8f2e4']
    T = mancha(T, bl(eli(545, 1420, 230, 26), 14), '#0b0604', .8)
    ar = lambda k: 2.6 * np.sin(Y * .045 * k + X * .06 + 1.4 * R(4, 6, 2)) + 1.6 * R(10, 14, 2)
    SX = 1.2; p1 = masc([(440, 770), (506, 780), (508, 860), (498, 1000), (492, 1160), (486, 1340), (488, 1378), (436, 1380), (430, 1330), (424, 1160), (418, 980), (420, 850)]); p2 = masc([(500, 780), (584, 770), (592, 860), (592, 990), (586, 1160), (584, 1330), (586, 1378), (530, 1380), (526, 1330), (520, 1160), (512, 1000), (502, 880)])
    for p, z in ((p2, [(528, 1372), (584, 1368), (612, 1396), (640, 1416), (626, 1430), (560, 1428), (528, 1412)]), (p1, [(434, 1372), (490, 1372), (494, 1412), (474, 1430), (410, 1432), (390, 1420), (412, 1398)])): T = pon(T, masc(z), ['#030303', '#0d0b0b', '#2a2524', '#8d8378', '#f0e4cc'], 16, 0, -.08, .5, 6); T = pon(T, p, NE, 36, ar(.8) * .8, -.06, .5, 8)
    SX = 1.1; cu = masc([(470, 350), (536, 350), (540, 420), (500, 440), (466, 420)]); T = pon(T, cu, PIEL, 30, 0, -.06)
    cm = masc([(462, 404), (500, 424), (544, 404), (566, 440), (548, 560), (516, 640), (488, 640), (462, 560), (440, 440)]); T = pon(T, cm, BL, 60, .5 * np.sin(X * .5), .10, .3, 4)
    for y in (490, 530, 572): T = mancha(T, bl(eli(503, y, 4, 4), .7), '#17130f', .9)
    SX = 1.13
    # brazo derecho de él, caído; el otro con la mano en el bolsillo
    T = pon(T, tubo([(392, 790, 15), (396, 818, 17), (404, 846, 11)]), PIEL, 15, 0, -.02, .5, 6); T = pon(T, tubo([(391, 772, 17), (391, 786, 17)]), BL, 17, 0, .05, .3, 3)
    T = pon(T, tubo([(402, 476, 40), (384, 580, 35), (380, 680, 27), (390, 768, 23)]), NE, 32, ar(1.3), -.02, .5, 9)
    ch = masc([(446, 414), (410, 430), (380, 456), (396, 560), (414, 660), (410, 760), (408, 846), (470, 862), (502, 830), (508, 700), (500, 640), (474, 560), (456, 480)]); c2 = masc([(554, 414), (592, 430), (624, 456), (612, 560), (594, 660), (604, 760), (612, 846), (556, 862), (510, 836), (494, 720), (504, 640), (534, 560), (550, 480)])
    T = pon(T, c2, NE, 95, ar(.6) * .7, -.04, .55, 9); T = pon(T, ch, NE, 95, ar(.6) * .7, .01, .55, 9)
    T = pon(T, tubo([(600, 476, 40), (636, 570, 36), (654, 650, 29), (628, 730, 26), (598, 778, 23)]), NE, 32, ar(1.3), -.05, .6, 9); T = mancha(T, bl(tubo([(566, 786, 4), (612, 768, 4)]), 1.5), '#030303', .9)
    SA = ['#08080a', '#1a1c21', '#3c414b', '#7e8590', '#d5d6d4']
    for p in ([(448, 412), (428, 450), (420, 486), (440, 498), (428, 516), (474, 596), (500, 650), (482, 570), (464, 490)], [(552, 412), (574, 450), (584, 486), (562, 498), (576, 516), (532, 596), (504, 650), (524, 570), (542, 490)]): T = pon(T, masc(p), SA, 14, 0, -.02, .55, 5)
    T = mancha(T, bl(eli(502, 668, 5, 5), .8), '#4d5059', .9); T = pon(T, masc([(574, 536), (582, 516), (592, 530), (602, 514), (606, 538)]), BL, 8, 0, .08, .4, 3)
    T = pon(T, eli(438, 528, 15, 14), ['#4a0f10', '#93302a', '#d47a62', '#f2cdb4'], 14, 1.6 * np.sin(np.hypot(X - 438 * K, Y - 528 * K) * .8 + 2 * np.arctan2(Y - 528 * K, X - 438 * K)), .06, .5, 4); T = pon(T, eli(452, 546, 12, 5, 50), ['#11150a', '#2a3217', '#525a2c', '#8f9152'], 5, 0, .04, .3, 3)
    for p in ([(502, 428), (470, 410), (456, 418), (458, 446), (470, 450)], [(502, 428), (536, 410), (550, 418), (548, 446), (536, 450)]): T = pon(T, masc(p), NE, 12, 0, .04, .5, 4)
    T = pon(T, eli(503, 429, 9, 10), NE, 9, 0, .08, .4, 3)
    SX = 1.; DY = 14
    T = pon(T, eli(552, 312, 9, 17), PIEL, 9, 0, -.1, .3, 3)
    ro = masc([(452, 290), (458, 246), (500, 226), (542, 246), (552, 290), (548, 336), (534, 368), (506, 388), (484, 382), (462, 356), (454, 326)]); T = pon(T, ro, PIEL, 48, 0, .04, .5, 6); T = cara(T, 500, 308, 1.02, True); T = mancha(T, bl(masc([(462, 340), (490, 372), (530, 366), (548, 330), (544, 372), (506, 396), (468, 372)]), 6), '#5a3423', .30)
    T = pelo(T, masc([(450, 296), (444, 256), (458, 222), (500, 205), (544, 216), (561, 252), (560, 304), (548, 296), (544, 262), (520, 244), (480, 250), (460, 264)]), PE, (420, 330), 14); DY = 0; SX = 1.15
    acaba(T, np.maximum.reduce([p1, p2, ch, c2, cm, ro, eli(520, 620, 170, 240), eli(505, 260, 80, 90), eli(510, 1400, 140, 40)]), eli(503, 310, 60, 96), 'caballero')

def disco():
    r = np.hypot(X - W / 2 + .5, Y - H / 2 + .5) / (W / 2); a = np.arctan2(Y - H / 2, X - W / 2); L = .20 + .10 * np.sin(r * 105) * (r > .45) + .10 * R(6, oct=3)
    T = rampa(np.clip(L, 0, 1), ['#080504', '#1c110c', '#3a2417', '#6e4a2c', '#a87a48'])
    for q in (.60, .76): T = mancha(T, np.exp(-((r - q) / .008) ** 2), '#050302', .8)
    oro = rampa(np.clip(.5 + .28 * np.sin(a * 2 + .6) + .16 * R(9, oct=3), 0, 1), ['#4a2c0c', '#8d6426', '#d2a24e', '#fbe7ae'])
    for q, g in ((.955, .042), (.415, .022)): m = s(g, g * .6, np.abs(r - q)); T = T * (1 - m[..., None]) + oro * m[..., None]
    m = s(.41, .395, r); T = T * (1 - m[..., None]) + rampa(np.clip(.62 + .13 * R(7, oct=3) - .22 * (r / .4) ** 3, 0, 1), ['#8d6a3c', '#cfae78', '#f3e0b8', '#fff4d8']) * m[..., None]
    g = Image.open('assets/gm.webp').convert('RGBA').getchannel('A'); n = int(W * .27); g = g.resize((int(n * g.width / g.height), n), Image.LANCZOS); M = Image.new('L', (W, H)); M.paste(g, ((W - g.width) // 2, (H - g.height) // 2)); M = cv2.dilate(np.asarray(M), np.ones((3, 3))).astype(np.float32) / 255
    C, Z = pinta(np.clip(T, 0, 1), a + np.pi / 2, [(40, 13, 3, .8, 0), (26, 6, 5, .75, 0), (14, 3.6, 6, .7, 0)], rng, None, .05); C = C * (1 - .92 * M[..., None]) + hx('#6b0c10') * (.92 * M[..., None])
    z = bl(Z, .7); C = np.clip(C * (1 + np.clip(-(cv2.Sobel(z, cv2.CV_32F, 1, 0) + cv2.Sobel(z, cv2.CV_32F, 0, 1)) * .1, -.16, .2))[..., None], 0, 1); al = s(1., .985, r)
    Image.fromarray((np.dstack([C, al]) * 255).astype(np.uint8)).resize((240, 240), Image.LANCZOS).save('assets/disco-oleo.webp', quality=88, method=6)
    b = np.clip(np.cos(2 * (a + .75)), 0, 1) ** 9 * s(.42, .5, r) * s(.93, .86, r) * np.clip(.75 + .35 * np.sin(r * 70) + .2 * R(20, oct=2), 0, 1) * .62   # reflejo: queda quieto mientras el disco gira
    Image.fromarray((np.dstack([np.ones((H, W, 3)) * hx('#f3cf94'), b]) * 255).astype(np.uint8)).resize((240, 240), Image.LANCZOS).save('assets/disco-brillo.webp', quality=80, method=6)
    x_, y_ = X / W, Y / H; m = np.maximum(s(.034, .026, np.abs(x_ - .5 - .10 * np.clip(y_ - .72, 0, 1))) * (y_ < .84), np.maximum(s(.075, .066, np.hypot(x_ - .5, y_ - .09)), s(.052, .044, np.abs(x_ - .514)) * (y_ > .80) * (y_ < .97)))
    C, _ = pinta(rampa(np.clip(.62 - (x_ - .5) * 7 + .16 * R(14, oct=3), 0, 1), ['#3f240a', '#8d6426', '#d2a24e', '#fbe7ae']), np.full((H, W), 1.57, np.float32), [(26, 7, 5, .8, 0), (14, 4, 5, .75, 0)], rng, None, .06)
    Image.fromarray((np.dstack([C, m]) * 255).clip(0, 255).astype(np.uint8)).crop((int(.40 * W), 0, int(.60 * W), H)).resize((48, 240), Image.LANCZOS).save('assets/aguja-oleo.webp', quality=88, method=6); print('disco')
globals()[Q]()
