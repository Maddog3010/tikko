#!/usr/bin/env bash
# Tikko @VERSION@ für Proxmox VE: legt einen kleinen Container an und installiert Tikko darin.
# Erneut starten aktualisiert eine vorhandene Installation. Alle Daten bleiben dabei erhalten.
# Aufruf auf dem Proxmox-Server als root:  bash tikko-installieren.sh
set -euo pipefail
VERSION="@VERSION@"; PRUEF="@SHA@"
ID=""; SPEICHER=""; BRUECKE=vmbr0; IP=dhcp; GW=""; RAM=512; PLATTE=8; PLATTE_GEWAEHLT=0; JA=0
rot() { printf '\033[1;31m%s\033[0m\n' "$*"; }
sag() { printf '\033[1m==> %s\033[0m\n' "$*"; }
die() { rot "Abbruch: $*" >&2; exit 1; }
hilfe() { cat <<TXT
Tikko $VERSION installieren oder aktualisieren

  --id N             Nummer des Containers (sonst die nächste freie)
  --speicher NAME    Speicher für den Container (sonst automatisch)
  --bruecke NAME     Netzwerkbrücke (Standard vmbr0)
  --ip ADRESSE/24    feste Adresse statt DHCP, dazu --gateway ADRESSE
  --gateway ADRESSE  Router, zum Beispiel die Adresse der Fritzbox
  --ram MB           Arbeitsspeicher (Standard 512)
  --platte GB        Größe der Platte in GB (Standard 8, ohne Angabe wird gefragt)
  --ja               nicht nachfragen
TXT
}
while [ $# -gt 0 ]; do
  case "$1" in
    --id) ID="${2:?}"; shift 2 ;; --speicher) SPEICHER="${2:?}"; shift 2 ;; --bruecke) BRUECKE="${2:?}"; shift 2 ;;
    --ip) IP="${2:?}"; shift 2 ;; --gateway) GW="${2:?}"; shift 2 ;; --ram) RAM="${2:?}"; shift 2 ;; --platte) PLATTE="${2:?}"; PLATTE_GEWAEHLT=1; shift 2 ;;
    --ja) JA=1; shift ;; -h|--hilfe|--help) hilfe; exit 0 ;; *) hilfe; die "Unbekannte Option: $1" ;;
  esac
