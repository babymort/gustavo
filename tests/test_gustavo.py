"""Tests sans matériel. Lancer : python tests/test_gustavo.py [dossier du modèle Vosk] [voix .onnx]"""
import datetime, hashlib, http.server, json, os, sys, tempfile, threading, time, unittest, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../appli"))
import commandes as C, gustavo as G, maison as M
D = datetime.datetime(2026, 12, 1, 13, 5)
MODELES = sys.argv[1:3]; del sys.argv[1:]

class HA(http.server.BaseHTTPRequestHandler):
    vus = []
    def log_message(self, *a): pass
    ETATS = [dict(entity_id=i, state=s, attributes=a) for i, s, a in (("light.salon", "on", dict(friendly_name="Salon", brightness=128)), ("light.cuisine", "off", dict(friendly_name="Cuisine")), ("cover.volets", "open", dict(friendly_name="Volets")),
        ("switch.cafe", "off", dict(friendly_name="Cafetière")), ("lock.porte", "locked", dict(friendly_name="Porte")), ("weather.maison", "partlycloudy", dict(temperature=3.6)), ("calendar.perso", "off", {}),
        ("media_player.salon", "playing", dict(friendly_name="Enceinte", media_title="Titre", media_artist="Artiste", media_duration=200, media_position=10, volume_level=.4, entity_picture="/api/media_player_proxy/media_player.salon?token=x&cache=1")))]
    def do_GET(self):
        p = self.path.split("?")[0]; t = datetime.datetime.now().astimezone()
        if p == "/api/states": return self.repondre(HA.ETATS)
        if p.startswith("/api/calendars/"): return self.repondre([dict(summary="Repérage", start=dict(dateTime=(t + datetime.timedelta(days=1)).isoformat())), dict(summary="Férié", start=dict(date=(t.date() + datetime.timedelta(days=2)).isoformat()))])
        if p.startswith("/api/media_player_proxy/"): self.send_response(200); self.send_header("Content-Type", "image/png"); self.send_header("Content-Length", "3"); self.end_headers(); return self.wfile.write(b"png")
        self.repondre({})
    def repondre(self, d, code=200):
        b = json.dumps(d).encode(); self.send_response(code); self.send_header("Content-Length", len(b)); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        t = self.rfile.read(int(self.headers["Content-Length"])).decode()
        if self.path == "/auth/token":
            q = dict(urllib.parse.parse_qsl(t)); HA.vus.append(q)
            if q.get("refresh_token") == "retire": return self.repondre({"error": "invalid_grant"}, 400)
            return self.repondre({"access_token": "A", "refresh_token": "R", "expires_in": 1800})
        assert self.headers["Authorization"] == "Bearer A"
        if self.path == "/api/template": return self.repondre(["Salon", "Lampe Bureau", "Xyzkw"])
        if "get_forecasts" in self.path:
            n = datetime.datetime.now(datetime.timezone.utc); g = json.loads(t)["type"]
            return self.repondre(dict(service_response={"weather.maison": dict(forecast=[dict(datetime=(n + datetime.timedelta(**{"hours" if g == "hourly" else "days": k})).isoformat(), condition="rainy", temperature=k, templow=k - 3, precipitation_probability=20) for k in range(24)])}))
        if self.path.startswith("/api/services/"): HA.vus.append((self.path, json.loads(t))); return self.repondre([])
        t = json.loads(t)["text"]; HA.vus.append(t)
        ok = "salon" in t
        self.repondre({"conversation_id": "1", "response": {"response_type": "action_done" if ok else "error", "data": {} if ok else {"code": "no_intent_match"},
                       "speech": {"plain": {"speech": "Lumière allumée" if ok else "Désolé"}}}})

