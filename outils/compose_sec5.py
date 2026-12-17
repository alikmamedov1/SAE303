# Section 05 : bien organisé. Amandine travaille au casque, la réunion passe en audio : l'onde vit sur l'écran.
# Avant : python3 extract.py sec5.svg sec5 1
#         python3 fond_plein.py sec5/amandine.png sec5/tete_1.png sec5/tete_2.png sec5/bras_1.png sec5/bras_2.png
#             sec5/chaise.png sec5/bureau.png sec5/ordinateur.png sec5/lampe.png sec5/plante.png sec5/casque.png
import json, base64
import cv2, numpy as np
D = 'sec5'; FPS = 25; OP = 100
it = json.load(open(f'{D}/meta.json'))['items']
OUT = '../site/assets/lottie'

# Deuxième tête et deuxième main posées sur les premières, calées par le trait noir
def trait(n):
    im = cv2.imread(f'{D}/{n}.png', cv2.IMREAD_UNCHANGED)
    m = ((im[:, :, 3] > 120) & (im[:, :, :3].max(axis=2) < 110)).astype(np.float32)
    return cv2.GaussianBlur(m, (9, 9), 0)
def caler(ref, n, part=1.0, P=60):
    A = cv2.copyMakeBorder(trait(ref), P, P, P, P, cv2.BORDER_CONSTANT, 0)
    T = trait(n); T = T[:, :int(T.shape[1] * part)]
    _, _, _, loc = cv2.minMaxLoc(cv2.matchTemplate(A, T, cv2.TM_CCORR_NORMED))
    it[n]['x'], it[n]['y'] = it[ref]['x'] + loc[0] - P, it[ref]['y'] + loc[1] - P
caler('tete_1', 'tete_2'); caler('bras_1', 'bras_2', 0.45)

# Onde : elle se dessine de gauche à droite, reste un instant, puis s'efface pour recommencer.
# Un masque rectangulaire qui s'élargit découvre l'onde ; la précomposition a la taille de l'onde.
o_im = cv2.imread(f'{D}/onde.png', cv2.IMREAD_UNCHANGED)
PAD = 8; OW, OH = o_im.shape[1] + 2 * PAD, o_im.shape[0] + 2 * PAD
REVELE, EFFACE = 60, 88   # fin du dessin, début de l'effacement (images)

def k(t, v, hold=False, e=(0.45, 0.55)):
    d = {"t": t, "s": v if isinstance(v, list) else [v]}
    if hold: d["h"] = 1
    else: d.update({"o": {"x": [e[0]], "y": [0]}, "i": {"x": [e[1]], "y": [1]}})
    return d

CLIGNE = [20, 70]   # deux clignements par boucle, comme en section 03

def frappe(on):   # deux poses de la main qui alternent : elle tape
    ks, t, vis = [], 0, on
    while t < OP:
        ks.append(k(t, 100 if vis else 0, True)); t += 3; vis = not vis
    return ks

def anim(n, pos):
    if n == 'bras_1': return {"o": frappe(True)}
    if n == 'bras_2': return {"o": frappe(False)}
    if n in ('tete_1', 'tete_2'):
        ouvert = n == 'tete_1'; o = [k(0, 100 if ouvert else 0, True)]
        for t in CLIGNE: o += [k(t, 0 if ouvert else 100, True), k(t + 4, 100 if ouvert else 0, True)]
        return {"o": o}
    return {}

ordre = ['sol', 'plante', 'chaise', 'amandine', 'bureau', 'ordinateur', 'onde', 'lampe',
         'tete_1', 'tete_2', 'casque', 'bras_2', 'bras_1']   # du fond vers l'avant

M = 10
x0 = min(it[n]['x'] for n in ordre) - M; y0 = min(it[n]['y'] for n in ordre) - M
x1 = max(it[n]['x'] + it[n]['w'] for n in ordre) + M; y1 = max(it[n]['y'] + it[n]['h'] for n in ordre) + M
W, H = round(x1 - x0), round(y1 - y0)

def rect(w):   # rectangle du masque, de x = 0 à x = w
    z = [[0, 0]] * 4
    return [{"i": z, "o": z, "v": [[-2, -6], [w, -6], [w, OH + 6], [-2, OH + 6]], "c": True}]
mk = lambda t, w, e: {"t": t, "s": rect(w), "o": {"x": [e[0]], "y": [0]}, "i": {"x": [e[1]], "y": [1]}}
ow = o_im.shape[1] + 2
onde_layer = {"ddd": 0, "ind": 1, "ty": 2, "nm": "onde", "refId": "onde", "sr": 1, "ao": 0, "ip": 0, "op": OP, "st": 0, "bm": 0, "hasMask": True,
              "masksProperties": [{"inv": False, "mode": "a", "nm": "revele", "o": {"a": 0, "k": 100}, "x": {"a": 0, "k": 0},
                                   "pt": {"a": 1, "k": [mk(0, 0, (0.3, 0.6)), mk(REVELE, ow, (0.3, 0.6)), mk(OP, ow, (0.3, 0.6))]}}],
              "ks": {"o": {"a": 1, "k": [k(0, 100), k(EFFACE, 100), k(OP - 2, 0), k(OP, 0)]}, "r": {"a": 0, "k": 0},
                     "a": {"a": 0, "k": [0, 0, 0]}, "s": {"a": 0, "k": [100, 100, 100]}, "p": {"a": 0, "k": [PAD, PAD, 0]}}}
assets, layers = [
    {"id": "onde", "w": o_im.shape[1], "h": o_im.shape[0], "u": "", "p": "data:image/png;base64," + base64.b64encode(open(f'{D}/onde.png', 'rb').read()).decode(), "e": 1},
    {"id": "onde_defile", "layers": [onde_layer]}], []
for idx, n in enumerate(ordre):
    m = it[n]
    if n == 'onde':   # l'onde qui se dessine, à la place exacte de l'onde dessinée
        layers.insert(0, {"ddd": 0, "ind": idx + 1, "ty": 0, "nm": n, "refId": "onde_defile", "sr": 1, "ao": 0, "ip": 0, "op": OP, "st": 0, "bm": 0,
                          "w": OW, "h": OH, "ks": {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "a": {"a": 0, "k": [0, 0, 0]},
                                                   "s": {"a": 0, "k": [100, 100, 100]}, "p": {"a": 0, "k": [m['x'] - x0 - PAD, m['y'] - y0 - PAD, 0]}}})
        continue
    assets.append({"id": n, "w": m['pw'], "h": m['ph'], "u": "", "p": "data:image/png;base64," + base64.b64encode(open(f'{D}/{n}.png', 'rb').read()).decode(), "e": 1})
    ax, ay = m['pw'] / 2, m['ph'] / 2
    pos = [m['x'] - x0 + ax, m['y'] - y0 + ay, 0]
    ks = {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": {"a": 0, "k": pos}, "a": {"a": 0, "k": [ax, ay, 0]}, "s": {"a": 0, "k": [100, 100, 100]}}
    for key, kf in anim(n, pos).items(): ks[key] = {"a": 1, "k": kf}
    layers.insert(0, {"ddd": 0, "ind": idx + 1, "ty": 2, "nm": n, "refId": n, "sr": 1, "ks": ks, "ao": 0, "ip": 0, "op": OP, "st": 0, "bm": 0})

json.dump({"v": "5.7.4", "fr": FPS, "ip": 0, "op": OP, "w": W, "h": H, "nm": "sec5", "ddd": 0, "assets": assets, "layers": layers, "markers": []},
          open(f'{OUT}/sec5.json', 'w'), separators=(',', ':'))
print(W, H)