done
[ "$(id -u)" -eq 0 ] || die "Bitte als root starten."
command -v pct >/dev/null || die "Dieses Skript gehört auf den Proxmox-Server selbst (pct nicht gefunden)."
for z in "$RAM" "$PLATTE" "${ID:-100}"; do case "$z" in ''|*[!0-9]*) die "Hier wird eine Zahl erwartet: $z" ;; esac; done
[ "$IP" = dhcp ] || { case "$IP" in */*) ;; *) die "Bitte die Adresse mit Netz angeben, zum Beispiel 192.168.2.50/24" ;; esac; [ -n "$GW" ] || die "Zu einer festen Adresse gehört --gateway."; }
frag() { [ "$JA" -eq 1 ] && return 0; [ -t 0 ] || die "Ohne Tastatur bitte mit --ja starten."; read -r -p "$1 [j/N] " a; case "$a" in j|J|ja|Ja) ;; *) die "Nichts geändert." ;; esac; }

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
sed '1,/^__TIKKO_PAKET__$/d' "$0" | base64 -d > "$TMP/tikko.tar.gz" 2>/dev/null || die "Die Datei ist beschädigt. Bitte noch einmal übertragen."
[ "$(sha256sum "$TMP/tikko.tar.gz" | cut -d' ' -f1)" = "$PRUEF" ] || die "Die Datei ist unvollständig. Bitte noch einmal übertragen."

einspielen() {
  pct push "$1" "$TMP/tikko.tar.gz" /root/tikko.tar.gz
  pct exec "$1" -- sh -c 'rm -rf /root/tikko-paket && mkdir /root/tikko-paket && tar -xzf /root/tikko.tar.gz -C /root/tikko-paket && sh /root/tikko-paket/einrichten.sh; r=$?; rm -rf /root/tikko-paket /root/tikko.tar.gz; exit $r'
}
adresse() { pct exec "$1" -- hostname -I 2>/dev/null | tr ' ' '\n' | awk '/^[0-9]+(\.[0-9]+)+$/ && !a {a=$0} END{print a}' || true; }
fertig() {
  local a; a="$(adresse "$1")"
  echo; sag "Fertig! Tikko $VERSION läuft im Container $1."
  if [ -n "$a" ]; then echo "    Im Browser öffnen:  http://$a"; echo "    Tipp: Gib dem Container in der Fritzbox immer dieselbe Adresse."; else echo "    Die Adresse steht in Proxmox unter $1 > Netzwerk."; fi
}

# Gibt es Tikko hier schon?
DA=""
for k in $(pct list 2>/dev/null | awk 'NR>1{print $1}'); do
  if pct config "$k" 2>/dev/null | grep -E '^tags:.*[ ;,]tikko([ ;,]|$)' >/dev/null; then DA="$k"; break; fi
done
if [ -n "$DA" ]; then
  frag "Tikko läuft schon im Container $DA. Auf $VERSION aktualisieren?"
  [ "$(pct status "$DA" | awk '{print $2}')" = running ] || { sag "Starte Container $DA"; pct start "$DA"; sleep 5; }
  sag "Aktualisiere Tikko"
  einspielen "$DA" || die "Das Update hat nicht geklappt. Die Daten sind unverändert, die vorige Version wurde wiederhergestellt."
  fertig "$DA"; exit 0
fi

[ -n "$ID" ] || ID="$(pvesh get /cluster/nextid | tr -dc 0-9)"
! pct status "$ID" >/dev/null 2>&1 || die "Container $ID gibt es schon."
waehle() { # Inhaltstyp, bevorzugte Namen ...
  local typ="$1" liste n; shift
  liste="$(pvesm status -content "$typ" 2>/dev/null | awk 'NR>1 && $3=="active"{print $1}')"
  for n in "$@"; do if grep -qx -- "$n" <<<"$liste"; then echo "$n"; return; fi; done
  head -n1 <<<"$liste"
}
[ -n "$SPEICHER" ] || SPEICHER="$(waehle rootdir local-lvm local-zfs)"
[ -n "$SPEICHER" ] || die "Kein Speicher für Container gefunden. Bitte mit --speicher angeben."
VORLAGEN="$(waehle vztmpl local)"
[ -n "$VORLAGEN" ] || die "Kein Speicher für Container-Vorlagen gefunden (Inhaltstyp 'Container template')."

# Ohne --platte fragt der Installer nach der Größe (nur an der Tastatur, Eingabetaste nimmt den Vorschlag).
if [ "$PLATTE_GEWAEHLT" -eq 0 ] && [ "$JA" -eq 0 ] && [ -t 0 ]; then
  read -r -p "Wie viel Speicher soll Tikko bekommen (in GB, mindestens 2)? [$PLATTE] " a
  [ -z "$a" ] || PLATTE="$a"
  case "$PLATTE" in ''|*[!0-9]*) die "Hier wird eine ganze Zahl erwartet: $PLATTE" ;; esac
fi
[ "$PLATTE" -ge 2 ] || die "Mindestens 2 GB, empfohlen sind 8."

cat <<TXT

Tikko $VERSION wird als neuer Container angelegt:
    Nummer $ID, Name tikko, 1 Kern, $RAM MB RAM, $PLATTE GB auf $SPEICHER
    Netzwerk $BRUECKE, Adresse $IP
TXT
frag "Loslegen?"

sag "Suche Debian-Vorlage"
pveam update >/dev/null 2>&1 || true
VORLAGE=""
for d in 13 12; do
  VORLAGE="$(pveam available --section system 2>/dev/null | awk '{print $2}' | grep -E "^debian-$d-standard_.*_amd64\." | sort -V | tail -n1 || true)"
  # Debian 13 braucht ein aktuelles Proxmox; ältere nehmen Debian 12.
  if [ "$d" = 13 ] && [ "$(pveversion 2>/dev/null | sed -n 's|^pve-manager/\([0-9]*\).*|\1|p')" -lt 9 ] 2>/dev/null; then VORLAGE=""; fi
  [ -z "$VORLAGE" ] || break
done
[ -n "$VORLAGE" ] || VORLAGE="$(pveam list "$VORLAGEN" 2>/dev/null | awk 'NR>1{print $1}' | sed 's|.*/||' | grep -E '^debian-1[23]-standard' | sort -V | head -n1 || true)"
[ -n "$VORLAGE" ] || die "Keine Debian-Vorlage gefunden. Hat der Server Internet?"
if ! pveam list "$VORLAGEN" 2>/dev/null | grep -F "/$VORLAGE" >/dev/null; then
  sag "Lade $VORLAGE"
  pveam download "$VORLAGEN" "$VORLAGE" || die "Die Vorlage ließ sich nicht laden."
fi

NETZ="name=eth0,bridge=$BRUECKE,ip=$IP"; [ "$IP" = dhcp ] || NETZ="$NETZ,gw=$GW"
sag "Lege Container $ID an"
pct create "$ID" "$VORLAGEN:vztmpl/$VORLAGE" --hostname tikko --unprivileged 1 --features nesting=1 --cores 1 --memory "$RAM" --swap 256 \
  --rootfs "$SPEICHER:$PLATTE" --net0 "$NETZ" --onboot 1 --timezone host --tags tikko --description "Tikko, das Ticketsystem für die Familie" \
  || die "Der Container ließ sich nicht anlegen."
pct start "$ID" || die "Container $ID startet nicht. Löschen mit: pct destroy $ID"
sag "Warte auf das Netzwerk"
for _ in $(seq 1 30); do [ -z "$(adresse "$ID")" ] || break; sleep 1; done
sag "Installiere Tikko"
einspielen "$ID" || die "Die Installation im Container $ID hat nicht geklappt. Noch einmal versuchen: Skript erneut starten. Aufräumen: pct stop $ID; pct destroy $ID"
fertig "$ID"
exit 0
__TIKKO_PAKET__
