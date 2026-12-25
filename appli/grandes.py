"""Claude, Gemini et ChatGPT sur Gustav0, avec l'abonnement de la personne, sans PC allumé.

On lance le programme officiel de chaque service (Claude Code, Antigravity, Codex), tel quel, avec un dossier vide et sans aucun
outil de la maison : il reçoit une question et rend une réponse. Aucun mot de passe ne passe ici ; la connexion se fait sur
la page du service. Une clé payante ou un dépassement facturé arrête l'échange. Même logique que renfort.py, dans OS XIII."""
import json
import os
import platform
import re
import shutil
import signal
import subprocess
import tempfile
import threading
import time

IA = {"claude": ("Claude", "claude", "Claude Code"), "gemini": ("Gemini", "agy", "Antigravity"), "chatgpt": ("ChatGPT", "codex", "Codex")}
POSE = {"claude": ("https://claude.ai/install.sh", []), "gemini": ("https://antigravity.google/cli/install.sh", ["--skip-aliases", "--skip-path"]), "chatgpt": ("https://chatgpt.com/codex/install.sh", [])}
# Codex sait agir sur un ordinateur : tout est retiré, il ne lui reste que la recherche web.
SANS = ("shell_tool", "unified_exec", "apps", "plugins", "hooks", "view_image", "computer_use", "browser_use", "browser_use_external", "in_app_browser", "image_generation", "goals")
INTERDIT = ("command_execution", "file_change", "mcp_tool_call", "collab_tool_call")
PLAFOND, SILENCE, SUITE = 40, 90, 300                       # questions par jour ; secondes sans un mot ; secondes où une question prolonge la précédente
CONSIGNES = ("Tu réponds à une question posée à voix haute à Gustav0, un petit appareil de bureau. Réponds en français, en tutoyant, en une à trois phrases courtes, "
             "comme à l'oral : ni liste, ni titre, ni adresse web, ni code. Écris les nombres comme ils se disent. Si un fait a pu changer, vérifie-le sur le web. "
             "Si tu n'es pas sûr, dis-le. N'écris aucun fichier et ne lance aucune commande.")
PAGE = re.compile(r"https://(?:claude\.ai|claude\.com|platform\.claude\.com|accounts\.google\.com|auth\.openai\.com|antigravity\.google|auth\.antigravity\.google)/[^\s\x1b\x07\"'<>]+")
# L'écoute du Pi écrit ces noms comme elle les entend.
_NOM = r"(?P<ia>claude|clode|claud|cloud|glaude|gemini|jemini|gemenie|jiminy|j ai mini|(?:chat |tchat |chatte )?(?:gpt|g p t|j ai pete)|chatgpt)"
DEMANDE = re.compile(r"(?:est ce que )?(?:tu peux |peux tu )?(?:demande[rsz]?|pose[rsz]?(?: la question)?|interroge[rsz]?)(?: donc)? (?:a |au pres de |aupres de )?" + _NOM + r"\b ?(?P<q>.*)")
AVEC = re.compile(r"(?:avec|via|par) " + _NOM + r"\b ?(?P<q>.*)")


class Pas(Exception):
    """Une phrase à dire : pourquoi il n'y a pas de réponse."""


def simple(t):
    import unicodedata
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", " ", t)                     # même longueur que le texte d'origine quand il est en NFC


def demandee(texte):
    """« Demande à Claude pourquoi le ciel est bleu » → ("claude", "pourquoi le ciel est bleu"), ou None."""
    s = re.sub(r"\s+", " ", simple(texte)).strip()
    s = re.sub(r"^(?:ok |dis |hey )?gustav\w*(?: (?:o|e|0|zero))? ", "", s)
    m = DEMANDE.fullmatch(s) or AVEC.fullmatch(s)
    if not m:
        return None
    ia = "chatgpt" if re.search(r"gpt|g p t|pete", m["ia"]) else "gemini" if m["ia"][0] == "j" or m["ia"].startswith("gem") else "claude"
    n = len(m["q"].split())
    if not n:
        return ia, ""
    mots = re.findall(r"[\w'’-]+[^\w\s]*", texte)           # la question garde ses majuscules et ses accents
    q, compte = [], 0
    for x in reversed(mots):
        if compte >= n:
            break
        q.insert(0, x)
        compte += len(simple(x).split())
    return ia, re.sub(r"^(?:d['’]|de |pour )(?=\w+(?:er|ir|re)\b)", "", " ".join(q)).strip()


