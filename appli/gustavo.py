#!/usr/bin/env python3
"""Gustav0, le boîtier : écoute, comprend, répond, et sert l'écran et la page de réglages."""
import collections
import copy
import datetime
import hashlib
import hmac
import http.cookies
import json
import os
import queue
import platform
import re
import secrets
import subprocess
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cerveau
import commandes
import grandes
from maison import Injoignable, Maison

ICI = os.path.dirname(os.path.realpath(__file__))
DONNEES = os.environ.get("GUSTAVO_DONNEES", "/var/lib/gustavo")
MODELES = os.environ.get("GUSTAVO_MODELES", "/opt/gustavo/modeles")
MAJ = os.environ.get("GUSTAVO_MAJ", "/var/lib/gustavo-maj")
AVATARS = ("visitor", "keeper", "sprout", "sentinel", "lantern", "flame", "warden", "simple")
CADRANS = ("geant", "fin", "aiguilles", "regie", "pixel", "minimaliste")
COULEURS = ("origine", "ambre", "bleu", "vert", "rose")
TEINTES = ("ambre", "bleu", "vert", "rose", "blanc")
BLOCS = ("date", "meteo", "agenda", "minuteur", "reveil")   # ce qui accompagne l'heure
PAGES = ("minuteurs", "meteo", "agenda", "maison", "musique")
# Réglages montrés sur la page web et mis dans la sauvegarde : jamais le mot de passe ni la liaison de la maison.
REGLABLES = ("micro", "enceinte", "volume", "vitesse", "nuit_debut", "nuit_fin", "avatar", "couleur", "expressivite", "cadran", "cadran_nuit",
             "teinte", "blocs", "pages", "retour", "maj_auto", "maj_canal", "maison_choix", "reveils", "reveil_lumiere",
             "routines", "courses", "notes")
# Signaux de Gustav0. Le sien monte comme son nom : Gus-ta-v0.
SONS = dict(nom=(523, 0, 659, 988), ecoute=(784, 1175), fin=(988, 784, 1175), reprise=(659, 784, 988, 1319))
TALLY = ("rouge", "vert", "eteint")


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
                  mdp_sel="", mdp="", maison_choix=[], reveils=[], reveil_lumiere="", retour=60,
                  cadran_nuit="", teinte="ambre", blocs=["date", "minuteur", "reveil"], pages=list(PAGES),
                  routines=[dict(id="nuit", nom="Bonne nuit", ordres=["éteins toutes les lumières"], reponse="Bonne nuit.")],
                  courses=[], notes=[], regie_cle="", pcs=[], ias=[], ia_seul=True)

    def __init__(self, fichier):
        super().__init__(copy.deepcopy(self.DEFAUT))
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


def valider(d):
    """Réglages reçus → réglages sûrs. ValueError si l'un d'eux est impossible."""
    if not isinstance(d, dict):
        raise ValueError("réglages illisibles")
    plus = {k: str(d[k])[:80] for k in ("micro", "enceinte") if k in d}
    for k, bas, haut in (("volume", 0, 100), ("retour", 0, 600), ("vitesse", 70, 140), ("expressivite", 0, 100)):
        if k in d:
            plus[k] = max(bas, min(haut, int(d[k])))
    for k, L in (("avatar", AVATARS), ("cadran", CADRANS), ("cadran_nuit", ("",) + CADRANS), ("couleur", COULEURS), ("teinte", TEINTES),
                 ("maj_canal", ("main", "beta")), ("maj_auto", (True, False))):
        if k in d:
            plus[k] = L[L.index(d[k])]
    for k, L in (("blocs", BLOCS), ("pages", PAGES)):
        if k in d:
            plus[k] = [x for x in L if x in list(d[k])]
    for k in ("nuit_debut", "nuit_fin"):
        if k in d:
            plus[k] = datetime.time.fromisoformat(d[k]).strftime("%H:%M")
    if "maison_choix" in d:
        plus["maison_choix"] = [str(x)[:120] for x in list(d["maison_choix"])[:24]]
    if "reveil_lumiere" in d:
        if d["reveil_lumiere"] and not re.fullmatch(r"light\.\w+", str(d["reveil_lumiere"])):
            raise ValueError("lumière inconnue")
        plus["reveil_lumiere"] = str(d["reveil_lumiere"])
    if "reveils" in d:
        try:
            plus["reveils"] = [dict(id=re.sub(r"\W", "", str(x.get("id") or ""))[:16] or secrets.token_hex(4), actif=bool(x["actif"]),
                                    heure=datetime.time.fromisoformat(x["heure"]).strftime("%H:%M"),
                                    jours=sorted({int(j) for j in x["jours"] if 0 <= int(j) <= 6})) for x in d["reveils"][:20]]
        except (KeyError, AttributeError):
            raise ValueError("réveil refusé")
    if "routines" in d:
        try:
            plus["routines"] = [dict(id=re.sub(r"\W", "", str(x.get("id") or ""))[:16] or secrets.token_hex(4), nom=str(x["nom"]).strip()[:40],
                                     ordres=[str(o).strip()[:200] for o in list(x["ordres"])[:12] if str(o).strip()], reponse=str(x.get("reponse") or "").strip()[:200])
                                for x in d["routines"][:20] if str(x["nom"]).strip()]
        except (KeyError, AttributeError):
            raise ValueError("routine refusée")
    if "courses" in d:
        plus["courses"] = [str(x).strip()[:60] for x in list(d["courses"])[:100] if str(x).strip()]
    if "notes" in d:
        try:
            plus["notes"] = [dict(quand=int(x["quand"]), texte=str(x["texte"])[:300]) for x in d["notes"][:100]]
        except (KeyError, AttributeError):
            raise ValueError("note refusée")
    return plus


