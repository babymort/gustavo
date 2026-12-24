"""Home Assistant : liaison du compte (OAuth, aucun jeton à copier), noms de la maison, ordres en français."""
import collections
import datetime
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "http://127.0.0.1:8123"


TEMPS = {"clear-night": "Ciel dégagé", "cloudy": "Couvert", "exceptional": "Temps inhabituel", "fog": "Brouillard", "hail": "Grêle",
         "lightning": "Orage", "lightning-rainy": "Orage et pluie", "partlycloudy": "Éclaircies", "pouring": "Forte pluie", "rainy": "Pluie",
         "snowy": "Neige", "snowy-rainy": "Neige fondue", "sunny": "Soleil", "windy": "Vent", "windy-variant": "Vent et nuages"}
# Ce que l'écran a le droit de demander, par famille d'appareils. Serrures et alarmes n'y sont pas, exprès.
ACTIONS = {"light": {"toggle", "turn_on", "turn_off"}, "switch": {"toggle", "turn_on", "turn_off"}, "fan": {"toggle"}, "scene": {"turn_on"},
           "script": {"turn_on"}, "cover": {"open_cover", "close_cover", "stop_cover", "toggle"},
           "media_player": {"media_play_pause", "media_next_track", "media_previous_track", "volume_set"}}
MONTRABLES = ("light", "cover", "switch", "fan", "scene", "script")


class Injoignable(Exception):
    pass


