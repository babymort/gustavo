/* Les cadrans de l'horloge. Utilisés par l'écran et par l'aperçu de la page de réglages.
   creerCadran(boite, nom) → { battre(date, minuteurs), marche(oui), points } ; points : les deux points de l'heure, ou null. */
const CADRANS = { geant: "Géant", fin: "Fin", aiguilles: "Aiguilles", regie: "Régie", pixel: "Pixel", minimaliste: "Minimaliste" };
const PALETTE = { ambre: ["Ambre", "#f0b378", "#8f4f10"], bleu: ["Bleu", "#9cc4ff", "#1f5cad"], vert: ["Vert", "#a3d9a5", "#2a6e3a"], rose: ["Rose", "#f5aec0", "#a33a58"], blanc: ["Blanc", "#e4e4e8", "#4a4a52"] };
function teinter(e, t) { const [, clair, encre] = PALETTE[t] || PALETTE.ambre; e.style.setProperty("--teinte", clair); e.style.setProperty("--encre", encre); }
/* Ligne sous la date : minuteurs d'abord, sinon météo et rendez-vous. */
function ligne(vue, d) {
  const deux = n => String(n).padStart(2, "0"), reste = s => { s = Math.max(0, Math.ceil(s)); const h = s / 3600 | 0; return (h ? h + ":" + deux(s % 3600 / 60 | 0) : s / 60 | 0) + ":" + deux(s % 60); };
  const b = vue.blocs || ["minuteur"], i = vue.infos || {};
  if (b.includes("minuteur") && vue.minuteurs.length) return vue.minuteurs.slice(0, 3).map(x => (x.nom ? x.nom + " " : "") + reste(x.fin - d / 1000)).join("  ·  ");
  return [b.includes("meteo") && i.meteo, b.includes("agenda") && i.agenda].filter(Boolean).join("  ·  ");
}
const ZERO = '<path fill-rule="evenodd" d="M50 4C71.08 4 84 21.48 84 50C84 78.52 71.08 96 50 96C28.92 96 16 78.52 16 50C16 21.48 28.92 4 50 4ZM50 15.2C63.7 15.2 72.8 29 72.8 50C72.8 71 63.7 84.8 50 84.8C36.3 84.8 27.2 71 27.2 50C27.2 29 36.3 15.2 50 15.2Z"/>';
const YEUX = ['<path d="M37 40a4 4 0 0 1 8 0v10a4 4 0 0 1-8 0Z"/>', '<path d="M55 40a4 4 0 0 1 8 0v10a4 4 0 0 1-8 0Z"/>'];

document.head.appendChild(document.createElement("style")).textContent = `
@font-face{font-family:"Space Grotesk";src:url(/SpaceGrotesk.ttf);font-weight:300 700}
@font-face{font-family:"Urbanist";src:url(/Urbanist-200.woff2);font-weight:200}
@font-face{font-family:"Plex Mono";src:url(/PlexMono-500.woff2);font-weight:500}
@font-face{font-family:"Pixelify";src:url(/Pixelify-500.woff2);font-weight:500}
.cadran{container-type:size;position:absolute;inset:0;overflow:hidden;background:var(--cf);color:var(--ct);font-family:"Space Grotesk",sans-serif;font-variant-numeric:tabular-nums;--cf:#0b0b0d;--ct:#f2f2f4;--cs:#a1a1a8;--ca:var(--teinte,#f0b378)}
.cadran.fin{--cf:#f2f2f4;--ct:#16161a;--cs:#55555c;--ca:var(--encre,#8f4f10)}
.cadran.pixel{--cf:var(--teinte,#f0b378);--ct:#1a1206;--cs:#3d2a10;--ca:#1a1206}
.nuit .cadran{--cf:#0b0b0d;--ct:#8a6a4a;--cs:#7a624a;--ca:#a8794c}
.cadran>div{--c:min(1cqw,1.7cqh);position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.cadran .h{display:flex;align-items:center;line-height:.86;font-size:calc(var(--c)*30);font-weight:500;letter-spacing:.015em;white-space:nowrap}
.cadran .h span{min-width:1.27em}.cadran .h span:first-child{text-align:right}
.cadran .pts{display:flex;flex-direction:column;gap:.2em;margin:.04em .11em 0 .13em}.cadran .pts i{width:.105em;height:.105em;border-radius:50%;background:var(--ca)}
.cadran .d{margin-top:calc(var(--c)*4.4);font-size:calc(var(--c)*4.2);color:var(--cs)}.cadran .d::first-letter{text-transform:uppercase}
.cadran .t{margin-top:calc(var(--c)*2);height:1.3em;font-size:calc(var(--c)*4.2);color:var(--ca)}
.cadran .t{max-width:92cqw;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.sans-date .cadran .d{visibility:hidden}.cadran.fin .h{display:block;font-family:Urbanist,sans-serif;font-weight:200;font-size:calc(var(--c)*33);letter-spacing:0}
.cadran.aiguilles svg{height:min(68cqh,84cqw)}.cadran.aiguilles .d{margin-top:calc(var(--c)*2.6)}.cadran.aiguilles .t{margin-top:0}
.cadran.regie .h{display:block;font-family:"Plex Mono",monospace;font-size:calc(var(--c)*13.6);line-height:1;letter-spacing:0}.cadran.regie .h b{font-weight:500;color:var(--ca)}
.cadran.pixel .h{display:block;font-family:Pixelify,monospace;font-size:calc(var(--c)*33);letter-spacing:0}.cadran.pixel svg{width:calc(var(--c)*76);margin-top:calc(var(--c)*3);fill:var(--ct)}.cadran.pixel .d{font-family:Pixelify,monospace;margin-top:calc(var(--c)*3)}.cadran.pixel .t{font-family:Pixelify,monospace;margin-top:0}
.cadran.minimaliste>div{align-items:flex-start;justify-content:flex-start;padding:calc(var(--c)*6)}.cadran.minimaliste .h{display:block;font-size:calc(var(--c)*14);font-weight:400}.cadran.minimaliste .d{margin-top:calc(var(--c)*3)}.cadran.minimaliste svg{position:absolute;right:calc(var(--c)*6);top:calc(var(--c)*6);height:calc(var(--c)*14);fill:var(--ca)}`;

