#!/usr/bin/env python3
"""Gustav0, le boîtier : écoute, comprend, répond, et sert l'écran et la page de réglages."""
import datetime
import hashlib
import hmac
import http.cookies
import json
import os
import queue
import re
import secrets
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import commandes
from maison import Injoignable, Maison

ICI = os.path.dirname(os.path.realpath(__file__))
DONNEES = os.environ.get("GUSTAVO_DONNEES", "/var/lib/gustavo")
MODELES = os.environ.get("GUSTAVO_MODELES", "/opt/gustavo/modeles")
MAJ = os.environ.get("GUSTAVO_MAJ", "/var/lib/gustavo-maj")
AVATARS = ("visitor", "keeper", "sprout", "sentinel", "lantern", "flame", "warden", "simple")
CADRANS = ("geant", "fin", "aiguilles", "regie", "pixel", "minimaliste")
COULEURS = ("origine", "ambre", "bleu", "vert", "rose")


def lire(*chemin):
    try:
        with open(os.path.join(*chemin), encoding="utf8") as f:
            return f.read().strip()
    except OSError:
        return ""


VERSION = lire(ICI, "../VERSION")
ID = os.path.basename(os.path.dirname(ICI))[:7]             # début du commit, ou « carte » pour la version de la carte SD


class Config(dict):
    DEFAUT = dict(micro="", enceinte="", volume=70, vitesse=100, avatar="visitor", cadran="geant", couleur="origine", expressivite=100,
                  maj_auto=True, maj_canal="main", nuit_debut="22:30", nuit_fin="07:00", ha_rafraichir="", ha_client="",
                  mdp_sel="", mdp="")

    def __init__(self, fichier):
        super().__init__(self.DEFAUT)
        self.f, self.verrou = fichier, threading.Lock()
        try:
            with open(fichier, encoding="utf8") as f:
                self.update({k: v for k, v in json.load(f).items() if k in self.DEFAUT})
        except (OSError, ValueError):
            pass

    def enregistrer(self, **plus):
        with self.verrou:
            self.update(plus)
            tmp = self.f + ".tmp"
            with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf8") as f:
                json.dump(self, f, ensure_ascii=False)
            os.replace(tmp, self.f)                         # une coupure de courant ne laisse jamais un fichier à moitié écrit


def demander_au_pc(texte):
    """PRISE POUR GUSTAVE (OS XIII) : ici, plus tard, la question part vers le meilleur PC du réseau.
    Renvoie la réponse à dire, ou None si aucun PC n'est disponible."""
    return None


