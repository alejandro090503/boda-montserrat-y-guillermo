# Imagen para compartir (sello al centro) y cambios de index.html: sobre nuevo, corte con fundido y tres fondos en tres tramos.
from PIL import Image, ImageFilter
i = Image.open('_src/sobre-gemini.jpg').convert('RGB')
w = 740; h = round(w * 630 / 1200); cx, cy = 385, 677   # centro del sello en 756x1344
x = max(0, min(i.width - w, cx - w // 2)); y = cy - h // 2
o = i.crop((x, y, x + w, y + h)).resize((1200, 630), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 60, 2))
o.save('og-image.jpg', quality=88, optimize=True, progressive=False)
s = open('index.html', encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70]); s = s.replace(a, b)
r('vercel.app/og.jpg">', 'vercel.app/og-image.jpg">')
r('assets/sobre-poster.jpg', 'assets/sobre-gm-poster.jpg', 2); r('assets/sobre.mp4', 'assets/sobre-gm.mp4')
r('background:#2a0610;transition:opacity 1.1s ease;', 'background:#2a0610;transition:opacity 2s cubic-bezier(.45,0,.4,1);')
a = s.index('/* ── Sobre: se abre'); b = s.index('  toca.t=toca.t||Date.now()}\n') + len('  toca.t=toca.t||Date.now()}\n')
s = s[:a] + """/* ── Sobre: al abrirse asoma la tarjetita y todo se funde suave hacia la invitación, sin destello ── */
var sobre=$('#sobre'),vid=$('#sobreVideo'),paso=0,reloj;
function tarjeta(){if(paso!==1)return;paso=2;cuadroVivo();sobre.classList.add('tarjeta');clearTimeout(reloj);reloj=setTimeout(entra,3200)}
function entra(){if(paso===3)return;if(paso===1)cuadroVivo();paso=3;clearTimeout(reloj);sobre.classList.add('fuera');document.body.classList.remove('bloqueado');document.body.classList.add('listo');setTimeout(function(){sobre.remove()},2100);arrancaAuto()}
function toca(){if(paso!==0)return;paso=1;sobre.classList.add('abierto');suena();vid.muted=true;
  vid.addEventListener('timeupdate',function(){if(vid.currentTime>1.35)tarjeta()});vid.addEventListener('ended',entra);
  reloj=setTimeout(tarjeta,6000);var q=vid.play();if(q&&q.catch)q.catch(tarjeta)}
""" + s[b:]
T = dict(portada='v', invitacion='v', cancion='v', cuenta='v', lugar='c', itinerario='c', familia='c', clima='c', vestimenta='o', regalos='o', hospedaje='o', album='o', rsvp='o')
for n, k in T.items():
    a = '<section id="%s" data-f="' % n; j = s.index(a) + len(a); s = s[:j] + k + s[j + 1:]
r('<footer data-f="c">', '<footer data-f="o">')
open('index.html', 'w', encoding='utf-8', newline='').write(s.replace('\n', nl)); print('listo')