class Gustavo:
    def __init__(self, config, maison, oreille=None, bouche=None, micro=None):
        self.c, self.maison, self.oreille, self.bouche, self.micro = config, maison, oreille, bouche, micro
        self.cerveau, self.en_voix = cerveau.Cerveau(config), False
        self.grandes = grandes.Grandes(config, os.path.join(os.path.dirname(os.path.abspath(config.f)), "ia"))
        self.abonnes, self.verrou = set(), threading.Lock()
        self.minuteurs = []                                 # [dict(id, fin, duree, nom)], le plus proche d'abord
        self.sonnerie = None                                # réveil en train de sonner
        self.n = 0
        self.journal = collections.deque(maxlen=30)         # dernières demandes, en mémoire seulement
        self.vue = dict(etat="veille", texte="", muet=False, micro=True, maison=maison.reliee, minuteurs=[],
                        humeur="warm", version=ID, pret=False, infos={}, reveil=None, plateau=None)
        self.pret = False
        self.regler()
        self.programmer(debut=True)
        self.reveille = threading.Event()                   # écran touché
        self.annule = threading.Event()

    def regler(self):
        """Reporte sur l'écran les réglages qui le concernent."""
        self.montrer(nuit=[self.c["nuit_debut"], self.c["nuit_fin"]], cadran=self.c["cadran"],
                     cadran_nuit=self.c["cadran_nuit"], teinte=self.c["teinte"], blocs=self.c["blocs"], pages=self.c["pages"],
                     retour=self.c["retour"], avatar={k: self.c[k] for k in ("avatar", "couleur", "expressivite")})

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

    def signal(self, nom):
        self.bip(*SONS[nom])

    def bip(self, *f):
        if self.bouche:
            import voix
            self.bouche.coupee.clear()
            self.bouche.jouer(*voix.note(f))

    # --- compréhension -----------------------------------------------------
    def repondre(self, *textes, maintenant=None, son=b""):
        """Textes entendus, du plus sûr au moins sûr → phrase à dire ('' pour se taire).
        « son » : la phrase enregistrée. Si rien n'est compris, un PC l'écoute mieux, et Gustav0 réessaie avant de poser la question."""
        premier = entendu = None
        self.compris = True
        textes = [x() if callable(x) else x for x in textes[:1]] + list(textes[1:])
        r = self.demande_explicite(textes[0] if textes else "", son)
        if r is not None:
            return r
        for x in textes:
            t = x() if callable(x) else x
            compris, r = self.comprendre(t, maintenant)
            if compris:
                self.noter(t, r, True)
                return r
            premier, entendu = premier or r, entendu or t
        fin = self.cerveau.entendre(son) if son and self.c["pcs"] and not self.annule.is_set() else ""
        fin = re.sub(r"^.{0,40}?\bgustav\w*(?:[ -][oe0]\b)?[\s,.!?…]*", "", fin, flags=re.I | re.S)
        if fin:
            entendu = fin
            self.montrer(texte=fin)
            compris, r = self.comprendre(fin, maintenant)
            if compris:
                self.noter(fin, r, True)
                return r
        r = self.demander_au_pc(entendu)                    # après tous les essais : une lampe mal entendue ne doit pas finir en question
        if r is not None:
            self.compris = True
            self.noter(entendu, r, True)
            return r
        if self.c["ia_seul"] and self.c["ias"] and len(commandes.nettoyer(entendu or "").split()) > 2:
            r = self.demander_a_une_ia(entendu)             # aucun PC : Claude ou Gemini, si la personne l'a permis
            if r is not None:
                self.noter(entendu, r, True)
                return r
        self.compris = False
        if self.c["pcs"] and len(commandes.nettoyer(entendu or "").split()) > 1:
            premier = "Je ne sais pas faire ça seul, et aucun ordinateur avec Gustave ne répond."
        if premier:
            self.noter(entendu, premier, False)
        return premier or ""

    def demande_explicite(self, texte, son):
        """« Demande à Claude… » : posée d'ici si cette IA y est reliée. Sinon None, et un PC s'en charge peut-être."""
        x = grandes.demandee(texte)
        if not x or x[0] not in self.c["ias"]:
            return None
        fin = grandes.demandee(self.cerveau.entendre(son)) if son and self.c["pcs"] and not self.annule.is_set() else None
        ia, q = fin if fin and fin[1] else x                # un PC relié entend mieux les noms propres et les chiffres
        r = self.demander_a_une_ia(q, ia) if len(q.split()) > 1 else "Que veux-tu demander à %s ?" % grandes.IA[ia][0]
        self.noter(texte, r, True)
        return r

    def demander_a_une_ia(self, texte, ia=""):
        """→ phrase à dire. À la voix, chaque phrase est dite dès qu'elle arrive ; la dernière est rendue."""
        L, voix = [], self.en_voix
        self.montrer(etat="reflexion", texte=texte)
        try:
            for phrase in self.grandes.demander(texte, ia, self.annule.is_set):
                if voix and L:
                    self.dire(L.pop())
                    self.montrer(etat="reflexion", texte=texte)
                L.append(phrase)
                if self.annule.is_set():
                    return ""
        except grandes.Pas as e:
            return str(e)
        return "" if self.annule.is_set() else " ".join(L) or "Je n'ai pas eu de réponse."

    def demander_au_pc(self, texte):
        """Ce que ni Gustav0 ni la maison ne savent faire part vers Gustave, sur un PC. → phrase à dire, ou None.
        À la voix, chaque phrase est dite dès qu'elle arrive ; la dernière est rendue."""
        t = (texte or "").strip()
        t = commandes.nettoyer(t) if t.islower() else t     # l'écoute fine garde majuscules, chiffres et ponctuation : utiles au PC
        if len(t.split()) < 2 or not self.c["pcs"]:
            return None
        L, voix = [], self.en_voix
        for phrase in self.cerveau.demander(t, self.annule.is_set):
            if voix and L:
                self.dire(L.pop())
                self.montrer(etat="reflexion", texte=t)
            L.append(phrase)
            if self.annule.is_set():
                return ""
        return "" if self.annule.is_set() else " ".join(L) or None

    def trouver_routine(self, t):
        def simple(x):
            return re.sub(r"[^a-z0-9]+", " ", commandes.sans_accents(x.lower())).strip()
        t = re.sub(r"^(?:lance|active|demarre)(?: la)?(?: routine)? ", "", simple(t))
        return next((x for x in self.c["routines"] if simple(x["nom"]) == t), None)

    def lancer_routine(self, x):
        """Chaque ordre est traité comme s'il avait été dit. Une routine n'en lance pas une autre."""
        rates, dernier = [], ""
        for o in x["ordres"]:
            compris, dit = self.comprendre(o, routines=False)
            if not compris or dit.startswith("Je n'arrive pas"):
                rates.append(o)
                dernier = dit
        if rates and len(rates) == len(x["ordres"]):
            return dernier
        if rates:
            return "C'est fait, sauf : %s." % ", ".join(rates)
        return x["reponse"] or "C'est fait."

    # --- plateau -----------------------------------------------------------
    def pause(self, duree):
        self.quitter_plateau()
        self.montrer(plateau=dict(mode="pause", fin=time.time() + duree, duree=duree))

    def tally(self, couleur):
        """Rouge : à l'antenne. Vert : prêt. Le micro se coupe et plus rien ne sonne."""
        p = self.vue["plateau"]
        if not p or p["mode"] != "tournage":
            p = dict(mode="tournage", muet=self.vue["muet"], tally="", depuis=0)
        if p["tally"] != couleur:
            p = dict(p, tally=couleur, depuis=time.time())
        self.annule.set()
        if self.bouche:
            self.bouche.couper()
        self.montrer(plateau=p, muet=True)

    def quitter_plateau(self):
        p = self.vue["plateau"]
        if p:
            self.montrer(plateau=None, **({"muet": p["muet"]} if p["mode"] == "tournage" else {}))
            if p["mode"] == "tournage":
                self.programmer(debut=True)                 # les réveils passés pendant la prise ne sonnent pas après coup

    def regie(self, ordre, duree=900):
        """Commandes de la page web, d'un Stream Deck ou de Companion."""
        if ordre in TALLY:
            self.tally(ordre)
        elif ordre == "pause":
            self.pause(max(60, min(7200, int(duree))))
        elif ordre == "plus" and (self.vue["plateau"] or {}).get("mode") == "pause":
            p = self.vue["plateau"]
            self.montrer(plateau=dict(p, fin=p["fin"] + 300, duree=p["duree"] + 300))
        elif ordre == "fin":
            self.quitter_plateau()
        else:
            raise ValueError("ordre inconnu")

    def noter(self, texte, reponse, compris):
        self.journal.appendleft(dict(quand=int(time.time()), texte=commandes.nettoyer(texte) or texte, reponse=reponse, compris=compris))

    def comprendre(self, texte, maintenant=None, routines=True):
        """→ (compris, phrase à dire). Dans l'ordre : les routines, Gustav0 seul, la maison, un PC."""
        t = commandes.nettoyer(texte)
        if not t:
            return False, ""
        x = routines and self.trouver_routine(t)
        if x:
            return True, self.lancer_routine(x)
        a = commandes.comprendre(t, maintenant or datetime.datetime.now())
        if a:
            return True, self.agir(*a)
        if self.maison.reliee:
            try:
                compris, dit = self.maison.ordre(t)
                if compris:
                    return True, dit
            except Injoignable:
                return False, "Je n'arrive pas à joindre la maison."
        if not self.maison.reliee:
            return False, "La maison n'est pas encore reliée. Ouvre gustavo point local sur ton téléphone."
        return False, "Je n'ai pas compris « %s »." % t

    def agir(self, action, v):
        if action == "dire":
            return v
        if action == "minuteur":
            self.minuteur(*v)
            return "Minuteur %sde %s lancé." % (v[1] + " " if v[1] else "", commandes.dire_duree(v[0]))
        if action == "minuteur_annuler":
            n, self.minuteurs = len(self.minuteurs), []
            self.montrer(minuteurs=[])
            return "Minuteur annulé." if n == 1 else "%d minuteurs annulés." % n if n else "Aucun minuteur en cours."
        if action == "minuteur_reste":
            return "Il reste %s." % commandes.dire_duree(max(1, self.minuteurs[0]["fin"] - time.time())) if self.minuteurs else "Aucun minuteur en cours."
        if action == "reveil":
            (h, m), jours = v
            p = self.reveil(h, m, jours)
            quand = commandes.dire_jours(jours) or {0: "aujourd'hui", 1: "demain"}[(datetime.datetime.fromtimestamp(p).date() - datetime.date.today()).days]
            return "Réveil à %s, %s." % (commandes.dire_hm(h, m), quand)
        if action == "reveil_quand":
            p = self.prochain()
            return "Prochain réveil %s à %s." % (self.dire_jour(p), commandes.dire_hm(*map(int, p["heure"].split(":")))) if p else "Aucun réveil prévu."
        if action == "reveil_annuler":
            p = self.prochain()
            if not p:
                return "Aucun réveil prévu."
            self.c.enregistrer(reveils=[dict(x, actif=False) if x["id"] == p["id"] else x for x in self.c["reveils"]])
            self.programmer()
            return "Réveil de %s annulé." % commandes.dire_hm(*map(int, p["heure"].split(":")))
        if action in ("volume", "volume_relatif"):
            self.c.enregistrer(volume=max(0, min(100, v + (self.c["volume"] if action == "volume_relatif" else 0))))
            return "Volume à %d." % self.c["volume"]
        if action == "pause":
            self.pause(v)
            return "Pause de %s." % commandes.dire_duree(v)
        if action == "tournage":
            self.tally("eteint")
            return "Mode tournage. Je me tais."
        if action == "plateau_fin":
            if not self.vue["plateau"]:
                return "Rien à arrêter."
            self.quitter_plateau()
            return "C'est reparti."
        if action == "courses_ajouter":
            L = [x for x in v if x.lower() not in (y.lower() for y in self.c["courses"])]
            self.c.enregistrer(courses=(self.c["courses"] + L)[:100])
            return "C'est noté : %s." % " et ".join(v) if L else "C'est déjà sur la liste."
        if action == "courses_oter":
            bas = [x.lower() for x in v]
            L = [x for x in self.c["courses"] if x.lower() not in bas]
            trouve = len(L) < len(self.c["courses"])
            self.c.enregistrer(courses=L)
            return "C'est retiré." if trouve else "Ce n'est pas sur la liste."
        if action == "courses_vider":
            self.c.enregistrer(courses=[])
            return "La liste est vide."
        if action == "courses_lire":
            L = self.c["courses"]
            return "Sur la liste : %s." % (", ".join(L[:-1]) + " et " + L[-1] if len(L) > 1 else L[0]) if L else "La liste est vide."
        if action == "note":
            self.c.enregistrer(notes=([dict(quand=int(time.time()), texte=v)] + self.c["notes"])[:100])
            return "C'est noté."
        if action == "notes_lire":
            L = [x["texte"] for x in self.c["notes"][:3]]
            return "%s : %s." % ("Tes dernières notes" if len(L) > 1 else "Ta note", ". ".join(L)) if L else "Aucune note."
        if action == "micro_couper":
            self.couper_micro(True)
            return "Micro coupé. Touche l'écran pour le rallumer."
        return ""

    def couper_micro(self, oui):
        self.montrer(muet=bool(oui))

    # --- minuteurs et réveils ----------------------------------------------
    def minuteur(self, duree, nom=""):
        self.n += 1
        self.minuteurs = sorted(self.minuteurs + [dict(id=self.n, fin=time.time() + duree, duree=duree, nom=nom)], key=lambda x: x["fin"])
        self.montrer(minuteurs=list(self.minuteurs))

    def changer_minuteur(self, i, plus=0):
        """plus = secondes ajoutées ; 0 = supprimer."""
        self.minuteurs = sorted((dict(x, fin=x["fin"] + plus, duree=x["duree"] + plus) if x["id"] == i else x
                                 for x in self.minuteurs if plus or x["id"] != i), key=lambda x: x["fin"])
        self.montrer(minuteurs=list(self.minuteurs))

    @staticmethod
    def echeance(x, apres):
        """Prochaine sonnerie d'un réveil, en heure locale (changements d'heure compris)."""
        h, m = map(int, x["heure"].split(":"))
        d = datetime.datetime.fromtimestamp(apres)
        for n in range(9):
            t = (d + datetime.timedelta(days=n)).replace(hour=h, minute=m, second=0, microsecond=0)
            if t.timestamp() > apres and (not x["jours"] or t.weekday() in x["jours"]):
                return t.timestamp()

    def programmer(self, debut=False):
        """Recalcule les échéances. Au démarrage, un réveil manqué de moins de 10 minutes sonne quand même."""
        t = time.time()
        L = []
        for x in self.c["reveils"]:
            x = dict(x)
            if debut and x["actif"] and x.get("prochain") and x["prochain"] < t - 600 and not x["jours"]:
                x["actif"] = False
            if not (debut and x.get("prochain") and t - 600 <= x["prochain"] <= t):
                x["prochain"] = self.echeance(x, t) if x["actif"] else None
            L.append(x)
        if L != self.c["reveils"]:
            self.c.enregistrer(reveils=L)
        p = self.prochain()
        self.montrer(reveil=dict(quand=p["prochain"], heure=p["heure"]) if p else None)

    def prochain(self):
        return min((x for x in self.c["reveils"] if x["actif"] and x.get("prochain")), key=lambda x: x["prochain"], default=None)

    @staticmethod
    def dire_jour(x):
        d = datetime.date.fromtimestamp(x["prochain"])
        n = (d - datetime.date.today()).days
        return {0: "aujourd'hui", 1: "demain"}.get(n, commandes.JOURS[d.weekday()])

    def reveil(self, h, m, jours):
        """Ajoute un réveil, ou réactive le même. → échéance"""
        x = dict(id=secrets.token_hex(4), heure="%02d:%02d" % (h, m), jours=sorted(jours), actif=True)
        self.c.enregistrer(reveils=[y for y in self.c["reveils"] if (y["heure"], y["jours"]) != (x["heure"], x["jours"])] + [x])
        self.programmer()
        return next(y["prochain"] for y in self.c["reveils"] if y["id"] == x["id"])

    def arreter_reveil(self, repeter=False):
        """Bouton de l'écran ou voix. Répéter : il sonnera de nouveau dans 9 minutes."""
        s, self.sonnerie = self.sonnerie, None
        self.annule.set()
        if self.bouche:
            self.bouche.couper()
        if s and repeter:
            t = datetime.datetime.fromtimestamp(time.time() + 540)
            self.reveil(t.hour, t.minute, [])

    def reveiller(self, blocs=None):
        """Fait sonner un réveil arrivé à échéance, de plus en plus fort, 10 minutes au plus. → vrai si ça a sonné"""
        x = self.prochain()
        if not x or x["prochain"] > time.time() or (self.vue["plateau"] or {}).get("mode") == "tournage":
            return False
        self.c.enregistrer(reveils=[dict(y, actif=bool(y["jours"])) if y["id"] == x["id"] else y for y in self.c["reveils"]])
        self.programmer()
        self.annule.clear()
        self.sonnerie = x
        self.montrer(etat="reveil", texte=x["heure"])
        fin, n = time.monotonic() + 600, 0
        while self.sonnerie and time.monotonic() < fin:
            if self.bouche:
                import voix
                self.bouche.coupee.clear()
                # Jamais muet, même si le volume est à zéro : un réveil doit réveiller.
                self.bouche.jouer(*voix.note([523, 659, 784, 1047, 784, 659] * 2, .16), volume=min(100, max(35, self.c["volume"]) * min(1, .4 + n * .1)))
            n += 1
            if not self.sonnerie:
                break
            if blocs and self.oreille:
                t = self.oreille.entendre(blocs, 2.5)
                if re.search(r"\b(?:stop|arrête|arrêter|gustav[eo]|merci|debout|réveillé)\b", t):
                    self.arreter_reveil()
                elif re.search(r"\b(?:encore|minutes?|plus tard|répète)\b", t):
                    self.arreter_reveil(repeter=True)
            else:
                self.annule.wait(2.5)
        self.sonnerie = None
        self.montrer(etat="veille", texte="")
        return True

    def aube(self):
        """Lumière qui monte pendant les 10 minutes avant le réveil."""
        x, i = self.prochain(), self.c["reveil_lumiere"]
        reste = x["prochain"] - time.time() if x else 9999
        if i and self.maison.reliee and 0 < reste <= 600:
            try:
                self.maison.agir(i, "turn_on", brightness_pct=max(1, round(100 * (1 - reste / 600))))
            except (Injoignable, ValueError):
                pass

    def infos(self):
        """Météo et prochain rendez-vous affichés sous l'heure, si on l'a demandé."""
        while True:
            self.montrer(infos=self.lire_infos())
            time.sleep(120)

    def lire_infos(self):
        r = {}
        if not self.maison.reliee:
            return r
        try:
            if "meteo" in self.c["blocs"]:
                m = self.maison.meteo()
                if m.get("degres") is not None:
                    r["meteo"] = "%d°, %s" % (m["degres"], m["dit"].lower())
            if "agenda" in self.c["blocs"]:
                for j in self.maison.agenda()["jours"][:1]:
                    n = (datetime.date.fromisoformat(j["date"]) - datetime.date.today()).days
                    e = j["evenements"][0]
                    if n < 2:
                        r["agenda"] = "%s%s" % (e["nom"][:40], ("" if e["heure"] == "Journée" else " à " + e["heure"]) + (" demain" if n else ""))
        except (Injoignable, ValueError, KeyError, TypeError):
            pass
        return r

    def toucher(self):
        """Écran touché : interrompt Gustav0 s'il parle, sinon lui donne la parole."""
        if self.sonnerie:
            return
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
        p = self.vue["plateau"]
        if p and p["mode"] == "tournage":
            return False                                    # rien ne sonne pendant une prise ; ce qui est fini sonnera après
        if p and p["fin"] <= time.time():
            self.montrer(plateau=None, etat="parole", texte="On reprend")
            self.signal("reprise")
            self.dire("La pause est terminée, on reprend.", "delighted")
            self.montrer(etat="veille", texte="")
            return True
        finis = [x for x in self.minuteurs if x["fin"] <= time.time()]
        if not finis:
            return False
        self.minuteurs = [x for x in self.minuteurs if x["fin"] > time.time()]
        x = finis[0]
        if len(finis) > 1:
            dit = "%d minuteurs sont terminés." % len(finis)
        else:
            dit = "Le minuteur %s est terminé." % x["nom"] if x["nom"] else "Ton minuteur de %s est terminé." % commandes.dire_duree(x["duree"])
        self.montrer(etat="parole", texte="C'est l'heure", minuteurs=list(self.minuteurs))
        self.annule.clear()
        for _ in range(3):
            if self.annule.is_set():
                break
            self.signal("fin")
            self.dire(dit, "delighted")
        self.montrer(etat="veille", texte="")
        return True

    def echange(self, blocs, touche=False):
        self.annule.clear()
        self.montrer(etat="ecoute", texte="")
        if self.c["pcs"]:
            threading.Thread(target=self.cerveau.prevenir, daemon=True).start()
        if touche:
            self.signal("ecoute")
        textes = self.oreille.ordre(blocs, lambda t: self.montrer(texte=t), lambda: not self.annule.is_set(), touche)
        if textes and not self.annule.is_set():
            self.montrer(etat="reflexion", texte=commandes.nettoyer(textes[0]))
            self.en_voix = True
            try:
                r = self.repondre(*textes, son=b"".join(self.oreille.son))
            finally:
                self.en_voix = False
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
            if self.reveiller(blocs) or self.sonner():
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
        """Minuteurs et réveils sonnent même sans micro. Prépare aussi la lumière du matin."""
        n = 0
        while True:
            time.sleep(.5)
            n += 1
            if n % 40 == 0:
                self.aube()
            if not self.vue["micro"]:
                self.reveiller() or self.sonner()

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
    try:                                                    # Raspberry Pi : 1 = tension trop basse, 0x10000 = c'est déjà arrivé depuis l'allumage
        faible = bool(int(lire("/sys/devices/platform/soc/soc:firmware/get_throttled") or "0", 16) & 0x10001)
    except ValueError:
        faible = False
    try:
        maj = json.loads(lire(MAJ, "etat.json") or "{}")
    except ValueError:
        maj = {}
    return dict(version=VERSION, id=ID, alim_faible=faible, temperature=int(temp) // 1000 if temp.isdigit() else None,
                memoire=round(100 - 100 * int(m.get("MemAvailable", 0)) / int(m.get("MemTotal", 0) or 1)),
                disque=round(100 - 100 * d.f_bavail / d.f_blocks), allume=int(float((lire("/proc/uptime") or "0").split()[0])),
                maj={k: maj.get(k) for k in ("etat", "message", "date")})


