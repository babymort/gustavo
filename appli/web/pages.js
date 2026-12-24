/* Pages à glisser de l'écran : minuteurs, météo, agenda, maison, musique. L'horloge est la première page.
   creerPages(scene, poster) → { horloge, aller(i), etat(vue), ici } */
document.head.appendChild(document.createElement("style")).textContent = `
#pages{position:absolute;inset:0;display:flex;overflow-x:auto;overflow-y:hidden;scroll-snap-type:x mandatory;scrollbar-width:none;transition:opacity .25s var(--courbe)}
#pages [hidden],#puces[hidden],#puces [hidden]{display:none}#pages::-webkit-scrollbar{display:none}.reveille #pages{opacity:0;pointer-events:none}.sonne #pages{visibility:hidden}
.page{position:relative;flex:0 0 100%;height:100%;scroll-snap-align:start;scroll-snap-stop:always;overflow:hidden;background:#0b0b0d}
.page.p{display:flex;flex-direction:column;gap:calc(var(--u)*2.4);padding:calc(var(--u)*4.4) calc(var(--u)*5) 72px;color:#f2f2f4;font-variant-numeric:tabular-nums}
.page button{font:inherit;color:inherit;border:0;cursor:none;touch-action:manipulation}.page button:focus-visible{outline:2px solid var(--teinte);outline-offset:2px}
.page h2{font-size:calc(var(--u)*3.4);font-weight:400;color:#a1a1a8;line-height:1.2}.tete{display:flex;justify-content:space-between;align-items:center;min-height:52px;gap:16px}
.bouton{min-height:52px;padding:0 22px;border-radius:26px;background:#232327!important;font-size:max(18px,calc(var(--u)*2.6))!important;white-space:nowrap;flex:none}.bouton:active{background:#35353b!important}
.vide{margin:auto;max-width:calc(var(--u)*70);text-align:center;font-size:calc(var(--u)*3.6);line-height:1.35;color:#c4c4ca;text-wrap:balance}
#puces{position:absolute;left:50%;bottom:8px;transform:translateX(-50%);display:flex;transition:opacity .4s}#puces button{width:48px;height:48px;border:0;background:none;display:grid;place-items:center;cursor:none}
#puces span{width:10px;height:10px;border-radius:5px;background:#55555c;transition:background-color .2s}#puces [aria-current=true] span{width:28px;background:var(--teinte)}
.reveille #puces,.sonne #puces,.endormi #puces,.pose #puces{opacity:0;pointer-events:none}.clair:not(.nuit):not(.ailleurs) #puces span{background:#3d2f20}
.tuiles{flex:1;min-height:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(max(150px,calc(var(--u)*24)),1fr));grid-auto-rows:minmax(84px,calc(var(--u)*26));gap:12px;overflow-y:auto;scrollbar-width:none}
.tuile{border-radius:20px;padding:calc(var(--u)*2) calc(var(--u)*2.4);display:flex;flex-direction:column;justify-content:space-between;align-items:flex-start;gap:6px;text-align:left;background:#1a1a1d;color:#d5d5da!important;transition:background-color .2s,color .2s}
.tuile b{font-weight:500;font-size:max(20px,calc(var(--u)*3.3));line-height:1.12;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.tuile span{font-size:max(16px,calc(var(--u)*2.4))}
.tuile.on{background:var(--teinte);color:#1a1206!important}.tuile:active{transform:scale(.98)}
.meteo{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:space-between}.meteo .g{display:flex;justify-content:space-between;align-items:flex-start}.meteo .g b{font-size:calc(var(--u)*17);line-height:1;font-weight:500}.meteo .g svg{width:calc(var(--u)*20);height:calc(var(--u)*20)}
.heures{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;font-size:max(16px,calc(var(--u)*2.8));color:#a1a1a8}.heures div{display:flex;flex-direction:column;gap:4px}.heures b{font-weight:500;font-size:calc(var(--u)*4);color:#f2f2f4}.heures svg{width:calc(var(--u)*5);height:calc(var(--u)*5)}
.jours{flex:1;min-height:0;overflow-y:auto;scrollbar-width:none;display:flex;flex-direction:column;gap:12px}.jours h2:not(:first-child){margin-top:12px}
.rdv{display:grid;grid-template-columns:calc(var(--u)*17) minmax(0,1fr);align-items:center;flex:none;min-height:calc(var(--u)*9.4);padding:0 calc(var(--u)*2.8);border-radius:16px;background:#1a1a1d;font-size:calc(var(--u)*3.4)}.rdv b{font-weight:500}.rdv span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.rdv.un{background:var(--teinte);color:#1a1206}
.disque{flex:1;min-height:0;display:grid;grid-template-columns:auto minmax(0,1fr);gap:calc(var(--u)*5);align-items:center}.disque .im{height:min(66vh,40vw);aspect-ratio:1;border-radius:20px;background:var(--teinte) center/cover;display:grid;place-items:center}.disque .im svg{width:70%}
.disque h2{color:#f2f2f4;font-size:calc(var(--u)*5);font-weight:500;line-height:1.12;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.disque p{font-size:calc(var(--u)*3.2);color:#a1a1a8;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rail{height:8px;border-radius:4px;background:#232327;margin-top:calc(var(--u)*3);overflow:hidden}.rail i{display:block;height:100%;width:100%;background:var(--teinte);transform-origin:0 0}.temps{display:flex;justify-content:space-between;font-size:max(16px,calc(var(--u)*2.4));color:#a1a1a8;margin-top:6px;min-height:1.4em}
.commandes{display:flex;gap:12px;margin-top:calc(var(--u)*1.6)}.commandes button{width:72px;height:72px;border-radius:50%;background:#1f1f23;display:grid;place-items:center}.commandes button:active{background:#35353b}.commandes .jouer{background:var(--teinte);color:#1a1206!important}.commandes svg{width:28px;height:28px;fill:currentColor}
.anneaux{flex:1;min-height:0;display:flex;gap:calc(var(--u)*4);justify-content:center;align-items:center}.anneau{display:flex;flex-direction:column;align-items:center;gap:12px;min-width:0}.anneau .rond{position:relative;width:min(56vh,70vw);aspect-ratio:1}.anneaux.n2 .rond{width:min(52vh,38vw)}.anneaux.n3 .rond{width:min(46vh,26vw)}
.anneau svg{position:absolute;inset:0;transform:rotate(-90deg)}.anneau circle{fill:none;stroke-width:7}.anneau .txt{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px}.anneau .rond{container-type:inline-size}.anneau b{font-weight:500;font-size:22cqw;white-space:nowrap}.anneau .txt span{font-size:max(15px,8.5cqw);color:#a1a1a8;max-width:80%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.anneau .act{display:flex;gap:8px}.anneau .bouton{padding:0 16px}
.presets{flex:1;min-height:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));grid-auto-rows:1fr;gap:12px}.presets button{border-radius:20px;background:#1a1a1d;font-size:calc(var(--u)*5.4);font-weight:500;line-height:1}.presets small{display:block;font-size:max(16px,calc(var(--u)*2.3));font-weight:400;color:#a1a1a8;margin-top:8px}.presets button:active{background:var(--teinte);color:#1a1206}.presets button:active small{color:#1a1206}
#sonnerie{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;gap:calc(var(--u)*5);background:var(--teinte);color:#1a1206}.sonne #sonnerie{display:flex}#sonnerie b{font-size:calc(var(--u)*27);font-weight:500;line-height:.8;font-variant-numeric:tabular-nums}#sonnerie p{font-size:calc(var(--u)*4)}
#sonnerie div{display:flex;gap:16px;flex-wrap:wrap;justify-content:center}#sonnerie button{font:inherit;font-size:max(22px,calc(var(--u)*3.4));font-weight:500;min-height:88px;padding:0 calc(var(--u)*5);border:0;border-radius:44px;background:#1a1206;color:#fff;cursor:none}#sonnerie button.doux{background:#d99a5c;color:#1a1206}
@media(orientation:portrait){.disque{grid-template-columns:1fr;justify-items:center;align-content:center;text-align:center}.disque>div:last-child{width:100%}.commandes{justify-content:center}.disque .im{height:min(40vh,80vw)}.presets{grid-template-columns:repeat(2,minmax(0,1fr))}.anneaux{flex-direction:column}.anneaux.n2 .rond{width:min(25vh,56vw)}.anneaux.n3 .rond{width:min(15vh,40vw)}.page.p{--u:min(1.55vw,1vh)}.meteo{justify-content:space-evenly}.n3 .anneau{flex-direction:row;gap:20px}.n3 .act{flex-direction:column}.heures{grid-template-columns:repeat(4,minmax(0,1fr))}.heures div:nth-child(5){display:none}}`;

