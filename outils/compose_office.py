# Section 05, bloc flex office : « Vide » puis « Occupé », composés par Alik dans office.ai.
# Image fixe.
# Avant : python3 extract.py office.svg office 1
#         python3 fond_plein.py large:office/table_agence.png large:office/table_agence-3.png office/chaise.png
#             office/lampe.png office/lampe-3.png office/collegue.png
import json, base64
D = 'office'; FPS = 25; OP = 100
it = json.load(open(f'{D}/meta.json'))['items']
OUT = '../site/assets/lottie'
ordre = ['table_agence', 'lampe', 'chaise', 'vide', 'table_agence-3', 'lampe-3', 'collegue', 'occupe']

def k(t, v):
    return {"t": t, "s": v, "o": {"x": [0.45], "y": [0]}, "i": {"x": [0.55], "y": [1]}}

M = 10
x0 = min(it[n]['x'] for n in ordre) - M; y0 = min(it[n]['y'] for n in ordre) - M
x1 = max(it[n]['x'] + it[n]['w'] for n in ordre) + M; y1 = max(it[n]['y'] + it[n]['h'] for n in ordre) + M
W, H = round(x1 - x0), round(y1 - y0)

assets, layers = [], []
for idx, n in enumerate(ordre):
    m = it[n]
    assets.append({"id": n, "w": m['pw'], "h": m['ph'], "u": "", "p": "data:image/png;base64," + base64.b64encode(open(f'{D}/{n}.png', 'rb').read()).decode(), "e": 1})
    ax, ay = (m['pw'] * 0.6, m['ph'] * 0.97) if n == 'collegue' else (m['pw'] / 2, m['ph'] / 2)   # collègue : pivot sous la chaise
    ks = {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": {"a": 0, "k": [m['x'] - x0 + ax, m['y'] - y0 + ay, 0]},
          "a": {"a": 0, "k": [ax, ay, 0]}, "s": {"a": 0, "k": [100, 100, 100]}}
    layers.insert(0, {"ddd": 0, "ind": idx + 1, "ty": 2, "nm": n, "refId": n, "sr": 1, "ks": ks, "ao": 0, "ip": 0, "op": OP, "st": 0, "bm": 0})

json.dump({"v": "5.7.4", "fr": FPS, "ip": 0, "op": OP, "w": W, "h": H, "nm": "office", "ddd": 0, "assets": assets, "layers": layers, "markers": []},
          open(f'{OUT}/office.json', 'w'), separators=(',', ':'))
print(W, H)
