"""Home Assistant : liaison du compte (OAuth, aucun jeton à copier), noms de la maison, ordres en français."""
import json
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:8123"


class Injoignable(Exception):
    pass


class Maison:
    def __init__(self, config, base=BASE):
        self.c, self.base = config, base
        self._jeton, self._fin = None, 0
        self.conversation = None

    @property
    def reliee(self):
        return bool(self.c["ha_rafraichir"])

    def repond(self):
        try:
            urllib.request.urlopen(self.base + "/manifest.json", timeout=3).close()
            return True
        except (OSError, urllib.error.HTTPError):
            return False

    def _post_jeton(self, **champs):
        r = urllib.request.Request(self.base + "/auth/token", urllib.parse.urlencode(champs).encode())
        with urllib.request.urlopen(r, timeout=10) as f:
            return json.load(f)

    def relier(self, code, client):
        d = self._post_jeton(grant_type="authorization_code", code=code, client_id=client)
        self._jeton, self._fin = d["access_token"], time.monotonic() + d["expires_in"] - 60
        self.c.enregistrer(ha_rafraichir=d["refresh_token"], ha_client=client)

    def delier(self):
        self._jeton = None
        self.c.enregistrer(ha_rafraichir="", ha_client="")

    def jeton(self):
        if not self._jeton or time.monotonic() > self._fin:
            d = self._post_jeton(grant_type="refresh_token", refresh_token=self.c["ha_rafraichir"], client_id=self.c["ha_client"])
            self._jeton, self._fin = d["access_token"], time.monotonic() + d["expires_in"] - 60
        return self._jeton

    def api(self, chemin, corps, delai=15):
        try:
            r = urllib.request.Request(self.base + chemin, json.dumps(corps).encode(),
                                       {"Authorization": "Bearer " + self.jeton(), "Content-Type": "application/json"})
            with urllib.request.urlopen(r, timeout=delai) as f:
                return f.read().decode()
        except urllib.error.HTTPError as e:
            if e.code in (400, 401) and "/auth/" in (e.url or ""):
                self.delier()                               # accès retiré dans Home Assistant
            raise Injoignable(str(e))
        except (OSError, ValueError, KeyError) as e:
            raise Injoignable(str(e))

    def noms(self):
        """Noms des pièces et des appareils pilotables, pour aider l'oreille."""
        modele = ("{{ (areas() | map('area_name') | list + states | selectattr('domain', 'in', "
                  "['light','switch','cover','climate','fan','media_player','scene','vacuum','script']) "
                  "| map(attribute='name') | list) | unique | list | to_json }}")
        return [n for n in json.loads(self.api("/api/template", {"template": modele})) if n]

    def ordre(self, texte):
        """→ (compris, réponse à dire)"""
        d = json.loads(self.api("/api/conversation/process",
                                {"text": texte, "language": "fr", "conversation_id": self.conversation}))
        self.conversation = d.get("conversation_id")
        r = d["response"]
        dit = (((r.get("speech") or {}).get("plain") or {}).get("speech") or "").strip()
        if r.get("response_type") == "error":
            return (r.get("data") or {}).get("code") != "no_intent_match", dit
        return True, dit or "C'est fait."
