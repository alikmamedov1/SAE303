/* SAÉ 3.Créa.03 - Univers B illustré
   GSAP + ScrollTrigger pour le scroll, lottie-web pour les illustrations animées. */
{
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const calme = matchMedia('(prefers-reduced-motion: reduce)').matches;
const fr = (v, d = 0) => (v < 0 ? '- ' : '') + Math.abs(v).toFixed(d).replace('.', ',');

/* ---------- Données (sources : voir #sources) */
const qui = [['Cadres', 52], ['Prof. intermédiaires', 17], ['Employés', 8], ['Ouvriers', 0]];
const course = [['Vélo', 0], ['RER ou Transilien', 0.24], ['Vélo électrique', 0.27], ['Autocar', 0.94],
  ['Covoiturage électrique', 1.29], ['Scooter', 1.91], ['Voiture électrique', 2.59], ['Covoiturage', 2.72], ['Voiture', 5.44]];
const rebond = [[19, 'énergie du logement', 'var(--white)'], [13, 'visios', 'var(--sky)'], [32, 'petits trajets', 'var(--gray)']];
const profils = [
  ['Amandine', '25 ans', '+ 64 kg', 'en plus', "Tram, 1 à 2 jours par semaine : rien à gagner sur le trajet, l'énergie et les visios s'ajoutent.",
   [['Trajets en tram évités', 0], ['Petits trajets en plus, autour de chez elle', 32], ['Chauffage et électricité à la maison', 19], ['Visios', 13]],
   "Le tram émet très peu : rester chez elle ne lui fait presque rien gagner sur le trajet, alors que le chauffage, les visios et les petits trajets s'ajoutent. C'est ce bilan qui l'a poussée à changer ses habitudes."],
  ['Murielle', '57 ans', '- 919 kg', 'en moins', '2 jours par semaine : un long trajet évité, de Rambouillet à La Défense.',
   [['Trajets en voiture évités', -945], ['Chauffage et électricité à la maison', 25]],
   "Deux jours par semaine, elle ne fait pas l'aller-retour en voiture entre Rambouillet et La Défense. Chauffer sa maison ces jours-là pèse très peu à côté."],
  ['Simon', '32 ans', '- 1,18 t', 'en moins', '4 jours par semaine, et un employeur en flex office : moins de bureaux à chauffer.',
   [['Bureaux en moins pour son entreprise', -936], ['Trajets domicile-travail évités', -544], ['Chauffage et électricité à la maison', 218],
    ['Écran, ordinateur et mobilier à la maison', 74], ['Visios', 11]],
   "Son entreprise est passée au flex office : les jours où il travaille chez lui, son bureau sert à un collègue. Elle loue donc moins de bureaux, et ce sont autant de mètres carrés en moins à chauffer et à éclairer."]
];
const nbsp = s => s.replace(/ (kg|t|%|:)/g, ' $1').replace(/^([+-]) /, '$1 ');

/* ---------- Rendu des graphiques */
$('#who').innerHTML = qui.map(([l, v]) =>
  `<div class="row"><span>${l}</span><div class="bar"><i data-w="${v / 52 * 78}"></i><b>${v} %</b></div></div>`).join('');
$('#race').innerHTML = course.map(([l, v]) =>
  `<div class="row"><span>${l}</span><div class="bar"><i data-w="${v / 5.44 * 72}"></i><b>${fr(v, v ? 2 : 0)}</b></div></div>`).join('');
$('#stack').innerHTML = rebond.map(([v, , c]) => `<div data-w="${v / 64 * 100}" style="background:${c}"></div>`).join('');
$('#stackL').innerHTML = rebond.map(([v, l, c]) => `<div style="width:${v / 64 * 100}%"><i style="background:${c}"></i><b>+ ${v} kg</b><small>${l}</small></div>`).join('');
// 06 : chaque carte se retourne. Au dos, le bilan poste par poste : une jauge de 10 cases,
// même échelle pour les trois profils (1 case = 100 kg, une case entamée compte).
const kg = v => (v > 0 ? '+ ' : '- ') + fr(Math.abs(v), 0) + ' kg';
const jauge = p => { const n = Math.ceil(Math.abs(p) / 100);   // 0 : aucune case
  return Array.from({ length: 10 }, (_, i) => `<i class="${i < n ? (p > 0 ? 'plus' : 'moins') : ''}"></i>`).join(''); };
$('#cards').innerHTML = profils.map(([n, a, v, sens, t, postes, cause], i) => `
  <div class="card" role="button" tabindex="0" aria-pressed="false" data-i="${i}" aria-label="${n}, ${a} : ${v} de CO₂ ${sens} par an. Retourner la carte pour voir le détail.">
   <div class="card-in">
    <div class="face recto">
      <span class="coin" aria-hidden="true"></span>
      <h3>${n} <small>${a}</small></h3>
      <div class="portrait"><img src="assets/img/portrait_${n.toLowerCase()}.png" alt=""></div>
      <p class="num m">${nbsp(v)}</p>
      <p class="sens">de CO₂ ${sens} par an</p>
      <p class="txt">${nbsp(t)}</p>
      <p class="tourne" aria-hidden="true">Retourner la carte <span>↻</span></p>
    </div>
    <div class="face verso" aria-hidden="true">
      <h3>À la place de ${n}</h3>
      <p class="src-l">${n === 'Amandine' ? 'Son bilan sur un an, avant de changer ses habitudes' : 'Son bilan sur un an, poste par poste'}</p>
      <p class="leg"><span><i class="moins"></i>évité</span><span><i class="plus"></i>émis en plus</span></p>
      <ul class="postes">${postes.map(([l, p]) => `
        <li><span class="l">${l}</span><span class="g">${jauge(p)}</span><b>${p ? nbsp(kg(p)) : 'presque rien'}</b></li>`).join('')}
      </ul>
      <p class="total"><span>Total</span><b>${nbsp(v)}</b></p>
      <p class="txt">${cause}</p>
      <p class="src-l">ADEME et Greenworking, effets rebond, 2020${n === 'Murielle' ? ' (arrondis de l\'ADEME)' : ''}</p>
      <p class="tourne" aria-hidden="true"><span>↺</span> Revenir</p>
    </div>
   </div>
  </div>`).join('');

const svg = $('#curve');
const pts = [[0, 9, '9 %', '2019'], [1, 31, '31 %', '2021'], [2, 26, '26 %', '2023']]
  .map(([i, v, l, y]) => ({ x: 40 + i * 220, y: 175 - v / 35 * 140, l, yr: y }));
svg.innerHTML = `<path id="cpath" d="M${pts.map(p => p.x + ' ' + p.y).join(' L')}" fill="none" stroke="#2A2826" stroke-width="4" stroke-linejoin="round"/>` +
  pts.map(p => `<g class="pt"><circle cx="${p.x}" cy="${p.y}" r="8" fill="#2A2826"/>
   <text class="lbl" x="${p.x}" y="${p.y - 18}" text-anchor="middle">${p.l}</text>
   <text class="yr" x="${p.x}" y="${p.y + 30}" text-anchor="middle">${p.yr}</text></g>`).join('');

/* ---------- Section 01 : scène (coordonnées du dessin, 1920 x 1080) */
const scene1 = {"voiture2": [28.4, 147.0, 824, 245], "voiture3": [1054.0, 163.0, 843, 229], "voiture1": [174.4, 441.0, 1019, 271], "tram": [586.0, 771, 1170, 293], "ligne1": [45, 116, 1830, 14], "ligne2": [45, 696, 1830, 14], "route": [45, 1042, 1830, 23.0], "tableau": [1560, 449.68, 200, 256]};
const place = (el, [x, y, w, h]) => Object.assign(el.style, {
  left: x / 19.2 + '%', top: y / 10.8 + '%', width: w / 19.2 + '%', height: h / 10.8 + '%'
});
['route', 'ligne1', 'ligne2', 'tableau'].forEach(n => place($('#scene1 .' + n), scene1[n]));
$$('[data-place]').forEach(el => place(el, scene1[el.dataset.place]));
const anims = {};
$$('[data-lottie]').forEach(el => {
  const n = el.dataset.lottie;
  anims[n] = lottie.loadAnimation({ container: el, renderer: 'svg', loop: true, autoplay: !calme, path: `assets/lottie/${n}.json` });
});

// Section 04 : le nombre du compteur suit les images de l'animation (voir compose_sec4.py)
const ETAPES_SEC4 = [[0, 0], [16, 0], [28, 19], [44, 19], [56, 32], [72, 32], [88, 64], [138, 64], [142, 0], [150, 0]];
if (anims.sec4) {
  const n4 = $('.compteur-n');
  const valeur = f => {
    for (let i = 1; i < ETAPES_SEC4.length; i++) {
      const [t0, v0] = ETAPES_SEC4[i - 1], [t1, v1] = ETAPES_SEC4[i];
      if (f <= t1) return Math.round(v0 + (v1 - v0) * (f - t0) / (t1 - t0));
    }
    return 0;
  };
  anims.sec4.addEventListener('enterFrame', () => { const v = valeur(anims.sec4.currentFrame); if (n4.textContent !== String(v)) n4.textContent = v; });
  if (calme) anims.sec4.addEventListener('DOMLoaded', () => { anims.sec4.goToAndStop(100, true); n4.textContent = '64'; });
}

/* ---------- Menu : section active */
const liens = $$('.nav a[href^="#s"]');
$$('.sec').forEach((s, i) => ScrollTrigger.create({
  trigger: s, start: 'top 50%', end: 'bottom 50%',
  onToggle: e => { if (!e.isActive) return;
    liens.forEach((a, j) => a.classList.toggle('on', i === j));
    // sur mobile, la barre affiche la section en cours
    $('.now i').textContent = '0' + (i + 1);
    $('.now span').textContent = liens[i].textContent;
  }
}));

/* ---------- Défilement doux vers les ancres
   Fait en JS et non avec scroll-behavior:smooth en CSS : avec le CSS, quand la page se recharge
   au milieu (retour, F5, rotation du téléphone), ScrollTrigger mesure les sections pendant que le
   navigateur défile encore, et toutes les animations au scroll se décalent (la scène 01 reste vide). */
$$('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
  const cible = $(a.getAttribute('href'));
  if (!cible) return;
  e.preventDefault();
  cible.scrollIntoView({ behavior: calme ? 'auto' : 'smooth' });
  history.pushState(null, '', a.getAttribute('href'));
}));

