"""Gustave, l'IA d'OS XIII : Gustav0 pose ses questions aux PC de la maison qui la font tourner.

Chaque PC est relié une fois, avec le code qu'il affiche. Gustav0 retient l'empreinte de son certificat :
aucun autre appareil du réseau ne peut se faire passer pour lui. Le PC prêt, libre et le plus capable répond ;
s'il ne répond pas, le suivant prend le relais."""
import concurrent.futures
import hashlib
import hmac
import http.client
import json
import re
import secrets
import socket
import ssl
import struct
import threading
import time

PORT = 8016
SERVICE = "_gustave._tcp.local"


class Refus(Exception):
    """Une phrase à montrer ou à dire."""


def chercher(duree=2.0):
    """PC du réseau où Gustave répond : [dict(nom, adresse, port, id)]. Une question mDNS, sans rien installer."""
    nom = b"".join(bytes([len(x)]) + x.encode() for x in SERVICE.split(".")) + b"\0"
    q = struct.pack("!6H", 0, 0, 1, 0, 0, 0) + nom + struct.pack("!2H", 12, 0x8001)
    vus = {}
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 255)
        try:
            s.sendto(q, ("224.0.0.251", 5353))
        except OSError:
            return []
        fin = time.monotonic() + duree
        while (reste := fin - time.monotonic()) > 0:
            s.settimeout(reste)
            try:
                b, (ip, _p) = s.recvfrom(9000)
                for x in lire_mdns(b):
                    vus[x["id"] or ip] = dict(x, adresse=ip)
            except (OSError, struct.error, IndexError, UnicodeDecodeError):
                continue
    return sorted(vus.values(), key=lambda x: x["nom"])


def lire_mdns(b):
    """Réponses utiles d'un message mDNS : nom du PC, port et début de l'empreinte."""
    def nom(i):
        L, fin, sauts = [], None, 0
        while b[i]:
            if b[i] >= 192:                                 # renvoi vers un nom déjà écrit plus haut
                fin, i, sauts = fin or i + 2, (b[i] & 63) << 8 | b[i + 1], sauts + 1
                if sauts > 20:
                    raise IndexError
                continue
            L.append(b[i + 1:i + 1 + b[i]].decode())
            i += 1 + b[i]
        return L, fin or i + 1
    _id, _f, nq, *n = struct.unpack("!6H", b[:12])
    i, R = 12, {}
    for _ in range(nq):
        i = nom(i)[1] + 4
    for _ in range(sum(n)):
        L, i = nom(i)
        genre, _c, _t, taille = struct.unpack("!2HIH", b[i:i + 10])
        i += 10
        if ".".join(L[1:]).lower() == SERVICE:
            x = R.setdefault(L[0], dict(nom=re.sub(r"^GUSTAVE de ", "", L[0])[:40], port=PORT, id=""))
            if genre == 33:
                x["port"] = struct.unpack("!H", b[i + 4:i + 6])[0]
            if genre == 16:
                j = i
                while j < i + taille:
                    t = b[j + 1:j + 1 + b[j]].decode("ascii", "ignore")
                    if re.fullmatch(r"id=[0-9a-f]{16}", t):
                        x["id"] = t[3:]
                    j += 1 + b[j]
        i += taille
    return list(R.values())