function creerCadran(boite, nom) {
  if (!CADRANS[nom]) nom = "geant";
  const e = document.createElement("div"); e.className = "cadran " + nom;
  const trait = (a, l, ep, c) => `<path d="M0-88V${-88 + l}" stroke="var(${c})" stroke-width="${ep}" transform="rotate(${a})"/>`;
  e.innerHTML = "<div>" + {
    geant: '<div class="h"><span></span><div class="pts"><i></i><i></i></div><span></span></div>',
    fin: '<div class="h"></div>', regie: '<div class="h"></div>',
    aiguilles: `<svg viewBox="-94 -94 188 188" role="img" stroke-linecap="round">${Array.from({ length: 12 }, (_, i) => i % 3 ? trait(i * 30, 10, 2.5, "--cs") : trait(i * 30, 13, 5, "--ct")).join("")}<path d="M0 0V-46" stroke="var(--ct)" stroke-width="9"/><path d="M0 0V-70" stroke="var(--ct)" stroke-width="6"/><path d="M0 14V-76" stroke="var(--ca)" stroke-width="2.5"/><circle r="6" fill="var(--ca)"/></svg>`,
    pixel: '<div class="h"></div><svg viewBox="0 0 528 24" shape-rendering="crispEdges" aria-hidden="true"><path d="M0 16H528V24H0ZM48 8H96V16H48ZM60 0H84V8H60ZM216 8H240V16H216ZM336 8H408V16H336ZM348 0H372V8H348ZM480 8H504V16H480Z"/></svg>',
    minimaliste: `<div class="h"></div><svg viewBox="14 2 72 96" aria-hidden="true">${ZERO + YEUX.join("")}</svg>`,
  }[nom] + '<div class="d"></div><div class="t"></div></div>';
  boite.prepend(e);
  const $ = s => e.querySelector(s), mettre = (x, t) => { if (x.textContent !== t) x.textContent = t; }, deux = n => String(n).padStart(2, "0");
  const svg0 = $("svg"); if (nom === "minimaliste") [...svg0.querySelectorAll("path")].slice(1).forEach(x => { x.style.transformBox = "fill-box"; x.style.transformOrigin = "center"; });
  const H = $(".h"), svg = nom === "aiguilles" && $("svg"), G = svg ? [...svg.querySelectorAll("path")].slice(-3) : [];
  const zone = nom === "regie" && (H.innerHTML = "<span></span><b></b>", [H.firstChild, H.lastChild]);
  let tourne = 0;
  /* Régie : heure du jour en 25 images par seconde, arrêtée dès que le cadran est caché. */
  function image() { const d = new Date(); mettre(zone[0], [d.getHours(), d.getMinutes(), d.getSeconds()].map(deux).join(":")); mettre(zone[1], ":" + deux(d.getMilliseconds() / 40 | 0)); }
  return {
    element: e, points: nom === "geant" ? [...$(".pts").children] : null,
    yeux: nom === "geant" ? [...$(".pts").children] : nom === "minimaliste" ? [...svg0.querySelectorAll("path")].slice(1) : [],
    battre(d, minuteurs = "") {
      const h = deux(d.getHours()), m = deux(d.getMinutes()), s = d.getSeconds();
      if (nom === "geant") { mettre(H.children[0], h); mettre(H.children[2], m); }
      else if (svg) { svg.setAttribute("aria-label", h + ":" + m); [(d.getHours() % 12) * 30 + d.getMinutes() / 2, d.getMinutes() * 6 + s / 10, s * 6].forEach((a, i) => G[i].setAttribute("transform", `rotate(${a})`)); }
      else if (zone) image();
      else mettre(H, h + ":" + m);
      mettre($(".d"), d.toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" }));
      mettre($(".t"), minuteurs);
    },
    marche(oui) { if (!zone) return; clearInterval(tourne); tourne = oui ? setInterval(image, 40) : 0; },
    retirer() { clearInterval(tourne); e.remove(); },
  };
}
