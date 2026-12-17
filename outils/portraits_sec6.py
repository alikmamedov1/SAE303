# Section 06 : les trois portraits, mis à la même échelle sur des toiles identiques, posés sur leur base.
# Avant : python3 extract.py sec6.svg sec6 1 ; python3 fond_plein.py sec6/amandine.png sec6/murielle.png sec6/simon.png
from PIL import Image
noms = ['amandine', 'murielle', 'simon']
ims = {n: Image.open(f'sec6/{n}.png') for n in noms}
W = max(i.width for i in ims.values()) + 40; H = max(i.height for i in ims.values()) + 30
for n, im in ims.items():
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    c.alpha_composite(im, ((W - im.width) // 2, H - im.height))
    c.resize((W // 2, H // 2), Image.LANCZOS).save(f'../site/assets/img/portrait_{n}.png', optimize=True)
print(W // 2, H // 2)
