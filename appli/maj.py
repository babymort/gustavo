#!/usr/bin/env python3
"""Mises à jour de Gustavo depuis son dépôt GitHub, et demandes de la page web (redémarrer, éteindre). Lancé par root.
  maj.py              vérifie, et installe si les mises à jour automatiques sont actives
  maj.py --demandes   traite les demandes de la page web
Une version qui ne démarre pas est retirée toute seule : l'ancienne revient et la mauvaise n'est plus essayée."""
import fcntl
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.request

DEPOT = "babymort/gustavo"
RACINE = os.environ.get("GUSTAVO_RACINE", "/opt/gustavo")
DONNEES = os.environ.get("GUSTAVO_DONNEES", "/var/lib/gustavo")
ETAT = os.environ.get("GUSTAVO_MAJ", "/var/lib/gustavo-maj")
UNITES = os.environ.get("GUSTAVO_UNITES", "/etc/systemd/system")
API = os.environ.get("GUSTAVO_API", "https://api.github.com/repos/")
ARCHIVES = os.environ.get("GUSTAVO_ARCHIVES", "https://codeload.github.com/")
SANTE = os.environ.get("GUSTAVO_SANTE", "http://127.0.0.1/api/sante")
UTILE = ("appli", "carte", "exigences.txt", "VERSION")


class Echec(Exception):
    pass


