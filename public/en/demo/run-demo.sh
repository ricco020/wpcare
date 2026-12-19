#!/usr/bin/env bash
# Wpcare demo reproductible : WordPress local jetable (WordPress Playground, SQLite), aucune donnee client.
set -u
D=$(cd "$(dirname "$0")" && pwd); MU="$D/mu"; PORT=${PORT:-9488}; URL=http://127.0.0.1:$PORT/
mkdir -p "$MU"
cat > "$MU/zz-demo-anomaly.php" <<'PHP'
<?php
/* WPCARE DEMO ONLY: anomalie benigne simulee, aucune charge utile. */
add_action('wp_footer', function () {
  echo '<div style="display:none"><a href="https://example.invalid/demo-spam">cheap demo links</a></div><!-- WPCARE-DEMO-INJECTION -->';
});
PHP
npx @wp-playground/cli server --port=$PORT --mount "$MU:/wordpress/wp-content/mu-plugins" >"$D/server.log" 2>&1 &
SP=$!; trap 'kill $SP 2>/dev/null' EXIT
for i in $(seq 1 90); do curl -s -o /dev/null "$URL" && break; sleep 2; done
for i in $(seq 1 120); do [ "$(curl -sL -o /dev/null -w "%{http_code}" "$URL")" = 200 ] && break; sleep 3; done
check() { # etiquette
  local h; h=$(curl -sL "$URL" -o "$D/page-$1.html" -w '%{http_code} %{time_total}s'); 
  echo "[$1] accueil HTTP/temps: $h"
  echo "[$1] marqueur injection: $(grep -c 'WPCARE-DEMO-INJECTION' "$D/page-$1.html")"
  echo "[$1] liens externes caches (display:none + href): $(grep -o 'display:none"><a href="[^"]*"' "$D/page-$1.html" | wc -l)"
  echo "[$1] fichiers inattendus dans mu-plugins: $(ls "$MU" | wc -l) -> $(ls "$MU" | tr '\n' ' ')"
  echo "[$1] motifs dangereux (eval|base64_decode|gzinflate) dans mu-plugins: $(grep -rEl 'eval\(|base64_decode|gzinflate' "$MU" 2>/dev/null | wc -l)"
  echo "[$1] REST /wp-json/ HTTP: $(curl -s -o /dev/null -w '%{http_code}' "${URL}wp-json/")"
}
echo "== DIAGNOSTIC (avant)"; check avant
echo "== CORRECTION: suppression du fichier zz-demo-anomaly.php (copie gardee dans quarantaine/)"
mkdir -p "$D/quarantaine"; mv "$MU/zz-demo-anomaly.php" "$D/quarantaine/"
echo "== CONTROLES (apres)"; check apres