class Connexion:
    """La connexion officielle : le programme donne l'adresse de sa page, la personne s'y identifie sur son téléphone, puis recopie le code affiché."""

    def __init__(self, g, k):
        self.g, self.k, self.url, self.etat, self.dit, self.texte, self.montre = g, k, "", "ouvre", "", "", ""
        p = g.programme(k)
        self.p = subprocess.Popen(dict(claude=[p, "auth", "login", "--claudeai"], gemini=[p, "login", "--no-browser"], chatgpt=[p, "login", "--device-auth"])[k],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True, cwd=g.maison, env=g.env())
        threading.Thread(target=self.lire, daemon=True).start()

    def lire(self):
        while True:
            b = os.read(self.p.stdout.fileno(), 4096)
            if not b:
                break
            self.texte = (self.texte + re.sub(r"\x1b\[[0-9;]*m", "", b.decode("utf-8", "replace")))[-20000:]
            m = PAGE.search(self.texte)
            n = re.search(r"one-time code.*\n\s*([A-Z0-9]{3,8}-[A-Z0-9]{3,8})\s", self.texte) if self.k == "chatgpt" else None
            if self.k == "chatgpt" and not n:
                continue
            if m and self.texte[m.end():] and self.etat == "ouvre":
                self.montre = n.group(1) if n else ""       # ChatGPT, à l'inverse : le code vient d'ici et se tape sur sa page
                self.url, self.etat = m.group(0), "attend"
        try:
            self.p.wait(30)
        except subprocess.TimeoutExpired:
            self.annuler()
        if self.etat == "rate":
            return
        self.etat = "verifie"
        ok, dit = self.g.compte(self.k)
        self.texte = ""
        if ok:
            self.g.relier(self.k)
        self.etat, self.dit = ("fini", dit) if ok else ("rate", dit if dit != "Pas encore connecté" else "La connexion n'a pas abouti. Recommence, et recopie le code en entier.")

    def code(self, c):
        c = str(c).strip()
        if self.montre or self.etat != "attend" or not re.fullmatch(r"[\w.~#/+=:?&%-]{4,2000}", c):
            return False
        self.etat = "verifie"
        try:
            self.p.stdin.write(c.encode() + b"\n")
            self.p.stdin.flush()
        except OSError:
            return False
        return True

    def annuler(self):
        self.etat, self.dit = "rate", "Connexion annulée"
        try:
            os.killpg(self.p.pid, signal.SIGTERM)
        except OSError:
            pass