def diagnostic(g):
    """Rapport à envoyer en cas de souci. Ni mot de passe, ni jeton, ni paroles entendues."""
    def sortie(*c):
        try:
            return subprocess.run(c, capture_output=True, text=True, timeout=10).stdout.strip()
        except (OSError, subprocess.SubprocessError) as e:
            return "indisponible (%s)" % type(e).__name__
    a = appareil()
    L = [("Date", time.strftime("%Y-%m-%d %H:%M:%S %Z")), ("Version", "%s (%s)" % (VERSION, ID)),
         ("Modèle", lire("/proc/device-tree/model").strip("\0") or platform.machine()),
         ("Système", (re.search(r'PRETTY_NAME="(.*)"', lire("/etc/os-release")) or [0, "?"])[1] + ", noyau " + platform.release()),
         ("Température", a["temperature"]), ("Alimentation", "trop faible" if a["alim_faible"] else "correcte"),
         ("Mémoire", "%s %%" % a["memoire"]), ("Carte SD", "%s %%" % a["disque"]), ("Charge", lire("/proc/loadavg")), ("Allumé depuis", "%s s" % a["allume"]),
         ("Mise à jour", json.dumps(a["maj"], ensure_ascii=False)), ("Voix prêtes", g.pret), ("Micro", "vu" if g.vue["micro"] else "absent"),
         ("PC avec Gustave", "%d reliés, %d répondent" % (len(g.c["pcs"]), sum(x["allume"] for x in g.cerveau.vue()))),
         ("Maison", ("reliée" if g.maison.reliee else "pas reliée") + (", répond" if g.maison.repond() else ", ne répond pas")),
         ("Réglages", json.dumps({k: g.c[k] for k in REGLABLES if k not in ("maison_choix", "reveils", "routines", "courses", "notes")}, ensure_ascii=False))]
    return ("\n".join("%s : %s" % x for x in L) + "\n\n--- micros\n" + sortie("arecord", "-l") + "\n\n--- enceintes\n" + sortie("aplay", "-l")
            + "\n\n--- adresses\n" + sortie("ip", "-brief", "address")
            + "\n\n--- journal\n" + sortie("journalctl", "-b", "--no-pager", "-n", "300", "-u", "gustavo", "-u", "gustavo-ecran", "-u", "gustavo-maj",
                                          "-u", "gustavo-installation", "-u", "gustavo-demandes", "-u", "docker") + "\n")