class Gustavo:
    def __init__(self, config, maison, oreille=None, bouche=None, micro=None):
        self.c, self.maison, self.oreille, self.bouche, self.micro = config, maison, oreille, bouche, micro
        self.abonnes, self.verrou = set(), threading.Lock()
        self.minuteurs = []                                 # [(fin, durée)]
        self.vue = dict(etat="veille", texte="", muet=False, micro=True, maison=maison.reliee, minuteurs=[],
                        humeur="warm", version=ID, pret=False)
        self.pret = False
        self.regler()
        self.reveille = threading.Event()                   # écran touché
        self.annule = threading.Event()

    def regler(self):
        """Reporte sur l'écran les réglages qui le concernent."""
        self.montrer(nuit=[self.c["nuit_debut"], self.c["nuit_fin"]], cadran=self.c["cadran"],
                     avatar={k: self.c[k] for k in ("avatar", "couleur", "expressivite")})

    # --- écran -------------------------------------------------------------
    def montrer(self, **plus):
        """Met l'écran à jour. « bouche » ne sert qu'une fois : elle n'est pas gardée."""
        with self.verrou:
            bouche = plus.pop("bouche", None)
            if not bouche and all(self.vue.get(k) == v for k, v in plus.items()):
                return
            self.vue.update(plus)
            m = dict(self.vue, **({"bouche": bouche} if bouche else {}))
            for q in list(self.abonnes):
                try:
                    q.put_nowait(m)
                except queue.Full:
                    self.abonnes.discard(q)

    def abonner(self):
        q = queue.Queue(50)
        with self.verrou:
            self.abonnes.add(q)
            q.put(dict(self.vue))
        return q

    # --- parole ------------------------------------------------------------
    def dire(self, texte, humeur="warm"):
        if not self.bouche:
            self.montrer(etat="parole", texte=texte, humeur=humeur)
            return
        self.bouche.coupee.clear()
        a, taux = self.bouche.synthese(texte)
        self.montrer(etat="parole", texte=texte, humeur=humeur, bouche=self.bouche.enveloppe(a, taux))
        if not self.bouche.jouer(a, taux) and not self.bouche.coupee.is_set():
            time.sleep(min(6, 1.5 + len(texte) / 18))       # pas d'enceinte : on laisse le temps de lire

    def bip(self, *f):
        if self.bouche:
            import voix
            self.bouche.coupee.clear()
            self.bouche.jouer(*voix.note(f))

    # --- compréhension -----------------------------------------------------
    def repondre(self, *textes, maintenant=None):
        """Textes entendus, du plus sûr au moins sûr → phrase à dire ('' pour se taire)."""
        r, premier = "", None
        self.compris = True
        for x in textes:
            compris, r = self.comprendre(x() if callable(x) else x, maintenant)
            if compris:
                return r
            premier = premier or r
        self.compris = False
        return premier or ""

    def comprendre(self, texte, maintenant=None):
        """→ (compris, phrase à dire). Dans l'ordre : Gustav0 seul, la maison, un PC."""
        t = commandes.nettoyer(texte)
        if not t:
            return False, ""
        a = commandes.comprendre(t, maintenant or datetime.datetime.now())
        if a:
            return True, self.agir(*a)
        if self.maison.reliee:
            try:
                compris, dit = self.maison.ordre(t)
                if compris:
                    return True, dit
            except Injoignable:
                return True, demander_au_pc(t) or "Je n'arrive pas à joindre la maison."
        r = demander_au_pc(t)
        if r:
            return True, r
        if not self.maison.reliee:
            return False, "La maison n'est pas encore reliée. Ouvre gustavo point local sur ton téléphone."
        return False, "Je n'ai pas compris « %s »." % t

    def agir(self, action, v):
        if action == "dire":
            return v
        if action == "minuteur":
            self.minuteurs = sorted(self.minuteurs + [(time.time() + v, v)])
            self.montrer(minuteurs=[f for f, _ in self.minuteurs])
            return "Minuteur de %s lancé." % commandes.dire_duree(v)
        if action == "minuteur_annuler":
            n, self.minuteurs = len(self.minuteurs), []
            self.montrer(minuteurs=[])
            return "Minuteur annulé." if n == 1 else "%d minuteurs annulés." % n if n else "Aucun minuteur en cours."
        if action == "minuteur_reste":
            return "Il reste %s." % commandes.dire_duree(max(1, self.minuteurs[0][0] - time.time())) if self.minuteurs else "Aucun minuteur en cours."
        if action in ("volume", "volume_relatif"):
            self.c.enregistrer(volume=max(0, min(100, v + (self.c["volume"] if action == "volume_relatif" else 0))))
            return "Volume à %d." % self.c["volume"]
        if action == "micro_couper":
            self.couper_micro(True)
            return "Micro coupé. Touche l'écran pour le rallumer."
        return ""

    def couper_micro(self, oui):
        self.montrer(muet=bool(oui))

    def toucher(self):
        """Écran touché : interrompt Gustav0 s'il parle, sinon lui donne la parole."""
        if self.vue["etat"] == "veille":
            if self.vue["muet"]:
                self.couper_micro(False)
            self.reveille.set()
        else:
            self.annule.set()
            if self.bouche:
                self.bouche.couper()

    # --- boucle ------------------------------------------------------------
    def sonner(self):
        """Annonce les minuteurs finis. → vrai si Gustav0 a parlé."""
        finis = [d for f, d in self.minuteurs if f <= time.time()]
        if not finis:
            return False
        self.minuteurs = [x for x in self.minuteurs if x[0] > time.time()]
        self.montrer(etat="parole", texte="C'est l'heure", minuteurs=[f for f, _ in self.minuteurs])
        self.annule.clear()
        for _ in range(3):
            if self.annule.is_set():
                break
            self.bip(784, 988, 1175)
            self.dire("Ton minuteur de %s est terminé." % commandes.dire_duree(finis[0]), "delighted")
        self.montrer(etat="veille", texte="")
        return True

    def echange(self, blocs, touche=False):
        self.annule.clear()
        self.montrer(etat="ecoute", texte="")
        if touche:
            self.bip(660, 880)
        textes = self.oreille.ordre(blocs, lambda t: self.montrer(texte=t), lambda: not self.annule.is_set(), touche)
        if textes and not self.annule.is_set():
            self.montrer(etat="reflexion", texte=commandes.nettoyer(textes[0]))
            r = self.repondre(*textes)
            if r and not self.annule.is_set():
                self.dire(r, "warm" if self.compris else "unsure")
        self.montrer(etat="veille", texte="")

    def ecouter(self, blocs):
        """Boucle principale. Pendant que Gustav0 parle, le son du micro est jeté : il ne s'entend pas lui-même."""
        blocs = iter(blocs)
        frais = time.monotonic()
        for b in blocs:
            # Blocs en retard après une réponse : lus bien plus vite que le temps réel, donc à jeter.
            if time.monotonic() < frais:
                continue
            touche = self.reveille.is_set()
            self.reveille.clear()
            if self.sonner():
                parle = True
            elif touche or not self.vue["muet"] and self.oreille.reveil(b):
                self.echange(blocs, touche)
                parle = True
            else:
                parle = False
            if parle:
                self.oreille.oublier()
                frais = time.monotonic() + .4

    def sans_micro(self):
        """Les minuteurs sonnent même sans micro."""
        while True:
            time.sleep(.5)
            if not self.vue["micro"]:
                self.sonner()

    def noms_maison(self):
        while True:
            try:
                noms = self.maison.noms() if self.maison.reliee else []
                self.montrer(maison=self.maison.reliee)
                self.oreille.apprendre(commandes.VOCABULAIRE + noms)
                time.sleep(600)
            except (Injoignable, ValueError):
                time.sleep(20)