class Grandes:
    def __init__(self, config, dossier):
        self.c, self.maison = config, dossier               # les programmes et leur connexion vivent là, dans le compte de Gustav0
        self.cours, self.comptes, self.repos = {}, {}, {}
        self.jour, self.n, self.fil = "", 0, (None, "", "", 0)

    # --- programmes --------------------------------------------------------
    def env(self, **plus):
        """Rien de ce que Gustav0 connaît : ni mot de passe, ni clé."""
        return dict(HOME=self.maison, PATH=self.maison + "/.local/bin:/usr/local/bin:/usr/bin:/bin", LANG="C.UTF-8", **plus)

    def programme(self, k):
        return shutil.which(IA[k][1], path=self.env()["PATH"])

    def possible(self):
        """Phrase à montrer si ce Pi ne peut pas, sinon ''."""
        if platform.machine() not in ("aarch64", "x86_64"):
            return "Il faut un système 64 bits."
        return ""

    def installer(self, k):
        self.cours[k] = "pose"

        def poser():
            url, plus = POSE[k]
            os.makedirs(self.maison, mode=0o700, exist_ok=True)
            d = tempfile.mkdtemp(dir=self.maison)
            f = os.path.join(d, "pose.sh")
            try:
                ok = subprocess.run(["curl", "-fsSL", "--proto", "=https", "--proto-redir", "=https", "-o", f, url], env=self.env(), timeout=60).returncode == 0 and \
                    subprocess.run(["bash", f] + plus, env=self.env(TMPDIR=d), cwd=d, stdin=subprocess.DEVNULL, capture_output=True, timeout=1800).returncode == 0
            except (OSError, subprocess.TimeoutExpired):
                ok = False
            shutil.rmtree(d, ignore_errors=True)
            self.comptes.pop(k, None)
            self.cours[k] = None if ok and self.programme(k) else ("rate", "L'installation n'a pas abouti. Vérifie Internet et la place libre, puis réessaie.")
        threading.Thread(target=poser, daemon=True).start()

    def compte(self, k):
        """(connecté avec l'abonnement, phrase à montrer)"""
        p = self.programme(k)
        if not p:
            return False, "Pas encore installé"
        try:
            r = subprocess.run(dict(claude=[p, "auth", "status"], gemini=[p, "login", "--status"], chatgpt=[p, "login", "status"])[k], env=self.env(), cwd=self.maison,
                               capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
        except (OSError, subprocess.TimeoutExpired):
            return False, IA[k][2] + " ne répond pas"
        if k == "chatgpt":
            t = r.stdout + r.stderr
            if "API key" in t:
                return False, "Codex utilise une clé payante, pas ton compte ChatGPT"
            return (True, "Compte ChatGPT connecté") if r.returncode == 0 and "ChatGPT" in t else (False, "Pas encore connecté")
        if k == "gemini":
            return r.returncode == 0, "Compte Google connecté" if r.returncode == 0 else "Pas encore connecté"
        try:
            d = json.loads(r.stdout)
        except ValueError:
            d = {}
        if d.get("authMethod") in ("api_key", "api_key_helper", "third_party"):
            return False, "Claude Code utilise une clé payante, pas ton abonnement"
        if not d.get("loggedIn"):
            return False, "Pas encore connecté"
        return True, " · ".join(x for x in ("Abonnement " + str(d.get("subscriptionType") or "").capitalize(), d.get("email")) if x)

    def relier(self, k, oui=True):
        L = [x for x in self.c["ias"] if x != k]
        self.repos.pop(k, None)
        self.c.enregistrer(ias=L + [k] if oui else L)

    def actives(self):
        return [k for k in self.c["ias"] if k in IA and self.programme(k)]

    # --- page web ----------------------------------------------------------
    def vue(self):
        R = []
        for k, (nom, _p, prog) in IA.items():
            p, x = self.programme(k), self.cours.get(k)
            c = x if isinstance(x, Connexion) else None
            t = self.comptes.get(k)
            if p and x is None and (not t or time.monotonic() - t[0] > 60):
                t = self.comptes[k] = (time.monotonic(),) + self.compte(k)
            R.append(dict(ia=k, nom=nom, programme=prog, installe=bool(p), installation=x == "pose", connecte=bool(p and t and t[1]), dit=t[2] if p and t else "",
                          relie=k in self.c["ias"], erreur=x[1] if isinstance(x, tuple) else "", connexion=c and dict(etat=c.etat, url=c.url, dit=c.dit, code=c.montre)))
        return dict(ias=R, seul=self.c["ia_seul"], impossible=self.possible())

    def ordonner(self, faire, k, valeur=None):
        if faire == "seul":
            return self.c.enregistrer(ia_seul=valeur is True)
        if k not in IA:
            raise ValueError
        x = self.cours.get(k)
        if faire == "installer" and x != "pose" and not self.possible():
            self.installer(k)
        elif faire == "connecter" and self.programme(k):
            if isinstance(x, Connexion):
                x.annuler()
            self.comptes.pop(k, None)
            self.cours[k] = Connexion(self, k)
        elif faire == "code":
            if not isinstance(x, Connexion) or not x.code(valeur or ""):
                raise ValueError
        elif faire == "fini":
            if isinstance(x, Connexion) and x.etat in ("ouvre", "attend", "verifie"):
                x.annuler()
            self.cours.pop(k, None)
        elif faire in ("relier", "retirer"):
            self.relier(k, faire == "relier")

    # --- question ----------------------------------------------------------
    def demander(self, texte, ia="", stop=lambda: False):
        """Phrases de la réponse, dès qu'elles sont prêtes. Lève Pas si aucune IA ne répond."""
        A = self.actives()
        ordre = [ia] if ia else A
        if not ordre or ordre[0] not in A:
            raise Pas("%s n'est pas encore relié. Ça se fait sur ma page web, menu Gustave." % (IA[ia][0] if ia else "Aucune grande IA"))
        jour = time.strftime("%Y-%m-%d")
        if jour != self.jour:
            self.jour, self.n = jour, 0
        if self.n >= PLAFOND:
            raise Pas("J'ai déjà posé %d questions aux grandes IA aujourd'hui. On reprend demain." % PLAFOND)
        raison = ""
        for k in ordre:
            if self.repos.get(k, 0) > time.time():
                raison = "%s a atteint la limite de ton compte. Réessaie plus tard." % IA[k][0]
                continue
            avant, q = self.fil, texte
            if avant[0] == k and time.time() - avant[3] < SUITE:
                q = "Échange précédent, pour le contexte :\nQuestion : %s\nRéponse : %s\n\nNouvelle question :\n%s" % (avant[1], avant[2], texte)
            self.n += 1
            dit = []
            try:
                for x in self.echanger(k, q, stop):
                    dit.append(x)
                    yield x
                self.fil = (k, texte, " ".join(dit), time.time())
                return
            except Pas as e:
                raison = str(e)
                if dit:
                    return
        raise Pas(raison)

    def echanger(self, k, q, stop):
        p, d = self.programme(k), tempfile.mkdtemp(prefix="gustavo-ia-")
        if k == "claude":
            c = [p, "-p", "--output-format", "stream-json", "--verbose", "--include-partial-messages", "--model", "sonnet", "--system-prompt", CONSIGNES, "--tools", "WebSearch",
                 "--allowedTools", "WebSearch", "--permission-mode", "dontAsk", "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence"]
        elif k == "chatgpt":
            c = [p, "exec", "--json", "--ephemeral", "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check", "--no-read-memories", "--no-subagents", "-s", "read-only",
                 "--web-search", "live"] + [x for f in SANS for x in ("--disable", f)] + ["-"]
            q = CONSIGNES + "\n\n" + q
        else:
            s = dict(useG1Credits=False, toolPermission="strict", allowNonWorkspaceAccess=False,
                     permissions=dict(deny=["command(*)", "read_file(*)", "write_file(*)", "execute_url(*)", "mcp(*)"]))
            c = [p, "--input-format", "stream-json", "--output-format", "stream-json", "--disable-slash-commands", "--settings", json.dumps(s)]
            q = json.dumps(dict(event="user", message=dict(content=CONSIGNES + "\n\n" + q)), ensure_ascii=False) + "\n"
        err = tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace")
        pr = subprocess.Popen(c, cwd=d, env=self.env(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True, encoding="utf-8", errors="replace", start_new_session=True)
        vu, fini = [time.monotonic()], threading.Event()

        def couper():
            try:
                os.killpg(pr.pid, signal.SIGTERM)
            except OSError:
                pass

        def veiller():
            while not fini.wait(.3):
                if stop() or time.monotonic() - vu[0] > SILENCE:
                    return couper()
        threading.Thread(target=veiller, daemon=True).start()
        texte, dit, fin = "", 0, None
        try:
            try:
                pr.stdin.write(q)                           # par l'entrée : les arguments se lisent dans la liste des programmes
                pr.stdin.close()
            except OSError:
                pass
            for ligne in pr.stdout:
                vu[0] = time.monotonic()
                try:
                    m = json.loads(ligne)
                except ValueError:
                    continue
                if not isinstance(m, dict):
                    continue
                t = m.get("type") or m.get("event")
                if k == "claude":
                    i = m.get("rate_limit_info") or {}
                    if t == "system" and m.get("subtype") == "init" and m.get("apiKeySource") not in (None, "none", "oauth"):
                        raise Pas("Claude utiliserait une clé payante au lieu de ton abonnement. Je n'ai rien envoyé.")
                    if i.get("isUsingOverage") or i.get("status") == "rejected":
                        r = i.get("resetsAt")
                        self.repos[k] = r if isinstance(r, (int, float)) and r > time.time() else time.time() + 3600
                        raise Pas("La limite de ton abonnement Claude est atteinte. J'arrête là, pour ne rien te faire payer en plus.")
                    if t == "stream_event" and not m.get("parent_tool_use_id"):
                        e = m.get("event") or {}
                        if e.get("type") == "message_start" and not dit:
                            texte = ""
                        texte += (e.get("delta") or {}).get("text") or ""
                    elif t == "result":
                        fin = m
                elif k == "chatgpt":
                    i = m.get("item") or {}
                    if i.get("type") in INTERDIT:
                        raise Pas("ChatGPT a voulu agir au lieu de répondre. J'ai arrêté l'échange.")
                    if i.get("type") == "agent_message" and i.get("text"):
                        texte = i["text"]
                    elif t == "turn.completed":
                        fin = dict(result=texte)
                    elif t in ("turn.failed", "error"):
                        fin = dict(is_error=True, result=(m.get("error") or {}).get("message") or m.get("message"))
                else:
                    x = m["step_update"] if isinstance(m.get("step_update"), dict) else m
                    if t == "step_update" and x.get("step_type") == "agent_response":
                        texte += x.get("text_delta") or ""
                    elif t == "result":
                        fin = m["result"] if isinstance(m.get("result"), dict) else m
                P = list(re.finditer(r"[.!?…](?=\s+[A-ZÀ-Ý«\d])", texte[dit:]))
                if P and k == "gemini":                     # Claude peut encore chercher sur le web et recommencer : on attend sa réponse finale
                    a, dit = dit, dit + P[-1].end()
                    yield oral(texte[a:dit])
            if stop():
                return
            erreur = not fin or fin.get("is_error") or fin.get("error") or fin.get("status") not in (None, "SUCCESS")
            r = str((fin or {}).get("response" if k == "gemini" else "result") or "").strip()
            if not erreur and (r or texte):
                r = r or texte
                reste = oral(r[dit:] if r.startswith(texte[:dit]) else "" if dit else r)
                if reste:
                    yield reste
                return
            err.seek(0)
            self.expliquer(k, str((fin or {}).get("result") or (fin or {}).get("error") or "") or err.read()[-600:], time.monotonic() - vu[0] > SILENCE)
        finally:
            fini.set()
            couper()
            try:
                pr.wait(5)
            except subprocess.TimeoutExpired:
                pr.kill()
                pr.wait()
            pr.stdout.close()
            err.close()
            shutil.rmtree(d, ignore_errors=True)

    def expliquer(self, k, t, muet):
        n = IA[k][0]
        if muet:
            raise Pas("%s ne répond plus." % n)
        if re.search(r"limit|quota|exhaust|credit", t, re.I):
            self.repos[k] = time.time() + 3600
            raise Pas("La limite de ton abonnement %s est atteinte pour le moment." % n)
        if re.search(r"log ?in|logged|authenticat|sign ?in|oauth|expired|credential", t, re.I):
            self.comptes.pop(k, None)
            raise Pas("%s demande de se reconnecter, sur ma page web, menu Gustave." % n)
        raise Pas("%s n'a pas répondu." % n)


def oral(t):
    """Ce qui se dit : sans adresse, sans mise en forme."""
    t = re.sub(r"```.*?(```|$)", " ", t, flags=re.S)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\s*\(?https?://\S+", "", t)
    t = re.sub(r"(?m)^\s*(?:[-•*]|\d+[.)]|#+)\s+", "", t)
    return re.sub(r"\s+", " ", re.sub(r"[*_`#]", "", t)).strip()[:900]
