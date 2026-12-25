"""Claude et Gemini sur Gustav0, avec de faux programmes officiels qui parlent comme les vrais. Lancer : python tests/test_grandes.py"""
import json, os, stat, sys, tempfile, threading, time, unittest, urllib.error, urllib.request, http.cookiejar
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "../appli"), os.path.dirname(os.path.abspath(__file__))]; sys.dont_write_bytecode = True
import grandes as A, gustavo as G
from test_cerveau import PC, CODE, monter
FAUX = '''#!%s
import sys, json, os, time
M = os.environ["HOME"]; a = sys.argv[1:]; ici = os.path.basename(sys.argv[0]); f = M + "/" + ici
mode = open(f + ".mode").read() if os.path.exists(f + ".mode") else "dehors"
def d(**k): print(json.dumps(k), flush=True)
if a[:2] == ["auth", "status"]: d(loggedIn=mode != "dehors", authMethod="api_key" if mode == "cle" else "claude.ai", subscriptionType="pro"); sys.exit(mode == "dehors")
if a == ["login", "--status"]: sys.exit(mode == "dehors")
if ici == "codex" and a == ["login", "status"]: print("Not logged in" if mode == "dehors" else "Logged in using ChatGPT", file=sys.stderr); sys.exit(mode == "dehors")
if a == ["login", "--device-auth"]:
    print("\\nWelcome\\n1. Open this link in your browser\\n   \\x1b[94mhttps://auth.openai.com/codex/device\\x1b[0m\\n\\n2. Enter this one-time code \\x1b[90m(expires in 15 minutes)\\x1b[0m\\n   \\x1b[94mABCD-12345\\x1b[0m\\n\\nContinue only", flush=True); time.sleep(1.5); open(f + ".mode", "w").write("ok"); sys.exit(0)
if a[:2] == ["auth", "login"] or a == ["login", "--no-browser"]:
    print("Opening browser...\\nIf the browser didn't open, visit:\\n" + ("https://accounts.google.com/o/oauth2?x=1" if ici == "agy" else "https://claude.ai/oauth/authorize?x=1") + "\\nPaste code here if prompted > ", end="", flush=True)
    if input().strip() == "bon#code": open(f + ".mode", "w").write("ok"); print("ok"); sys.exit(0)
    sys.exit(1)
q = sys.stdin.read(); open(f + ".vu", "w").write(json.dumps([a, q, sorted(os.environ), os.listdir(".")]))
if ici == "claude":
    d(type="system", subtype="init", apiKeySource="ANTHROPIC_API_KEY" if mode == "cle" else "none")
    if mode == "credits": d(type="rate_limit_event", rate_limit_info={"isUsingOverage": True, "resetsAt": time.time() + 7200}); time.sleep(20)
    if mode == "limite": d(type="result", is_error=True, result="You've hit your session limit"); sys.exit(1)
    if mode == "dehors": d(type="result", is_error=True, result="Not logged in · Please run /login", rate_limit=None, total_credits=0); sys.exit(1)
    if mode == "long": time.sleep(30)
    d(type="stream_event", event={"type": "message_start"}); d(type="stream_event", event={"type": "content_block_delta", "delta": {"text": "Je cherche. "}})
    d(type="result", is_error=False, result="Le ciel **diffuse** le bleu. Voir https://exemple.fr/x pour la suite.")
elif ici == "codex":
    d(type="turn.started")
    if mode == "agit": d(type="item.started", item={"type": "command_execution", "command": "ls"}); time.sleep(20)
    if mode == "limite": d(type="turn.failed", error={"message": "You've hit your usage limit."}); sys.exit(1)
    d(type="item.completed", item={"type": "agent_message", "text": "Je cherche."}); d(type="item.completed", item={"type": "agent_message", "text": "Réponse de ChatGPT."}); d(type="turn.completed", usage={})
else:
    if mode == "limite": d(type="result", status="ERROR", error="quota exhausted"); sys.exit(3)
    for x in ("Première phrase. ", "Deuxième phrase. Et", " la fin."): d(type="step_update", step_type="agent_response", text_delta=x); time.sleep(.05)
    d(type="result", status="SUCCESS", response="Première phrase. Deuxième phrase. Et la fin.")
''' % sys.executable