def fabriquer_serveur(g, port=80, adresse=""):
    acces, etats = Acces(g.c), {}
    types = {".html": "text/html; charset=utf-8", ".ttf": "font/ttf", ".js": "text/javascript; charset=utf-8", ".woff2": "font/woff2",
             ".svg": "image/svg+xml", ".png": "image/png", ".webmanifest": "application/manifest+json"}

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
            if u.path in ("/SpaceGrotesk.ttf", "/Urbanist-200.woff2", "/PlexMono-500.woff2", "/Pixelify-500.woff2", "/icone.svg", "/icone.png", "/gustavo.webmanifest",
                          "/avatar.js", "/pages.js", "/plateau.js", "/visage.js", "/visi.js", "/cadrans.js", "/demarrage.js"):
                return self.fichier(u.path[1:])
            if u.path == "/api/sante" and self.ecran():
                return self.rendre(200, {"pret": g.pret, "id": ID, "occupe": g.vue["etat"] != "veille" or bool(g.minuteurs) or bool(g.vue["plateau"])
                                         or (g.prochain() or {"prochain": 9e12})["prochain"] - time.time() < 900})
            m = re.fullmatch(r"/regie/(\w+)", u.path)
            if m and g.c["regie_cle"] and hmac.compare_digest(q.get("cle", "").encode(), g.c["regie_cle"].encode()):
                try:                                        # adresse à coller dans un Stream Deck : la clé remplace le mot de passe
                    g.regie(m[1], float(q.get("minutes", 15)) * 60)
                    return self.rendre(200, {})
                except (ValueError, OverflowError):
                    return self.rendre(400, {"erreur": "ordre inconnu"})
            if not self.connecte():
                return self.rendre(401, {"erreur": "mot de passe"})
            if u.path == "/api/appareil":
                return self.rendre(200, dict(appareil(), vue={k: g.vue[k] for k in ("etat", "texte", "muet", "micro", "pret", "reveil", "minuteurs", "infos", "plateau")}))
            if u.path == "/api/pcs":
                return self.rendre(200, {"pcs": g.cerveau.vue(frais=True)})
            if u.path == "/api/ias":
                return self.rendre(200, g.grandes.vue())
            if u.path == "/api/pcs/chercher":
                pris = {x["id"] for x in g.c["pcs"]}
                return self.rendre(200, {"trouves": [x for x in cerveau.chercher() if x["id"] not in pris]})
            if u.path == "/api/journal":
                return self.rendre(200, {"demandes": list(g.journal)})
            if u.path == "/api/niveau":
                return self.rendre(200, {"niveau": getattr(g.micro, "niveau", 0)})
            if u.path == "/api/sauvegarde":
                return self.rendre(200, json.dumps({"gustav0": VERSION, "reglages": {k: g.c[k] for k in REGLABLES}}, ensure_ascii=False, indent=1).encode(),
                                   Content_Disposition='attachment; filename="Gustav0-reglages-%s.json"' % time.strftime("%Y-%m-%d"))
            if u.path == "/api/diagnostic":
                return self.rendre(200, diagnostic(g).encode(), "text/plain; charset=utf-8",
                                   Content_Disposition='attachment; filename="Gustav0-diagnostic-%s.txt"' % time.strftime("%Y-%m-%d-%Hh%M"))
            if u.path == "/flux":
                return self.flux()
            if u.path in ("/api/maison", "/api/meteo", "/api/agenda", "/api/musique", "/api/appareils"):
                if not g.maison.reliee:
                    return self.rendre(200, {"etat": "pas_reliee"})
                try:
                    f = {"/api/maison": lambda: [dict(id=x["id"], genre="routine", nom=x["nom"], actif=False) for x in g.c["routines"]] + g.maison.page_maison(), "/api/meteo": g.maison.meteo, "/api/agenda": g.maison.agenda,
                         "/api/musique": g.maison.musique, "/api/appareils": g.maison.appareils}[u.path]
                    return self.rendre(200, {"etat": "ok", "contenu": f()})
                except (Injoignable, ValueError, KeyError, TypeError):
                    return self.rendre(200, {"etat": "injoignable"})
            if u.path == "/pochette":
                try:
                    genre, b = g.maison.pochette()
                    return self.rendre(200, b, genre)
                except (Injoignable, ValueError):
                    return self.rendre(404, {"erreur": "introuvable"})
            if u.path == "/api/reglages":
                import voix
                if not g.c["regie_cle"]:
                    g.c.enregistrer(regie_cle=secrets.token_urlsafe(12))
                return self.rendre(200, dict({k: g.c[k] for k in REGLABLES}, regie_cle=g.c["regie_cle"],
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
                if n > 20000 or not (self.headers.get("Content-Type") or "").startswith("application/json"):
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
            elif self.path == "/api/maison/agir":
                try:
                    plus = {"volume_level": max(0.0, min(1.0, float(d["volume"])))} if d.get("action") == "volume_set" else {}
                    g.maison.agir(d.get("ids") or [], str(d.get("action")), **plus)
                except (ValueError, KeyError, TypeError, AttributeError):
                    return self.rendre(400, {"erreur": "action refusée"})
                except Injoignable:
                    return self.rendre(502, {"erreur": "La maison ne répond pas"})
            elif self.path == "/api/regie":
                try:
                    if d.get("ordre") == "nouvelle_cle":
                        g.c.enregistrer(regie_cle=secrets.token_urlsafe(12))
                        return self.rendre(200, {"regie_cle": g.c["regie_cle"]})
                    g.regie(str(d.get("ordre")), int(d.get("duree", 900)))
                except (ValueError, TypeError):
                    return self.rendre(400, {"erreur": "ordre inconnu"})
            elif self.path == "/api/routine":
                x = next((x for x in g.c["routines"] if x["id"] == d.get("id")), None)
                if not x:
                    return self.rendre(404, {"erreur": "routine inconnue"})
                return self.rendre(200, {"reponse": g.lancer_routine(x)})
            elif self.path == "/api/minuteur":
                try:
                    if "duree" in d:
                        g.minuteur(max(5, min(86400, int(d["duree"]))), str(d.get("nom", ""))[:24].strip())
                    else:
                        g.changer_minuteur(int(d["id"]), max(0, min(3600, int(d.get("plus", 0)))))
                except (ValueError, KeyError, TypeError):
                    return self.rendre(400, {"erreur": "minuteur refusé"})
            elif self.path == "/api/reveil":
                if d.get("action") in ("arreter", "repeter"):
                    g.arreter_reveil(d["action"] == "repeter")
                else:
                    try:
                        g.c.enregistrer(reveils=valider({"reveils": d["reveils"]})["reveils"])
                    except (ValueError, KeyError, TypeError):
                        return self.rendre(400, {"erreur": "réveil refusé"})
                    g.programmer()
                    return self.rendre(200, {"reveils": g.c["reveils"]})
            elif self.path == "/api/pcs":
                if d.get("retirer"):
                    g.cerveau.retirer(str(d["retirer"]))
                else:
                    try:
                        return self.rendre(200, {"nom": g.cerveau.lier(str(d.get("adresse", "")).strip(), d.get("port"), d.get("code", ""))})
                    except (cerveau.Refus, ValueError, TypeError) as e:
                        return self.rendre(400, {"erreur": str(e) if isinstance(e, cerveau.Refus) else "Cette adresse n'est pas bonne."})
            elif self.path == "/api/ias":
                try:
                    g.grandes.ordonner(str(d.get("faire")), str(d.get("ia") or ""), d.get("valeur"))
                except ValueError:
                    return self.rendre(400, {"erreur": "Ce code n'a pas la bonne forme, ou il n'est plus attendu."})
                return self.rendre(200, g.grandes.vue())
            elif self.path == "/api/maison/delier":
                g.maison.delier()
                g.montrer(maison=False)
            elif self.path in ("/api/reglages", "/api/restaurer"):
                try:
                    if self.path == "/api/restaurer" and "gustav0" not in d:
                        return self.rendre(400, {"erreur": "Ce fichier n'est pas une sauvegarde de Gustav0"})
                    plus = valider(d["reglages"] if self.path == "/api/restaurer" else {k: v for k, v in d.items() if k != "reveils"})
                except (ValueError, TypeError, KeyError):
                    return self.rendre(400, {"erreur": "réglage refusé"})
                g.c.enregistrer(**plus)
                g.regler()
                if "reveils" in plus:
                    g.programmer()
                if "blocs" in plus:
                    threading.Thread(target=lambda: g.montrer(infos=g.lire_infos()), daemon=True).start()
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
    for f in (g.noms_maison, g.sans_micro, g.infos):
        threading.Thread(target=f, daemon=True).start()
    g.pret = True
    g.montrer(pret=True)
    if float((lire("/proc/uptime") or "999").split()[0]) < 600 and 8 <= datetime.datetime.now().hour < 22:
        g.signal("nom")                                     # à l'allumage seulement, pas après une mise à jour
    g.ecouter(g.micro)


if __name__ == "__main__":
    principal()