const CIEL = (() => {
  const nuage = (y = 0) => `<path d="M25 ${66 + y}h46a15 15 0 0 0 2-29.9a22 22 0 0 0-42.4-4.6A17.4 17.4 0 0 0 25 ${66 + y}Z" fill="#c4c4ca"/>`, soleil = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#f0b378"/>` + Array.from({ length: 8 }, (_, i) => `<path d="M${x} ${y - r - 5}v-7" stroke="#f0b378" stroke-width="5" stroke-linecap="round" transform="rotate(${i * 45} ${x} ${y})"/>`).join("");
  const lune = '<path d="M60 14a36 36 0 1 0 26 52a30 30 0 0 1-26-52Z" fill="#f0b378"/>', gouttes = n => Array.from({ length: n }, (_, i) => `<path d="M${34 + i * (36 / (n - 1))} 74l-5 13" stroke="#8fb8ff" stroke-width="5" stroke-linecap="round"/>`).join("");
  const flocons = [32, 50, 68].map((x, i) => `<circle cx="${x}" cy="${i % 2 ? 88 : 79}" r="4" fill="#f2f2f4"/>`).join(""), eclair = '<path d="M52 62l-12 18h10l-5 15l17-21H51l7-12Z" fill="#f0b378"/>', vent = '<path d="M12 40h48a11 11 0 1 0-11-11M12 56h64a11 11 0 1 1-11 11M12 72h30a9 9 0 1 1-9 9" fill="none" stroke="#c4c4ca" stroke-width="6" stroke-linecap="round"/>';
  return { "clear-night": lune, sunny: soleil(50, 50, 20), cloudy: nuage(), partlycloudy: soleil(66, 32, 13) + nuage(8).replace(/^/, '<g transform="translate(-6 8)">') + "</g>", rainy: nuage() + gouttes(3), pouring: nuage() + gouttes(4), snowy: nuage() + flocons, "snowy-rainy": nuage() + gouttes(2) + '<circle cx="51" cy="84" r="4" fill="#f2f2f4"/>',
    hail: nuage() + flocons, lightning: nuage() + eclair, "lightning-rainy": nuage() + eclair, fog: '<path d="M18 34h64M12 50h76M20 66h60" stroke="#c4c4ca" stroke-width="7" stroke-linecap="round"/>', windy: vent, "windy-variant": vent, exceptional: nuage() };
})();
const ciel = t => `<svg viewBox="0 0 100 100" aria-hidden="true">${CIEL[t] || CIEL.cloudy}</svg>`;
const CLES_PAGES = ["", "minuteurs", "meteo", "agenda", "maison", "musique"], NOMS_PAGES = ["Horloge", "Minuteurs", "Météo", "Agenda", "Maison", "Musique"];

