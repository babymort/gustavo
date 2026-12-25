# Gustav0, le boîtier (Raspberry Pi 4 B)

- `dist/Preparer-Gustavo.html` : la page à ouvrir pour préparer la carte SD. Elle contient tout.
- `appli/` : le logiciel. `commandes.py` (ce que Gustav0 comprend seul), `maison.py` (Home Assistant), `voix.py` (micro, écoute, parole), `gustavo.py` (boucle, serveur), `maj.py` (mises à jour, retour arrière), `web/` (écran, avatar, réglages).
- `carte/` : la page de préparation, l'installation au premier démarrage, les services.
- `outils/construire-visi.sh` : refabrique `web/visi.js` depuis le dépôt de Visi.
- `construire.py` : refabrique la page après une modification.
- `tests/test_gustavo.py` : tests sans matériel. Avec le modèle Vosk français et la voix Piper en arguments, teste aussi la voix.

Vocabulaire : **Gustav0** est cet appareil et son système ; **Gustave** est l'IA d'OS XIII, sur les PC. L'appareil répond aux deux noms.

Gustave : `appli/cerveau.py` trouve les PC (mDNS), les relie par code et leur pose les questions. L'autre côté est `boitier.py`, dans babymort/xiii-os : changer le protocole d'un côté oblige à changer l'autre. Tests : `tests/test_cerveau.py`.

Mises à jour : au retour du réseau, 2 minutes après le démarrage, puis toutes les 6 heures, Gustav0 lit `github.com/babymort/gustavo` (branche `main`, ou `beta` au choix). Une version qui ne démarre pas est retirée et l'ancienne revient. Tout ce qui est poussé sur la branche suivie s'installe chez toi : protège bien le compte GitHub.

Dépannage : `ssh gustavo@gustavo.local`, puis `journalctl -u gustavo-installation` (installation), `-u gustavo` (voix), `-u gustavo-ecran` (écran), `-u gustavo-maj` (mises à jour).

Avatar : Visi, de joshkim456 (MIT), inclus. Logiciels tiers téléchargés à l'installation : Home Assistant (Apache-2.0), Vosk et son modèle français (Apache-2.0), Piper (GPL-3.0) et la voix « tom ». Police Space Grotesk (OFL).

`tests/test_maj.py` : mises à jour de bout en bout avec un faux GitHub.

Régie : `http://gustavo.local/regie/rouge?cle=…` (aussi `vert`, `eteint`, `pause`, `fin`). La clé est dans la page web, onglet Régie.

Claude et Gemini : `appli/grandes.py` lance les programmes officiels (Claude Code, Antigravity) avec l'abonnement de la personne, dans `/var/lib/gustavo/ia`. Même logique que `renfort.py`, dans babymort/xiii-os : corriger les deux. `tests/test_grandes.py` : essais avec de faux programmes.
