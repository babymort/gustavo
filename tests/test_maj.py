"""Mises à jour, de bout en bout : faux GitHub, vrais fichiers, vrai Gustavo redémarré à chaque version."""
import http.server, io, json, os, shutil, subprocess, sys, tarfile, tempfile, threading, time, unittest
R = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); T = tempfile.mkdtemp()
A, B, C, D = (x * 40 for x in "abcd"); H = {"main": A, "beta": A, "code": 200, "archives": {}}

class Hub(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        p = self.path.split("/"); b = H[p[-1]].encode() if "commits" in p else H["archives"].get(p[-1], b""); self.send_response(H["code"]); self.send_header("Content-Length", len(b)); self.end_headers(); self.wfile.write(b)

def archive(change=lambda d: None, intrus=False):
    d = tempfile.mkdtemp(); 
    for f in ("appli", "carte", "exigences.txt", "VERSION", "tests"): (shutil.copytree if os.path.isdir(R + "/" + f) else shutil.copy)(R + "/" + f, d + "/" + f)
    change(d); b = io.BytesIO()
    with tarfile.open(fileobj=b, mode="w:gz") as t:
        t.add(d, "gustavo-x")
        if intrus:
            for n in ("gustavo-x/appli/../../../intrus", "gustavo-x/appli/lien"): i = tarfile.TarInfo(n); i.type = tarfile.SYMTYPE if "lien" in n else tarfile.REGTYPE; i.linkname = "/etc/passwd"; t.addfile(i, io.BytesIO())
    return b.getvalue()

class Maj(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Hub); threading.Thread(target=s.serve_forever, daemon=True).start(); U = "http://127.0.0.1:%d/" % s.server_port
        for d in ("r/versions/carte", "d/demandes", "m", "u", "bin"): os.makedirs(T + "/" + d)
        for f in ("appli", "carte"): shutil.copytree(R + "/" + f, T + "/r/versions/carte/" + f)
        for f in ("exigences.txt", "VERSION"): shutil.copy(R + "/" + f, T + "/r/versions/carte/")
        os.symlink(T + "/r/versions/carte", T + "/r/actuelle"); cls.config({})
        # Lanceur sans voix ; faux systemctl qui redémarre vraiment Gustavo ; faux pip.
        open(T + "/lance.py", "w").write("import sys;sys.path.insert(0,sys.argv[1]);import gustavo as G;c=G.Config(G.DONNEES+'/config.json');g=G.Gustavo(c,G.Maison(c));g.pret=True;G.fabriquer_serveur(g,18099,'127.0.0.1').serve_forever()")
        open(T + "/bin/systemctl", "w").write('#!/bin/sh\necho "$@" >> %s/journal\n[ "$1 $2" = "restart gustavo.service" ] || exit 0\n[ -e %s/pid ] && kill $(cat %s/pid); sleep .3\nPYTHONDONTWRITEBYTECODE=1 %s %s/lance.py $(readlink -f %s/r/actuelle)/appli >/dev/null 2>&1 & echo $! > %s/pid\n' % (T, T, T, sys.executable, T, T, T)); os.chmod(T + "/bin/systemctl", 0o755)
        os.makedirs(T + "/r/py/bin"); open(T + "/r/py/bin/pip", "w").write('#!/bin/sh\necho pip >> %s/journal\n' % T); os.chmod(T + "/r/py/bin/pip", 0o755)
        cls.e = dict(os.environ, PATH=T + "/bin:" + os.environ["PATH"], GUSTAVO_RACINE=T + "/r", GUSTAVO_DONNEES=T + "/d", GUSTAVO_MAJ=T + "/m", GUSTAVO_UNITES=T + "/u", GUSTAVO_API=U, GUSTAVO_ARCHIVES=U, GUSTAVO_SANTE="http://127.0.0.1:18099/api/sante", GUSTAVO_DELAI="8", PYTHONDONTWRITEBYTECODE="1")
        subprocess.run(["systemctl", "restart", "gustavo.service"], env=cls.e); time.sleep(1.5)
    @classmethod
    def tearDownClass(cls): os.kill(int(open(T + "/pid").read()), 9); shutil.rmtree(T)
    @staticmethod
    def config(c): open(T + "/d/config.json", "w").write(json.dumps(c))
    def maj(self, *a):
        r = subprocess.run([sys.executable, T + "/r/actuelle/appli/maj.py", *a], env=self.e, capture_output=True, text=True, timeout=60); self.assertEqual(r.stderr, ""); return json.load(open(T + "/m/etat.json"))
    def quelle(self): return os.path.basename(os.path.realpath(T + "/r/actuelle"))
    def test_tout(self):
        H["code"] = 404; self.assertIn("pas encore en ligne", self.maj()["message"]); H["code"] = 200
        self.config({"maj_auto": False}); H["archives"][A] = archive(lambda d: open(d + "/VERSION", "w").write("9.1"), intrus=True)
        self.assertEqual(self.maj()["etat"], "disponible"); self.assertEqual(self.quelle(), "carte")
        self.config({}); self.assertIn("abîmée", self.maj()["message"]); self.assertEqual(self.quelle(), "carte"); self.config({"maj_auto": False})
        H["archives"][A] = archive(lambda d: open(d + "/VERSION", "w").write("9.1"))
        open(T + "/d/demandes/maj", "w"); d = self.maj("--demandes"); self.assertEqual((d["etat"], self.quelle()), ("a_jour", A), d); self.assertEqual(os.listdir(T + "/d/demandes"), [])
        self.assertFalse(os.path.exists(T + "/intrus") or os.path.exists(T + "/r/intrus") or os.path.lexists(T + "/r/actuelle/appli/lien") or os.path.exists(T + "/r/actuelle/tests")); self.assertIn("gustavo.service", os.listdir(T + "/u"))
        self.config({}); self.assertIn("est à jour", self.maj()["message"])
        # Version qui plante au démarrage : retour à la précédente, et plus d'essai.
        H["main"] = B; H["archives"][B] = archive(lambda d: open(d + "/appli/maison.py", "w").write("raise SystemExit"))
        d = self.maj(); self.assertEqual((d["etat"], self.quelle()), ("erreur", A), d); self.assertIn("ancienne est revenue", d["message"]); time.sleep(1)
        import urllib.request; self.assertEqual(json.load(urllib.request.urlopen(self.e["GUSTAVO_SANTE"]))["id"], A[:7]); self.assertIn("attend la suivante", self.maj()["message"])
        # Code abîmé : refusé avant même de l'activer.
        H["main"] = C; H["archives"][C] = archive(lambda d: open(d + "/appli/voix.py", "w").write("def (")); self.assertIn("abîmée", self.maj()["message"]); self.assertEqual(self.quelle(), A)
        H["archives"][C] = b"rien"; self.assertIn("abîmée", self.maj()["message"]); self.assertEqual(self.quelle(), A)
        # Suivante bonne, avec de nouvelles bibliothèques.
        H["main"] = D; H["archives"][D] = archive(lambda d: open(d + "/exigences.txt", "a").write("requests\n")); d = self.maj(); self.assertEqual((d["etat"], self.quelle()), ("a_jour", D), d); self.assertEqual(sorted(os.listdir(T + "/r/versions")), sorted([A, D])); self.assertIn("pip", open(T + "/journal").read())

unittest.main(warnings='ignore')