def monter(**c):
    d = tempfile.mkdtemp(); f = G.Config(d + "/config.json"); f.enregistrer(mdp_sel="00" * 16, mdp=hashlib.pbkdf2_hmac("sha256", b"motdepasse1", bytes(16), 200000).hex(), **c)
    h = http.server.ThreadingHTTPServer(("127.0.0.1", 0), HA); threading.Thread(target=h.serve_forever, daemon=True).start()
    return G.Gustavo(f, M.Maison(f, "http://127.0.0.1:%d" % h.server_port))

class Texte(unittest.TestCase):
    def test_ordres(self):
        for t, a in {"gustavo quelle heure est-il": ("dire", "Il est 13 heures 5."), "quel jour sommes-nous": ("dire", "Nous sommes le mardi premier décembre."),
                     "mais un minuteur de cinq minutes": ("minuteur", (300, "")), "mets un minuteur de vingt-cinq minutes": ("minuteur", (1500, "")), "minuteur une heure et demie": ("minuteur", (5400, "")),
                     "minuteur d'une heure et quart": ("minuteur", (4500, "")), "minuteur de deux minutes trente": ("minuteur", (150, "")), "minuteur de quatre-vingt-dix secondes": ("minuteur", (90, "")),
                     "minuteur une minute et demie": ("minuteur", (90, "")), "minuteur d'une demi-heure": ("minuteur", (1800, "")), "minuteur de trente secondes": ("minuteur", (30, "")),
                     "minuteur de deux minutes trente secondes": ("minuteur", (150, "")), "minuteur de soixante et onze minutes": ("minuteur", (4260, "")),
                     "Minuteur de 5 min.": ("minuteur", (300, "")), "minuteur d'1h30": ("minuteur", (5400, "")), "Réveille-moi à 7h30.": ("reveil", ((7, 30), [])), "minuteur de 45s": ("minuteur", (45, "")),
                     "annule le minuteur": ("minuteur_annuler", None), "combien de temps reste-t-il au minuteur": ("minuteur_reste", None),
                     "mets un minuteur": ("dire", "Un minuteur de combien de temps ?"),
                     "baisse le son": ("volume_relatif", -15), "mets le volume à cinquante": ("volume", 50), "mets le son à trente pour cent": ("volume", 30), "monte le volume de dix": ("volume_relatif", 10),
                     "plus fort": ("volume_relatif", 15), "stop": ("silence", None), "coupe le micro": ("micro_couper", None),
                     "baisse le son de la télé": None, "allume le salon": None, "arrête la musique": None, "éteins toutes les lumières": None, "monte le volet du salon": None}.items():
            self.assertEqual(C.comprendre(C.nettoyer(t), D), a, t)
        self.assertEqual(C.nettoyer("gustavo tint toutes les lumières"), "éteins toutes les lumières")
        self.assertEqual(C.dire_duree(3725), "une heure, 2 minutes et 5 secondes")
        self.assertEqual(C.dire_heure(D.replace(hour=0, minute=0)), "Il est minuit.")

class Maison(unittest.TestCase):
    def test_sans_maison(self): self.assertIn("pas encore reliée", monter().repondre("allume le salon"))
    def test_ordre(self):
        g = monter(ha_rafraichir="R", ha_client="c")
        self.assertEqual(g.repondre("gustavo allume le salon"), "Lumière allumée"); self.assertIn("pas compris", g.repondre("raconte une histoire"))
        self.assertEqual(g.maison.noms()[0], "Salon")
    def test_acces_retire(self):
        g = monter(ha_rafraichir="retire", ha_client="c"); self.assertIn("joindre", g.repondre("allume le salon")); self.assertFalse(g.maison.reliee)
    def test_coupee(self):
        g = monter(ha_rafraichir="R", ha_client="c"); g.maison.base = "http://127.0.0.1:9"; self.assertIn("joindre", g.repondre("allume le salon"))
    def test_minuteur(self):
        g = monter(); g.repondre("minuteur dix minutes"); g.repondre("minuteur cinq minutes"); self.assertIn("Il reste 5 minutes", g.repondre("combien reste-t-il au minuteur")); self.assertIn("2 minuteurs", g.repondre("annule les minuteurs"))
        g.minuteurs = [dict(id=9, fin=time.time() - 1, duree=60, nom="")]; g.dire = lambda t, h=0: setattr(g, "dit", t); self.assertTrue(g.sonner()); self.assertIn("une minute", g.dit); self.assertFalse(g.sonner())