/* ---------- Menu mobile */
const nav = $('.nav'), burger = $('.burger'), voile = $('.voile');
function menu(ouvrir) {
  nav.classList.toggle('ouvert', ouvrir);
  burger.setAttribute('aria-expanded', ouvrir);
  if (ouvrir) { voile.hidden = false; requestAnimationFrame(() => voile.classList.add('vu')); }
  else { voile.classList.remove('vu'); setTimeout(() => { if (!nav.classList.contains('ouvert')) voile.hidden = true; }, 300); }
}
burger.addEventListener('click', () => menu(!nav.classList.contains('ouvert')));
voile.addEventListener('click', () => menu(false));
$$('.menu a').forEach(a => a.addEventListener('click', () => menu(false)));
addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('ouvert')) { menu(false); burger.focus(); } });

/* ---------- Animations */
if (calme) {
  $$('[data-w]').forEach(e => e.style.width = e.dataset.w + (e.closest('.trip') ? 'px' : '%'));
  $('#g271').style.width = '2.71%';
} else {
  const vu = (el, o = {}) => ({ trigger: el, start: 'top 80%', ...o });

  // compteurs
  $$('[data-count]').forEach(el => {
    const fin = +el.dataset.count, d = +(el.dataset.dec || 0), o = { v: 0 };
    gsap.to(o, { v: fin, duration: 1.4, ease: 'power2.out', scrollTrigger: vu(el),
      onUpdate: () => el.textContent = fr(o.v, d) });
  });
  gsap.from('[data-frac]', { scale: .4, opacity: 0, duration: .8, ease: 'back.out(2)', transformOrigin: 'left bottom', delay: .3 });

  // 01 : quand l'illustration arrive à l'écran, la route se trace, le panneau se plante,
  // les trois voitures entrent ensemble (même distance, même départ : l'écart entre elles ne change pas),
  // puis le tram passe.
  const sc1 = $('#scene1');
  const lots = ['voiture1', 'voiture2', 'voiture3'].map(n => $(`[data-place="${n}"]`));
  const tram = $('[data-place="tram"]');
  // distance commune : de quoi faire sortir entièrement le véhicule le plus éloigné du bord
  const entree = els => () => -Math.max(...els.map(e => e.offsetLeft + e.offsetWidth)) - 20;
  const sortie = els => () => sc1.clientWidth - Math.min(...els.map(e => e.offsetLeft)) + 30;
  const inner = els => els.map(e => e.firstElementChild);
  gsap.set(inner(lots), { x: entree(lots) });
  gsap.set(inner([tram]), { x: entree([tram]) });
  gsap.timeline({ scrollTrigger: { trigger: '#scene1', start: 'top 85%', once: true } })
    .from('#scene1 .route, #scene1 .ligne1, #scene1 .ligne2', { clipPath: 'inset(0 100% 0 0)', duration: 1, ease: 'power2.inOut', stagger: .15 })
    .from('#scene1 .tableau', { scale: 0, transformOrigin: '50% 100%', duration: .6, ease: 'back.out(2)' }, .6)
    .to(inner(lots), { x: 0, duration: 2, ease: 'power3.out' }, .3)
    .to(inner([tram]), { x: 0, duration: 2, ease: 'power2.out' }, .9);

  // Au scroll vers le bas, le trafic repart vers la droite et sort entièrement du cadre.
  // Les trois voitures avancent ensemble, à la même vitesse : elles ne se rattrapent jamais.
  // sur mobile, la scène est sous le texte : les véhicules ne partent que quand la scène arrive en haut de l'écran
  const mobile = matchMedia('(max-width:900px)').matches;
  const scrub = mobile
    ? { trigger: '#scene1', start: 'top 64px', end: 'bottom 64px', scrub: .6, invalidateOnRefresh: true }
    : { trigger: '#s1', start: 'top top', endTrigger: '#scene1', end: 'bottom 64px', scrub: .6, invalidateOnRefresh: true };
  gsap.fromTo(lots, { x: 0 }, { x: sortie(lots), ease: 'power2.in', immediateRender: false, scrollTrigger: { ...scrub } });
  gsap.fromTo(tram, { x: 0 }, { x: sortie([tram]), ease: 'power1.in', immediateRender: false, scrollTrigger: { ...scrub } });

  // 02 : courbe et barres
  const p = $('#cpath'), L = p.getTotalLength();
  gsap.set(p, { strokeDasharray: L, strokeDashoffset: L });
  gsap.timeline({ scrollTrigger: vu('#curve') })
    .to(p, { strokeDashoffset: 0, duration: 1.4, ease: 'power1.inOut' })
    .from('#curve .pt', { opacity: 0, y: 10, stagger: .45, duration: .4 }, 0);
  gsap.to('#who i', { width: (i, e) => e.dataset.w + '%', duration: .9, ease: 'power2.out', stagger: .12,
    scrollTrigger: vu('#who') });
  ScrollTrigger.create({ ...vu('#race'), once: true, onEnter: () =>
    gsap.fromTo('#race i', { width: 0 }, { width: (i, e) => e.dataset.w + '%', duration: 1, ease: 'power2.out', stagger: .15 }) });

  // 03 : trajets et jauge
  gsap.to('.trip .line', { width: (i, e) => { const m = matchMedia('(max-width:900px)').matches ? 130 : 230; return +e.dataset.w * Math.min(1, (e.parentNode.clientWidth - m) / 360) + 'px'; },
    duration: 1, ease: 'power2.out', stagger: .3, scrollTrigger: vu('.trip') });
  gsap.to('#g271', { width: '2.71%', duration: 1.2, ease: 'power2.out', scrollTrigger: vu('#g271') });

  // 04 : les trois parts du + 64 kg
  gsap.to('#stack div', { width: (i, e) => e.dataset.w + '%', duration: .7, ease: 'power2.out', stagger: .5,
    scrollTrigger: vu('#stack') });

  // 05 / 06
  gsap.from('.card', { y: 60, opacity: 0, duration: .7, stagger: .2, scrollTrigger: vu('#cards') });
  // les cartes amorcent un demi-tour puis reviennent : on comprend qu'elles se retournent
  gsap.to('.card', { rotationY: 24, transformPerspective: 1400, duration: .45, ease: 'power2.out', yoyo: true, repeat: 1,
    stagger: .25, delay: 1.1, scrollTrigger: vu('#cards') });
  // les blocs montent légèrement en apparaissant ; les phrases du récit (.key) apparaissent sur place, sans bouger
  $$('.b:not(.card), .ill').forEach(b => b.closest('.s1') || gsap.from(b, { y: b.classList.contains('key') ? 0 : 24, opacity: 0,
    duration: b.classList.contains('key') ? .9 : .6, scrollTrigger: vu(b, { start: 'top 90%' }) }));
}

