#!/usr/bin/env bash
# Baut eine Version: tikko-installieren.sh (darin steckt alles) und neueste.json (danach sucht die Update-Funktion).
# Beide gehören mit in denselben Commit. Was auf main liegt, spielen alle Tikkos in der nächsten Nacht ein.
set -euo pipefail; cd "$(dirname "$0")"
V="$(sed -n 's/^VERSION = "\(.*\)"/\1/p' server.py)"; T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
mkdir "$T/p"; cp -R server.py nachrichten.py aktualisieren.py web LIZENZEN.txt paket/einrichten.sh "$T/p/"; rm -rf "$T/p/__pycache__"
tar --sort=name --owner=0 --group=0 --mtime='2026-12-16' -C "$T/p" -czf "$T/t.tgz" .
S="$(sha256sum "$T/t.tgz" | cut -d' ' -f1)"; 
{ sed "s/@VERSION@/$V/g; s/@SHA@/$S/" paket/kopf.sh; base64 -w 120 "$T/t.tgz"; } > tikko-installieren.sh
python3 - "$V" <<'PY'
import ast, hashlib, json, sys
b = open("tikko-installieren.sh", "rb").read()
neu = next(ast.literal_eval(n.value) for n in ast.parse(open("server.py", encoding="utf-8").read()).body if isinstance(n, ast.Assign) and n.targets[0].id == "NEU")
json.dump({"produkt": "tikko", "format": 1, "version": sys.argv[1], "groesse": len(b), "sha256": hashlib.sha256(b).hexdigest(), "neu": neu}, open("neueste.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
PY
echo "Tikko $V gebaut"