class Acces:
    """Mot de passe choisi à la préparation de la carte, sessions en mémoire, essais limités."""

    def __init__(self, config):
        self.c, self.sessions, self.essais = config, {}, []

    def entrer(self, mdp):
        t = time.monotonic()
        self.essais = [x for x in self.essais if t - x < 60]
        if len(self.essais) >= 5:
            return None
        h = hashlib.pbkdf2_hmac("sha256", mdp.encode(), bytes.fromhex(self.c["mdp_sel"]), 200000).hex()
        if not self.c["mdp"] or not hmac.compare_digest(h, self.c["mdp"]):
            self.essais.append(t)
            return None
        s = secrets.token_urlsafe(32)
        self.sessions[s] = t + 30 * 86400
        return s

    def changer(self, ancien, nouveau):
        """Change le mot de passe et déconnecte tous les appareils."""
        if not self.entrer(ancien) or len(nouveau) < 10:
            return False
        sel = secrets.token_bytes(16)
        self.c.enregistrer(mdp_sel=sel.hex(), mdp=hashlib.pbkdf2_hmac("sha256", nouveau.encode(), sel, 200000).hex())
        self.sessions.clear()
        return True

    def valide(self, s):
        return self.sessions.get(s, 0) > time.monotonic()


def appareil():
    """État du boîtier pour la page web."""
    m = dict(re.findall(r"^(\w+):\s+(\d+)", lire("/proc/meminfo"), re.M))
    d = os.statvfs("/")
    temp = lire("/sys/class/thermal/thermal_zone0/temp")
    try:
        maj = json.loads(lire(MAJ, "etat.json") or "{}")
    except ValueError:
        maj = {}
    return dict(version=VERSION, id=ID, temperature=int(temp) // 1000 if temp.isdigit() else None,
                memoire=round(100 - 100 * int(m.get("MemAvailable", 0)) / int(m.get("MemTotal", 0) or 1)),
                disque=round(100 - 100 * d.f_bavail / d.f_blocks), allume=int(float((lire("/proc/uptime") or "0").split()[0])),
                maj={k: maj.get(k) for k in ("etat", "message", "date")})


