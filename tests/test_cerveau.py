"""Liaison avec Gustave sur les PC, avec de faux PC chiffrés. Lancer : python tests/test_cerveau.py"""
import hashlib, hmac, http.server, json, os, socket, ssl, struct, subprocess, sys, tempfile, threading, time, unittest, urllib.error, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../appli"))
import cerveau as K, gustavo as G, maison as M
CODE = "ABCD2345"

class PC:
    """Un faux PC : même protocole que boitier.py d'OS XIII."""
    def __init__(self, nom, rang, phrases=(), menteur=False, **etat):
        self.d = tempfile.mkdtemp(); c, k = self.d + "/c", self.d + "/k"; self.texte = ""; self.vus, self.phrases, self.etat, self.port = [], phrases, dict(nom=nom, pret=True, rang=rang, occupe=0, arret=False, modele="Rapide", **etat), 0
        subprocess.run(["openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-days", "9", "-subj", "/CN=g", "-keyout", k, "-out", c], check=True, capture_output=True)
        self.fp = hashlib.sha256(ssl.PEM_cert_to_DER_cert(open(c).read())).hexdigest(); cle = hashlib.pbkdf2_hmac("sha256", CODE.encode(), b"GUSTAVE boitier", 200000).hex(); moi = self
        p = lambda *x: hmac.new(cle.encode(), "|".join(x).encode(), hashlib.sha256).hexdigest()
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def rendre(self, code, b): self.send_response(code); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            def do_GET(self): self.rendre(200, json.dumps(moi.etat).encode()) if self.headers["Authorization"] == "Bearer J" + nom else self.rendre(401, b"{}")
            def do_POST(self):
                if self.path == "/ecouter": moi.son = self.rfile.read(int(self.headers["Content-Length"])); return self.rendre(200 if moi.texte else 503, json.dumps({"texte": moi.texte}).encode())
                d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                if self.path == "/lier":
                    if not hmac.compare_digest(d["preuve"], p("boitier", moi.fp, d["nonce"])): return self.rendre(403, b"{}")
                    return self.rendre(200, json.dumps(dict(jeton="J" + nom, nom=nom, preuve="0" * 64 if menteur else p("pc", moi.fp, d["nonce"], "J" + nom))).encode())
                moi.vus.append(d["texte"]); self.send_response(200); self.end_headers()
                for x in moi.phrases:
                    if x is None: return
                    self.wfile.write(json.dumps(x if isinstance(x, dict) else {"dit": x}).encode() + b"\n"); self.wfile.flush()
                self.wfile.write(b'{"fin": true}\n')
        x = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); x.load_cert_chain(c, k); self.x, self.H = x, H; self.allumer()
    def allumer(self):
        self.s = http.server.ThreadingHTTPServer(("127.0.0.1", self.port), self.H); self.s.socket = self.x.wrap_socket(self.s.socket, server_side=True); self.port = self.s.server_port; threading.Thread(target=self.s.serve_forever, daemon=True).start()
    def eteindre(self): self.s.shutdown(); self.s.server_close()

def monter():
    f = G.Config(tempfile.mkdtemp() + "/config.json"); f.enregistrer(mdp_sel="00" * 16, mdp=hashlib.pbkdf2_hmac("sha256", b"motdepasse1", bytes(16), 200000).hex()); return G.Gustavo(f, M.Maison(f, "http://127.0.0.1:9"))

