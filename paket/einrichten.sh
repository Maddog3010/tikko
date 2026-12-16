#!/bin/sh
# Läuft IM Container: richtet Tikko ein oder aktualisiert es. Daten in /var/lib/tikko bleiben immer erhalten.
set -eu
QUELLE="$(cd "$(dirname "$0")" && pwd)"
ZIEL=/opt/tikko
DATEN=/var/lib/tikko
sag() { printf '    %s\n' "$*"; }
if ! command -v python3 >/dev/null 2>&1 || [ ! -s /etc/ssl/certs/ca-certificates.crt ]; then
  sag "Installiere Python und Zertifikate ..."
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y -qq --no-install-recommends python3 tzdata ca-certificates >/dev/null
fi
id tikko >/dev/null 2>&1 || useradd --system --home-dir "$DATEN" --shell /usr/sbin/nologin tikko
mkdir -p "$ZIEL" "$DATEN"
chown tikko:tikko "$DATEN"; chmod 700 "$DATEN"
# Im Datenordner nie als root arbeiten: Er gehört dem eingeschränkten Benutzer.
als_tikko() { runuser -u tikko -- sh -c "cd '$DATEN' && $1"; }
gesund() {
  i=0
  while [ "$i" -lt 25 ]; do
    if python3 -c 'import urllib.request as u; u.urlopen("http://127.0.0.1/api/gesund", timeout=2).read()' >/dev/null 2>&1; then return 0; fi
    i=$((i + 1)); sleep 1
  done
  return 1
}
if [ -f "$DATEN/tikko.db" ]; then
  sag "Sichere die Daten vor dem Update ..."
  systemctl stop tikko 2>/dev/null || true
  als_tikko 'rm -rf vor-update; mkdir vor-update; cp -p tikko.db* vor-update/'
fi
rm -rf "$ZIEL/neu"; mkdir "$ZIEL/neu"
cp -R "$QUELLE/server.py" "$QUELLE/nachrichten.py" "$QUELLE/aktualisieren.py" "$QUELLE/web" "$QUELLE/LIZENZEN.txt" "$ZIEL/neu/"
chown -R root:root "$ZIEL/neu"; chmod -R u=rwX,go=rX "$ZIEL" 
rm -rf "$ZIEL/alt"
if [ -d "$ZIEL/app" ]; then mv "$ZIEL/app" "$ZIEL/alt"; fi
mv "$ZIEL/neu" "$ZIEL/app"
cat > /etc/systemd/system/tikko.service <<'UNIT'
[Unit]
Description=Tikko, das Ticketsystem für die Familie
After=network.target

[Service]
User=tikko
Environment=TIKKO_DATEN=/var/lib/tikko TIKKO_PORT=80 PYTHONDONTWRITEBYTECODE=1
ExecStart=/usr/bin/python3 /opt/tikko/app/server.py
AmbientCapabilities=CAP_NET_BIND_SERVICE
NoNewPrivileges=true
RuntimeDirectory=tikko
RuntimeDirectoryMode=0750
RuntimeDirectoryPreserve=yes
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
UNIT
# Updates: jede Nacht oder auf Wunsch der Oberfläche. Der Dienst läuft als root.
cat > /etc/systemd/system/tikko-update.service <<'UNIT'
[Unit]
Description=Tikko-Update suchen und einspielen
StartLimitIntervalSec=0
Wants=network-online.target
After=network-online.target

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 -B /opt/tikko/app/aktualisieren.py
TimeoutStartSec=20min
UNIT
cat > /etc/systemd/system/tikko-update.path <<'UNIT'
[Unit]
Description=Tikko-Update auf Wunsch der Oberfläche

[Path]
PathExistsGlob=/run/tikko/update-*

[Install]
WantedBy=multi-user.target
UNIT
cat > /etc/systemd/system/tikko-update.timer <<'UNIT'
[Unit]
Description=Jede Nacht nach einer neuen Tikko-Version suchen

[Timer]
OnCalendar=*-*-* 03:15:00
RandomizedDelaySec=90min
Persistent=true

[Install]
WantedBy=timers.target
UNIT
mkdir -p /var/lib/tikko-update; chmod 755 /var/lib/tikko-update
[ -f /var/lib/tikko-update/status.json ] || { echo '{"auto": true}' > /var/lib/tikko-update/status.json; chmod 644 /var/lib/tikko-update/status.json; }
systemctl daemon-reload
systemctl enable --now tikko-update.path tikko-update.timer >/dev/null 2>&1 || sag "Hinweis: Die automatische Update-Suche ließ sich nicht starten."
systemctl enable tikko >/dev/null 2>&1
systemctl restart tikko
if gesund; then sag "Tikko läuft."; exit 0; fi
sag "Tikko startet nicht. Letzte Meldungen:"
journalctl -u tikko -n 20 --no-pager 2>/dev/null || true
if [ -d "$ZIEL/alt" ]; then
  sag "Ich stelle die vorige Version wieder her."
  systemctl stop tikko || true
  rm -rf "$ZIEL/app"; mv "$ZIEL/alt" "$ZIEL/app"
  if [ -f "$DATEN/vor-update/tikko.db" ]; then als_tikko 'rm -f tikko.db*; cp -p vor-update/* .'; fi
  systemctl start tikko
fi
exit 1