function creerPages(scene, poster) {
  const H = (n, props = {}, ...enfants) => { const e = Object.assign(document.createElement(n), props); e.append(...enfants.filter(x => x != null)); return e; };
  const deux = n => String(n).padStart(2, "0"), duree = s => { s = Math.max(0, Math.ceil(s)); const h = s / 3600 | 0; return (h ? h + ":" + deux(s % 3600 / 60 | 0) : s / 60 | 0) + ":" + deux(s % 60); };
  const bouton = (texte, f, c = "bouton") => H("button", { className: c, textContent: texte, onclick: f });
  const pages = scene.insertBefore(H("div", { id: "pages" }), scene.firstChild), P = NOMS_PAGES.map((n, i) => pages.appendChild(H("section", { className: "page" + (i ? " p" : ""), ariaLabel: n })));
  const puces = scene.appendChild(H("nav", { id: "puces", ariaLabel: "Pages" })); puces.append(...NOMS_PAGES.map((n, i) => H("button", { ariaLabel: n, onclick: () => aller(i) }, H("span"))));
  let ici = 0, vue = { minuteurs: [], etat: "veille", retour: 60 }, retour = 0, sonde = 0, lu = {}, pose = 0;
  const vide = t => H("p", { className: "vide", textContent: t }), ALLURE = { pas_reliee: "Pour voir cette page, relie la maison depuis gustavo.local sur ton téléphone", injoignable: "La maison ne répond pas. Nouvel essai dans un instant" };
  /* Ne redessine que si le contenu a changé : un doigt posé sur une tuile n'est jamais interrompu. */
  function poser(i, cle, ...e) { cle = JSON.stringify(cle); if (lu[i] === cle) return; lu[i] = cle; const y = P[i].querySelector(".tuiles,.jours"), haut = y ? y.scrollTop : 0; P[i].replaceChildren(...e.flat()); const z = P[i].querySelector(".tuiles,.jours"); if (z) z.scrollTop = haut; }

  const DESSIN = {
    2: d => d.absente ? [vide("Ajoute une météo dans Home Assistant pour remplir cette page")] : (() => {
      const g = H("div", { className: "g" }, H("div", {}, H("h2", { textContent: d.dit }), H("b", { textContent: (d.degres ?? "–") + "°" }), d.demain ? H("h2", { textContent: `Demain : ${d.demain.dit.toLowerCase()}, ${d.demain.mini != null ? d.demain.mini + "° à " : ""}${d.demain.degres}°` }) : null)); g.insertAdjacentHTML("beforeend", ciel(d.temps));
      const h = H("div", { className: "heures" }, ...d.heures.map(x => { const e = H("div", {}, H("span", { textContent: x.h })); e.insertAdjacentHTML("beforeend", ciel(x.temps)); e.append(H("b", { textContent: x.degres + "°" }), H("span", { textContent: x.pluie != null ? Math.round(x.pluie) + " %" : x.mm ? x.mm + " mm" : "sec" })); return e; }));
      return [H("div", { className: "meteo" }, g, h)];
    })(),
    3: d => d.absent ? [vide("Ajoute un agenda dans Home Assistant, Google Agenda par exemple")] : !d.jours.length ? [vide("Rien de prévu cette semaine")] : [H("div", { className: "jours" }, ...d.jours.flatMap((j, n) => {
      const t = new Date(j.date + "T12:00"), k = Math.round((t - new Date().setHours(12, 0, 0, 0)) / 864e5), nom = k === 0 ? "Aujourd'hui" : k === 1 ? "Demain" : t.toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" });
      return [H("h2", { textContent: nom[0].toUpperCase() + nom.slice(1) }), ...j.evenements.map((e, m) => H("div", { className: "rdv" + (n + m ? "" : " un") }, H("b", { textContent: e.heure }), H("span", { textContent: e.nom })))];
    }))],
    4: d => {
      if (!d.length) return [vide("Aucune lumière trouvée. Choisis les appareils à montrer depuis gustavo.local")];
      const L = d.filter(x => x.genre === "light"), n = L.filter(x => x.actif).length;
      const dit = x => x.genre === "cover" ? (x.actif ? "Ouvert" : "Fermé") : ["scene", "script", "routine"].includes(x.genre) ? "Lancer" : x.actif ? (x.niveau && x.niveau < 100 ? x.niveau + " %" : "Allumé") : "Éteint";
      const tuile = x => { const lancer = ["scene", "script", "routine"].includes(x.genre), b = H("button", { className: "tuile" + (x.actif && !lancer ? " on" : ""), ariaPressed: String(x.actif) }, H("b", { textContent: x.nom }), H("span", { textContent: dit(x) }));
        b.onclick = async () => { if (!lancer) { x.actif = !x.actif; x.niveau = null; b.className = "tuile" + (x.actif ? " on" : ""); b.lastChild.textContent = dit(x); } lu[4] = ""; if (lancer) { b.lastChild.textContent = "C'est parti"; } if (x.genre === "routine") await poster("/api/routine", { id: x.id }); else await poster("/api/maison/agir", { ids: [x.id], action: lancer ? "turn_on" : "toggle" }); setTimeout(lire, 1200); }; return b; };
      return [H("div", { className: "tete" }, H("h2", { textContent: !L.length ? "Appareils" : n === 0 ? "Tout est éteint" : n === 1 ? "Une lumière allumée" : n + " lumières allumées" }), n ? bouton("Tout éteindre", async () => { await poster("/api/maison/agir", { ids: L.map(x => x.id), action: "turn_off" }); setTimeout(lire, 600); }) : null), H("div", { className: "tuiles" }, ...d.map(tuile))];
    },
    5: d => {
      if (d.rien) return [vide("Aucune musique en cours")];
      const f = a => async () => { await poster("/api/maison/agir", { ids: [d.id], action: a }); setTimeout(lire, 500); }, im = H("div", { className: "im" }), i = (p, nom, a, c) => { const b = H("button", { ariaLabel: nom, onclick: f(a), className: c || "" }); b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${p}"/></svg>`; return b; };
      if (d.image != null) im.style.backgroundImage = `url(/pochette?${d.image})`; else im.innerHTML = '<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="50" fill="#1a1206"/><circle cx="50" cy="50" r="18" fill="#f2f2f4"/><circle cx="50" cy="50" r="4" fill="#1a1206"/></svg>';
      return [H("div", { className: "disque" }, im, H("div", {}, H("h2", { textContent: d.titre || "Sans titre" }), H("p", { textContent: d.artiste || d.ou || "" }), d.duree ? H("div", { className: "rail" }, H("i")) : null, d.duree ? H("div", { className: "temps" }, H("span"), H("span", { textContent: duree(d.duree) })) : null,
        H("div", { className: "commandes" }, i("M20 4v16L8 12ZM4 4h3v16H4Z", "Précédent", "media_previous_track"), i(d.joue ? "M5 4h5v16H5ZM14 4h5v16h-5Z" : "M6 4v16l14-8Z", d.joue ? "Pause" : "Lecture", "media_play_pause", "jouer"), i("M4 4v16l12-8ZM17 4h3v16h-3Z", "Suivant", "media_next_track"))))];
    },
  };
  let musique = null;
  function avancer() { if (!musique || !musique.duree || ici !== 5) return; const p = Math.min(musique.duree, (musique.position || 0) + (musique.joue ? (performance.now() - musique.t) / 1000 : 0)), r = P[5].querySelector(".rail i"), t = P[5].querySelector(".temps span"); if (r) { r.style.transform = `scaleX(${p / musique.duree})`; t.textContent = duree(p); } }
  async function lire() {
    clearTimeout(sonde); const i = ici, u = { 2: "meteo", 3: "agenda", 4: "maison", 5: "musique" }[i]; if (!u) return;
    let r; try { r = await (await fetch("/api/" + u)).json(); } catch { r = { etat: "injoignable" }; }
    if (r.etat === "ok") { const c = r.contenu; if (i === 5) { musique = { ...c, t: performance.now() }; } poser(i, i === 5 ? { ...c, position: 0 } : c, DESSIN[i](c)); avancer(); } else if (r.etat === "pas_reliee" || !lu[i]) poser(i, r.etat, vide(ALLURE[r.etat] || ALLURE.injoignable));
    if (ici === i) sonde = setTimeout(lire, r.etat !== "ok" ? 8000 : { 2: 6e5, 3: 3e5, 4: 3000, 5: 3000 }[i]);
  }
  function minuteurs() {
    const L = vue.minuteurs, t = Date.now() / 1000;
    if (!L.length) return poser(1, "presets", H("div", { className: "tete" }, H("h2", { textContent: "Lancer un minuteur" })), H("div", { className: "presets" }, ...[1, 3, 5, 10, 15, 20, 30, 60].map(m => { const b = H("button", { onclick: () => poster("/api/minuteur", { duree: m * 60 }) }, String(m)); b.append(H("small", { textContent: m > 1 ? "minutes" : "minute" })); return b; })));
    const M = L.slice(0, 3);
    poser(1, M.map(x => [x.id, x.nom]), H("div", { className: "anneaux n" + M.length }, ...M.map(x => {
      const e = H("div", { className: "anneau" }), r = H("div", { className: "rond" }); r.innerHTML = '<svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="46" stroke="#232327"/><circle cx="50" cy="50" r="46" stroke="var(--teinte)" stroke-linecap="round" pathLength="100" stroke-dasharray="100 100"/></svg>';
      r.append(H("div", { className: "txt" }, H("b"), x.nom ? H("span", { textContent: x.nom }) : null)); e.append(r, H("div", { className: "act" }, bouton("+ 1 min", () => poster("/api/minuteur", { id: x.id, plus: 60 })), bouton("Annuler", () => poster("/api/minuteur", { id: x.id })))); return e;
    })));
    P[1].querySelectorAll(".anneau").forEach((e, i) => { const s = M[i].fin - t; e.querySelector("b").textContent = s >= 3600 ? (s / 3600 | 0) + " h " + deux(s % 3600 / 60 | 0) : duree(s); e.querySelectorAll("circle")[1].style.strokeDashoffset = 100 - 100 * Math.max(0, Math.min(1, s / M[i].duree)); });
  }
  function rester() { clearTimeout(retour); document.body.classList.remove("pose"); clearTimeout(pose); pose = setTimeout(() => document.body.classList.toggle("pose", !ici), 5000); if (ici && vue.retour && !(ici === 1 && vue.minuteurs.length)) retour = setTimeout(() => aller(0), vue.retour * 1000); }
  function aller(i) { pages.scrollTo({ left: P[i].offsetLeft, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth" }); }
  function arrive() { const i = P.reduce((m, e, k) => !e.hidden && Math.abs(e.offsetLeft - pages.scrollLeft) < Math.abs(P[m].offsetLeft - pages.scrollLeft) ? k : m, 0); if (i !== ici) { ici = i; document.body.classList.toggle("ailleurs", !!i); [...puces.children].forEach((b, k) => b.setAttribute("aria-current", k === i)); lire(); minuteurs(); } rester(); }
  pages.addEventListener("scroll", arrive, { passive: true }); addEventListener("pointerdown", rester); addEventListener("resize", () => pages.scrollTo({ left: P[ici].offsetLeft, behavior: "instant" }));
  puces.children[0].setAttribute("aria-current", true); rester(); minuteurs();
  setInterval(() => { if (ici === 1) minuteurs(); else avancer(); }, 500);

  const son = scene.appendChild(H("div", { id: "sonnerie" }, H("b"), H("p", { textContent: "Bonjour" }), H("div", {}, bouton("Encore 9 minutes", () => poster("/api/reveil", { action: "repeter" }), "doux"), bouton("Arrêter", () => poster("/api/reveil", { action: "arreter" }), ""))));
  return {
    horloge: P[0], aller, get ici() { return ici; },
    etat(v) {
      const avant = vue; vue = v;
      if (v.pages) P.forEach((e, i) => { const cachee = i > 0 && !v.pages.includes(CLES_PAGES[i]); if (e.hidden !== cachee) { e.hidden = puces.children[i].hidden = cachee; if (cachee && ici === i) aller(0); } }), puces.hidden = !v.pages.length; document.body.classList.toggle("sonne", v.etat === "reveil"); if (v.etat === "reveil") son.firstChild.textContent = v.texte.replace(/^0/, "");
      if (v.etat !== "veille" && avant.etat === "veille") clearTimeout(retour); if (v.etat === "veille" && avant.etat !== "veille") { rester(); lire(); }
      if (v.minuteurs.length > avant.minuteurs.length && ici === 1) lu[1] = ""; minuteurs();
    },
  };
}
