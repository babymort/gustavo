#!/usr/bin/env python3
"""Assemble tout dans une seule page : dist/Preparer-Gustavo.html"""
import base64, json, os, subprocess
R = os.path.dirname(os.path.abspath(__file__))
b = lambda f: base64.b64encode(open(os.path.join(R, f), "rb").read()).decode()
L = {"gustavo/" + f: b(f) for f in ("carte/installer.sh", "exigences.txt", "VERSION")}
for d, vers in (("appli", "gustavo/appli"), ("carte/services", "gustavo/carte/services")):
    for r, D, F in os.walk(os.path.join(R, d)):
        D[:] = [x for x in D if x != "__pycache__"]
        for f in sorted(F):
            c = os.path.relpath(os.path.join(r, f), os.path.join(R, d))
            L["%s/%s" % (vers, c)] = b(os.path.join(d, c))
t = open(os.path.join(R, "carte/preparer.html"), encoding="utf8").read()
# La carte suit la branche dont elle vient : une carte beta ne redescend pas en version stable.
canal = "main" if subprocess.run(["git", "-C", R, "branch", "--show-current"], capture_output=True, text=True).stdout.strip() == "main" else "beta"
t = t.replace("__CANAL__", canal).replace("__POLICE__", b("appli/web/SpaceGrotesk.ttf")).replace("__FICHIERS__", json.dumps(L))
os.makedirs(os.path.join(R, "dist"), exist_ok=True)
open(os.path.join(R, "dist/Preparer-Gustavo.html"), "w", encoding="utf8").write(t)
print(len(L), "fichiers,", len(t) // 1024, "Ko")
