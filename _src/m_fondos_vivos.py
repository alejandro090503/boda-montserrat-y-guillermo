# Piezas para los fondos en movimiento.   python _src/m_fondos_vivos.py nubes|frente|hojas|seda
import sys, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
Q = sys.argv[1]; TAM = {'nubes': (1800, 1780), 'hojas': (640, 320)}.get(Q, (1000, 1780))
src = open('_src/h_oleo.py', encoding='utf-8').read().replace('W, H = 1000, 1780', 'W, H = %d, %d' % TAM).replace('os.chdir(', '(lambda *_: 0)(')
src = src[:src.index('t = time.time(); {')]
if Q == 'frente': src = src.replace("ang = .55 * R(5, 8, 3) + .10;", "return lej, cer, d, mr;")
exec(src)
def webp(C, a, n, q):
    C = np.clip(C, 0, 1); C = C if a is None else np.dstack([C, np.clip(a, 0, 1)]); Image.fromarray((C * 255).astype(np.uint8)).save(n, quality=q, method=6); print(n, os.path.getsize(n) // 1024, 'KB')
def seda(): Image.open('assets/oleo-cortina.webp').transpose(Image.FLIP_LEFT_RIGHT).save('assets/oleo-seda.webp', quality=88, method=6)
def frente():
    lej, cer, d, mr = cielo(); C = np.asarray(Image.open('assets/oleo-cielo.webp').convert('RGB')).astype(np.float32) / 255
    webp(C, np.maximum.reduce([lej * .94, cer, s(mr + .002, mr - .006, d)]), 'assets/oleo-cielo-frente.webp', 84)
def nubes():
    # cielo sin luna que se repite sin costura cada 1600 px: ruido periódico y las orillas se funden
    rng = np.random.default_rng(31); P = 1600; xs = (X % P)
    def per(nx, ny, pl=False, oct=6):
        o = np.zeros((H, W), np.float32); a = 1.
        for _ in range(oct):
            nx_, ny_ = int(nx), int(ny * H / 1000) + 3; g = rng.normal(0, .55, (ny_, nx_)).astype(np.float32); g = np.concatenate([g[:, -3:], g, g[:, :4]], 1)
            q = cv2.remap(cv2.resize(g, (g.shape[1] * 24, g.shape[0] * 24), interpolation=cv2.INTER_CUBIC), ((xs / P * nx + 3 + .5) * 24).astype(np.float32), ((Y / H * (ny_ - 2) + 1) * 24).astype(np.float32), cv2.INTER_LINEAR)
            o += a * ((1 - 1.5 * np.abs(q)) if pl else q); a *= .55; nx *= 2; ny *= 2
        return o
    wx, wy = per(5, 5, oct=4) * 55, per(6, 7, oct=4) * 34
    def capa(nx, ny, cob, op, T):
        q = per(nx, ny, True) / 2.; q = cv2.remap(q, np.clip(X + wx, 0, W - 1), np.clip(Y + wy, 0, H - 1), cv2.INTER_LINEAR); den = s(.30, .74, q + cob) * op
        g = cv2.GaussianBlur(q, (0, 0), 3); lz = np.clip(.5 + 2.4 * (g - np.roll(g, (24, -8), (0, 1))), 0, 1)
        return T * (1 - den[..., None]) + rampa(np.clip(.16 + .52 * lz + .14 * s(.9, 1.4, V * W / 1000), 0, 1), ['#222832', '#3b414c', '#5f5a53', '#8d7a5c', '#bfa576', '#ead6a2']) * den[..., None]
    v = Y / 1000; T = rampa(np.clip(v / 1.78 + .03 * per(4, 6, oct=4), 0, 1), ['#0c121b', '#16222f', '#22344b', '#2b3f5c', '#434860', '#64503f', '#2a2018'])
    T = capa(4, 4.6, -.15 + .15 * np.exp(-((v - .42) / .16) ** 2) + .15 * np.exp(-((v - 1.12) / .16) ** 2), .75, T); T = capa(5, 6.5, -.25 + .22 * np.exp(-((v - .62) / .12) ** 2) + .10 * np.exp(-((v - .15) / .1) ** 2), .9, T)
    C, Z = pinta(np.clip(T, 0, 1), .5 * per(8, 8, oct=3) + .1, [(80, 34, 3, .8, 0), (42, 17, 4, .78, 0), (24, 9, 3, .7, 0)], rng, None, .05)
    z = cv2.GaussianBlur(Z, (0, 0), .7); C = np.clip(C * (1 + np.clip(-(cv2.Sobel(z, cv2.CV_32F, 1, 0) + cv2.Sobel(z, cv2.CV_32F, 0, 1)) * .1, -.16, .2))[..., None], 0, 1)
    k = (np.arange(200, dtype=np.float32) / 199)[None, :, None]; k = k * k * (3 - 2 * k); O = C[:, :P].copy(); O[:, :200] = C[:, :200] * k + C[:, P:P + 200] * (1 - k); webp(O, None, 'assets/oleo-nubes.webp', 80)
def hojas():
    rng = np.random.default_rng(6); T = np.zeros((H, W, 3), np.float32); M = T.copy(); co = [hx(c) for c in ('#5d6a2f', '#7c8440', '#8f7a35', '#3f4d22', '#a08a45', '#6d6e38')]; ce = 160
    for i in range(6):
        cx, cy, a = (i % 4 + .5) * ce, (i // 4 + .5) * ce, rng.uniform(-.5, .5); e = rng.bit_generator.state; hoja(T, cx, cy, 128, a, co[i], rng); rng.bit_generator.state = e; hoja(M, cx, cy, 128, a, np.float32([1, 1, 1]), rng)
    for i, cs in ((6, ['#7a2f2a', '#c07868', '#f2cdb4']), (7, ['#8a6a48', '#d2b088', '#fbeed2'])):
        x, y = (X - (i % 4 + .5) * ce) / 58, (Y - 1.5 * ce) / 46; q = np.hypot(x, y * (1 + .35 * x)) + .05 * np.sin(np.arctan2(y, x) * 5); m = s(1.02, .96, q); T += rampa(np.clip(.62 - .35 * x - .3 * y + .3 * np.exp(-((q - .88) / .08) ** 2), 0, 1), cs) * m[..., None]; M += m[..., None]
    a = np.clip(M.max(-1) * 2.2, 0, 1); lleno = cv2.GaussianBlur(T, (0, 0), 6) / np.maximum(cv2.GaussianBlur(a, (0, 0), 6), .02)[..., None]; T = T * a[..., None] + lleno * (1 - a[..., None])
    C, _ = pinta(np.clip(T, 0, 1), .3 * Ruido(2)(6), [(26, 9, 5, .75, 0), (13, 4, 7, .75, 0)], rng, None, .05); webp(C, cv2.GaussianBlur(a, (0, 0), .8), 'assets/oleo-sueltas.webp', 86)
globals()[Q]()
