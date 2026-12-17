# Met un blanc plein sous chaque objet, à l'intérieur de son contour noir.
# Le blanc du dessin est fait au pinceau texturé : sans ce fond, la couleur de la section passe entre les traits.
import sys, cv2, numpy as np
from scipy.ndimage import binary_fill_holes
for f in sys.argv[1:]:
    # cadre: objet rectangulaire, on prend l'enveloppe du trait noir
    # trait: on ne suit que le trait noir (contour fermé)
    # sans préfixe : on suit toute la peinture, sans rien retirer
    # large: comme sans préfixe, mais bouche des trous plus grands (contour très ouvert)
    mode = f.split(':')[0] if ':' in f else ''; f = f.split(':')[-1]; hull = mode == 'cadre'
    taille = 45 if mode == 'large' else 25
    if mode == 'large': mode = ''
    im = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    a = (im[:, :, 3] > 120) & (im[:, :, :3].max(axis=2) < 110) if mode else im[:, :, 3] > 40
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (taille, taille))
    ferme = cv2.morphologyEx(a.astype(np.uint8), cv2.MORPH_CLOSE, k) > 0   # bouche les petits trous du trait
    if hull:
        pts = cv2.findNonZero(a.astype(np.uint8)); plein = np.zeros(a.shape, np.uint8)
        cv2.fillConvexPoly(plein, cv2.convexHull(pts), 1); plein = plein > 0
    else:
        plein = binary_fill_holes(ferme)
    plein = cv2.erode(plein.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0  # reste sous le trait noir
    # traits blancs qui débordent du contour : on les retire
    dehors = ~(cv2.dilate(plein.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0)
    clair = im[:, :, :3].min(axis=2) > 190
    if mode: im[dehors & clair, 3] = 0
    fond = np.zeros_like(im); fond[plein] = (255, 255, 255, 255)
    al = im[:, :, 3:4].astype(np.float32) / 255
    out = fond.astype(np.float32)
    out[:, :, :3] = im[:, :, :3] * al + out[:, :, :3] * (1 - al)
    out[:, :, 3] = np.maximum(im[:, :, 3], fond[:, :, 3])
    cv2.imwrite(f, out.astype(np.uint8))
    print(f, round(plein.mean() * 100), '% rempli')
