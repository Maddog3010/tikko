"""Nachrichten über Home Assistant: verschicken, in Ruhezeiten aufheben, Knöpfe in Nachrichten auswerten.

Tikko ruft die notify-Dienste von Home Assistant auf und hört im Ereignisstrom mit, welcher Knopf gedrückt wurde.
In Home Assistant ist dafür keine Automation nötig, nur ein Zugangsschlüssel."""
import hashlib, hmac, json, re, secrets, ssl, sys, threading, time, urllib.error, urllib.request
from datetime import datetime


class HaFehler(Exception):
    pass


def ruf(ha, pfad, daten=None, zeit=15, strom=False):
    if not ha or not ha.get("url") or not ha.get("token"):
        raise HaFehler("Home Assistant ist noch nicht verbunden.")
    req = urllib.request.Request(ha["url"] + pfad, data=None if daten is None else json.dumps(daten).encode(),
                                 headers={"Authorization": "Bearer " + ha["token"], "Content-Type": "application/json"})
    try:
        r = OEFFNER.open(req, timeout=zeit)
        if strom:
            return r
        with r:
            b = r.read(8_000_000)
        return json.loads(b) if b else None
    except urllib.error.HTTPError as e:
        e.close()
        raise HaFehler({401: "Home Assistant lehnt den Zugangsschlüssel ab.", 403: "Home Assistant sperrt Tikko. Bitte dort unter http: ip_ban prüfen.",
                        404: "Unter dieser Adresse antwortet kein Home Assistant.", 400: "Home Assistant kennt diesen Empfänger nicht mehr."}.get(e.code, f"Home Assistant meldet Fehler {e.code}.")) from None
    except urllib.error.URLError as e:
        if isinstance(e.reason, ssl.SSLError):
            raise HaFehler("Das Zertifikat von Home Assistant ist ungültig. Im Heimnetz geht auch die Adresse mit http://.") from None
        raise HaFehler("Home Assistant ist nicht erreichbar. Stimmt die Adresse?") from None
    except (OSError, ValueError):
        raise HaFehler("Home Assistant antwortet nicht wie erwartet.") from None


class KeineUmleitung(urllib.request.HTTPRedirectHandler):
    """Der Zugangsschlüssel soll nie an eine andere Adresse gehen."""
    def redirect_request(self, *a):
        return None


OEFFNER = urllib.request.build_opener(KeineUmleitung, urllib.request.ProxyHandler({}))


def dienste(ha):
    l = ruf(ha, "/api/services")
    n = next((d.get("services", {}) for d in l if isinstance(d, dict) and d.get("domain") == "notify"), {}) if isinstance(l, list) else {}
    return sorted((x for x in n if x not in ("send_message", "persistent_notification") and re.fullmatch(r"[a-z0-9_]{1,120}", x)), key=lambda x: (not x.startswith("mobile_app_"), x))


def minuten(s):
    return int(s[:2]) * 60 + int(s[3:])


def ruht(von, bis, jetzt=None):
    if not von or not bis or von == bis:
        return False
    j = jetzt if jetzt is not None else datetime.now().hour * 60 + datetime.now().minute
    a, b = minuten(von), minuten(bis)
    return a <= j < b if a < b else j >= a or j < b


