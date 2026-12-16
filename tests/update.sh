#!/bin/bash
# Spielt Updates durch: gutes, kaputtes, beschädigtes, altes, abgeschaltetes.
set -eu; H="$(cd "$(dirname "$0")/.." && pwd)"; W=/tmp/upd; rm -rf $W /opt/tikko /var/lib/tikko /var/lib/tikko-update; mkdir -p $W/www /run/tikko
export PATH=$H/tests/attrappe:$PATH; mkdir -p /tmp/pve; export TIKKO_TEST=1 TIKKO_QUELLE=http://127.0.0.1:8190/
baue() { rm -rf $W/q; cp -r $H $W/q; sed -i "s/^VERSION = .*/VERSION = \"$1\"/" $W/q/server.py; sed -i 's/-lt 25/-lt 4/' $W/q/paket/einrichten.sh; [ -z "${2:-}" ] || sed -i "s/^def main():/def main():\n    raise SystemExit(3)/" $W/q/server.py; bash $W/q/packen.sh >/dev/null; }
lege() { baue "$@"; cp $W/q/tikko-installieren.sh $W/q/neueste.json $W/www/; }
akt() { python3 -B /opt/tikko/app/aktualisieren.py 2>&1 || true; }
wunsch() { runuser -u tikko -- touch /run/tikko/update-$1; akt; }
st() { python3 -c "import json;s=json.load(open('/var/lib/tikko-update/status.json'));print(s.get('zustand'),s.get('auto'),(s.get('neu') or {}).get('version'),s.get('meldung') or '-')"; }
ver() { curl -s --retry 8 --retry-connrefused --retry-delay 1 --noproxy '*' http://127.0.0.1/api/gesund; echo; }
zeig() { echo "## $1"; st; ver; }
(cd $W/www && exec python3 -m http.server 8190 --bind 127.0.0.1 >/dev/null 2>&1) & S=$!; trap 'kill $S; systemctl stop' EXIT; sleep 1
baue 1.1.0; mkdir $W/p; sed '1,/^__TIKKO_PAKET__$/d' $W/q/tikko-installieren.sh | base64 -d | tar -xz -C $W/p; sh $W/p/einrichten.sh; chown tikko:tikko /run/tikko
curl -s --noproxy '*' -H 'X-Tikko: 1' -d '{"leute":[{"name":"Bleibt","rolle":"eltern","bild":"1f468","farbe":"#112233","pin":"1234"}]}' http://127.0.0.1/api/einrichten; echo
akt; zeig "noch keine Veröffentlichung"
lege 1.1.0; akt; zeig "gleiche Version"
lege 1.1.1; wunsch suchen; zeig "nur suchen: gefunden, nicht eingespielt"
wunsch auto-aus; akt; zeig "Automatik aus: Nacht spielt nicht ein"
wunsch auto-an; akt; zeig "Automatik an: Nacht spielt 1.1.1 ein"
lege 1.1.2; echo x >> $W/www/tikko-installieren.sh; akt; zeig "Datei verändert"
lege 1.1.2 kaputt; akt; zeig "Version startet nicht: zurück auf 1.1.1"
akt; zeig "Automatik versucht sie nicht noch einmal"
lege 1.0.9; akt; zeig "ältere Version"
lege 1.2.0; wunsch einspielen; zeig "von Hand eingespielt"
curl -s --noproxy '*' http://127.0.0.1/api/zustand | grep -o Bleibt; ls /run/tikko