def prete(**modes):
    g = monter(); b = g.grandes.maison + "/.local/bin"; os.makedirs(b)
    for n in ("claude", "agy", "codex"): open(b + "/" + n, "w").write(FAUX); os.chmod(b + "/" + n, 0o755)
    for n, m in modes.items(): open(g.grandes.maison + "/%s.mode" % n, "w").write(m)
    g.c.enregistrer(ias=[k for k, n in (("claude", "claude"), ("gemini", "agy"), ("chatgpt", "codex")) if n in modes]); return g
def vu(g, n): return json.load(open(g.grandes.maison + "/%s.vu" % n))
def attendre(f, n=10):
    t = time.time()
    while not f() and time.time() - t < n: time.sleep(.05)
    return f()

class Grandes(unittest.TestCase):
    def test_reconnaitre(self):
        for t, r in (("Gustav0, demande à Claude pourquoi le ciel est bleu ?", ("claude", "pourquoi le ciel est bleu")), ("demande à clode combien pèse la tour", ("claude", "combien pèse la tour")), ("demande à gémini d'écrire un haïku", ("gemini", "écrire un haïku")),
                     ("avec claude trouve un titre", ("claude", "trouve un titre")), ("demande à claude", ("claude", "")), ("allume le salon", None), ("demande à paul s'il vient", None), ("avec claudine on mange", None)): self.assertEqual(A.demandee(t), r, t)

    def test_question(self):
        os.environ["ANTHROPIC_API_KEY"] = "secret"; g = prete(claude="ok"); r = g.repondre("demande à claude pourquoi le ciel est bleu"); del os.environ["ANTHROPIC_API_KEY"]
        self.assertEqual(r, "Le ciel diffuse le bleu. Voir pour la suite."); a, q, env, reste = vu(g, "claude")
        self.assertEqual((q, reste), ("pourquoi le ciel est bleu", [])); self.assertNotIn("ANTHROPIC_API_KEY", env); self.assertEqual(a[a.index("--tools") + 1], "WebSearch"); self.assertFalse(any("ciel" in x for x in a)); self.assertTrue(g.compris)
        g.repondre("demande à claude et la nuit alors"); self.assertIn("pourquoi le ciel est bleu", vu(g, "claude")[1], "une question prolonge la précédente")

    def test_phrases(self):
        g = prete(agy="ok"); self.assertEqual(list(g.grandes.demander("raconte", "gemini")), ["Première phrase. Deuxième phrase.", "Et la fin."])
        dits = []; g.dire = lambda t, *_: dits.append(t); g.en_voix = True; self.assertEqual(g.repondre("demande à gemini de raconter une histoire"), "Et la fin."); self.assertEqual(dits, ["Première phrase. Deuxième phrase."])

    def test_jamais_de_credits(self):
        for mode, dit in (("cle", "clé payante"), ("credits", "rien te faire payer"), ("limite", "limite"), ("dehors", "se reconnecter")):
            g = prete(claude=mode); t = time.time(); self.assertIn(dit, g.repondre("demande à claude une chose difficile")); self.assertLess(time.time() - t, 6)
        g = prete(claude="limite"); g.repondre("demande à claude une chose difficile"); self.assertGreater(g.grandes.repos["claude"], time.time()); os.remove(g.grandes.maison + "/claude.vu"); g.repondre("demande à claude une autre chose"); self.assertFalse(os.path.exists(g.grandes.maison + "/claude.vu"), "au repos : on ne redemande pas")
        g = prete(claude="ok"); g.grandes.jour, g.grandes.n = time.strftime("%Y-%m-%d"), A.PLAFOND; self.assertIn("demain", g.repondre("demande à claude une chose"))

    def test_relais_et_arret(self):
        g = prete(claude="limite", agy="ok"); self.assertIn("Première phrase.", g.repondre("raconte moi une histoire de pirates"), "l'autre prend le relais")
        g = prete(claude="long"); threading.Timer(.5, g.annule.set).start(); t = time.time(); self.assertEqual(g.repondre("demande à claude une longue chose"), ""); self.assertLess(time.time() - t, 4)

    def test_ordre(self):
        g = prete(claude="ok"); self.assertNotIn("diffuse", g.repondre("volume à vingt")); self.assertEqual(g.c["volume"], 20); self.assertFalse(os.path.exists(g.grandes.maison + "/claude.vu"), "ce qu'il sait faire reste chez lui")
        p = PC("t420", 1, ["Le PC répond."]); g.cerveau.lier("127.0.0.1", p.port, CODE); self.assertEqual(g.repondre("combien pèse la tour eiffel"), "Le PC répond."); p.eteindre(); g.cerveau.quand = 0
        self.assertIn("diffuse", g.repondre("combien pèse la tour eiffel")); g.c.enregistrer(ia_seul=False); os.remove(g.grandes.maison + "/claude.vu"); g.repondre("combien pèse la tour eiffel"); self.assertFalse(os.path.exists(g.grandes.maison + "/claude.vu"))
        g = prete(); self.assertNotIn("diffuse", g.repondre("demande à claude une chose")); self.assertNotIn("ias", G.REGLABLES)

    def test_connexion(self):
        for k, n in (("claude", "claude"), ("gemini", "agy")):
            g = prete(); g.grandes.ordonner("connecter", k); c = g.grandes.cours[k]; self.assertTrue(attendre(lambda: c.etat == "attend")); self.assertRegex(c.url, r"^https://(claude\.ai|accounts\.google\.com)/\S+x=1$")
            with self.assertRaises(ValueError): g.grandes.ordonner("code", k, "x; rm")
            g.grandes.ordonner("code", k, "faux"); self.assertTrue(attendre(lambda: c.etat == "rate")); self.assertEqual(g.c["ias"], [])
            g.grandes.ordonner("connecter", k); c = g.grandes.cours[k]; attendre(lambda: c.etat == "attend"); g.grandes.ordonner("code", k, "bon#code"); self.assertTrue(attendre(lambda: c.etat == "fini"), c.dit); self.assertEqual(g.c["ias"], [k]); self.assertTrue(next(x for x in g.grandes.vue()["ias"] if x["ia"] == k)["relie"])

    def test_chatgpt(self):
        for t in ("demande à chat gpt une idée de titre", "Demande à ChatGPT une idée de titre", "demande à gpt une idée de titre"): self.assertEqual(A.demandee(t), ("chatgpt", "une idée de titre"), t)
        g = prete(codex="ok"); self.assertEqual(g.repondre("demande à chat gpt une idée de titre"), "Réponse de ChatGPT."); a, q, env, reste = vu(g, "codex"); self.assertTrue(q.endswith("une idée de titre")); self.assertEqual(a[a.index("shell_tool") - 1], "--disable"); self.assertIn("read-only", a)
        t = time.time(); self.assertIn("voulu agir", prete(codex="agit").repondre("demande à gpt une chose")); self.assertLess(time.time() - t, 5); self.assertIn("limite", prete(codex="limite").repondre("demande à gpt une chose"))
        g = prete(); g.grandes.ordonner("connecter", "chatgpt"); c = g.grandes.cours["chatgpt"]; self.assertTrue(attendre(lambda: c.etat == "attend")); self.assertEqual((c.url, c.montre), ("https://auth.openai.com/codex/device", "ABCD-12345")); self.assertFalse(c.code("quoi-que-ce-soit")); self.assertTrue(attendre(lambda: c.etat == "fini"), c.dit); self.assertEqual(g.c["ias"], ["chatgpt"])

    def test_page(self):
        g = prete(claude="ok"); s = G.fabriquer_serveur(g, 0, "127.0.0.1"); threading.Thread(target=s.serve_forever, daemon=True).start(); u = "http://localhost:%d" % s.server_port; o = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
        def a(c, d=None): return json.load(o.open(urllib.request.Request(u + c, None if d is None else json.dumps(d).encode(), {"Content-Type": "application/json"})))
        with self.assertRaises(urllib.error.HTTPError): a("/api/ias")
        with self.assertRaises(urllib.error.HTTPError): a("/api/ias", {"faire": "retirer", "ia": "claude"})
        a("/api/entrer", {"mdp": "motdepasse1"}); self.assertTrue(a("/api/ias")["ias"][0]["connecte"]); a("/api/ias", {"faire": "retirer", "ia": "claude"}); self.assertEqual(g.c["ias"], []); self.assertFalse(a("/api/ias", {"faire": "seul", "valeur": False})["seul"])

if __name__ == "__main__": unittest.main()
