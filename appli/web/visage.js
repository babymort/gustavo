/* Visage de secours : deux yeux et une bouche. Utilisé si la puce graphique ne suit pas Visi, ou au choix dans les réglages.
   Au repos, les yeux sont les deux points de l'horloge. */
function creerVisage(scene, points) {
  const NS = "http://www.w3.org/2000/svg";
  const yeux = [0, 1].map(() => scene.appendChild(Object.assign(document.createElement("div"), { className: "oeil" })));
  const svg = scene.appendChild(document.createElementNS(NS, "svg"));
  svg.setAttribute("class", "bouche");
  const trait = svg.appendChild(document.createElementNS(NS, "path"));
  const calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Chaque humeur : écart, largeur et hauteur des yeux, regard, sourire (-1 à 1), largeur et opacité de la bouche.
  const HUMEURS = {
    veille:    { l: 1, h: 1, x: 0, y: 0, s: 0, b: 0, visage: 0 },
    ecoute:    { l: 1.08, h: 1.5, x: 0, y: -.02, s: .3, b: .55, visage: 1 },
    reflexion: { l: .95, h: 1.1, x: .28, y: -.16, s: 0, b: .35, visage: 1 },
    parole:    { l: 1, h: 1.35, x: 0, y: 0, s: .5, b: .8, visage: 1 },
  };
  let but = HUMEURS.veille, nom = "veille", p = { ...but, o: 0 }, G = {}, marche = 0, avant = 0, clin = 0, prochain = 2500, env = null, debut = 0;

  function placer() {
    const R = scene.getBoundingClientRect(), P = points.map(e => e.getBoundingClientRect());
    const u = Math.min(R.width / 1.7, R.height);
    G = { d: P[0].width, P: P.map(r => [r.x + r.width / 2, r.y + r.height / 2]),
          cx: R.width / 2, cy: R.height * .43, r: u * .17, e: u * .25, by: R.height * .43 + u * .23, u };
    yeux.forEach(o => { o.style.width = o.style.height = G.r + "px"; });
    const L = u * .5, H = u * .3;
    svg.setAttribute("viewBox", `${-L / 2} ${-H / 2} ${L} ${H}`);
    Object.assign(svg.style, { width: L + "px", height: H + "px", left: G.cx - L / 2 + "px", top: G.by - H / 2 + "px" });
    dessiner(performance.now());
  }

  function dessiner(t) {
    const v = p.visage, ferme = clin > 0 ? Math.abs(1 - 2 * (1 - clin)) : 1;
    yeux.forEach((o, i) => {
      const [px, py] = G.P[i], c = i ? 1 : -1;
      const x = px + (G.cx + c * G.e + p.x * G.r - px) * v, y = py + (G.cy + p.y * G.r * 1.6 - py) * v;
      const k = G.d / G.r * (1 - v) + v;
      o.style.transform = `translate(${x - G.r / 2}px,${y - G.r / 2}px) scale(${k * p.l},${k * p.h * Math.max(v > .5 ? .07 : .12, ferme)})`;
    });
    const l = G.u * .11 * p.b, ouvert = p.o * G.u * .085, s = p.s * G.u * .035;
    trait.setAttribute("d", `M${-l} ${-s / 2} Q0 ${s - ouvert * .7} ${l} ${-s / 2} Q0 ${s + ouvert * 1.7} ${-l} ${-s / 2}Z`);
    trait.setAttribute("stroke-width", G.u * .022);
    svg.style.opacity = Math.max(0, v * 1.6 - .6) * Math.min(1, p.b * 4);
  }

  function image(t) {
    const dt = Math.min(50, t - avant) / 1000; avant = t;
    const k = calme ? 1 : 1 - Math.exp(-dt * 11);
    let reste = 0;
    for (const c in but) { p[c] += (but[c] - p[c]) * k; reste += Math.abs(but[c] - p[c]); }
    const i = env ? Math.max(0, (t - debut) / 50) : 0;
    if (env && i >= env.length) env = null;
    p.o += ((env ? env[Math.floor(i)] : 0) - p.o) * (1 - Math.exp(-dt * 28));
    if (!calme) {
      if (clin > 0) clin = Math.max(0, clin - dt / .16);
      else if (nom !== "veille" && (prochain -= dt * 1000) < 0) { clin = 1; prochain = 2200 + Math.random() * 3800; }
    } else clin = 0;
    dessiner(t);
    // Horloge posée : plus rien ne bouge, on arrête de dessiner pour laisser le processeur à la voix.
    marche = nom === "veille" && reste < .002 && p.o < .01 && !clin ? 0 : requestAnimationFrame(image);
  }
  const lancer = () => { if (!marche) { avant = performance.now(); marche = requestAnimationFrame(image); } };

  addEventListener("resize", placer); placer();
  return {
    placer,
    etat(n) { nom = HUMEURS[n] ? n : "ecoute"; but = HUMEURS[nom]; if (nom !== "parole") env = null; lancer(); },
    cligner() { if (nom === "veille") { clin = 1; lancer(); } },
    parler(e) { env = e; debut = performance.now() + 60; lancer(); },
  };
}