class Pages(unittest.TestCase):
    def setUp(self): self.m = monter(ha_rafraichir="R", ha_client="c").maison
    def test_lecture(self):
        m = self.m; self.assertEqual([x["nom"] for x in m.page_maison()], ["Cuisine", "Salon", "Volets"]); self.assertEqual(m.page_maison()[1]["niveau"], 50); self.assertNotIn("lock.porte", [x["id"] for x in m.appareils()])
        m.c["maison_choix"] = ["switch.cafe", "light.salon", "light.parti"]; self.assertEqual([x["id"] for x in m.page_maison()], ["switch.cafe", "light.salon"])
        d = m.meteo(); self.assertEqual((d["degres"], d["dit"], len(d["heures"]), d["demain"]["dit"]), (4, "Éclaircies", 5, "Pluie")); a = m.agenda()["jours"]; self.assertEqual([x["evenements"][0]["nom"] for x in a], ["Repérage", "Férié"]); self.assertEqual(a[1]["evenements"][0]["heure"], "Journée")
        u = m.musique(); self.assertEqual((u["titre"], u["joue"], u["volume"]), ("Titre", True, .4)); self.assertEqual(m.pochette(), ("image/png", b"png"))
    def test_actions(self):
        self.m.agir("light.salon", "toggle"); self.assertEqual(HA.vus[-1], ("/api/services/light/toggle", {"entity_id": ["light.salon"]}))
        for i, a in (("lock.porte", "unlock"), ("light.salon", "unlock"), ("light.inconnue", "toggle"), ([], "toggle"), (["light.salon", "cover.volets"], "toggle")):
            with self.assertRaises(ValueError): self.m.agir(i, a)