def fabriquer_serveur(g, port=80, adresse=""):
    acces, etats = Acces(g.c), {}
    types = {".html": "text/html; charset=utf-8", ".ttf": "font/ttf", ".js": "text/javascript; charset=utf-8", ".woff2": "font/woff2",
             ".svg": "image/svg+xml"}

    class Page(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def hote(self):
            return (self.headers.get("Host") or "").rsplit(":", 1)[0]

        def ecran(self):
            """L'écran du boîtier lui-même : seul à être dispensé de mot de passe."""
            return self.client_address[0] == "127.0.0.1" and self.hote() == "127.0.0.1"

        def connecte(self):
            c = http.cookies.SimpleCookie(self.headers.get("Cookie", ""))
            return self.ecran() or "gustavo" in c and acces.valide(c["gustavo"].value)

        def rendre(self, code, corps=b"", genre="application/json", **entetes):
            if not isinstance(corps, bytes):
                corps = json.dumps(corps, ensure_ascii=False).encode()
            self.send_response(code)
            for k, v in {"Content-Type": genre, "Content-Length": len(corps), "Cache-Control": "no-store",
                         "X-Frame-Options": "DENY", "X-Content-Type-Options": "nosniff", **entetes}.items():
                self.send_header(k.replace("_", "-"), str(v))
            self.end_headers()
            self.wfile.write(corps)

        def fichier(self, nom):
            with open(os.path.join(ICI, "web", nom), "rb") as f:
                self.rendre(200, f.read(), types[os.path.splitext(nom)[1]])

        def do_GET(self):
            u = urllib.parse.urlsplit(self.path)
            q = dict(urllib.parse.parse_qsl(u.query))
            if u.path == "/":
                return self.fichier("ecran.html" if self.ecran() else "reglages.html")
            if u.path in ("/SpaceGrotesk.ttf", "/Urbanist-200.woff2", "/PlexMono-500.woff2", "/Pixelify-500.woff2", "/icone.svg",
                          "/avatar.js", "/visage.js", "/visi.js", "/cadrans.js", "/demarrage.js"):
                return self.fichier(u.path[1:])
            if u.path == "/api/sante" and self.ecran():
                return self.rendre(200, {"pret": g.pret, "id": ID, "occupe": g.vue["etat"] != "veille" or bool(g.minuteurs)})
            if not self.connecte():
                return self.rendre(401, {"erreur": "mot de passe"})
            if u.path == "/api/appareil":
                return self.rendre(200, appareil())
            if u.path == "/flux":
                return self.flux()
            if u.path == "/api/reglages":
                import voix
                return self.rendre(200, dict({k: g.c[k] for k in ("micro", "enceinte", "volume", "vitesse", "nuit_debut", "nuit_fin",
                                                                   "avatar", "couleur", "expressivite", "cadran", "maj_auto", "maj_canal")},
                                             micros=voix.cartes("arecord"), enceintes=voix.cartes("aplay"),
                                             maison=g.maison.reliee, maison_prete=g.maison.repond(), muet=g.vue["muet"]))
            if u.path == "/maison/relier":
                e = secrets.token_urlsafe(16)
                etats[e] = "http://%s/" % self.headers["Host"]
                return self.rendre(302, Location="http://%s:8123/auth/authorize?%s" % (self.hote(), urllib.parse.urlencode(
                    dict(client_id=etats[e], redirect_uri=etats[e] + "maison/retour", state=e))))
            if u.path == "/maison/retour":
                client = etats.pop(q.get("state"), None)
                try:
                    if not client or "code" not in q:
                        raise ValueError
                    g.maison.relier(q["code"], client)
                    g.montrer(maison=True)
                    return self.rendre(302, Location="/")
                except (OSError, ValueError, KeyError):
                    return self.rendre(302, Location="/?maison=echec")
            self.rendre(404, {"erreur": "introuvable"})

        def flux(self):
            q = g.abonner()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            try:
                while True:
                    try:
                        m = "data: %s\n\n" % json.dumps(q.get(timeout=15), ensure_ascii=False)
                    except queue.Empty:
                        if q not in g.abonnes:
                            return
                        m = ": la\n\n"
                    self.wfile.write(m.encode())
                    self.wfile.flush()
            except OSError:
                pass
            finally:
                with g.verrou:
                    g.abonnes.discard(q)

        def do_POST(self):
            try:
                n = int(self.headers.get("Content-Length") or 0)
                if n > 10000 or not (self.headers.get("Content-Type") or "").startswith("application/json"):
                    self.close_connection = True
                    return self.rendre(400, {"erreur": "demande refusée"})
                d = json.loads(self.rfile.read(n) or b"{}")
                if not isinstance(d, dict):
                    raise ValueError
            except ValueError:
                return self.rendre(400, {"erreur": "demande illisible"})
            if self.path == "/api/entrer":
                s = acces.entrer(str(d.get("mdp", "")))
                if not s:
                    return self.rendre(403, {"erreur": "Attends une minute" if len(acces.essais) >= 5 else "Mot de passe incorrect"})
                return self.rendre(200, {}, Set_Cookie="gustavo=%s; HttpOnly; SameSite=Strict; Path=/; Max-Age=2592000" % s)
            if not self.connecte():
                return self.rendre(401, {"erreur": "mot de passe"})
            if self.path == "/api/toucher":
                g.toucher()
            elif self.path == "/api/micro":
                g.couper_micro(d.get("muet"))
            elif self.path == "/api/dire" and g.vue["etat"] == "veille":
                threading.Thread(target=lambda: (g.dire("Bonjour, je suis Gustav0."), g.montrer(etat="veille", texte="")), daemon=True).start()
            elif self.path == "/api/ordre":
                return self.rendre(200, {"reponse": g.repondre(str(d.get("texte", ""))[:300])})
            elif self.path == "/api/mdp":
                if not acces.changer(str(d.get("ancien", "")), str(d.get("nouveau", ""))):
                    return self.rendre(403, {"erreur": "Mot de passe actuel incorrect, ou nouveau trop court"})
            elif self.path == "/api/demande" and d.get("action") in ("maj", "redemarrer", "eteindre"):
                D = os.path.join(DONNEES, "demandes")
                os.makedirs(D, exist_ok=True)
                open(os.path.join(D, d["action"]), "w").close()
            elif self.path == "/api/maison/delier":
                g.maison.delier()
                g.montrer(maison=False)
            elif self.path == "/api/reglages":
                try:
                    plus = {k: str(d[k])[:80] for k in ("micro", "enceinte") if k in d}
                    for k, bas, haut in (("volume", 0, 100), ("vitesse", 70, 140), ("expressivite", 0, 100)):
                        if k in d:
                            plus[k] = max(bas, min(haut, int(d[k])))
                    for k, L in (("avatar", AVATARS), ("cadran", CADRANS), ("couleur", COULEURS), ("maj_canal", ("main", "beta")), ("maj_auto", (True, False))):
                        if k in d:
                            plus[k] = L[L.index(d[k])]
                    for k in ("nuit_debut", "nuit_fin"):
                        if k in d:
                            plus[k] = datetime.time.fromisoformat(d[k]).strftime("%H:%M")
                except (ValueError, TypeError):
                    return self.rendre(400, {"erreur": "réglage refusé"})
                g.c.enregistrer(**plus)
                g.regler()
                if "micro" in plus and g.micro:
                    g.micro.relancer()
            else:
                return self.rendre(404, {"erreur": "introuvable"})
            self.rendre(200, {})

    s = ThreadingHTTPServer((adresse, port), Page)
    s.daemon_threads = True
    return s


def principal():
    c = Config(os.path.join(DONNEES, "config.json"))
    g = Gustavo(c, Maison(c))
    s = fabriquer_serveur(g, int(os.environ.get("GUSTAVO_PORT", 80)))
    threading.Thread(target=s.serve_forever, daemon=True).start()    # l'écran s'affiche avant le chargement des voix
    import voix
    g.bouche = voix.Bouche(os.path.join(MODELES, "voix.onnx"), c)
    g.oreille = voix.Oreille(os.path.join(MODELES, "oreille"))
    g.oreille.apprendre(commandes.VOCABULAIRE)
    g.micro = voix.Micro(c, lambda present: g.montrer(micro=present))
    for f in (g.noms_maison, g.sans_micro):
        threading.Thread(target=f, daemon=True).start()
    g.pret = True
    g.montrer(pret=True)
    g.ecouter(g.micro)


if __name__ == "__main__":
    principal()
