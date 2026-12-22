# Portada como cuadro vivo: nubes, luna, follaje, cortinaje y pétalos sobre la pintura original.
# La pareja nunca se mueve: en el video es la pintura tal cual y además la máscara deja ver la imagen fija.
# python _src/f_cuadro_vivo.py [prueba]
import numpy as np, cv2, sys, subprocess, os
from PIL import Image
cv2.setNumThreads(4)
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W, H, FPS, NF = 852, 1280, 24, 192
prueba = 'prueba' in sys.argv
I = np.asarray(Image.open('assets/cuadro.webp').convert('RGB').crop((0, 0, W, H))).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
tau = 2 * np.pi

def s(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ruido(n, k):
    return cv2.resize(np.random.default_rng(k).random((int(n * H / W) + 1, n)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
def poli(*ps):
    m = np.zeros((H, W), np.uint8)
    for p in ps: cv2.fillPoly(m, [np.int32(p)], 255)
    return m
def dentro(m): return cv2.distanceTransform(cv2.copyMakeBorder(m, 1, 1, 1, 1, cv2.BORDER_REPLICATE), cv2.DIST_L2, 5)[1:-1, 1:-1]
def fuera(m): return cv2.distanceTransform(255 - m, cv2.DIST_L2, 5)

pareja = poli([(370,280),(306,305),(290,365),(252,385),(236,450),(160,500),(160,560),(180,595),(146,680),(140,900),(110,935),(145,1000),(172,1050),(130,1130),(90,1190),(104,1279),(208,1279),(222,1210),(296,1145),(350,1045),(446,1036),(456,1000),(410,935),(425,895),(546,856),(552,800),(505,745),(476,690),(476,640),(640,640),(700,636),(770,604),(851,612),(851,470),(744,412),(694,392),(646,334),(566,296),(552,240),(492,216),(430,226),(396,262)])
dp = fuera(pareja)

# cielo: solo zona limpia; el movimiento muere antes de tocar torre, columna, hojas o capa
cielo = poli([(0,0),(284,0),(284,18),(226,42),(230,92),(242,140),(236,185),(250,222),(306,244),(312,276),(292,300),(284,345),(258,366),(246,415),(230,440),(182,425),(168,404),(132,394),(100,416),(90,360),(82,326),(62,314),(44,338),(40,400),(14,372),(0,400)])
luna = (140, 117, 28)
dl = np.hypot(xx - luna[0], yy - luna[1])
flujo = s(1, 26, dentro(cielo)) * s(luna[2] + 3, luna[2] + 34, dl) * s(0, 24, xx)
base = cv2.GaussianBlur(I, (0, 0), 2.6); trazo = I - base           # el trazo y el lienzo se quedan quietos
DX, DY = 46., -5.
medio = cv2.GaussianBlur(I, (0, 0), 26); FASE = (ruido(3, 9) - .5) * .7     # el relevo ocurre en momentos distintos de cada nube
halo = np.exp(-((dl - luna[2]).clip(0) / 46) ** 1.15) * s(0, 16, dentro(cielo)) * (dl > 0)

hsv = cv2.cvtColor(I.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
def zona(p, b): return s(0, b, dentro(poli(p)))
libre = s(5, 34, dp)
hojas = np.maximum.reduce([
    zona([(214,24),(300,24),(318,100),(334,150),(334,300),(300,330),(262,240),(236,190),(226,110)], 14) * 4.6,   # enredadera de la columna
    zona([(0,548),(172,548),(182,650),(0,662)], 20) * 3.0,                                                   # jarrón
    zona([(690,570),(851,560),(851,900),(760,960),(640,1000),(560,1279),(330,1279),(250,1279),(300,1190),(440,1060),(520,900),(570,800),(660,730)], 26) * 4.2,
    zona([(20,930),(120,940),(176,1040),(130,1110),(40,1180),(0,1180),(0,950)], 20) * 3.0]) * libre
tela = zona([(500,0),(664,0),(664,140),(640,250),(590,290),(560,235),(470,215),(500,120)], 26) * 3.4 * s(6, 60, dp) * s(0, 120, yy)
bx = np.minimum(xx, W - 1 - xx); by = H - 1 - yy
canto = .15 + .85 * s(0, 22, np.minimum(bx, by)); hojas *= canto
f1, f2, f3 = [ruido(n, k) * tau for n, k in ((4, 1), (11, 2), (26, 3))]

def petalo(px, py, r, giro, vuelco, col):
    """pétalo pintado: forma de corazón suave, dos tonos y borde de luz"""
    n = int(r * 3) + 2; x0, y0 = int(px) - n, int(py) - n
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(int(px) + n, W), min(int(py) + n, H)
    if X0 >= X1 or Y0 >= Y1: return None
    u, v = xx[Y0:Y1, X0:X1] - px, yy[Y0:Y1, X0:X1] - py
    a, b = u * np.cos(giro) + v * np.sin(giro), (-u * np.sin(giro) + v * np.cos(giro)) / max(.34, abs(vuelco))
    ancho = .74 + .26 * a / r
    q = np.hypot(a / r, b / (r * ancho.clip(.3))) + .13 * np.exp(-((a - r) ** 2 + b ** 2) / (r * .35) ** 2)
    m = np.clip((1 - q) * r / 1.3 + .5, 0, 1)
    c = np.float32(col) * (.74 + .24 * s(-1, 1, a / r) + .16 * s(-.8, .8, -b / r) * np.sign(vuelco))[..., None]
    c = c * (1 + .05 * np.sin(b * 1.7 + a * .4))[..., None]
    return np.s_[Y0:Y1, X0:X1], m, c
# x inicial, y inicial, recorrido x, recorrido y, tamaño, fase, color
PET = [(262, 205, -150, 560, 6.2, .05, (214, 142, 128)), (742, 640, -70, 470, 7.0, .42, (226, 158, 138)), (640, 760, -96, 430, 5.6, .80, (222, 176, 142))]

def cuadro(i):
    t = tau * i / NF; f = i / NF
    # nubes: dos fases del mismo flujo que se relevan; el bucle cierra exacto
    A = np.zeros_like(I)
    for ph in (0., .5):
        g = (f + ph + FASE) % 1; w = .5 - .5 * np.cos(tau * g)
        A += w[..., None] * cv2.remap(base, xx - (g - .5) * DX * flujo, yy - (g - .5) * DY * flujo, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ga = 1 / np.sqrt(w * w + (1 - w) ** 2 + .5 * w * (1 - w))         # conserva el contraste durante el relevo
    A = medio + (A - medio) * (1 + (ga - 1) * s(.2, 1, flujo))[..., None]
    z = s(0, .25, flujo)[..., None]
    F = I * (1 - z) + (A + trazo) * z
    # respiración de la luna
    F = F + (halo * (15 + 15 * np.sin(t - .6)))[..., None] * np.float32([1., .90, .66])
    # brisa en hojas y tela
    raf = .66 + .34 * np.sin(t + f1 * .5)
    u = (np.sin(t + f1) * .7 + np.sin(2 * t + f2) * .42 + np.sin(3 * t + f3) * .16) * raf * hojas
    v = (np.sin(t + f1 + 1.3) * .3 + np.sin(2 * t + f3) * .2) * raf * hojas
    onda = np.sin(t - yy / 74 + xx / 90)
    u += tela * onda; v += tela * .25 * np.sin(t - yy / 90)
    k = s(0, .3, hojas + tela)[..., None]
    G = cv2.remap(I, xx + u, yy + v, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    G = G * (1 + (.05 * onda * s(0, 2, tela))[..., None])
    F = F * (1 - k) + G * k
    for x, y, rx, ry, r, ph, col in PET:
        g = (f + ph) % 1
        px = x + rx * g + 20 * np.sin(tau * 2 * g + ph * 9); py = y + ry * (g + .035 * np.sin(tau * 2 * g + 1))
        p = petalo(px, py, r, .6 + 2.4 * np.sin(tau * g + ph * 5), np.cos(tau * 1.5 * g + ph * 7), col)
        if p is None: continue
        S, m, c = p; al = m * s(0, .09, g) * s(1, .88, g) * .94 * (dp[S] > 3)
        so = cv2.GaussianBlur(al, (0, 0), 2.2) * .22
        F[S] = F[S] * (1 - so[..., None]) * (1 - al[..., None]) + c * al[..., None]
    F = np.where((dp > 3)[..., None], F, I)
    return F.clip(0, 255).astype(np.uint8)

mk = (s(3, 16, dp) * 255).astype(np.uint8)
Image.merge('RGBA', [Image.new('L', (W, H), 0)] * 3 + [Image.fromarray(mk)]).resize((426, 640)).save('assets/cuadro-mascara.webp', quality=80)
if prueba:
    A = [cuadro(k) for k in (0, 48, 96, 144)]
    print('cambio en la pareja', max(np.abs(a.astype(int) - I.astype(int)).max(-1)[pareja > 0].max() for a in A))
    print('salto del cierre / normales', [round(float(np.abs(cuadro(k % NF).astype(int) - cuadro((k + 1) % NF)).mean()), 3) for k in (NF - 1, 20, 95, 150)])
    D = (np.abs(A[0].astype(int) - A[2]).max(-1) * 4).clip(0, 255).astype(np.uint8)
    Image.fromarray(np.hstack([A[0], A[1], A[2], np.dstack([D] * 3)])).resize((1704, 640), Image.LANCZOS).save('_src/cv1.jpg', quality=92)
    Image.fromarray(np.vstack([np.hstack([a[0:460, 0:426] for a in A]), np.hstack([a[600:1060, 426:852] for a in A])])).save('_src/cv2.jpg', quality=92)
else:
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+lanczos', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-profile:v', 'high',
        '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '17', '-x264-params', 'ipratio=1.0:pbratio=1.0:keyint=192:scenecut=0:mbtree=0:aq-mode=1:qcomp=1:deblock=-2,-2', '-threads', '4', '-movflags', '+faststart', 'assets/cuadro.mp4'], stdin=subprocess.PIPE)
    for i in range(NF): p.stdin.write(cuadro(i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
