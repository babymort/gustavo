/* Écran de tournage (rouge, vert, attente) et compte à rebours de pause, en plein écran. creerPlateau(scene, poster) → etat(vue) */
document.head.appendChild(document.createElement("style")).textContent = `
#plateau{position:absolute;inset:0;display:none;flex-direction:column;align-items:center;justify-content:center;gap:calc(var(--u)*3.4);background:#0b0b0d;color:#f2f2f4;font-variant-numeric:tabular-nums;text-align:center}
.plateau:not(.reveille):not(.sonne) #plateau{display:flex}.plateau #avis,.plateau #puces,.plateau #micro,.plateau:not(.reveille) .oeil{visibility:hidden}
#plateau h2{font-weight:500;font-size:calc(var(--u)*5);line-height:1.1}#plateau b{font-weight:500;font-size:calc(var(--u)*27);line-height:.86;letter-spacing:-.01em}#plateau b.long{font-size:calc(var(--u)*17)}
#plateau .avance{width:min(76vw,900px);height:10px;border-radius:5px;background:#232327;overflow:hidden}#plateau .avance i{display:block;height:100%;background:var(--teinte);transform-origin:0 0}
#plateau div.b{display:flex;gap:12px;flex-wrap:wrap;justify-content:center}#plateau button{font:inherit;font-size:max(20px,calc(var(--u)*2.8));min-height:64px;padding:0 calc(var(--u)*3.6);border:0;border-radius:32px;background:rgba(255,255,255,.14);color:#fff;cursor:none}#plateau button:active{background:rgba(255,255,255,.3)}#plateau button:focus-visible{outline:2px solid #fff;outline-offset:2px}
#plateau.rouge{background:#bd1a17;color:#fff}#plateau.vert{background:#17713a;color:#fff}`;
function creerPlateau(scene, poster) {
  const H = (n, p = {}, ...e) => { const x = Object.assign(document.createElement(n), p); x.append(...e); return x; }, deux = n => String(n).padStart(2, "0");
  const ordre = o => e => { e.stopPropagation(); poster("/api/regie", { ordre: o }); }, titre = H("h2"), temps = H("b"), barre = H("i"), avance = H("div", { className: "avance" }, barre), boutons = H("div", { className: "b" });
  const e = scene.appendChild(H("div", { id: "plateau" }, titre, temps, avance, boutons)); let p = null, mode = "", minuterie = 0;
  function battre() {
    if (!p) return; const t = Date.now() / 1000;
    if (p.mode === "pause") { const s = Math.max(0, Math.ceil(p.fin - t)); temps.textContent = (s / 60 | 0) + ":" + deux(s % 60); temps.className = s >= 6000 ? "long" : ""; barre.style.transform = `scaleX(${Math.min(1, s / p.duree)})`; }
    else { const s = Math.max(0, t - p.depuis | 0), d = new Date(); temps.textContent = p.tally === "rouge" ? deux(s / 3600 | 0) + ":" + deux(s % 3600 / 60 | 0) + ":" + deux(s % 60) : deux(d.getHours()) + ":" + deux(d.getMinutes()); temps.className = p.tally === "rouge" ? "long" : ""; }
    minuterie = setTimeout(battre, 1000 - Date.now() % 1000 + 5);
  }
  return v => {
    p = v.plateau; clearTimeout(minuterie); document.body.classList.toggle("plateau", !!p); if (!p) { mode = ""; return; }
    const m = p.mode + (p.tally || ""); if (m !== mode) {
      mode = m; e.className = p.tally || ""; avance.hidden = p.mode !== "pause"; avance.style.display = p.mode === "pause" ? "" : "none";
      titre.textContent = p.mode === "pause" ? "Pause" : { rouge: "À l'antenne", vert: "Prêt", eteint: "En attente" }[p.tally];
      boutons.replaceChildren(...(p.mode === "pause" ? [["plus", "+ 5 minutes"], ["fin", "On reprend"]] : [["rouge", "Antenne"], ["vert", "Prêt"], ["eteint", "Attente"], ["fin", "Quitter"]].filter(x => x[0] !== p.tally)).map(([o, n]) => H("button", { textContent: n, onclick: ordre(o) })));
    }
    battre();
  };
}