class Maison:
    def __init__(self, config, base=BASE):
        self.c, self.base = config, base
        self._jeton, self._fin = None, 0
        self.conversation = None
        self._cache, self._verrous = {}, collections.defaultdict(threading.Lock)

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

    def api(self, chemin, corps=None, delai=15):
        """corps absent = simple lecture"""
        try:
            r = urllib.request.Request(self.base + chemin, None if corps is None else json.dumps(corps).encode(),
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

    # --- pages de l'écran --------------------------------------------------
    def garder(self, cle, secondes, lire):
        """Petite mémoire : l'écran peut demander souvent sans fatiguer Home Assistant."""
        with self._verrous[cle]:
            t, v = self._cache.get(cle, (0, None))
            if v is None or time.monotonic() - t > secondes:
                v = lire()
                self._cache[cle] = (time.monotonic(), v)
            return v

    def etats(self, frais=2):
        return self.garder("etats", frais, lambda: {e["entity_id"]: e for e in json.loads(self.api("/api/states"))})

    def appareils(self):
        """Tout ce qui peut être montré sur la page Maison, lumières d'abord."""
        L = []
        for i, e in self.etats().items():
            d, a = i.split(".")[0], e.get("attributes") or {}
            if d in MONTRABLES and e["state"] != "unavailable":
                L.append(dict(id=i, genre=d, nom=a.get("friendly_name") or i, actif=e["state"] in ("on", "open", "opening"),
                              niveau=round((a.get("brightness") or 0) / 2.55) if d == "light" and e["state"] == "on" and a.get("brightness") else None))
        return sorted(L, key=lambda x: (MONTRABLES.index(x["genre"]), x["nom"].lower()))

    def page_maison(self):
        """Les appareils choisis dans les réglages ; sans choix, les lumières et les volets."""
        L, choix = self.appareils(), self.c["maison_choix"]
        if choix:
            return sorted((x for x in L if x["id"] in choix), key=lambda x: choix.index(x["id"]))
        return [x for x in L if x["genre"] in ("light", "cover")][:12]

    def agir(self, ids, action, **plus):
        """Commande des appareils connus, avec une action permise pour leur famille."""
        ids = [ids] if isinstance(ids, str) else list(ids)
        connus = self.etats(60)
        d = {str(i).split(".")[0] for i in ids}
        if not ids or len(d) != 1 or any(i not in connus for i in ids) or action not in ACTIONS.get(next(iter(d)), ()):
            raise ValueError("action refusée")
        self.api("/api/services/%s/%s" % (d.pop(), action), dict(entity_id=ids, **plus))
        self._cache.pop("etats", None)

    def _previsions(self, i, genre):
        try:
            r = json.loads(self.api("/api/services/weather/get_forecasts?return_response", {"entity_id": i, "type": genre}))
            return r["service_response"][i]["forecast"] or []
        except (Injoignable, ValueError, KeyError, TypeError):
            return []                                       # toutes les météos ne donnent pas les deux

    def _meteo(self):
        i = next((x for x in self.etats() if x.startswith("weather.")), None)
        if not i:
            return dict(absente=True)
        e = self.etats()[i]
        heures, jours = self._previsions(i, "hourly"), self._previsions(i, "daily")
        def ici(x):
            return datetime.datetime.fromisoformat(x["datetime"].replace("Z", "+00:00")).astimezone()
        def tout(x):
            return dict(temps=x.get("condition"), degres=round(x["temperature"]) if x.get("temperature") is not None else None,
                        pluie=x.get("precipitation_probability"), mm=x.get("precipitation"))
        maintenant = datetime.datetime.now().astimezone()
        H = [x for x in heures if ici(x) > maintenant]
        J = [x for x in jours if ici(x).date() > maintenant.date()]
        t = (e.get("attributes") or {}).get("temperature")
        return dict(temps=e["state"], dit=TEMPS.get(e["state"], ""), degres=round(t) if t is not None else None,
                    heures=[dict(h="%d h" % ici(x).hour, **tout(x)) for x in H[1::3][:5]],
                    demain=dict(tout(J[0]), dit=TEMPS.get(J[0].get("condition"), ""), mini=round(J[0]["templow"]) if J[0].get("templow") is not None else None) if J else None)

    def meteo(self):
        return self.garder("meteo", 600, self._meteo)

    def _agenda(self):
        cals = [i for i in self.etats() if i.startswith("calendar.")]
        if not cals:
            return dict(absent=True, jours=[])
        t = datetime.datetime.now().astimezone()
        fin = (t + datetime.timedelta(days=7)).replace(hour=0, minute=0, second=0, microsecond=0)
        L = []
        for c in cals:
            q = urllib.parse.urlencode(dict(start=t.isoformat(), end=fin.isoformat()))
            for x in json.loads(self.api("/api/calendars/%s?%s" % (c, q))):
                d = x["start"]
                if d.get("dateTime"):
                    quand = datetime.datetime.fromisoformat(d["dateTime"].replace("Z", "+00:00")).astimezone()
                    L.append((quand, quand.strftime("%-H h %M").replace(" 00", ""), x.get("summary") or "Sans titre"))
                else:
                    quand = datetime.datetime.fromisoformat(d["date"]).astimezone()
                    L.append((max(quand, t.replace(hour=0, minute=0, second=0, microsecond=0)), "Journée", x.get("summary") or "Sans titre"))
        jours = {}
        for quand, h, nom in sorted(L, key=lambda x: x[0]):
            jours.setdefault(quand.date().isoformat(), []).append(dict(heure=h, nom=nom))
        return dict(jours=[dict(date=d, evenements=e) for d, e in jours.items()])

    def agenda(self):
        return self.garder("agenda", 300, self._agenda)

    def musique(self):
        """Le lecteur qui joue, sinon celui en pause."""
        L = [(e, i) for i, e in self.etats().items() if i.startswith("media_player.") and e["state"] in ("playing", "paused", "buffering")]
        if not L:
            return dict(rien=True)
        e, i = min(L, key=lambda x: x[0]["state"] == "paused")
        a = e.get("attributes") or {}
        pos = a.get("media_position")
        if pos is not None and e["state"] == "playing" and a.get("media_position_updated_at"):
            pos += (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(a["media_position_updated_at"].replace("Z", "+00:00"))).total_seconds()
        return dict(id=i, joue=e["state"] != "paused", titre=a.get("media_title") or a.get("friendly_name"), artiste=a.get("media_artist") or a.get("app_name") or "",
                    ou=a.get("friendly_name"), position=pos, duree=a.get("media_duration"), volume=a.get("volume_level"),
                    image=abs(hash(a["entity_picture"])) if a.get("entity_picture") else None)

    def pochette(self):
        """Image du morceau en cours, relayée : l'écran n'a pas accès à Home Assistant."""
        i = self.musique().get("id")
        u = ((self.etats().get(i) or {}).get("attributes") or {}).get("entity_picture") or ""
        if not re.match(r"/api/media_player_proxy/media_player\.\w+\?", u):
            raise Injoignable("pas d'image")
        try:
            with urllib.request.urlopen(self.base + u, timeout=10) as f:
                genre, b = f.headers.get_content_type(), f.read(4 * 2**20)
        except OSError as e:
            raise Injoignable(str(e))
        if genre not in ("image/jpeg", "image/png", "image/webp"):
            raise Injoignable("image refusée")
        return genre, b
