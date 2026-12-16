#!/usr/bin/env python3
"""Tikko-Updates. Läuft als root im Container, gestartet von systemd: jede Nacht oder wenn die Oberfläche es wünscht.

Die Oberfläche selbst hat keine root-Rechte. Sie legt nur leere Dateien mit festem Namen nach /run/tikko,
deren Inhalt hier nie gelesen wird. Eingespielt wird, was auf dem Zweig main von github.com/Maddog3010/tikko liegt
und neuer als die laufende Version ist. Geschützt ist das durch HTTPS und das GitHub-Konto, dazu kommt eine Prüfsumme
gegen unvollständige Downloads."""
import base64, hashlib, io, json, os, re, subprocess, sys, tarfile, tempfile, time, urllib.error, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
TEST = os.environ.get("TIKKO_TEST") == "1"
QUELLE = (os.environ.get("TIKKO_QUELLE") if TEST else None) or "https://raw.githubusercontent.com/Maddog3010/tikko/main/"
ABLAGE = os.environ.get("TIKKO_UPDATE", "/var/lib/tikko-update")
LAUF = os.environ.get("TIKKO_LAUF", "/run/tikko")
STATUS = os.path.join(ABLAGE, "status.json")
MARKE = b"\n__TIKKO_PAKET__\n"
HOECHST = 60 * 1024 * 1024


class Abbruch(Exception):
    pass


class StartetNicht(Abbruch):
    pass


def lies():
    try:
        with open(STATUS, encoding="utf-8") as f:
            return {"auto": True, **json.load(f)}
    except (OSError, ValueError):
        return {"auto": True}


def schreib(s):
    os.makedirs(ABLAGE, mode=0o755, exist_ok=True)
    tmp = STATUS + ".neu"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False)
    os.chmod(tmp, 0o644)
    os.replace(tmp, STATUS)


def installiert():
    with open(os.path.join(HIER, "server.py"), encoding="utf-8") as f:
        return re.search(r'^VERSION = "(\d+\.\d+\.\d+)"', f.read(), re.M).group(1)


def nummer(v):
    return tuple(int(x) for x in v.split("."))


class NurHttps(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://") and not TEST:
            raise Abbruch("GitHub leitet auf eine unsichere Adresse um.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def hole(name, hoechst):
    try:
        req = urllib.request.Request(QUELLE + name, headers={"User-Agent": "Tikko"})
        with urllib.request.build_opener(NurHttps).open(req, timeout=60) as r:
            b = r.read(hoechst + 1)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise Abbruch("Auf GitHub liegt noch keine Version von Tikko.") from None
        raise Abbruch(f"GitHub meldet Fehler {e.code}.") from None
    except (OSError, ValueError):
        raise Abbruch("GitHub ist nicht erreichbar.") from None
    if len(b) > hoechst:
        raise Abbruch("Die Datei auf GitHub ist zu groß.")
    return b


def beschreibung():
    roh = hole("neueste.json", 100_000)
    try:
        d = json.loads(roh)
        ok = (d["produkt"] == "tikko" and d["format"] == 1 and re.fullmatch(r"\d{1,4}\.\d{1,4}\.\d{1,4}", d["version"]) and type(d["groesse"]) is int
              and 0 < d["groesse"] <= HOECHST and re.fullmatch(r"[0-9a-f]{64}", d["sha256"]) and isinstance(d["neu"], list))
    except (ValueError, KeyError, TypeError):
        ok = False
    if not ok:
        raise Abbruch("Die Beschreibung des Updates ist fehlerhaft.")
    return d


def einspielen(d):
    b = hole("tikko-installieren.sh", HOECHST)
    if len(b) != d["groesse"] or hashlib.sha256(b).hexdigest() != d["sha256"]:
        raise Abbruch("Das Update ist noch nicht vollständig auf GitHub angekommen. Bitte in zehn Minuten noch einmal versuchen.")
    try:
        paket = base64.b64decode(b.split(MARKE, 1)[1])
        with tempfile.TemporaryDirectory(prefix="tikko-update-") as t:
            with tarfile.open(fileobj=io.BytesIO(paket), mode="r:gz") as z:
                z.extractall(t, filter="data")
            r = subprocess.run(["sh", os.path.join(t, "einrichten.sh")], timeout=600)
    except (IndexError, ValueError, tarfile.TarError):
        raise Abbruch("Das Update ist beschädigt. Es wurde nichts eingespielt.") from None
    except subprocess.TimeoutExpired:
        raise Abbruch("Das Update hat zu lange gedauert.") from None
    if r.returncode:
        raise StartetNicht(f"Version {d['version']} startet nicht. Tikko läuft mit der alten Version weiter.")


def main():
    wunsch = set()
    for w in ("suchen", "einspielen", "auto-an", "auto-aus"):
        try:
            os.unlink(os.path.join(LAUF, "update-" + w))
            wunsch.add(w)
        except OSError:
            pass
    s = lies()
    if wunsch & {"auto-an", "auto-aus"}:
        s["auto"] = "auto-aus" not in wunsch
        schreib(s)
        if not wunsch & {"suchen", "einspielen"}:
            return 0
    nacht = not wunsch
    alt = installiert()
    s.update(zustand="sucht", meldung="")
    schreib(s)
    try:
        d = beschreibung()
        s.update(geprueft=int(time.time()), neu=None)
        if nummer(d["version"]) <= nummer(alt):
            s["zustand"] = "aktuell"
        else:
            s.update(zustand="neu", neu={"version": d["version"], "punkte": [str(x)[:200] for x in d["neu"][:12]]})
            # Eine Version, die schon einmal nicht lief, versucht die Automatik nicht jede Nacht wieder.
            if "einspielen" in wunsch or (nacht and s["auto"] and s.get("gescheitert") != d["version"]):
                s["zustand"] = "laeuft"
                schreib(s)
                try:
                    einspielen(d)
                except StartetNicht:
                    s["gescheitert"] = d["version"]
                    raise
                s.update(zustand="aktuell", neu=None, gescheitert=None, zuletzt={"version": d["version"], "zeit": int(time.time())})
    except Abbruch as e:
        s.update(zustand="fehler", meldung=str(e))
        print(e, file=sys.stderr)
    except Exception as e:
        s.update(zustand="fehler", meldung="Das Update hat nicht geklappt.")
        print(type(e).__name__, e, file=sys.stderr)
    schreib(s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
