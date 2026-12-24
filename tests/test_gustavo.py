"""Tests sans matériel. Lancer : python tests/test_gustavo.py [dossier du modèle Vosk] [voix .onnx]"""
import datetime, hashlib, http.server, json, os, sys, tempfile, threading, time, unittest, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../appli"))
import commandes as C, gustavo as G, maison as M
D = datetime.datetime(2026, 12, 1, 13, 5)
MODELES = sys.argv[1:3]; del sys.argv[1:]

class HA(http.server.BaseHTTPRequestHandler):
    vus = []
    def log_message(self, *a): pass
    def do_GET(self): self.repondre({})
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
                     "mais un minuteur de cinq minutes": ("minuteur", 300), "mets un minuteur de vingt-cinq minutes": ("minuteur", 1500), "minuteur une heure et demie": ("minuteur", 5400),
                     "minuteur d'une heure et quart": ("minuteur", 4500), "minuteur de deux minutes trente": ("minuteur", 150), "minuteur de quatre-vingt-dix secondes": ("minuteur", 90),
                     "minuteur une minute et demie": ("minuteur", 90), "minuteur d'une demi-heure": ("minuteur", 1800), "minuteur de trente secondes": ("minuteur", 30),
                     "minuteur de deux minutes trente secondes": ("minuteur", 150), "minuteur de soixante et onze minutes": ("minuteur", 4260),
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
        g.minuteurs = [(time.time() - 1, 60)]; g.dire = lambda t, h=0: setattr(g, "dit", t); self.assertTrue(g.sonner()); self.assertIn("une minute", g.dit); self.assertFalse(g.sonner())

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
        for u, d in (("/flux", None), ("/api/reglages", None), ("/maison/relier", None), ("/maison/retour?code=x", None), ("/api/ordre", {"texte": "x"}), ("/api/toucher", {}), ("/api/reglages", {"volume": 1})):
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
             "Gustave, allume le salon.": "allumée", "Gustave, quelle heure est-il ?": "Il est", "Gustave, mets un minuteur de dix minutes.": "10 minutes lancé", "Gustavo, annule le minuteur.": "annulé", "Gustavo, quel jour sommes-nous ?": "Nous sommes", "Gustavo, baisse le son.": "Volume", "Gustavo, mets un minuteur de vingt-cinq minutes.": "25 minutes lancé"}
        for p, a in E.items():
            t = time.time(); r = self.parler(p); ok = len(r) == 1 and a in r[0]; bon += ok; print(" ", "ok " if ok else "NON", p, r, "%.1fs" % (time.time() - t))
        self.assertGreaterEqual(bon, 10)
    def test_pause(self): self.assertIn("allumée", " ".join(self.parler("Gustavo.", "Allume le salon.")))
    def test_pas_de_reveil(self):
        r = self.parler("Bonjour, comment vas-tu aujourd'hui ?", "On a juste acheté du pain ce matin.", "Il fait beau, on devrait sortir avec Auguste et les enfants.", "Le tournage commence à neuf heures en régie.", "Elle est juste à la cave, mets le couvert.", "Le buste est arrivé, allume la télé."); self.assertEqual(r, [])
    def test_enveloppe(self):
        a, f = self.g.bouche.synthese("Bonjour"); e = self.g.bouche.enveloppe(a, f); self.assertAlmostEqual(len(e) * .05, len(a) / f, delta=.06); self.assertTrue(max(e) == 1 and min(e) >= 0)

unittest.main(verbosity=1)
