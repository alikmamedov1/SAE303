# Section 04 : le piège. Les appareils s'allument un à un, le compteur monte, la fumée s'élève.
# Avant : python3 extract.py sec4.svg sec4 1
#         python3 fond_plein.py sec4/amandine.png sec4/tete_1.png sec4/bras.png sec4/chaise.png sec4/bureau.png
#             sec4/ordinateur.png sec4/visio.png sec4/lampe.png sec4/compteur.png sec4/radiateur.png
#             sec4/fumee_1.png sec4/trottinette.png large:sec4/fumee_2.png
# Le nombre dans la fenêtre du compteur est du texte HTML, synchronisé sur les images (main.js, ETAPES_SEC4).
import json, base64
import cv2, numpy as np
D = 'sec4'; FPS = 25; OP = 150
it = json.load(open(f'{D}/meta.json'))['items']
OUT = '../site/assets/lottie'
png = {}

# Fil allumé : un halo citron sous le trait noir du fil
CITRON = (26, 238, 242)   # BGR de #F2EE1A
for n in ('fil_radiateur', 'fil_lampe', 'fil_ordinateur', 'fil_trottinette'):
    im = cv2.imread(f'{D}/{n}.png', cv2.IMREAD_UNCHANGED); P = 8
    im = cv2.copyMakeBorder(im, P, P, P, P, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    m = cv2.dilate((im[:, :, 3] > 80).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    h = np.zeros_like(im); h[m > 0] = CITRON + (255,)
    png[n + '_on'] = cv2.imencode('.png', h)[1].tobytes()
    it[n + '_on'] = dict(it[n], x=it[n]['x'] - P, y=it[n]['y'] - P, pw=im.shape[1], ph=im.shape[0])

# Les chiffres : un halo blanc dessous, pour les lire sur la trame
for n in ('chiffre_19', 'chiffre_13', 'chiffre_32'):
    im = cv2.imread(f'{D}/{n}.png', cv2.IMREAD_UNCHANGED); P = 14
    im = cv2.copyMakeBorder(im, P, P, P, P, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    m = cv2.dilate((im[:, :, 3] > 60).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * P - 3, 2 * P - 3)))
    out = np.zeros_like(im); out[m > 0] = (255, 255, 255, 255)
    a = im[:, :, 3:4].astype(np.float32) / 255
    out[:, :, :3] = (im[:, :, :3] * a + out[:, :, :3] * (1 - a)).astype(np.uint8)
    png[n] = cv2.imencode('.png', out)[1].tobytes()
    it[n].update(x=it[n]['x'] - P, y=it[n]['y'] - P, w=it[n]['w'] + 2 * P, h=it[n]['h'] + 2 * P, pw=im.shape[1], ph=im.shape[0])

# Les chiffres vont au-dessus de leur appareil (centre x, bas y)
def poser(n, cx, bas):
    it[n]['x'] = cx - it[n]['w'] / 2; it[n]['y'] = bas - it[n]['h']
poser('chiffre_19', 1235, 650)                                                    # batterie (et lampe)
poser('chiffre_13', it['ordinateur']['x'] + it['ordinateur']['w'] / 2, it['ordinateur']['y'] - 18)
poser('chiffre_32', 1650, it['trottinette']['y'] - 14)

def k(t, v, hold=False, e=(0.4, 0.3)):
    d = {"t": t, "s": v if isinstance(v, list) else [v]}
    if hold: d["h"] = 1
    else: d.update({"o": {"x": [e[0]], "y": [0]}, "i": {"x": [e[1]], "y": [1]}})
    return d

E1, E2, E3, FIN = 10, 38, 66, 138    # trois étapes, puis tout s'éteint
S = [100, 100, 100]

def apparait(t, fin=FIN, dur=5):
    return [k(0, 0), k(t, 0), k(t + dur, 100), k(fin, 100), k(fin + 6, 0)]

def saute(t):   # le chiffre jaillit puis se pose
    return {"o": apparait(t, dur=3), "s": [k(0, [0, 0, 100]), k(t, [0, 0, 100]), k(t + 5, [118, 118, 100]), k(t + 9, S),
                                          k(FIN, S), k(FIN + 6, [80, 80, 100])]}

PER = 30   # les mouvements continus tournent sur 30 images (1,2 s) : 5 cycles par boucle, sans à-coup

def onde(v0, v1, per=PER, dec=0):   # va-et-vient doux entre deux valeurs, sur toute la boucle
    ks = []
    for j, t in enumerate(range(-per, OP + per + 1, per // 2)):
        tt = t + dec
        if -per // 2 <= tt <= OP + per // 2:
            ks.append(k(tt, v0 if j % 2 == 0 else v1, e=(0.45, 0.55)))
    return ks

# Fumée : les deux dessins se fondent l'un dans l'autre au même endroit, sans jamais disparaître,
fb = it['fumee_2']; base_fumee = (fb['x'] + fb['w'] / 2, fb['y'] + fb['h'])   # bas du nuage, posé sur le compteur
f1 = it['fumee_1']; f1['x'] = base_fumee[0] - f1['w'] / 2; f1['y'] = base_fumee[1] - f1['h']

def fumee(n, pos):
    x, y = pos[0], pos[1]
    # fumee_1 reste pleine derrière, fumee_2 se fond par-dessus : le nuage n'est jamais transparent
    d = {"p": onde([x, y, 0], [x, y - 8, 0])}   # taille fixe : le nuage reste grand
    if n == 'fumee_2': d["o"] = onde(100, 0)
    return d

def anim(n, pos):
    if n == 'fil_radiateur_on' or n == 'fil_lampe_on': return {"o": apparait(E1)}
    if n == 'fil_ordinateur_on': return {"o": apparait(E2)}
    if n == 'fil_trottinette_on': return {"o": apparait(E3)}
    if n.startswith('effet_chaleur'):   # les vagues restent et ondulent doucement, chacune à son rythme
        i = int(n[-1]); x, y = pos[0], pos[1]
        return {"p": onde([x - 4, y, 0], [x + 4, y - 6, 0], dec=-8 * (i - 1))}
    if n == 'visio':   # les visages arrivent doucement, en glissant vers le haut
        return {"o": [k(0, 0), k(E2 - 4, 0), k(E2 + 8, 100), k(FIN, 100), k(FIN + 6, 0)],
                "s": [k(0, [100, 60, 100]), k(E2 - 4, [100, 60, 100]), k(E2 + 10, S)]}
    if n == 'chiffre_19': return saute(E1 + 4)
    if n == 'chiffre_13': return saute(E2 + 4)
    if n == 'chiffre_32': return saute(E3 + 4)
    if n == 'compteur': return {"s": onde(S, [103, 103, 100])}   # respire à peine
    if n.startswith('effet_compteur'):   # les traits restent, ils s'éloignent et reviennent doucement
        x, y = pos[0], pos[1]; d = -6 if n.endswith('1') else 6
        return {"o": onde(100, 55), "p": onde([x, y, 0], [x + d, y, 0])}
    if n in ('fumee_1', 'fumee_2'): return fumee(n, pos)
    if n == 'bras': return {"r": onde(7, -7, per=50)}   # la main monte et descend en 2 s : « aïe aïe aïe »
    return {}

ordre = ['sol', 'fumee_1', 'fumee_2',
         'fil_radiateur_on', 'fil_lampe_on', 'fil_ordinateur_on', 'fil_trottinette_on',
         'fil_radiateur', 'fil_lampe', 'fil_ordinateur', 'fil_trottinette',
         'radiateur', 'effet_chaleur1', 'effet_chaleur2', 'effet_chaleur3',
         'compteur', 'effet_compteur1', 'effet_compteur2',
         'chaise', 'amandine', 'bureau', 'ordinateur', 'visio', 'lampe', 'trottinette',
         'tete_1', 'bras', 'chiffre_19', 'chiffre_13', 'chiffre_32']

M = 10
x0 = min(it[n]['x'] for n in ordre) - M; y0 = min(it[n]['y'] for n in ordre) - M
x1 = max(it[n]['x'] + it[n]['w'] for n in ordre) + M; y1 = max(it[n]['y'] + it[n]['h'] for n in ordre) + M
W, H = round(x1 - x0), round(y1 - y0)

ANCRE = {'visio': lambda m: (m['pw'] / 2, m['ph']),
         'bras': lambda m: (18, 118),                                    # épaule
         'compteur': lambda m: (98, 66),                                  # centre de la fenêtre : le nombre HTML ne bouge pas
         'fumee_1': lambda m: (m['pw'] / 2, m['ph']), 'fumee_2': lambda m: (m['pw'] / 2, m['ph'])}

assets, layers = [], []
for idx, n in enumerate(ordre):
    m = it[n]; data = png.get(n) or open(f'{D}/{n}.png', 'rb').read()
    assets.append({"id": n, "w": m['pw'], "h": m['ph'], "u": "", "p": "data:image/png;base64," + base64.b64encode(data).decode(), "e": 1})
    ax, ay = ANCRE[n](m) if n in ANCRE else (m['pw'] / 2, m['ph'] / 2)
    pos = [m['x'] - x0 + ax, m['y'] - y0 + ay, 0]
    ks = {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": {"a": 0, "k": pos},
          "a": {"a": 0, "k": [ax, ay, 0]}, "s": {"a": 0, "k": S}}
    for key, kf in anim(n, pos).items(): ks[key] = {"a": 1, "k": kf}
    layers.insert(0, {"ddd": 0, "ind": idx + 1, "ty": 2, "nm": n, "refId": n, "sr": 1, "ks": ks, "ao": 0, "ip": 0, "op": OP, "st": 0, "bm": 0})

json.dump({"v": "5.7.4", "fr": FPS, "ip": 0, "op": OP, "w": W, "h": H, "nm": "sec4", "ddd": 0, "assets": assets, "layers": layers, "markers": []},
          open(f'{OUT}/sec4.json', 'w'), separators=(',', ':'))

# Fenêtre du compteur (pour le nombre HTML), en % de la composition
fx, fy = it['compteur']['x'] + 31 - x0, it['compteur']['y'] + 45 - y0
fen = [round(fx / W * 100, 2), round(fy / H * 100, 2), round(135 / W * 100, 2), round(42 / H * 100, 2)]
etapes = [[0, 0], [E1 + 6, 0], [E1 + 18, 19], [E2 + 6, 19], [E2 + 18, 32], [E3 + 6, 32], [E3 + 22, 64], [FIN, 64], [FIN + 4, 0], [OP, 0]]
print(W, H, 'fenetre', fen)
print('const ETAPES_SEC4 = ' + json.dumps(etapes) + ';')
