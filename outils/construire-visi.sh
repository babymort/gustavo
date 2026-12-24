#!/bin/sh
# Refabrique appli/web/visi.js à partir de github.com/joshkim456/visi (MIT), sans React ni modification du code d'origine.
# Seul ajout : les images passent par visiImage(), pour mettre l'avatar en pause quand il est caché et ménager le Pi.
set -e
cd "$(dirname "$0")"
C=54a88aa
[ -d visi ] || git clone -q https://github.com/joshkim456/visi visi
git -C visi checkout -q $C
{ printf '/*! visi (%s) https://github.com/joshkim456/visi\n' $C; cat visi/LICENSE; echo '*/'; } > /tmp/licence-visi
npx --yes esbuild@0.25.0 visi-entree.js --bundle --minify --format=iife --global-name=VISI --target=chrome110,safari16,firefox115 \
  --define:requestAnimationFrame=visiImage --define:cancelAnimationFrame=visiAnnuler --legal-comments=none --outfile=/tmp/visi.js
cat /tmp/licence-visi /tmp/visi.js > ../appli/web/visi.js