class Gustave(unittest.TestCase):
    def setUp(self): self.vrai, K.chercher = K.chercher, lambda duree=0: []
    def tearDown(self): K.chercher = self.vrai

    def test_lier(self):
        c, p = K.Cerveau(monter().c), PC("t420", 1)
        self.assertEqual(c.lier("127.0.0.1", p.port, "abcd 2345"), "t420"); self.assertEqual(c.c["pcs"][0]["empreinte"], p.fp); self.assertNotIn("pcs", G.REGLABLES)
        for a, port, code, dit in (("127.0.0.1", p.port, "ZZZZ9999", "pas bon"), ("127.0.0.1", p.port, "AB", "huit"), ("a b/c", 1, CODE, "adresse"), ("127.0.0.1", 9, CODE, "ne répond pas"), ("127.0.0.1", PC("faux", 1, menteur=True).port, CODE, "pas celui")):
            with self.assertRaisesRegex(K.Refus, dit): c.lier(a, port, code)
        self.assertEqual(len(c.c["pcs"]), 1); c.lier("127.0.0.1", p.port, CODE); self.assertEqual(len(c.c["pcs"]), 1, "relié deux fois : un seul")
        c.c.enregistrer(pcs=[dict(c.c["pcs"][0], port=PC("intrus", 9).port)]); self.assertEqual(c.releve(True), {p.fp[:16]: None}, "un autre appareil à cette adresse n'est pas écouté, et ne reçoit pas le jeton")

    def test_choix(self):
        c = K.Cerveau(monter().c); a, b, d = PC("petit", 1, ["Petit répond."]), PC("gros", 4, ["Gros répond.", "Et finit."]), PC("arrete", 5)
        for p in (a, b, d): c.lier("127.0.0.1", p.port, CODE)
        d.etat["arret"] = True; dire = lambda: list(c.demander("pourquoi le ciel est bleu"))
        self.assertEqual(dire(), ["Gros répond.", "Et finit."]); b.etat["occupe"] = 1; c.quand = 0; self.assertEqual(dire(), ["Petit répond."], "le gros est occupé")
        b.etat["occupe"] = 0; c.quand = 0; c.releve(); b.eteindre(); self.assertEqual(dire(), ["Petit répond."], "éteint depuis : le suivant prend le relais"); b.allumer(); c.quand = 0
        b.phrases = [{"erreur": "modèle"}]; self.assertEqual(dire(), ["Petit répond."], "erreur avant le premier mot : le suivant"); a.eteindre(); b.eteindre(); c.quand = 0; self.assertEqual(dire(), [])

    def test_adresse_changee(self):
        c, p = K.Cerveau(monter().c), PC("t420", 1); c.lier("127.0.0.1", p.port, CODE); bon = p.port; c.c.enregistrer(pcs=[dict(c.c["pcs"][0], port=9)])
        K.chercher = lambda duree=0: [dict(nom="t420", adresse="127.0.0.1", port=bon, id=p.fp[:16])]; c.releve(True); self.assertEqual(c.c["pcs"][0]["port"], bon)

    def test_parole(self):
        g, p = monter(), PC("t420", 1, ["Une phrase.", "Une autre.", "La dernière."]); g.cerveau.lier("127.0.0.1", p.port, CODE); dits = []; g.dire = lambda t, h="warm": dits.append(t)
        self.assertEqual(g.repondre("gustavo pourquoi le ciel est bleu"), "Une phrase. Une autre. La dernière."); self.assertEqual((dits, p.vus), ([], ["pourquoi le ciel est bleu"]))
        g.en_voix = True; self.assertEqual(g.repondre("gustavo pourquoi le ciel est bleu"), "La dernière."); self.assertEqual(dits, ["Une phrase.", "Une autre."], "à la voix, on n'attend pas la fin")
        n = len(p.vus); self.assertIn("Il est", g.repondre("quelle heure est-il")); g.repondre("euh"); self.assertEqual(len(p.vus), n, "ce qu'il sait faire seul, ou un mot isolé, ne part pas")
        self.assertIn("Il est", g.repondre("quel air est il", lambda: "quelle heure est-il")); self.assertEqual(len(p.vus), n, "deuxième écoute avant de déranger un PC")
        p.eteindre(); g.cerveau.quand = 0; self.assertIn("aucun ordinateur", g.repondre("gustavo pourquoi le ciel est bleu")); p.allumer(); g.cerveau.quand = 0
        g.annule.set(); self.assertEqual(g.repondre("gustavo raconte moi une histoire"), "", "écran touché : il se tait")

    def test_ecoute_fine(self):
        g, p = monter(), PC("t420", 1, ["Voilà."]); g.cerveau.lier("127.0.0.1", p.port, CODE); son = b"\1\0" * 16000
        p.texte = "Gustavo, mets un minuteur de 5 min."; self.assertEqual(g.repondre("mais un mineur de sein", son=son), "Minuteur de 5 minutes lancé."); self.assertEqual((p.son, p.vus), (son, []), "mieux entendu, il le fait seul")
        p.texte = "Gustav O, range les rushes de mardi."; self.assertEqual(g.repondre("range les ruches de mardi", son=son), "Voilà."); self.assertEqual(p.vus, ["range les rushes de mardi"])
        p.texte = "Que vaut le Sony FX3 à 12 800 ISO ?"; g.repondre("que vaut le sauna", son=son); self.assertEqual(p.vus[-1], p.texte, "chiffres et majuscules gardés pour le PC")
        p.texte = ""; self.assertEqual(g.repondre("range les ruches de mardi", son=son), "Voilà."); self.assertEqual(p.vus[-1], "range les ruches de mardi", "écoute fine absente : on garde le texte du Pi")
        p.son = None; g.repondre("quelle heure est-il", son=son); self.assertIsNone(p.son, "ce que le Pi comprend seul n'envoie aucun son")

    def test_web(self):
        g, p = monter(), PC("t420", 1); s = G.fabriquer_serveur(g, 0, "127.0.0.1"); threading.Thread(target=s.serve_forever, daemon=True).start(); u = "http://localhost:%d" % s.server_port
        def aller(c, d=None, b=""):
            try: r = urllib.request.urlopen(urllib.request.Request(u + c, None if d is None else json.dumps(d).encode(), {"Content-Type": "application/json", "Cookie": b})); return r.status, json.load(r), r.headers
            except urllib.error.HTTPError as e: return e.code, json.load(e), e.headers
        self.assertEqual([aller("/api/pcs")[0], aller("/api/pcs/chercher")[0], aller("/api/pcs", {})[0]], [401] * 3); b = aller("/api/entrer", {"mdp": "motdepasse1"})[2]["Set-Cookie"].split(";")[0]
        self.assertEqual(aller("/api/pcs", dict(adresse="127.0.0.1", port=p.port, code="ZZZZ9999"), b)[0], 400); self.assertEqual(aller("/api/pcs", dict(adresse="127.0.0.1", port=p.port, code=CODE), b)[1], {"nom": "t420"})
        r = aller("/api/pcs", None, b)[1]["pcs"][0]; self.assertTrue(r["allume"] and r["pret"]); self.assertNotIn("jeton", r); self.assertNotIn("Jt420", json.dumps(aller("/api/sauvegarde", None, b)[1]) + G.diagnostic(g))
        aller("/api/pcs", {"retirer": r["id"]}, b); self.assertEqual(g.c["pcs"], [])

    def test_mdns(self):
        """Message mDNS avec noms raccourcis, puis messages abîmés."""
        s = b"\x08_gustave\x04_tcp\x05local\x00"; b = struct.pack("!6H", 0, 0x8400, 0, 1, 0, 2) + s + struct.pack("!2HIH", 12, 1, 10, 18) + b"\x0fGUSTAVE de t420\xc0\x0c"; i = 12 + len(s) + 10
        b += struct.pack("!H", 0xC000 | i) + struct.pack("!2HIH", 33, 1, 10, 12) + struct.pack("!3H", 0, 0, 8016) + b"\x04t420\x00" + struct.pack("!H", 0xC000 | i) + struct.pack("!2HIH", 16, 1, 10, 20) + b"\x13id=0123456789abcdef"
        self.assertEqual(K.lire_mdns(b), [dict(nom="t420", port=8016, id="0123456789abcdef")])
        for k in range(12, len(b), 3):
            try: K.lire_mdns(b[:k])
            except (struct.error, IndexError, UnicodeDecodeError): pass
        with self.assertRaises(IndexError): K.lire_mdns(struct.pack("!6H", 0, 0, 0, 1, 0, 0) + b"\xc0\x0c" + bytes(10))

    def test_reseau(self):
        """La vraie recherche, face à un vrai annonceur (paquet zeroconf, pour cet essai seulement)."""
        try: import zeroconf as Z
        except ImportError: self.skipTest("zeroconf absent")
        z = Z.Zeroconf(ip_version=Z.IPVersion.V4Only); z.register_service(Z.ServiceInfo("_gustave._tcp.local.", "GUSTAVE de t420._gustave._tcp.local.", 8016, properties={"id": "0123456789abcdef"}, server="t420.local.", parsed_addresses=["127.0.0.1"]))
        try: r = self.vrai(2)
        finally: z.close()
        self.assertEqual([(x["nom"], x["port"], x["id"]) for x in r], [("t420", 8016, "0123456789abcdef")])

if __name__ == "__main__": unittest.main()
