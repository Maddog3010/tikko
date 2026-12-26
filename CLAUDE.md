# Tikko weiterentwickeln

- Server: `server.py` (nur Python-Standardbibliothek, SQLite). Oberfläche: `web/` (ohne Framework, ohne Build). Nachrichten über Home Assistant: `nachrichten.py`. Update-Dienst: `aktualisieren.py` (läuft als root im Container).
- Sprache im Code und in der Oberfläche: Deutsch.

## Neue Version veröffentlichen

1. `VERSION` und `NEU` (Stichpunkte für die Familie) in `server.py` anpassen. Die Nummer muss steigen.
2. Prüfen: `python3 tests/regeln.py`, `python3 tests/version3.py`, `python3 tests/nachrichten.py`, `python3 tests/browser.py`, `python3 tests/glas.py`, `bash tests/update.sh` (nur in einer Wegwerf-Umgebung, schreibt nach /opt und /var/lib).
3. `bash packen.sh` baut `tikko-installieren.sh` und `neueste.json`. Beide mit committen.
4. Auf `main` hochladen. **Achtung: `main` ist sofort scharf.** Jedes Tikko mit eingeschalteter Automatik spielt diese Version in der nächsten Nacht ein. Unfertiges gehört auf einen anderen Zweig.

Datenbank: Tabellen nur ergänzen, vorhandene Daten müssen jedes Update überstehen.