class Quotidien(unittest.TestCase):
    def test_listes(self):
        g = monter(); d = g.repondre
        self.assertEqual(d("ajoute du lait et des œufs à la liste de courses"), "C'est noté : lait et œufs."); self.assertEqual(d("ajoute du lait sur la liste"), "C'est déjà sur la liste."); self.assertEqual(d("mets six yaourts dans les courses"), "C'est noté : six yaourts.")
        self.assertEqual(d("qu'est-ce qu'il y a sur la liste de courses"), "Sur la liste : lait, œufs et six yaourts."); self.assertEqual(d("enlève le lait de la liste"), "C'est retiré."); self.assertEqual(g.c["courses"], ["œufs", "six yaourts"]); d("vide la liste de courses"); self.assertEqual(g.c["courses"], [])
        self.assertEqual(d("note que le disque deux est plein"), "C'est noté."); self.assertEqual(g.c["notes"][0]["texte"], "le disque deux est plein"); self.assertIn("disque deux", d("lis mes notes"))
        self.assertIsNone(C.comprendre("mets la lumière du salon à dix pour cent", D)); self.assertIsNone(C.comprendre("pause", D)); self.assertIsNone(C.comprendre("mets en pause la télé", D))
    def test_routines(self):
        g = monter(ha_rafraichir="R", ha_client="c"); g.repondre("bonne nuit"); self.assertIn("éteins toutes les lumières", HA.vus); g.c["routines"][0]["ordres"] = ["allume le salon", "volume à trente"]; self.assertEqual(g.repondre("bonne nuit"), "Bonne nuit."); self.assertEqual(g.c["volume"], 30)
        g.c.enregistrer(routines=[dict(id="a", nom="Départ", ordres=["réveille-moi à huit heures", "départ"], reponse="")]); r = g.repondre("lance la routine départ"); self.assertEqual(g.vue["reveil"]["heure"], "08:00"); self.assertTrue(r)
        g = monter(routines=[dict(id="a", nom="Test", ordres=["volume à vingt", "allume le salon"], reponse="ok")]); self.assertEqual(g.repondre("test"), "C'est fait, sauf : allume le salon."); self.assertEqual(g.c["volume"], 20)
    def test_plateau(self):
        g = monter(); self.assertEqual(g.repondre("pause de dix minutes"), "Pause de 10 minutes."); self.assertEqual(g.vue["plateau"]["duree"], 600); g.regie("plus"); self.assertEqual(g.vue["plateau"]["duree"], 900); g.repondre("on reprend"); self.assertIsNone(g.vue["plateau"])
        g.repondre("mode pause"); self.assertEqual(g.vue["plateau"]["duree"], 900); g.montrer(plateau=dict(mode="pause", fin=time.time() - 1, duree=60)); self.assertTrue(g.sonner()); self.assertIsNone(g.vue["plateau"])
        g.minuteurs = [dict(id=1, fin=time.time() - 1, duree=60, nom="")]; g.reveil(7, 0, [0, 1, 2, 3, 4, 5, 6]); g.c.enregistrer(reveils=[dict(g.c["reveils"][0], prochain=time.time() - 900)]); g.regie("rouge"); self.assertTrue(g.vue["muet"]); self.assertFalse(g.sonner()); self.assertFalse(g.reveiller())
        a = g.vue["plateau"]["depuis"]; g.regie("rouge"); self.assertEqual(g.vue["plateau"]["depuis"], a); g.regie("fin"); self.assertFalse(g.vue["muet"]); self.assertGreater(g.prochain()["prochain"], time.time()); self.assertTrue(g.sonner())
        with self.assertRaises(ValueError): g.regie("bleu")

class Reveils(unittest.TestCase):
    def test_echeance(self):
        g = monter(); t = datetime.datetime(2026, 12, 24, 20, 0).timestamp(); e = lambda h, j: datetime.datetime.fromtimestamp(g.echeance(dict(heure=h, jours=j), t)).strftime("%a %d %H:%M")
        self.assertEqual([e("07:00", []), e("21:00", []), e("07:00", [0]), e("20:00", [3])], ["Fri 25 07:00", "Thu 24 21:00", "Mon 28 07:00", "Thu 31 20:00"])
    def test_voix(self):
        g = monter(); self.assertRegex(g.repondre("réveille-moi à sept heures en semaine"), "7 heures, en semaine"); self.assertRegex(g.repondre("à quelle heure est mon réveil"), "Prochain réveil .* à 7 heures"); self.assertIsNotNone(g.vue["reveil"])
        self.assertIn("annulé", g.repondre("annule le réveil")); self.assertIsNone(g.vue["reveil"]); self.assertIn("Aucun", g.repondre("annule le réveil"))
        self.assertRegex(g.repondre("minuteur de dix minutes pour les pâtes"), "pâtes de 10 minutes"); g.changer_minuteur(1, 60); self.assertEqual(g.minuteurs[0]["duree"], 660); g.changer_minuteur(1); self.assertEqual(g.vue["minuteurs"], [])
    def test_sonne(self):
        g = monter(); g.reveil(7, 0, []); g.reveil(7, 0, [0, 1, 2, 3, 4, 5, 6]); L = g.c["reveils"]; self.assertEqual(len(L), 2)
        g.c.enregistrer(reveils=[dict(x, prochain=time.time() - 1) for x in L]); th = threading.Thread(target=g.reveiller); th.start(); time.sleep(.2); self.assertEqual(g.vue["etat"], "reveil"); g.arreter_reveil(repeter=True); th.join(5); self.assertEqual(g.vue["etat"], "veille")
        self.assertEqual(sorted((bool(x["jours"]), x["actif"]) for x in g.c["reveils"]), [(False, False), (False, True), (True, True)]); self.assertAlmostEqual(g.prochain()["prochain"], time.time() + 540, delta=61); self.assertFalse(g.reveiller())
        # Réveil unique manqué appareil éteint : oublié ; manqué de peu : sonne.
        for retard, actif in ((3600, False), (60, True)): g.c.enregistrer(reveils=[dict(id="a", heure="07:00", jours=[], actif=True, prochain=time.time() - retard)]); g.programmer(debut=True); self.assertEqual(g.c["reveils"][0]["actif"], actif); self.assertEqual(g.prochain() is not None and g.prochain()["prochain"] < time.time(), actif)

