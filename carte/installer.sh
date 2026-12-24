#!/bin/bash
# Gustav0 : installation au premier démarrage. Relançable : chaque étape finie est notée et n'est pas refaite.
set -euo pipefail
SRC=/boot/firmware/gustavo
ETAT=/var/lib/gustavo-installation
VOIX=https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR/tom/medium/fr_FR-tom-medium.onnx
OREILLE=https://alphacephei.com/vosk/models/vosk-model-small-fr-0.22.zip
export DEBIAN_FRONTEND=noninteractive
mkdir -p "$ETAT"

dire() { echo "$*"; { printf '\033c\n\n   Gustav0 s'\''installe\n\n   %s\n\n   Ne débranche pas le boîtier. Il redémarrera tout seul.\n' "$*" > /dev/tty1; } 2>/dev/null || true; }
trap '[ $? = 0 ] || dire "Un souci à cette étape. Nouvel essai dans 30 secondes. Vérifie Internet si ça dure."' EXIT
etape() { # etape nom "texte" fonction
  [ -e "$ETAT/$1" ] && return 0
  dire "$2"; "$3"; touch "$ETAT/$1"
}

internet() {
  # Sans pile, l'heure du Pi est fausse au départ et les sites sécurisés refusent : ce test attend donc aussi l'heure.
  for _ in $(seq 60); do curl -fsI -m 10 https://pypi.org/simple/pip/ >/dev/null 2>&1 && return 0; sleep 5; done
  dire "Pas d'Internet. Vérifie le nom et le mot de passe du Wi-Fi, ou branche un câble réseau."; sleep 15; return 1
}
paquets() {
  apt-get -o DPkg::Lock::Timeout=600 update
  apt-get -o DPkg::Lock::Timeout=600 install -y --no-install-recommends \
    cage chromium alsa-utils avahi-daemon docker.io python3-venv curl unzip ca-certificates fonts-dejavu-core
}
voix() {
  python3 -m venv /opt/gustavo/py
  /opt/gustavo/py/bin/pip install --no-cache-dir -r "$SRC/exigences.txt"
  mkdir -p /var/lib/gustavo-maj; printf %s "$(sha256sum < "$SRC/exigences.txt" | cut -d" " -f1)" > /var/lib/gustavo-maj/exigences
  mkdir -p /opt/gustavo/modeles; cd /opt/gustavo/modeles
  curl -fL --retry 5 -o voix.onnx.part "$VOIX"; curl -fL --retry 5 -o voix.onnx.json "$VOIX.json"; mv voix.onnx.part voix.onnx
  curl -fL --retry 5 -o oreille.zip "$OREILLE"; rm -rf oreille vosk-model-small-fr-0.22; unzip -q oreille.zip
  mv vosk-model-small-fr-0.22 oreille; rm oreille.zip
}
appli() {
  id gustavo-voix >/dev/null 2>&1 || useradd -r -M -s /usr/sbin/nologin -G audio gustavo-voix
  id gustavo-ecran >/dev/null 2>&1 || useradd -r -m -d /var/lib/gustavo-ecran -s /bin/bash -G video,render,input gustavo-ecran
  local V=/opt/gustavo/versions/carte
  rm -rf "$V"; mkdir -p "$V"; cp -R "$SRC/appli" "$SRC/carte" "$SRC/exigences.txt" "$SRC/VERSION" "$V/"
  ln -sfn "$V" /opt/gustavo/actuelle
  chown -R root:root /opt/gustavo/versions; chmod -R u=rwX,go=rX /opt/gustavo
  install -d -m 700 -o gustavo-voix -g gustavo-voix /var/lib/gustavo /var/lib/gustavo/demandes
  [ -e /var/lib/gustavo/config.json ] || install -m 600 -o gustavo-voix -g gustavo-voix "$SRC/acces.json" /var/lib/gustavo/config.json
  install -m 644 "$SRC"/carte/services/gustavo* /etc/systemd/system/
  printf 'auth required pam_unix.so nullok\naccount required pam_unix.so\nsession required pam_unix.so\nsession required pam_systemd.so class=user type=wayland\n' > /etc/pam.d/gustavo-ecran
  # Dès que le réseau revient, Gustav0 cherche sa mise à jour.
  mkdir -p /etc/NetworkManager/dispatcher.d
  printf '#!/bin/sh\n[ "$2" = up ] && [ "$1" != lo ] && systemctl start --no-block gustavo-maj.service\nexit 0\n' > /etc/NetworkManager/dispatcher.d/50-gustavo
  chmod 755 /etc/NetworkManager/dispatcher.d/50-gustavo
}
maison() {
  systemctl enable --now docker
  docker rm -f maison >/dev/null 2>&1 || true
  # privileged et /run/dbus : demandés par Home Assistant pour les clés Zigbee et le Bluetooth.
  docker run -d --name maison --restart unless-stopped --privileged --network host -e TZ=Europe/Paris \
    -v /srv/maison:/config -v /run/dbus:/run/dbus:ro --log-opt max-size=5m --log-opt max-file=2 \
    ghcr.io/home-assistant/home-assistant:stable
}
fin() {
  systemctl daemon-reload
  systemctl enable avahi-daemon gustavo.service gustavo-ecran.service gustavo-maj.timer gustavo-demandes.path
  rm -f "$SRC/acces.json"
  systemctl disable getty@tty1.service gustavo-installation.service
}

etape 1 "Étape 1 sur 5 : connexion à Internet" internet
etape 2 "Étape 2 sur 5 : écran et son" paquets
etape 3 "Étape 3 sur 5 : voix et écoute" voix
etape 4 "Étape 4 sur 5 : Gustav0" appli
etape 5 "Étape 5 sur 5 : domotique (la plus longue)" maison
etape 6 "C'est prêt" fin
systemctl --no-block reboot