class Post:
    """Arbeitet den Postausgang ab und hört auf die Knöpfe."""
    def __init__(self, app, sperre, tx, fehlerklasse):
        self.a, self.sperre, self.tx, self.Fehler = app, sperre, tx, fehlerklasse
        self.wach, self.stand, self.nr, self.gen = threading.Event(), {"ok": None, "text": "", "strom": None}, 0, 0

    def start(self):
        for f in (self.senden, self.hoeren):
            threading.Thread(target=f, daemon=True).start()

    def neu_verbinden(self):
        self.gen += 1
        self.merke(strom=None)
        self.wach.set()

    def merke(self, **k):
        if any(self.stand.get(x) != v for x, v in k.items()):
            self.stand.update(k)
            self.nr += 1

    # --- Knöpfe ---
    def schluessel(self):
        s = self.a.einst("knopf")
        if not s:
            s = secrets.token_hex(32)
            self.a.setze("knopf", s)
        return s

    def siegel(self, tun, nr, pid):
        return hmac.new(self.schluessel().encode(), f"{tun}|{nr}|{pid}".encode(), hashlib.sha256).hexdigest()[:20]

    def knopf(self, tun, nr, pid, titel):
        return {"action": f"TIKKO_{tun}_{nr}_{pid}_{self.siegel(tun, nr, pid)}", "title": titel}

    def gedrueckt(self, aktion):
        m = re.fullmatch(r"TIKKO_(nehmen|passt|erlauben|ablehnen|zusagen|absagen)_(\d{1,12})_(\d{1,9})_([0-9a-f]{20})", aktion if isinstance(aktion, str) else "")
        if not m:
            return
        tun, nr, pid = m[1], int(m[2]), int(m[3])

        def tat():
            if not hmac.compare_digest(self.siegel(tun, nr, pid), m[4]):
                return
            p = self.a.eins("SELECT * FROM person WHERE id=? AND aktiv=1", pid)
            if p and tun in ("erlauben", "ablehnen"):
                self.a.entscheiden(p, {"id": nr, "ok": tun == "erlauben"})
            elif p and tun in ("zusagen", "absagen"):
                self.a.antworten(p, {"id": nr, "ok": tun == "zusagen"})
            elif p:
                self.a.handeln(p, {"id": nr, "tun": tun})
        try:
            self.tx(tat)
        except self.Fehler as e:
            self.tx(lambda: self.a.melde(pid, "Das ging nicht mehr", str(e)))
        self.wach.set()

    def hoeren(self):
        pause = 5
        while True:
            gen = self.gen
            with self.sperre:
                ha = self.a.einst("ha")
            if not ha:
                time.sleep(5)
                continue
            try:
                with ruf(ha, "/api/stream?restrict=mobile_app_notification_action", zeit=120, strom=True) as r:
                    self.merke(strom=True)
                    pause = 5
                    for z in r:
                        if gen != self.gen:
                            break
                        if z.startswith(b"data: {"):
                            try:
                                d = json.loads(z[6:])
                                if d.get("event_type") == "mobile_app_notification_action":
                                    self.gedrueckt((d.get("data") or {}).get("action"))
                            except (ValueError, AttributeError):
                                pass
            except (HaFehler, OSError):
                if gen == self.gen:
                    self.merke(strom=False)
            except Exception as e:
                print("Ereignisse:", type(e).__name__, e, file=sys.stderr, flush=True)
            for _ in range(pause):
                if gen != self.gen:
                    break
                time.sleep(1)
            pause = min(300, pause * 2) if gen == self.gen else 5

    # --- Postausgang ---
    def schick(self, ha, dienst, titel, text, ticket=None, knoepfe=(), dringend=False):
        d = {"title": titel, "message": text}
        if dienst.startswith("mobile_app_"):
            ziel = (ha.get("adresse") or "") + (f"/?t={ticket}" if ticket else "/")
            d["data"] = {"group": "tikko", "channel": "Tikko dringend" if dringend else "Tikko"}
            if ha.get("adresse"):
                d["data"].update(url=ziel, clickAction=ziel)
            if ticket:
                d["data"]["tag"] = f"tikko-{ticket}"
            if knoepfe:
                d["data"]["actions"] = list(knoepfe)
            if dringend:
                d["data"].update(ttl=0, priority="high", push={"interruption-level": "time-sensitive"})
        ruf(ha, "/api/services/notify/" + dienst, d)

    def runde(self):
        """Eine Runde Postausgang. Das Netz wird nie unter der Datenbank-Sperre benutzt."""
        n = int(time.time())
        with self.sperre:
            ha = self.a.einst("ha")
            if not ha:
                return
            self.tx(self.a.morgenpost, False) if self.a.morgen_faellig() else None
            auftraege = []
            for p in self.a.alle("SELECT * FROM person WHERE aktiv=1 AND dienst!=''"):
                l = self.a.alle("SELECT * FROM nachricht WHERE person=? AND naechst<=? ORDER BY id", p["id"], n)
                if ruht(p["ruhe_von"], p["ruhe_bis"]):
                    sofort = [x for x in l if x["dringend"] and p["rolle"] == "eltern"]
                    halten = [x["id"] for x in l if x not in sofort and not x["gehalten"]]
                    for i in halten:
                        self.a.db.execute("UPDATE nachricht SET gehalten=1 WHERE id=?", (i,))
                    l = sofort
                g = [x for x in l if x["gehalten"]]
                if len(g) > 1:
                    z = [f"• {x['titel']}: {x['text']}" if x["art"] != "morgen" else x["text"] for x in g]
                    auftraege.append((p, [x["id"] for x in g], f"Guten Morgen, {p['name']}", "\n".join(z[:8] + ([f"und {len(z) - 8} weitere"] if len(z) > 8 else [])), None, [], False))
                    l = [x for x in l if not x["gehalten"]]
                auftraege += [(p, [x["id"]], x["titel"], x["text"], x["ticket"], json.loads(x["knoepfe"]), bool(x["dringend"])) for x in l]
        for p, ids, titel, text, ticket, knoepfe, dringend in auftraege:
            try:
                self.schick(ha, p["dienst"], titel, text, ticket, knoepfe, dringend)
                self.merke(ok=True, text="")
                f = None
            except HaFehler as e:
                f = str(e)
                self.merke(ok=False, text=f)
            with self.sperre:
                for i in ids:
                    v = self.a.wert("SELECT versuche FROM nachricht WHERE id=?", i)
                    if f is None or v is None or v >= 7:
                        self.a.db.execute("DELETE FROM nachricht WHERE id=?", (i,))
                    else:
                        self.a.db.execute("UPDATE nachricht SET versuche=versuche+1, naechst=? WHERE id=?", (n + 30 * 2 ** v, i))

    def senden(self):
        while True:
            self.wach.wait(15)
            self.wach.clear()
            try:
                self.runde()
            except Exception as e:
                print("Postausgang:", type(e).__name__, e, file=sys.stderr, flush=True)