class Serveur(unittest.TestCase):
    def setUp(self):
        self.g = monter(); s = G.fabriquer_serveur(self.g, 0, "127.0.0.1"); self.p = s.server_port; threading.Thread(target=s.serve_forever, daemon=True).start()
    def appel(self, u, d=None, hote="gustavo.local", **e):
        class Non(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a): return None
        r = urllib.request.Request("http://127.0.0.1:%d%s" % (self.p, u), None if d is None else json.dumps(d).encode(), {"Host": hote, "Content-Type": "application/json", **e})
        try: return urllib.request.build_opener(Non).open(r, timeout=5)
        except urllib.error.HTTPError as x: return x
    def test_acces(self):
        for u, d in (("/flux", None), ("/api/reglages", None), ("/maison/relier", None), ("/maison/retour?code=x", None), ("/api/ordre", {"texte": "x"}), ("/api/toucher", {}), ("/api/maison", None), ("/pochette", None), ("/api/journal", None), ("/api/sauvegarde", None), ("/api/diagnostic", None), ("/api/niveau", None), ("/api/restaurer", {}), ("/api/regie", {"ordre": "rouge"}), ("/api/routine", {"id": "nuit"}), ("/api/maison/agir", {}), ("/api/minuteur", {"duree": 9}), ("/api/reveil", {"reveils": []}), ("/api/reglages", {"volume": 1})):
            self.assertEqual(self.appel(u, d).status, 401, u)
        self.assertEqual(self.appel("/api/entrer", {"mdp": "faux"}).status, 403)
        r = self.appel("/api/entrer", {"mdp": "motdepasse1"}); self.assertEqual(r.status, 200); k = r.headers["Set-Cookie"].split(";")[0]
        self.assertEqual(self.appel("/api/reglages", Cookie=k).status, 200)
        self.assertEqual(self.appel("/api/reglages", {"volume": 999, "nuit_debut": "21:00"}, Cookie=k).status, 200); self.assertEqual(self.g.c["volume"], 100)
        self.assertEqual(self.appel("/api/reglages", {"nuit_debut": "<b>"}, Cookie=k).status, 400)
        l = self.appel("/maison/relier", Cookie=k).headers["Location"]; q = dict(urllib.parse.parse_qsl(l.split("?")[1])); self.assertTrue(l.startswith("http://gustavo.local:8123/auth/authorize?"))
        self.assertIn("echec", self.appel("/maison/retour?code=x&state=faux", Cookie=k).headers["Location"]); self.assertFalse(self.g.maison.reliee)
        self.assertEqual(self.appel("/maison/retour?code=x&state=" + q["state"], Cookie=k).headers["Location"], "/"); self.assertTrue(self.g.maison.reliee); self.assertEqual(HA.vus[-1]["client_id"], "http://gustavo.local/")
        self.assertEqual(self.appel("/../gustavo.py", Cookie=k).status, 404)
        for _ in range(5): self.appel("/api/entrer", {"mdp": "faux"})
        self.assertEqual(self.appel("/api/entrer", {"mdp": "motdepasse1"}).status, 403)
        self.assertEqual(oct(os.stat(self.g.c.f).st_mode)[-3:], "600")
    def test_flux(self):
        r = self.appel("/flux", hote="127.0.0.1"); self.assertEqual(json.loads(r.readline()[6:])["etat"], "veille"); r.readline(); self.g.montrer(etat="ecoute"); self.assertEqual(json.loads(r.readline()[6:])["etat"], "ecoute")

    def test_reglages(self):
        a = lambda **d: self.appel("/api/reglages", d, hote="127.0.0.1").status
        self.assertEqual(a(avatar="flame", couleur="ambre", vitesse=900, maj_auto=False, maj_canal="beta"), 200); self.assertEqual((self.g.vue["avatar"]["avatar"], self.g.c["vitesse"], self.g.c["maj_auto"]), ("flame", 140, False))
        for d in ({"avatar": "../x"}, {"maj_canal": "autre"}, {"maj_auto": "oui"}, {"volume": "x"}): self.assertEqual(a(**d), 400, d)
        self.assertEqual(self.appel("/api/sante").status, 401); self.assertIs(json.load(self.appel("/api/sante", hote="127.0.0.1"))["occupe"], False)
        d = json.load(self.appel("/api/appareil", hote="127.0.0.1")); self.assertTrue(0 < d["memoire"] < 100 and d["version"])
        G.DONNEES = tempfile.mkdtemp(); self.assertEqual(self.appel("/api/demande", {"action": "eteindre"}, hote="127.0.0.1").status, 200); self.assertEqual(os.listdir(G.DONNEES + "/demandes"), ["eteindre"])
        self.assertEqual(self.appel("/api/demande", {"action": "../x"}, hote="127.0.0.1").status, 404); self.assertEqual(self.appel("/api/demande", {"action": "eteindre"}).status, 401)
    def test_pages(self):
        a = lambda u, d=None: self.appel(u, d, hote="127.0.0.1"); self.assertEqual(json.load(a("/api/meteo"))["etat"], "pas_reliee"); self.g.c.enregistrer(ha_rafraichir="R", ha_client="c")
        for u in ("/api/meteo", "/api/maison", "/api/agenda", "/api/musique", "/api/appareils"): self.assertEqual(json.load(a(u))["etat"], "ok", u)
        self.assertEqual(a("/pochette").read(), b"png"); self.assertEqual(a("/api/maison/agir", {"ids": ["light.salon"], "action": "toggle"}).status, 200); self.assertEqual(a("/api/maison/agir", {"ids": ["lock.porte"], "action": "unlock"}).status, 400)
        self.assertEqual(a("/api/minuteur", {"duree": 60, "nom": "thé"}).status, 200); self.assertEqual(a("/api/minuteur", {"duree": "x"}).status, 400)
        self.assertEqual(len(json.load(a("/api/reveil", {"reveils": [{"heure": "07:30", "jours": [0, 6], "actif": True}]}))["reveils"]), 1); self.assertEqual(a("/api/reveil", {"reveils": [{"heure": "99:99", "jours": [], "actif": True}]}).status, 400)
        self.g.maison.base = "http://127.0.0.1:9"; self.g.maison._cache.clear(); self.g.maison._jeton = None; self.assertEqual(json.load(a("/api/maison"))["etat"], "injoignable")
    def test_sauvegarde(self):
        a = lambda u, d=None: self.appel(u, d, hote="127.0.0.1"); g = self.g
        g.c.enregistrer(ha_rafraichir="SECRET", volume=35, teinte="bleu"); g.reveil(7, 0, [1]); s = json.load(a("/api/sauvegarde")); self.assertNotIn("SECRET", json.dumps(s)); self.assertFalse({"mdp", "mdp_sel", "ha_rafraichir"} & set(s["reglages"]))
        g.c.enregistrer(volume=80, teinte="ambre", reveils=[]); self.assertEqual(a("/api/restaurer", s).status, 200); self.assertEqual((g.c["volume"], g.vue["teinte"], g.vue["reveil"]["heure"], g.c["ha_rafraichir"]), (35, "bleu", "07:00", "SECRET"))
        for d in ({}, {"gustav0": "x"}, {"gustav0": "x", "reglages": {"cadran": "../x"}}, {"gustav0": "x", "reglages": {"reveils": [{}]}}, {"gustav0": "x", "reglages": []}): self.assertEqual(a("/api/restaurer", d).status, 400, d)
        a("/api/restaurer", {"gustav0": "x", "reglages": {"mdp": "pirate", "volume": 50}}); self.assertNotEqual(g.c["mdp"], "pirate")
        a("/api/ordre", {"texte": "quelle heure est-il"}); a("/api/ordre", {"texte": "xyz abc"}); j = json.load(a("/api/journal"))["demandes"]; self.assertEqual([x["compris"] for x in j], [False, True])
        d = a("/api/diagnostic").read().decode(); self.assertIn("Version", d); self.assertNotIn("SECRET", d); self.assertNotIn("xyz", d); self.assertNotIn(g.c["mdp"], d)
        self.assertEqual(a("/gustavo.webmanifest").headers["Content-Type"], "application/manifest+json"); self.assertEqual(a("/api/niveau").status, 200)
    def test_regie(self):
        a = lambda u, d=None, h="gustavo.local": self.appel(u, d, hote=h); self.assertEqual(a("/regie/rouge?cle=").status, 401); k = json.load(a("/api/reglages", h="127.0.0.1"))["regie_cle"]
        self.assertEqual(a("/regie/rouge?cle=x").status, 401); self.assertEqual(a("/regie/rouge?cle=" + k).status, 200); self.assertEqual(self.g.vue["plateau"]["tally"], "rouge"); self.assertEqual(a("/regie/zzz?cle=" + k).status, 400); self.assertEqual(a("/regie/pause?minutes=5&cle=" + k).status, 200); self.assertEqual(self.g.vue["plateau"]["duree"], 300)
        self.assertEqual(a("/regie/pause?minutes=nan&cle=" + k).status, 400); a("/regie/fin?cle=" + k); a("/api/regie", {"ordre": "nouvelle_cle"}, "127.0.0.1"); self.assertEqual(a("/regie/rouge?cle=" + k).status, 401); self.assertNotIn(self.g.c["regie_cle"], a("/api/sauvegarde", h="127.0.0.1").read().decode() + a("/api/diagnostic", h="127.0.0.1").read().decode())
        self.assertEqual(json.load(a("/api/routine", {"id": "nuit"}, "127.0.0.1"))["reponse"][:9], "La maison"); self.assertEqual(a("/api/routine", {"id": "x"}, "127.0.0.1").status, 404)
        for d in ({"routines": [{}]}, {"notes": [3]}, {"courses": 4}): self.assertEqual(a("/api/reglages", d, "127.0.0.1").status, 400, d)
    def test_infos(self):
        g = monter(ha_rafraichir="R", ha_client="c", blocs=["meteo", "agenda"]); d = g.lire_infos(); self.assertEqual(d["meteo"], "4°, éclaircies"); self.assertRegex(d["agenda"], "^Repérage à .* demain$")
    def test_mdp(self):
        k = lambda m: self.appel("/api/entrer", {"mdp": m}); c = k("motdepasse1").headers["Set-Cookie"].split(";")[0]
        self.assertEqual(self.appel("/api/mdp", {"ancien": "faux", "nouveau": "nouveaumot12"}, Cookie=c).status, 403); self.assertEqual(self.appel("/api/mdp", {"ancien": "motdepasse1", "nouveau": "court"}, Cookie=c).status, 403)
        self.assertEqual(self.appel("/api/mdp", {"ancien": "motdepasse1", "nouveau": "nouveaumot12"}, Cookie=c).status, 200); self.assertEqual(self.appel("/api/reglages", Cookie=c).status, 401); self.assertEqual(k("nouveaumot12").status, 200)