/* ---------- 06 : retourner une carte (clic, Entrée ou Espace) */
const retourner = c => {
  const f = !c.classList.contains('flip');
  c.classList.toggle('flip', f); c.setAttribute('aria-pressed', f);
  c.querySelector('.recto').setAttribute('aria-hidden', f); c.querySelector('.verso').setAttribute('aria-hidden', !f);
  hauteur(c);
};
// Sur mobile, les cartes sont l'une sous l'autre : chaque carte prend la hauteur de la face visible,
// sinon le recto garde la hauteur du verso (très long pour Simon) et laisse un grand vide.
const etroit = matchMedia('(max-width:900px)');
let attente;
function hauteur(c) {
  const face = c.querySelector(c.classList.contains('flip') ? '.verso' : '.recto');
  c.querySelector('.card-in').style.height = etroit.matches ? face.offsetHeight + 'px' : '';
  clearTimeout(attente); attente = setTimeout(() => ScrollTrigger.refresh(), 850);
}
const hauteurs = () => $$('.card').forEach(hauteur);
hauteurs();
document.fonts.ready.then(hauteurs);
addEventListener('resize', hauteurs);
$('#cards').addEventListener('click', e => { const c = e.target.closest('.card'); if (c) retourner(c); });
$('#cards').addEventListener('keydown', e => { const c = e.target.closest('.card');
  if (c && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); retourner(c); } });
}
