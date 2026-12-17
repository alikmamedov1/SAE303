# Section 03 : Amandine travaille chez elle. Par la fenêtre, les bureaux s'éteignent un à un.
# Avant : python3 extract.py sec3.svg sec3 1
#         python3 fond_plein.py cadre:sec3/fenetre.png cadre:sec3/immeuble1.png cadre:sec3/immeuble2.png
#             sec3/amandine.png sec3/tete_1.png sec3/tete_2.png sec3/bras_1.png sec3/bras_2.png
#             sec3/bureau.png sec3/tasse.png sec3/ordinateur.png sec3/plante.png sec3/chaise.png
import json, base64, io
import cv2, numpy as np
D = 'sec3'; FPS = 25; OP = 100
it = json.load(open(f'{D}/meta.json'))['items']
OUT = '../site/assets/lottie'
png = {}

def lire(n):
    return open(f'{D}/{n}.png', 'rb').read()

# Le trait noir des immeubles passe au-dessus des fenêtres éteintes
for n in ('immeuble1', 'immeuble2'):
    im = cv2.imread(f'{D}/{n}.png', cv2.IMREAD_UNCHANGED)
    noir = (im[:, :, 3] > 60) & (im[:, :, :3].max(axis=2) < 110)
    t = np.zeros_like(im); t[noir] = im[noir]
    png[n + '_traits'] = cv2.imencode('.png', t)[1].tobytes(); it[n + '_traits'] = dict(it[n])

# Deuxième tête et deuxième main : à la place exacte des premières (calé par le trait, voir align)
it['tete_2']['x'], it['tete_2']['y'] = it['tete_1']['x'], it['tete_1']['y'] - 1
it['bras_2']['x'], it['bras_2']['y'] = it['bras_1']['x'], it['bras_1']['y']

def k(t, v, hold=False):
    d = {"t": t, "s": v if isinstance(v, list) else [v]}
    if hold: d["h"] = 1
    else: d.update({"i": {"x": [0.3], "y": [1]}, "o": {"x": [0.4], "y": [0]}})
    return d

ORDRE_ETEINT = ['eteint1_1', 'eteint2_1', 'eteint1_2', 'eteint2_2', 'eteint1_3', 'eteint2_3', 'eteint1_4', 'eteint2_4']
CLIGNE = [20, 70]   # elle cligne des yeux deux fois par cycle (4 images)

def frappe(on):   # deux poses de la main qui alternent : elle tape
    ks, t, vis = [], 0, on
    while t < OP:
        ks.append(k(t, 100 if vis else 0, True))
        t += 3; vis = not vis
    return ks

def anim(n):
    if n in ORDRE_ETEINT:
        i = ORDRE_ETEINT.index(n); t0 = 8 + i * 5; t1 = 92 - i
        return {"o": [k(0, 0), k(t0, 0), k(t0 + 3, 100), k(t1, 100), k(t1 + 3, 0)]}
    if n in ('effet_ville1', 'effet_ville2'):   # pulsent tant que l'immeuble est allumé
        fin = 46 if n == 'effet_ville1' else 51; o = []
        for t in range(0, fin - 6, 8): o.append(k(t, 100 if (t // 8) % 2 == 0 else 35))
        o += [k(fin, 0), k(90, 0), k(OP, 100)]
        return {"o": o}
    if n == 'bras_1': return {"o": frappe(True)}
    if n == 'bras_2': return {"o": frappe(False)}
    if n in ('tete_1', 'tete_2'):
        ouvert = n == 'tete_1'; o = [k(0, 100 if ouvert else 0, True)]
        for t in CLIGNE: o += [k(t, 0 if ouvert else 100, True), k(t + 4, 100 if ouvert else 0, True)]
        return {"o": o}
    return {}

ordre = ['sol', 'fenetre', 'immeuble1', 'immeuble2'] + ORDRE_ETEINT + ['immeuble1_traits', 'immeuble2_traits',
         'effet_ville1', 'effet_ville2', 'chaise', 'amandine', 'bureau', 'ordinateur', 'tasse', 'plante',
         'tete_1', 'tete_2', 'bras_2', 'bras_1']   # du fond vers l'avant

M = 10
x0 = min(it[n]['x'] for n in ordre) - M; y0 = min(it[n]['y'] for n in ordre) - M
x1 = max(it[n]['x'] + it[n]['w'] for n in ordre) + M; y1 = max(it[n]['y'] + it[n]['h'] for n in ordre) + M
W, H = round(x1 - x0), round(y1 - y0)

assets, layers = [], []
for idx, n in enumerate(ordre):
    m = it[n]; data = png.get(n) or lire(n)
    assets.append({"id": n, "w": m['pw'], "h": m['ph'], "u": "", "p": "data:image/png;base64," + base64.b64encode(data).decode(), "e": 1})
    ax, ay = m['pw'] / 2, m['ph'] / 2
    ks = {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": {"a": 0, "k": [m['x'] - x0 + ax, m['y'] - y0 + ay, 0]},
          "a": {"a": 0, "k": [ax, ay, 0]}, "s": {"a": 0, "k": [100, 100, 100]}}
    for key, kf in anim(n).items(): ks[key] = {"a": 1, "k": kf}
    layers.insert(0, {"ddd": 0, "ind": idx + 1, "ty": 2, "nm": n, "refId": n, "sr": 1, "ks": ks, "ao": 0, "ip": 0, "op": OP, "st": 0, "bm": 0})

json.dump({"v": "5.7.4", "fr": FPS, "ip": 0, "op": OP, "w": W, "h": H, "nm": "sec3", "ddd": 0, "assets": assets, "layers": layers, "markers": []},
          open(f'{OUT}/sec3.json', 'w'), separators=(',', ':'))
print(W, H)