@unittest.skipUnless(len(MODELES) == 2, "modèles absents")
class Voix(unittest.TestCase):
    """Bout en bout : une voix de synthèse parle à Gustavo, il entend, comprend et répond."""
    @classmethod
    def setUpClass(cls):
        import numpy as np, voix; cls.np, cls.v = np, voix
        g = cls.g = monter(ha_rafraichir="R", ha_client="c"); g.bouche = voix.Bouche(MODELES[1], g.c); g.oreille = voix.Oreille(MODELES[0]); g.oreille.apprendre(C.VOCABULAIRE + g.maison.noms())
    def son(self, t, bruit=60):
        a, f = self.g.bouche.synthese(t); np = self.np; a = np.interp(np.arange(0, len(a), f / 16000), np.arange(len(a)), a)
        a = np.concatenate([np.zeros(9600), a, np.zeros(24000)]) + np.random.default_rng(1).normal(0, bruit, len(a) + 33600)
        a = a.clip(-32768, 32767).astype(np.int16); return [a[i:i + 1600].tobytes() for i in range(0, len(a) - 1600, 1600)]
    def parler(self, *phrases, **k):
        L = []; g = self.g; g.oreille.oublier(); g.dire = lambda t, h=0: L.append(t)
        t = [0.0]; vrai = time.monotonic
        def blocs():
            for p in phrases:
                for b in self.son(p, **k): t[0] += .1; yield b
        G.time.monotonic = lambda: vrai() + t[0]
        try: g.ecouter(blocs())
        finally: G.time.monotonic = vrai
        return L
    def test_ordres(self):
        bon = 0; E = {"Gustavo, allume le salon.": "allumée", "Gustavo, quelle heure est-il ?": "Il est", "Gustavo, mets un minuteur de cinq minutes.": "5 minutes lancé", "Gustavo, éteins le salon.": "allumée",
             "Gustave, allume le salon.": "allumée", "Gustave, quelle heure est-il ?": "Il est", "Gustave, mets un minuteur de dix minutes.": "10 minutes lancé", "Gustavo, annule le minuteur.": "annulé", "Gustavo, ajoute du lait à la liste de courses.": "lait", "Gustavo, mode pause.": "15 minutes", "Gustavo, réveille-moi à sept heures trente.": "7 heures 30", "Gustavo, mets un minuteur de dix minutes pour les pâtes.": "10 minutes lancé", "Gustavo, quel jour sommes-nous ?": "Nous sommes", "Gustavo, baisse le son.": "Volume", "Gustavo, mets un minuteur de vingt-cinq minutes.": "25 minutes lancé"}
        for p, a in E.items():
            t = time.time(); r = self.parler(p); ok = len(r) == 1 and a in r[0]; bon += ok; print(" ", "ok " if ok else "NON", p, r, "%.1fs" % (time.time() - t))
        self.assertGreaterEqual(bon, 14)
    def test_pause(self): self.assertIn("allumée", " ".join(self.parler("Gustavo.", "Allume le salon.")))
    def test_pas_de_reveil(self):
        r = self.parler("Bonjour, comment vas-tu aujourd'hui ?", "On a juste acheté du pain ce matin.", "Il fait beau, on devrait sortir avec Auguste et les enfants.", "Le tournage commence à neuf heures en régie.", "Elle est juste à la cave, mets le couvert.", "Le buste est arrivé, allume la télé."); self.assertEqual(r, [])
    def test_enveloppe(self):
        a, f = self.g.bouche.synthese("Bonjour"); e = self.g.bouche.enveloppe(a, f); self.assertAlmostEqual(len(e) * .05, len(a) / f, delta=.06); self.assertTrue(max(e) == 1 and min(e) >= 0)

unittest.main(verbosity=1)
