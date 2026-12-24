/* L'avatar : Visi (visi.js) si le matériel suit, sinon le visage simple (visage.js).
   creerAvatar(scene, points, reglages) → { etat(nom, humeur), parler(enveloppe), placer() } */
const TEINTES = { origine: null, ambre: "#f0a050", bleu: "#4f8dff", vert: "#4cc38a", rose: "#ff6f9f" };
const PALIERS = [380, 300, 230, 180, 140];                  // taille calculée, en pixels ; agrandie ensuite à l'écran

/* Visi demande ses images ici : 30 par seconde au plus, aucune quand il est caché. */
let visiActif = false, visiAttente = null, visiAvant = 0;
function visiImage(f) {
  visiAttente = f;
  if (visiActif) requestAnimationFrame(function pas(t) {
    if (!visiActif || visiAttente !== f) return;
    if (t - visiAvant < 30) return requestAnimationFrame(pas);
    visiAvant = t; visiAttente = null; f(t);
  });
  return 1;
}
function visiAnnuler() { visiAttente = null; }
function visiMarche(oui) { if (oui === visiActif) return; visiActif = oui; if (oui && visiAttente) visiImage(visiAttente); }

function creerVisi(r) {
  const teinte = TEINTES[r.couleur];
  return VISI.createVisi({ figure: r.avatar, followPointer: false, restingMood: "calm", expressiveness: r.expressivite / 100, ballWhileWorking: true,
    ...(teinte ? { colours: { tint: teinte } } : {}) });
}

function creerAvatar(scene, points, r) {
  if (r.avatar === "simple" || !window.VISI) return creerVisage(scene, points);
  const boite = scene.appendChild(document.createElement("div")), toile = boite.appendChild(document.createElement("canvas"));
  boite.className = "visi";
  const visi = creerVisi(r);
  let vue;
  try { vue = VISI.mount(toile, visi, { target: { x: 0, y: 0 } }); }
  catch (e) { console.warn(e); boite.remove(); return creerVisage(scene, points); }
  scene.classList.add("avec-visi");
  const memoire = { lire: () => { try { return +localStorage.palier || 0; } catch { return 0; } }, ecrire: n => { try { localStorage.palier = n; } catch {} } };
  let palier = Math.min(memoire.lire(), PALIERS.length - 1), env = null, debut = 0, nom = "veille", arret = 0, secours = null, images = [], coup = 0;

  function placer() {
    if (secours) return secours.placer();
    const R = scene.getBoundingClientRect(), T = Math.min(R.width, R.height * .93), n = PALIERS[palier] / devicePixelRatio;
    toile.style.width = toile.style.height = n + "px"; toile.style.transform = `scale(${T / n})`;
    Object.assign(boite.style, { width: T + "px", height: T + "px", left: (R.width - T) / 2 + "px", top: (R.width > R.height ? -.035 : .1) * R.height + "px" });
  }
  function abandonner() {
    visiMarche(false); vue.destroy(); boite.remove(); scene.classList.remove("avec-visi");
    secours = creerVisage(scene, points); secours.placer(); secours.etat(nom); if (env) secours.parler(env);
  }
  /* Rythme de la voix et surveillance de la fluidité, tant que l'avatar est visible. */
  function battre(t) {
    if (nom === "veille" || secours) return;
    if (env) {
      const i = Math.floor((performance.now() - debut) / 50), v = i < 0 ? 0 : env[i];
      if (v === undefined) { env = null; visi.voice(0); }
      else { visi.voice(v); if (v > .92 && t - coup > 1300) { coup = t; visi.accent(); } }
    }
    images.push(t); if (images.length > 40) {
      const ms = (t - images[8]) / (images.length - 9); images = [];
      if (ms > 45) {                                         // moins de 22 images par seconde : on calcule plus petit
        if (palier < PALIERS.length - 1) { memoire.ecrire(++palier); placer(); }
        else if (ms > 110) return abandonner();
      }
    }
    requestAnimationFrame(battre);
  }
  addEventListener("resize", placer); placer();
  visiMarche(true); setTimeout(() => nom === "veille" && visiMarche(false), 1500);      // dessins préparés d'avance : réveil immédiat
  return {
    placer,
    etat(n, humeur) {
      const dormait = nom === "veille"; nom = n;
      if (secours) return secours.etat(n);
      clearTimeout(arret);
      if (n === "veille") { visi.idle(); visi.feel(null); env = null; arret = setTimeout(() => visiMarche(false), 600); return; }
      visiMarche(true);
      if (n === "ecoute") { visi.listen(); visi.feel("curious", { over: .3 }); setTimeout(() => nom === "ecoute" && visi.accent("soft-nod"), 350); }
      else if (n === "reflexion") { visi.think(); visi.feel("curious"); }
      else if (n === "travail") { visi.work(); visi.feel("calm"); }
      else { visi.speak(); visi.voice(0); visi.feel(humeur || "warm", { over: .4, settleMotion: true }); }
      if (dormait) { images = []; requestAnimationFrame(battre); }
    },
    parler(e) { if (secours) return secours.parler(e); env = e; debut = performance.now() + 60; },
  };
}