class Cerveau:
    def __init__(self, config):
        self.c, self.verrou = config, threading.Lock()
        self.etats, self.quand = {}, 0

    # --- liaison -----------------------------------------------------------
    def connexion(self, pc, delai=4):
        """Connexion chiffrée → (connexion, empreinte du certificat vu). Refusée si ce n'est pas le PC relié."""
        c = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        c.check_hostname, c.verify_mode = False, ssl.CERT_NONE   # certificat fait par le PC : on vérifie son empreinte, juste dessous
        h = http.client.HTTPSConnection(pc["adresse"], pc["port"], timeout=delai, context=c)
        h.connect()
        vue = hashlib.sha256(h.sock.getpeercert(binary_form=True)).hexdigest()
        if pc.get("empreinte") and not hmac.compare_digest(vue, pc["empreinte"]):
            h.close()
            raise OSError("ce n'est pas le PC relié")
        return h, vue

    def appeler(self, pc, methode, chemin, d=None, delai=4):
        h, vue = self.connexion(pc, delai)
        try:
            h.request(methode, chemin, None if d is None else json.dumps(d).encode(),
                      {"Content-Type": "application/json", "Authorization": "Bearer " + pc.get("jeton", "")})
            r = h.getresponse()
            return r.status, json.loads(r.read(100000) or b"{}"), vue
        except (http.client.HTTPException, ValueError) as e:
            raise OSError(str(e))
        finally:
            h.close()

    def lier(self, adresse, port, code):
        """Relie un PC avec le code qu'il affiche. → son nom"""
        code = re.sub(r"[^A-Z0-9]", "", str(code).upper())
        if len(code) != 8:
            raise Refus("Le code fait huit caractères.")
        if not re.fullmatch(r"[\w.:-]{1,100}", str(adresse)):
            raise Refus("Cette adresse n'est pas bonne.")
        pc = dict(adresse=str(adresse), port=int(port or PORT))
        k = hashlib.pbkdf2_hmac("sha256", code.encode(), b"GUSTAVE boitier", 200000).hex()
        preuve = lambda *x: hmac.new(k.encode(), "|".join(x).encode(), hashlib.sha256).hexdigest()
        n = secrets.token_hex(16)
        try:
            h, vue = self.connexion(pc)
            h.close()
            s, r, _v = self.appeler(dict(pc, empreinte=vue), "POST", "/lier", dict(nom="Gustav0", nonce=n, preuve=preuve("boitier", vue, n)))
        except OSError:
            raise Refus("Ce PC ne répond pas. Le code est-il encore affiché ?")
        if s != 200:
            raise Refus("Ce code n'est pas bon, ou il n'est plus valable.")
        if not hmac.compare_digest(str(r.get("preuve")), preuve("pc", vue, n, str(r.get("jeton")))):
            raise Refus("Ce PC n'est pas celui qui affiche le code. Rien n'a été relié.")
        x = dict(pc, id=vue[:16], nom=str(r.get("nom") or "PC")[:40], empreinte=vue, jeton=r["jeton"])
        with self.verrou:
            self.c.enregistrer(pcs=[y for y in self.c["pcs"] if y["id"] != x["id"]] + [x])
            self.quand = 0
        return x["nom"]

    def retirer(self, i):
        with self.verrou:
            self.c.enregistrer(pcs=[x for x in self.c["pcs"] if x["id"] != i])

    # --- choix du PC -------------------------------------------------------
    def releve(self, frais=False):
        """État de chaque PC relié, demandé à tous à la fois : {id: état, ou None s'il est éteint}."""
        L = self.c["pcs"]
        if not L or not frais and time.monotonic() - self.quand < 30 and set(self.etats) == {x["id"] for x in L}:
            return self.etats if L else {}

        def un(pc):
            try:
                s, r, _v = self.appeler(pc, "GET", "/etat", delai=2)
                return r if s == 200 else dict(refuse=s == 401)
            except OSError:
                return None
        with concurrent.futures.ThreadPoolExecutor(8) as x:
            self.etats = dict(zip([pc["id"] for pc in L], x.map(un, L)))
        if any(e is None for e in self.etats.values()) and frais:
            self.retrouver([pc for pc in L if self.etats[pc["id"]] is None])
        self.quand = time.monotonic()
        return self.etats

    def retrouver(self, absents):
        """Un PC a changé d'adresse sur la box : son empreinte, elle, ne change pas."""
        for x in chercher(1.5):
            for pc in absents:
                if x["id"] == pc["id"] and (x["adresse"], x["port"]) != (pc["adresse"], pc["port"]):
                    with self.verrou:
                        self.c.enregistrer(pcs=[dict(y, adresse=x["adresse"], port=x["port"]) if y["id"] == pc["id"] else y for y in self.c["pcs"]])

    def ordre(self):
        """PC à essayer, le meilleur d'abord : prêt, libre, puis le modèle le plus capable."""
        e = self.releve()
        if self.c["pcs"] and not any(x and x.get("pret") for x in e.values()):
            e = self.releve(frais=True)
        L = [(x, e.get(x["id"])) for x in self.c["pcs"]]
        return [x for x, s in sorted(((x, s) for x, s in L if s and s.get("pret") and not s.get("arret")),
                                     key=lambda y: (bool(y[1].get("occupe")), -int(y[1].get("rang") or 0)))]

    # --- écoute ------------------------------------------------------------
    def prevenir(self):
        """Gustav0 vient d'entendre son nom : le PC charge son écoute pendant que la personne parle."""
        for pc in self.ordre()[:1]:
            try:
                self.appeler(pc, "GET", "/etat?parle", delai=2)
            except OSError:
                self.quand = 0

    def entendre(self, son):
        """Le son de la phrase (16 kHz, 16 bits) → texte transcrit par un PC, bien plus juste que l'écoute du Pi. '' si aucun ne sait."""
        for pc in self.ordre():
            try:
                h, _v = self.connexion(pc)
                try:
                    h.sock.settimeout(40)                   # un T420 met quelques secondes
                    h.request("POST", "/ecouter", son[-60 * 32000:], {"Content-Type": "application/octet-stream", "Authorization": "Bearer " + pc["jeton"]})
                    r = h.getresponse()
                    d = json.loads(r.read(20000) or b"{}")
                    if r.status == 200:
                        return str(d.get("texte") or "")[:1000]
                finally:
                    h.close()
            except (OSError, ValueError, http.client.HTTPException):
                self.quand = 0
        return ""

    # --- question ----------------------------------------------------------
    def demander(self, texte, stop=lambda: False):
        """Phrases de la réponse, une par une, dès qu'elles arrivent. Rien si aucun PC n'est disponible."""
        for pc in self.ordre():
            dit = False
            try:
                h, _v = self.connexion(pc)
                try:
                    h.sock.settimeout(120)                  # un vieux PC met du temps à dire son premier mot
                    h.request("POST", "/demander", json.dumps({"texte": texte}).encode(),
                              {"Content-Type": "application/json", "Authorization": "Bearer " + pc["jeton"]})
                    r = h.getresponse()
                    if r.status != 200:
                        continue
                    for ligne in r:
                        if stop():
                            return
                        d = json.loads(ligne)
                        if d.get("erreur") and not dit:
                            break
                        if d.get("dit"):
                            dit = True
                            yield str(d["dit"])[:800]
                        if d.get("fin") or d.get("attend"):
                            return
                finally:
                    h.close()
            except (OSError, ValueError, http.client.HTTPException):
                self.quand = 0
            if dit:                                         # coupé en pleine réponse : un autre PC la recommencerait du début
                yield "J'ai perdu la liaison avec ton ordinateur."
                return

    def vue(self, frais=False):
        """Pour la page web."""
        e = self.releve(frais)
        return [dict(id=x["id"], nom=x["nom"], adresse=x["adresse"], **{k: (e.get(x["id"]) or {}).get(k) for k in ("pret", "modele", "occupe", "arret", "refuse")},
                     allume=e.get(x["id"]) is not None) for x in self.c["pcs"]]