def lire(chemin, defaut=""):
    try:
        with open(chemin, encoding="utf8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return defaut


def ecrire(chemin, texte):
    with open(chemin + ".tmp", "w", encoding="utf8") as f:
        f.write(texte)
    os.chmod(chemin + ".tmp", 0o644)
    os.replace(chemin + ".tmp", chemin)


def etat(**plus):
    f = os.path.join(ETAT, "etat.json")
    d = dict(json.loads(lire(f, "{}") or "{}"), **plus, date=int(time.time()))
    ecrire(f, json.dumps(d, ensure_ascii=False))
    return d


def telecharger(url, limite, **entetes):
    r = urllib.request.Request(url, headers={"User-Agent": "gustavo", **entetes})
    with urllib.request.urlopen(r, timeout=30) as f:
        b = f.read(limite + 1)
    if len(b) > limite:
        raise Echec("Mise à jour trop grosse, refusée.")
    return b


def actuelle():
    return os.path.realpath(os.path.join(RACINE, "actuelle"))


def derniere(canal):
    try:
        s = telecharger("%s%s/commits/%s" % (API, DEPOT, canal), 200, Accept="application/vnd.github.sha").decode().strip()
    except urllib.error.HTTPError as e:
        raise Echec("Le dépôt babymort/gustavo n'est pas encore en ligne." if e.code in (404, 409, 422) else "GitHub ne répond pas (%d)." % e.code)
    except OSError:
        raise Echec("Pas de connexion à GitHub.")
    if not re.fullmatch(r"[0-9a-f]{40}", s):
        raise Echec("Réponse de GitHub illisible.")
    return s


def preparer(sha):
    """Télécharge et vérifie une version, sans toucher à celle qui tourne. → dossier"""
    cible = os.path.join(RACINE, "versions", sha)
    neuf = cible + ".neuf"
    shutil.rmtree(neuf, ignore_errors=True)
    try:
        b = telecharger("%s%s/tar.gz/%s" % (ARCHIVES, DEPOT, sha), 30 * 2**20)
    except OSError:
        raise Echec("Téléchargement interrompu.")
    os.makedirs(neuf)
    try:
        with tarfile.open(fileobj=io.BytesIO(b), mode="r:gz") as t:
            for m in t:
                nom = m.name.partition("/")[2]
                if nom.split("/")[0] in UTILE and (m.isfile() or m.isdir()):
                    m.name = nom
                    t.extract(m, neuf, filter="data")       # « data » refuse tout fichier qui sortirait du dossier
    except (tarfile.TarError, EOFError, OSError):
        raise Echec("Version abîmée, refusée.")
    for f in ("appli/gustavo.py", "appli/maj.py", "appli/web/ecran.html", "carte/services/gustavo.service", "exigences.txt", "VERSION"):
        if not os.path.isfile(os.path.join(neuf, f)):
            raise Echec("Version incomplète, refusée.")
    for r, _, F in os.walk(neuf):
        os.chmod(r, 0o755)
        for f in F:
            os.chmod(os.path.join(r, f), 0o644)
            if f.endswith(".py"):
                try:
                    compile(lire(os.path.join(r, f)), f, "exec")
                except SyntaxError:
                    raise Echec("Version abîmée, refusée.")
    shutil.rmtree(cible, ignore_errors=True)
    os.rename(neuf, cible)
    return cible


def systeme(*commande):
    return subprocess.run(commande, check=False, capture_output=True, text=True).returncode == 0


def exigences(dossier):
    """Bibliothèques Python : réinstallées seulement si la liste a changé."""
    t = lire(os.path.join(dossier, "exigences.txt"))
    h, f = hashlib.sha256(t.encode()).hexdigest(), os.path.join(ETAT, "exigences")
    if h != lire(f):
        if not systeme(os.path.join(RACINE, "py/bin/pip"), "install", "--no-cache-dir", "-r", os.path.join(dossier, "exigences.txt")):
            raise Echec("Installation des bibliothèques impossible.")
        ecrire(f, h)


def activer(dossier):
    exigences(dossier)
    ecran = False
    S = os.path.join(dossier, "carte/services")
    for f in os.listdir(S):
        if re.fullmatch(r"gustavo[a-z-]*\.(service|timer|path)", f) and lire(os.path.join(S, f)) != lire(os.path.join(UNITES, f)):
            ecrire(os.path.join(UNITES, f), lire(os.path.join(S, f)))
            ecran |= f == "gustavo-ecran.service"
    lien = os.path.join(RACINE, "actuelle")
    if os.path.lexists(lien + ".neuf"):
        os.unlink(lien + ".neuf")
    os.symlink(dossier, lien + ".neuf")
    os.replace(lien + ".neuf", lien)
    systeme("systemctl", "daemon-reload")
    systeme("systemctl", "restart", "gustavo.service")
    if ecran:
        systeme("systemctl", "restart", "gustavo-ecran.service")


def sante():
    try:
        with urllib.request.urlopen(SANTE, timeout=5) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def attendre(quoi, secondes):
    fin = time.monotonic() + secondes
    while time.monotonic() < fin:
        if quoi(sante()):
            return True
        time.sleep(2)
    return False


def installer(sha):
    avant = actuelle()
    if not attendre(lambda s: not s.get("occupe"), 900):
        raise Echec("Gustavo est occupé. Nouvel essai plus tard.")
    etat(etat="installation", message="Installation en cours.")
    neuf = preparer(sha)
    try:
        activer(neuf)
        # La nouvelle version doit répondre, et répondre en son nom.
        bon = attendre(lambda s: s.get("pret") and s.get("id") == sha[:7], int(os.environ.get("GUSTAVO_DELAI", 180)))
    except (Echec, OSError):
        bon = False
    if not bon:
        ecrire(os.path.join(ETAT, "refusee"), sha)
        activer(avant)
        raise Echec("La nouvelle version ne démarrait pas. L'ancienne est revenue.")
    garde = {os.path.basename(neuf), os.path.basename(avant)}
    for v in os.listdir(os.path.join(RACINE, "versions")):
        if v not in garde:
            shutil.rmtree(os.path.join(RACINE, "versions", v), ignore_errors=True)


def mettre_a_jour(force=False):
    with open(os.path.join(ETAT, "verrou"), "w") as v:
        fcntl.flock(v, fcntl.LOCK_EX)                       # jamais deux mises à jour en même temps
        return _mettre_a_jour(force)


def _mettre_a_jour(force):
    try:
        c = json.loads(lire(os.path.join(DONNEES, "config.json"), "{}"))
    except ValueError:
        c = {}
    canal = c.get("maj_canal") if c.get("maj_canal") in ("main", "beta") else "main"
    try:
        etat(etat="recherche", message="Recherche en cours.")
        sha = derniere(canal)
        if os.path.basename(actuelle()) == sha:
            return etat(etat="a_jour", message="Gustavo est à jour.")
        if not force and lire(os.path.join(ETAT, "refusee")) == sha:
            return etat(etat="erreur", message="La dernière version ne démarrait pas ici. Gustavo attend la suivante.")
        if not force and not c.get("maj_auto", True):
            return etat(etat="disponible", message="Une mise à jour est disponible.")
        installer(sha)
        return etat(etat="a_jour", message="Gustavo vient de se mettre à jour.")
    except Echec as e:
        return etat(etat="erreur", message=str(e))
    except Exception as e:
        etat(etat="erreur", message="Mise à jour impossible.")
        raise e


def demandes():
    """Le service web n'a aucun droit sur le système : il dépose un fichier vide, dont seul le nom compte."""
    for nom, faire in (("maj", lambda: mettre_a_jour(force=True)),
                       ("redemarrer", lambda: systeme("systemctl", "--no-block", "reboot")),
                       ("eteindre", lambda: systeme("systemctl", "--no-block", "poweroff"))):
        try:
            os.unlink(os.path.join(DONNEES, "demandes", nom))
        except OSError:
            continue
        faire()


if __name__ == "__main__":
    os.makedirs(ETAT, exist_ok=True)
    if "--demandes" in sys.argv:
        demandes()
    else:
        mettre_a_jour()
