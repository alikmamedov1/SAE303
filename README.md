# Est-ce que le télétravail réduit la pollution ?

Site one page réalisé pour la SAÉ 3.Créa.03 (BUT MMI, IUT de Limoges), en partenariat avec l'Ademe.
Thème : Travail. Univers graphique B, illustré.

## Structure

- `index.html` : les six sections du site
- `css/style.css` : direction artistique (couleurs, typographies Fraunces et Onest)
- `js/main.js` : animations au scroll (GSAP + ScrollTrigger) et chargement des animations Lottie
- `assets/lottie/` : animations Lottie (JSON) générées à partir des illustrations dessinées à la main
- `assets/img/` : éléments fixes des illustrations, portraits de la section 06, logos des sources
- `outils/` : scripts Python qui découpent l'export SVG d'Illustrator et génèrent les fichiers Lottie

## Lancer en local

Les fichiers Lottie se chargent par `fetch` : ouvrir le site avec un petit serveur, par exemple
`python3 -m http.server` dans ce dossier, puis http://localhost:8000.
