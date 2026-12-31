#!/usr/bin/env python3
"""Tikko – das Ticketsystem für die Familie. Nur Python-Standardbibliothek."""
import calendar, hashlib, hmac, io, json, mimetypes, os, re, secrets, shutil, sqlite3, sys, threading, time, zipfile
from datetime import date, datetime, timedelta
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from nachrichten import HaFehler, Post, dienste, minuten, ruht

VERSION = "3.4.0"
NEU = ["Bonus-Knochen: Wenn Mama oder Papa ein Ticket freigeben, können sie bis zu 5 Bonus-Knochen obendrauf legen, wenn etwas besonders gut war. Mit einem Satz, warum. Das Kind sieht es in der Feier, und es steht als eigene Zeile im Knochenkonto.",
       "Neue Glas-Optik: Karten wie aus Milchglas, farbige 3D-Symbole und runde Knöpfe. Unter Einstellungen, Darstellung wählst du pro Gerät zwischen Klassisch und Glas, dazu Hell oder Dunkel und vier Hintergründe.",
       "Der Symbolkatalog hat jetzt 416 Symbole in 12 Bereichen, mit Suche, Zuletzt benutzt und Vorschlägen passend zum Titel. Bereits vergebene Symbole bleiben, wie sie sind.",
       "Jede Karte hat einen feinen Rand in der Farbe der Person, und wer diese Woche etwas geschafft hat, bekommt einen Ring ums Gesicht.",
       "Sparmodus ohne Unschärfe für ältere Tablets (er schaltet sich bei schwachen Geräten selbst ein) und ein Schalter für weniger Bewegung.",
       "Das Wandtablet bekommt in der Glas-Optik größere Kacheln. Es folgt der Optik, die du an diesem Gerät eingestellt hast.",
       "Auf dem Titelbild steht ein kleiner Hinweis auf die GitHub-Sponsoren von Maddog3010. Tikko bleibt kostenlos und ohne Werbung.",
       "Das Wandtablet von Strom & Wärme kann Tikko zeigen: Kinder erledigen ihre Aufgaben ohne PIN, Eltern schauen mit PIN nach und haken ab.",
       "Einkaufsliste für alle, auch am Wandtablet in der Küche.",
       "Tauschen und Helfen: Ein Ticket abgeben, gegen ein anderes tauschen oder jemanden zur Hilfe holen. Wer hilft, bekommt Knochen.",
       "Familienrat: Wochenrückblick, Wünsche, Themen sammeln und am Sonntag gemeinsam abhaken.",
       "Jahreszeiten: Die Bulldogge trägt Mütze, Sonnenbrille oder Blume, und draußen schneit oder blüht es mit.",
       "Home Assistant kann selbst Tickets anlegen, zum Beispiel wenn die Waschmaschine fertig ist."]
HIER = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HIER, "web")
DATEN = os.environ.get("TIKKO_DATEN", os.path.join(HIER, "daten"))
FOTOS = os.path.join(DATEN, "fotos")
SICHERUNG = os.path.join(DATEN, "sicherung")
UPDATE = os.path.join(os.environ.get("TIKKO_UPDATE", "/var/lib/tikko-update"), "status.json")
LAUF = os.environ.get("TIKKO_LAUF", "/run/tikko")
SITZUNG_TAGE = 180
STATUS = ("neu", "angenommen", "arbeit", "pruefen", "fertig")
KATEGORIEN = ("kaputt", "besorgen", "aufraeumen", "wunsch", "termin", "anderes")
SPERRE = threading.RLock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS einst(k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS person(id INTEGER PRIMARY KEY, name TEXT NOT NULL, rolle TEXT NOT NULL, bild TEXT NOT NULL, farbe TEXT NOT NULL,
  pin TEXT, salz TEXT, thema TEXT DEFAULT 'dunkel', aktiv INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS sitzung(hash TEXT PRIMARY KEY, person INTEGER NOT NULL, bis INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS ticket(id INTEGER PRIMARY KEY, titel TEXT NOT NULL, text TEXT DEFAULT '', bild TEXT NOT NULL, kat TEXT NOT NULL, raum TEXT DEFAULT '',
  status TEXT NOT NULL, eilig INTEGER DEFAULT 0, wer INTEGER, von INTEGER, bis TEXT, knochen INTEGER DEFAULT 1, nur_gross INTEGER DEFAULT 0,
  wdh INTEGER, foto TEXT, erstellt INTEGER NOT NULL, geaendert INTEGER NOT NULL, fertig INTEGER);
CREATE TABLE IF NOT EXISTS schritt(id INTEGER PRIMARY KEY, ticket INTEGER NOT NULL, text TEXT NOT NULL, ok INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS verlauf(id INTEGER PRIMARY KEY, ticket INTEGER NOT NULL, person INTEGER, art TEXT NOT NULL, text TEXT DEFAULT '', zeit INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS wichtig(ticket INTEGER, person INTEGER, herzen INTEGER, PRIMARY KEY(ticket, person));
CREATE TABLE IF NOT EXISTS konto(id INTEGER PRIMARY KEY, person INTEGER NOT NULL, menge INTEGER NOT NULL, grund TEXT NOT NULL, bild TEXT, ticket INTEGER, zeit INTEGER NOT NULL, gesehen INTEGER DEFAULT 0);
CREATE UNIQUE INDEX IF NOT EXISTS konto_ticket ON konto(ticket) WHERE ticket IS NOT NULL;
CREATE TABLE IF NOT EXISTS belohnung(id INTEGER PRIMARY KEY, titel TEXT NOT NULL, bild TEXT NOT NULL, preis INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS einloesung(id INTEGER PRIMARY KEY, person INTEGER NOT NULL, titel TEXT NOT NULL, bild TEXT NOT NULL, preis INTEGER NOT NULL,
  status TEXT NOT NULL, zeit INTEGER NOT NULL, durch INTEGER);
CREATE TABLE IF NOT EXISTS trophaee(person INTEGER, schluessel TEXT, zeit INTEGER NOT NULL, gesehen INTEGER DEFAULT 0, PRIMARY KEY(person, schluessel));
CREATE TABLE IF NOT EXISTS wdh(id INTEGER PRIMARY KEY, titel TEXT NOT NULL, bild TEXT NOT NULL, kat TEXT NOT NULL, raum TEXT DEFAULT '', knochen INTEGER DEFAULT 1,
  nur_gross INTEGER DEFAULT 0, alle INTEGER NOT NULL, einheit TEXT NOT NULL, tag INTEGER NOT NULL, naechst TEXT NOT NULL, leute TEXT NOT NULL,
  dran INTEGER DEFAULT 0, schritte TEXT DEFAULT '[]');
CREATE TABLE IF NOT EXISTS nachricht(id INTEGER PRIMARY KEY, person INTEGER NOT NULL, titel TEXT NOT NULL, text TEXT NOT NULL, ticket INTEGER, knoepfe TEXT DEFAULT '[]',
  dringend INTEGER DEFAULT 0, art TEXT DEFAULT '', gehalten INTEGER DEFAULT 0, versuche INTEGER DEFAULT 0, naechst INTEGER DEFAULT 0, zeit INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS einkauf(id INTEGER PRIMARY KEY, text TEXT NOT NULL, von INTEGER, zeit INTEGER NOT NULL, ok INTEGER DEFAULT 0, ok_von INTEGER, ok_zeit INTEGER, weg INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS einkauf_oft(k TEXT PRIMARY KEY, text TEXT NOT NULL, n INTEGER NOT NULL, zeit INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS bitte(id INTEGER PRIMARY KEY, art TEXT NOT NULL, ticket INTEGER NOT NULL, von INTEGER NOT NULL, an INTEGER NOT NULL, gegen INTEGER, text TEXT DEFAULT '', status TEXT NOT NULL, zeit INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS helfer(ticket INTEGER, person INTEGER, bezahlt INTEGER DEFAULT 0, PRIMARY KEY(ticket, person));
CREATE TABLE IF NOT EXISTS rat_thema(id INTEGER PRIMARY KEY, text TEXT NOT NULL, von INTEGER, zeit INTEGER NOT NULL, besprochen INTEGER DEFAULT 0, rat TEXT);
CREATE TABLE IF NOT EXISTS rat(woche TEXT PRIMARY KEY, zeit INTEGER NOT NULL, von INTEGER, notiz TEXT DEFAULT '', bilanz TEXT DEFAULT '{}');
CREATE INDEX IF NOT EXISTS t_status ON ticket(status);
CREATE INDEX IF NOT EXISTS s_ticket ON schritt(ticket);
CREATE INDEX IF NOT EXISTS v_ticket ON verlauf(ticket);
"""
BONUS_MAX = 5
SPALTEN = [("person", "dienst", "TEXT DEFAULT ''"), ("person", "ruhe_von", "TEXT DEFAULT ''"), ("person", "ruhe_bis", "TEXT DEFAULT ''"), ("ticket", "quelle", "TEXT"), ("ticket", "bonus", "INTEGER DEFAULT 0"), ("ticket", "bonus_text", "TEXT DEFAULT ''"), ("konto", "bonus_fuer", "INTEGER"), ("konto", "notiz", "TEXT DEFAULT ''"), ("konto", "von", "INTEGER")]
PACKLISTE = ["Müll rausbringen", "Kühlschrank leeren", "Heizung herunterstellen", "Fenster und Türen schließen", "Stecker ziehen", "Blumen versorgen"]
WANDTABLET = {"id": 0, "rolle": "tablet", "name": "Wandtablet"}
GESEHEN_BELOHNUNGEN = [("30 Minuten zocken", "1f3ae", 12), ("Länger aufbleiben", "1f319", 15), ("Filmabend aussuchen", "1f37f", 20), ("Übernachtungsbesuch", "26fa", 35)]
RAEUME = ["Küche", "Bad", "Wohnzimmer", "Schlafzimmer", "Kinderzimmer", "Flur", "Keller", "Garage", "Garten"]

# Trophäen: Schlüssel, Titel, Beschreibung, Symbol, Ziel, für wen
TROPHAEEN = [
    ("erstes", "Erster Biss", "Das erste Ticket geschafft", "1f3af", 1, "alle"),
    ("zehn", "Anpacker", "10 Tickets geschafft", "1f91d", 10, "kind"),
    ("tonne", "Tonnen-Profi", "10-mal eine Tonne rausgestellt", "1f5d1-fe0f", 10, "kind"),
    ("sammler", "Knochen-Sammler", "50 Knochen verdient", "1f9b4", 50, "kind"),
    ("ordnung", "Ordnungs-Ass", "10-mal aufgeräumt", "1f9f9", 10, "alle"),
    ("woche", "Wochen-Star", "5 Tickets in einer Woche", "1f947", 5, "kind"),
    ("feuerwehr", "Feuerwehr", "5 brennende Tickets gelöscht", "1f9ef", 5, "eltern"),
    ("heimwerker", "Heimwerker", "25 Sachen repariert", "1f527", 25, "eltern"),
    ("puenktlich", "Dranbleiber", "20 Tickets rechtzeitig geschafft", "23f0", 20, "alle"),
    ("wunsch", "Wunscherfüller", "20 Wünsche erfüllt", "1fa84", 20, "eltern"),
    ("legende", "Hauslegende", "100 Tickets geschafft", "1f451", 100, "alle"),
    ("helfer", "Helfende Pfote", "10-mal bei einem Ticket geholfen", "1f381", 10, "alle"),
    ("einkauf", "Einkaufs-Ass", "25 Artikel von der Liste besorgt", "1f6d2", 25, "alle"),
]
TAGE = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")
BILD_KAT = {"kaputt": "1f527", "besorgen": "1f6d2", "aufraeumen": "1f9f9", "wunsch": "2b50", "termin": "1f4c5", "anderes": "1f3e0"}
RAT_VOR = {"an": True, "tag": 6, "zeit": "18:00"}


class Fehler(Exception):
    def __init__(self, text, code=400):
        super().__init__(text)
        self.code = code


def heute():
    return date.today()


def jetzt():
    return int(time.time())


def woche_ab(tag=None):
    t = tag or heute()
    m = t - timedelta(days=t.weekday())
    return int(datetime(m.year, m.month, m.day).timestamp())


def woche_tag(tag=None):
    t = tag or heute()
    return (t - timedelta(days=t.weekday())).isoformat()


def wort(d, k, laenge, pflicht=False, name="Das Feld"):
    v = d.get(k)
    v = "" if v is None else v
    if not isinstance(v, str):
        raise Fehler("Ungültige Eingabe.")
    v = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", v).strip()
    if pflicht and not v:
        raise Fehler(f"{name} fehlt noch.")
    if len(v) > laenge:
        raise Fehler(f"{name} ist zu lang (höchstens {laenge} Zeichen).")
    return v


def zahl(d, k, lo, hi, vor=None):
    v = d.get(k, vor)
    if isinstance(v, bool) or not isinstance(v, int) or not lo <= v <= hi:
        raise Fehler("Ungültige Zahl.")
    return v


def tag_(v):
    if not v:
        return None
    try:
        return date.fromisoformat(v).isoformat()
    except (TypeError, ValueError):
        raise Fehler("Das Datum ist ungültig.")


def symbol(v):
    if not isinstance(v, str) or not re.fullmatch(r"[0-9a-f-]{4,24}", v) or not any(os.path.isfile(os.path.join(WEB, "img", o, v + ".webp")) for o in ("e", "g")):
        raise Fehler("Dieses Symbol gibt es nicht.")
    return v


def weiter(tag, alle, einheit, anker):
    if einheit == "tag":
        return tag + timedelta(days=alle)
    if einheit == "woche":
        return tag + timedelta(weeks=alle)
    m = tag.month - 1 + alle
    j, m = tag.year + m // 12, m % 12 + 1
    return date(j, m, min(anker, calendar.monthrange(j, m)[1]))


def pin_hash(pin, salz):
    return hashlib.pbkdf2_hmac("sha256", pin.encode(), bytes.fromhex(salz), 200_000).hex()


class Tikko:
    def __init__(self):
        for p in (DATEN, FOTOS, SICHERUNG):
            os.makedirs(p, mode=0o700, exist_ok=True)
        self.db = sqlite3.connect(os.path.join(DATEN, "tikko.db"), check_same_thread=False, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(SCHEMA)
        for tab, sp, typ in SPALTEN:
            if sp not in [r["name"] for r in self.db.execute(f"PRAGMA table_info({tab})")]:
                self.db.execute(f"ALTER TABLE {tab} ADD COLUMN {sp} {typ}")
                if sp in ("ruhe_von", "ruhe_bis"):
                    v = ("22:00", "20:00") if sp == "ruhe_von" else ("06:30", "07:00")
                    self.db.execute(f"UPDATE person SET {sp}=CASE rolle WHEN 'eltern' THEN ? ELSE ? END", v)
        self.post = None
        self.versuche = {}
        self.ha_fehl = (0, 0)
        self.tabsitz = {}

    # --- kleine Helfer ---
    def alle(self, sql, *a):
        return [dict(r) for r in self.db.execute(sql, a)]

    def eins(self, sql, *a):
        r = self.db.execute(sql, a).fetchone()
        return dict(r) if r else None

    def wert(self, sql, *a):
        r = self.db.execute(sql, a).fetchone()
        return r[0] if r else None

    def einst(self, k, vor=None):
        v = self.wert("SELECT v FROM einst WHERE k=?", k)
        return vor if v is None else json.loads(v)

    def setze(self, k, v):
        self.db.execute("INSERT INTO einst VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, json.dumps(v, ensure_ascii=False)))

    def stand(self):
        try:
            u = os.stat(UPDATE).st_mtime_ns
        except OSError:
            u = 0
        return f"{self.einst('rev', 0)}.{heute().isoformat()}.{VERSION}.{u}.{int(self.update_wartet())}.{self.post.nr if self.post else 0}"

    # --- Updates (die Arbeit macht aktualisieren.py als root) ---
    @staticmethod
    def update_wartet():
        return any(os.path.exists(os.path.join(LAUF, "update-" + w)) for w in ("suchen", "einspielen"))

    def update_stand(self):
        try:
            with open(UPDATE, encoding="utf-8") as f:
                s = json.load(f)
        except (OSError, ValueError):
            return None
        if s.get("zustand") in ("sucht", "laeuft") and time.time() - os.stat(UPDATE).st_mtime > 1500:
            s.update(zustand="fehler", meldung="Das letzte Update wurde unterbrochen. Bitte noch einmal suchen.")
        return {**s, "wartet": self.update_wartet(), "punkte": NEU}

    def update(self, ich, d):
        self.nur_gross(ich)
        w = d.get("tun")
        if w not in ("suchen", "einspielen", "auto-an", "auto-aus"):
            raise Fehler("Unbekannte Aktion.")
        try:
            if w.startswith("auto"):
                for x in ("auto-an", "auto-aus"):
                    if os.path.lexists(os.path.join(LAUF, "update-" + x)):
                        os.unlink(os.path.join(LAUF, "update-" + x))
            with open(os.path.join(LAUF, "update-" + w), "w"):
                pass
        except OSError:
            raise Fehler("Die Update-Funktion ist auf diesem Server nicht eingerichtet.", 503)

    def notiz(self, t, p, art, text=""):
        self.db.execute("INSERT INTO verlauf(ticket,person,art,text,zeit) VALUES(?,?,?,?,?)", (t, p, art, text, jetzt()))

    # --- Nachrichten ---
    def melde(self, pid, titel, text, ticket=None, knoepfe=(), dringend=False, art=""):
        """Legt eine Nachricht in den Postausgang. Verschickt wird sie von nachrichten.py."""
        if not pid or not self.post or not self.einst("ha") or not self.wert("SELECT dienst FROM person WHERE id=? AND aktiv=1", pid):
            return
        kn = [self.post.knopf(tun, nr, pid, ti) for tun, nr, ti in knoepfe]
        self.db.execute("INSERT INTO nachricht(person,titel,text,ticket,knoepfe,dringend,art,zeit) VALUES(?,?,?,?,?,?,?,?)",
                        (pid, titel, text[:400], ticket, json.dumps(kn, ensure_ascii=False), int(dringend), art, jetzt()))
        self.post.wach.set()

    def eltern(self):
        return [r["id"] for r in self.alle("SELECT id FROM person WHERE aktiv=1 AND rolle='eltern'")]

    def melde_ticket(self, tid, ich, neu_vergeben):
        """Neues oder neu vergebenes Ticket: der Zuständige erfährt es, bei „Brennt“ ohne Zuständigen alle, die es nehmen dürfen."""
        t = self.eins("SELECT * FROM ticket WHERE id=?", tid)
        if t["wer"]:
            if neu_vergeben and t["wer"] != ich["id"]:
                self.melde(t["wer"], "Brennt: " + t["titel"] if t["eilig"] == 2 else "Neues Ticket für dich", f"{ich['name']} hat es dir gegeben." if t["eilig"] == 2 else f"{t['titel']} (von {ich['name']})", tid, dringend=t["eilig"] == 2)
        elif t["eilig"] == 2:
            for p in self.alle("SELECT id,rolle FROM person WHERE aktiv=1"):
                if p["id"] != ich["id"] and not (t["nur_gross"] and p["rolle"] == "kind"):
                    self.melde(p["id"], "Brennt: " + t["titel"], f"{ich['name']} braucht Hilfe. Wer nimmt das?", tid, [("nehmen", tid, "Nehm ich")], True)

    def urlaub(self, tag=None):
        u = self.einst("urlaub")
        return bool(u) and u["von"] <= (tag or heute().isoformat()) <= u["bis"]

    def morgen_faellig(self):
        j = datetime.now().hour * 60 + datetime.now().minute
        erl = self.einst("morgenpost", {})
        r = []
        for p in self.alle("SELECT * FROM person WHERE aktiv=1 AND dienst!=''"):
            ab = minuten(p["ruhe_bis"]) if p["ruhe_von"] != p["ruhe_bis"] and p["ruhe_bis"] else 420
            if erl.get(str(p["id"])) != heute().isoformat() and ab <= j < ab + 180 and not ruht(p["ruhe_von"], p["ruhe_bis"]):
                r.append(p)
        return r

    def morgenpost(self):
        erl = self.einst("morgenpost", {})
        for p in self.morgen_faellig():
            erl[str(p["id"])] = heute().isoformat()
            if self.urlaub():
                continue
            z = []
            for t in self.alle("SELECT titel,bis FROM ticket WHERE wer=? AND status IN ('angenommen','arbeit') AND bis IS NOT NULL AND bis<=? ORDER BY bis", p["id"], heute().isoformat()):
                z.append(f"• {'Heute' if t['bis'] == heute().isoformat() else 'Überfällig'}: {t['titel']}")
            n = sum(1 for t in self.alle("SELECT * FROM ticket WHERE status='pruefen'") if self.darf_pruefen(p, t))
            if n:
                z.append(f"• {'Ein Ticket wartet' if n == 1 else f'{n} Tickets warten'} auf dein Okay")
            if p["rolle"] == "eltern":
                n = self.wert("SELECT COUNT(*) FROM einloesung WHERE status='offen'")
                if n:
                    z.append("• Eine Belohnung wartet auf dein Okay" if n == 1 else f"• {n} Belohnungen warten auf dein Okay")
            # Ist nichts fällig, kommt auch keine Nachricht.
            if z:
                self.melde(p["id"], f"Guten Morgen, {p['name']}", "\n".join(z[:8]), art="morgen")
                self.db.execute("UPDATE nachricht SET gehalten=1 WHERE person=? AND art='morgen'", (p["id"],))
        self.setze("morgenpost", erl)

    def ha_speichern(self, ich, d):
        self.nur_gross(ich)
        alt = self.einst("ha") or {}
        if d.get("weg") is True:
            self.db.execute("DELETE FROM einst WHERE k='ha'")
            self.db.execute("DELETE FROM nachricht")
            self.post.merke(ok=None, text="")
            self.post.neu_verbinden()
            return
        url = wort(d, "url", 200, True, "Die Adresse").rstrip("/")
        if not re.fullmatch(r"https?://[A-Za-z0-9.\-\[\]:]+", url):
            raise Fehler("Bitte die Adresse so eingeben: http://192.168.2.10:8123")
        token = wort(d, "token", 1000, name="Der Zugangsschlüssel") or (alt.get("token", "") if url == alt.get("url") else "")
        if not token:
            raise Fehler("Der Zugangsschlüssel fehlt noch.")
        adr = wort(d, "adresse", 200, name="Die Adresse von Tikko").rstrip("/")
        self.setze("ha", {"url": url, "token": token, "adresse": adr if re.fullmatch(r"https?://[A-Za-z0-9.\-\[\]:]+", adr) else ""})
        self.post.neu_verbinden()

    # --- Anmeldung ---
    def person_zu(self, token):
        if not token:
            return None
        h = hashlib.sha256(token.encode()).hexdigest()
        if self.wert("SELECT COUNT(*) FROM sitzung WHERE hash=? AND person=0 AND bis>?", h, jetzt()):
            return dict(WANDTABLET)
        return self.eins("SELECT p.* FROM sitzung s JOIN person p ON p.id=s.person WHERE s.hash=? AND s.bis>? AND p.aktiv=1",
                         h, jetzt())

    def sitzung(self, pid):
        tok = secrets.token_urlsafe(32)
        self.db.execute("DELETE FROM sitzung WHERE bis<?", (jetzt(),))
        self.db.execute("INSERT INTO sitzung VALUES(?,?,?)", (hashlib.sha256(tok.encode()).hexdigest(), pid, jetzt() + SITZUNG_TAGE * 86400))
        return tok

    def pin_setzen(self, pid, pin):
        if pin:
            if not isinstance(pin, str) or not re.fullmatch(r"\d{4,8}", pin):
                raise Fehler("Die PIN braucht 4 bis 8 Ziffern.")
            salz = secrets.token_hex(16)
            self.db.execute("UPDATE person SET pin=?, salz=? WHERE id=?", (pin_hash(pin, salz), salz, pid))
        else:
            self.db.execute("UPDATE person SET pin=NULL, salz=NULL WHERE id=?", (pid,))

    def pin_ok(self, p, pin):
        if not p["pin"]:
            return True
        n, bis = self.versuche.get(p["id"], (0, 0))
        if bis > time.time():
            raise Fehler(f"Zu viele Versuche. Bitte {int(bis - time.time()) + 1} Sekunden warten.", 429)
        if isinstance(pin, str) and len(pin) <= 8 and hmac.compare_digest(pin_hash(pin, p["salz"]), p["pin"]):
            self.versuche.pop(p["id"], None)
            return True
        n += 1
        self.versuche[p["id"]] = (n, time.time() + min(900, 30 * 2 ** (n // 5 - 1)) if n % 5 == 0 else 0)
        return False

    def anmelden(self, d):
        p = self.eins("SELECT * FROM person WHERE id=? AND aktiv=1", zahl(d, "id", 1, 10**9))
        if not p:
            raise Fehler("Diese Person gibt es nicht.", 404)
        if not self.pin_ok(p, d.get("pin")):
            raise Fehler("Die PIN stimmt nicht.", 403)
        return self.sitzung(p["id"])

    def tablet_tun(self, ich, d):
        """Am Wandtablet ist niemand angemeldet. Wer tippt, wählt sein Gesicht; freigeben geht nur mit PIN."""
        if ich["rolle"] != "tablet":
            raise Fehler("Das geht nur am Wandtablet.", 403)
        p = self.eins("SELECT * FROM person WHERE id=? AND aktiv=1", zahl(d, "als", 1, 10**9))
        if not p:
            raise Fehler("Diese Person gibt es nicht.", 404)
        tun = d.get("tun")
        if tun == "neu":
            f = d.get("ticket")
            if not isinstance(f, dict):
                raise Fehler("Ungültige Anfrage.")
            # Ohne Anmeldung gelten die Rechte eines Kindes: keine Knochen vergeben, niemanden einteilen.
            return self.ticket_speichern({**p, "rolle": "kind"}, {**{k: f[k] for k in ("titel", "kat", "bild", "raum", "eilig", "text", "schritte") if f.get(k) is not None}, "wer": None})
        if tun == "einkauf_neu":
            return self.einkauf(p, {"tun": "neu", "text": d.get("text")})
        if tun == "einkauf_ok":
            return self.einkauf(p, {"tun": "ok", "id": d.get("id"), "ok": d.get("ok")})
        if tun not in ("nehmen", "start", "fertig", "passt", "nochmal", "schritt"):
            raise Fehler("Das geht am Wandtablet nicht.", 403)
        if tun in ("passt", "nochmal") and not (p["pin"] and self.pin_ok(p, d.get("pin")) or not p["pin"] and p["rolle"] == "kind"):
            raise Fehler("Die PIN stimmt nicht.", 403)
        return self.handeln(p, {k: d[k] for k in ("id", "tun", "schritt", "ok", "text", "bonus", "warum") if k in d})

    def tablets_weg(self, ich, d):
        self.nur_gross(ich)
        self.db.execute("DELETE FROM sitzung WHERE person=0")

    # --- Personen ---
    def person_felder(self, d):
        rolle = d.get("rolle")
        if rolle not in ("eltern", "kind"):
            raise Fehler("Bitte Elternteil oder Kind wählen.")
        farbe = d.get("farbe")
        if not isinstance(farbe, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", farbe):
            raise Fehler("Bitte eine Farbe wählen.")
        return wort(d, "name", 24, True, "Der Name"), rolle, symbol(d.get("bild")), farbe

    def einrichten(self, d):
        if self.wert("SELECT COUNT(*) FROM person"):
            raise Fehler("Tikko ist schon eingerichtet.", 409)
        leute = d.get("leute")
        if not isinstance(leute, list) or not 1 <= len(leute) <= 12 or not all(isinstance(x, dict) for x in leute):
            raise Fehler("Bitte mindestens eine Person anlegen.")
        if leute[0].get("rolle") != "eltern":
            raise Fehler("Die erste Person muss ein Elternteil sein.")
        ids = []
        for x in leute:
            f = self.person_felder(x)
            ruhe = ("22:00", "06:30") if f[1] == "eltern" else ("20:00", "07:00")
            if f[1] == "eltern" and not x.get("pin"):
                raise Fehler(f"{f[0]} braucht eine PIN, weil Eltern Knochen vergeben dürfen.")
            pid = self.db.execute("INSERT INTO person(name,rolle,bild,farbe,ruhe_von,ruhe_bis) VALUES(?,?,?,?,?,?)", (*f, *ruhe)).lastrowid
            self.pin_setzen(pid, x.get("pin"))
            ids.append((pid, f[1]))
        for b in GESEHEN_BELOHNUNGEN:
            self.db.execute("INSERT INTO belohnung(titel,bild,preis) VALUES(?,?,?)", b)
        self.setze("raeume", RAEUME)
        self.setze("ziel", {"titel": "Gemeinsamer Ausflug", "bild": "1f3a1", "anzahl": 50, "ab": jetzt()})
        if d.get("beispiele") is True:
            self.beispiele(ids)
        return self.sitzung(ids[0][0])

    def beispiele(self, ids):
        ich = ids[0][0]
        kind = next((i for i, r in ids if r == "kind"), None)
        h = heute()
        bsp = [("Wasserhahn im Bad tropft", "1f4a7", "kaputt", "Bad", "angenommen", 2, ich, h, 3, 1, ["Dichtung besorgen", "Wasser abstellen", "Dichtung tauschen"]),
               ("Lampe im Flur flackert", "1f4a1", "kaputt", "Flur", "neu", 0, None, None, 2, 1, []),
               ("Blumen gießen", "1fab4", "anderes", "Wohnzimmer", "neu", 0, None, None, 1, 0, []),
               ("Garage aufräumen", "1f9f9", "aufraeumen", "Garage", "neu", 0, None, None, 4, 0, ["Werkzeug sortieren", "Boden fegen", "Kisten beschriften"]),
               ("Papiertonne rausstellen", "1f5d1-fe0f", "anderes", "", "angenommen", 1, kind or ich, h + timedelta(days=1), 2, 0, [])]
        for ti, b, k, r, s, e, w, bis, kn, g, st in bsp:
            tid = self.db.execute("INSERT INTO ticket(titel,bild,kat,raum,status,eilig,wer,von,bis,knochen,nur_gross,erstellt,geaendert) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                  (ti, b, k, r, s, e, w, ich, bis and bis.isoformat(), kn, g, jetzt(), jetzt())).lastrowid
            for x in st:
                self.db.execute("INSERT INTO schritt(ticket,text) VALUES(?,?)", (tid, x))
            self.notiz(tid, ich, "erstellt")

    def person_speichern(self, ich, d):
        gross = ich["rolle"] == "eltern"
        pid = d.get("id")
        if pid is None:
            if not gross:
                raise Fehler("Das dürfen nur Eltern.", 403)
            if self.wert("SELECT COUNT(*) FROM person WHERE aktiv=1") >= 12:
                raise Fehler("Mehr als 12 Personen gehen nicht.")
            f = self.person_felder(d)
            if f[1] == "eltern" and not d.get("pin"):
                raise Fehler("Eltern brauchen eine PIN.")
            pid = self.db.execute("INSERT INTO person(name,rolle,bild,farbe,ruhe_von,ruhe_bis) VALUES(?,?,?,?,?,?)", (*f, *(("22:00", "06:30") if f[1] == "eltern" else ("20:00", "07:00")))).lastrowid
            self.pin_setzen(pid, d.get("pin"))
            return
        p = self.eins("SELECT * FROM person WHERE id=? AND aktiv=1", zahl(d, "id", 1, 10**9))
        if not p:
            raise Fehler("Diese Person gibt es nicht.", 404)
        if not gross and p["id"] != ich["id"]:
            raise Fehler("Das dürfen nur Eltern.", 403)
        d = {"name": p["name"], "rolle": p["rolle"], "bild": p["bild"], "farbe": p["farbe"], **d}
        if not gross:
            d["rolle"], d["name"] = p["rolle"], p["name"]
        f = self.person_felder(d)
        if p["rolle"] == "eltern" and f[1] == "kind" and self.wert("SELECT COUNT(*) FROM person WHERE aktiv=1 AND rolle='eltern'") < 2:
            raise Fehler("Mindestens ein Elternteil muss bleiben.")
        if f[1] == "eltern" and not p["pin"] and not d.get("pin"):
            raise Fehler("Eltern brauchen eine PIN.")
        self.db.execute("UPDATE person SET name=?,rolle=?,bild=?,farbe=? WHERE id=?", (*f, pid))
        if gross and ("ruhe_von" in d or "ruhe_bis" in d):
            v, b = d.get("ruhe_von"), d.get("ruhe_bis")
            if not all(isinstance(x, str) and re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", x) for x in (v, b)) and (v, b) != ("", ""):
                raise Fehler("Bitte beide Uhrzeiten angeben.")
            self.db.execute("UPDATE person SET ruhe_von=?, ruhe_bis=? WHERE id=?", (v, b, pid))
        if "dienst" in d and gross:
            dn = wort(d, "dienst", 120)
            if dn and not re.fullmatch(r"[a-z0-9_]+", dn):
                raise Fehler("Diesen Empfänger gibt es nicht.")
            self.db.execute("UPDATE person SET dienst=? WHERE id=?", (dn, pid))
            if not dn:
                self.db.execute("DELETE FROM nachricht WHERE person=?", (pid,))
        if d.get("thema") in ("dunkel", "hell", "auto"):
            self.db.execute("UPDATE person SET thema=? WHERE id=?", (d["thema"], pid))
        if d.get("pin") or (d.get("pin_weg") is True and f[1] == "kind"):
            if pid == ich["id"] and not self.pin_ok(p, d.get("pin_alt")):
                raise Fehler("Die alte PIN stimmt nicht.", 403)
            self.pin_setzen(pid, d.get("pin"))
            if pid != ich["id"]:
                self.db.execute("DELETE FROM sitzung WHERE person=?", (pid,))

    def person_weg(self, ich, d):
        self.nur_gross(ich)
        pid = zahl(d, "id", 1, 10**9)
        if pid == ich["id"]:
            raise Fehler("Dich selbst kannst du nicht entfernen.")
        self.db.execute("UPDATE person SET aktiv=0 WHERE id=?", (pid,))
        self.db.execute("DELETE FROM sitzung WHERE person=?", (pid,))
        self.db.execute("UPDATE ticket SET wer=NULL, status='neu' WHERE wer=? AND status!='fertig'", (pid,))
        self.db.execute("DELETE FROM einloesung WHERE person=? AND status='offen'", (pid,))
        self.db.execute("DELETE FROM nachricht WHERE person=?", (pid,))
        self.db.execute("DELETE FROM bitte WHERE von=? OR an=?", (pid, pid))
        self.db.execute("DELETE FROM helfer WHERE person=? AND bezahlt=0", (pid,))
        for w in self.alle("SELECT * FROM wdh"):
            l = [x for x in json.loads(w["leute"]) if x != pid]
            self.db.execute("UPDATE wdh SET leute=?, dran=0 WHERE id=? AND leute!=?", (json.dumps(l), w["id"], json.dumps(l)))

    @staticmethod
    def nur_gross(ich):
        if ich["rolle"] != "eltern":
            raise Fehler("Das dürfen nur Eltern.", 403)

    # --- Tickets ---
    def ticket(self, d):
        t = self.eins("SELECT * FROM ticket WHERE id=?", zahl(d, "id", 1, 10**12))
        if not t:
            raise Fehler("Dieses Ticket gibt es nicht mehr.", 404)
        return t

    def wer_gueltig(self, wer, nur_gross):
        if wer is None:
            return None
        p = self.eins("SELECT * FROM person WHERE id=? AND aktiv=1", wer) if isinstance(wer, int) and not isinstance(wer, bool) else None
        if not p:
            raise Fehler("Diese Person gibt es nicht.")
        if nur_gross and p["rolle"] != "eltern":
            raise Fehler("Dieses Ticket ist nur für Erwachsene.")
        return wer

    def ticket_speichern(self, ich, d):
        gross = ich["rolle"] == "eltern"
        alt = self.ticket(d) if d.get("id") is not None else None
        if alt and not (gross or alt["von"] == ich["id"]):
            raise Fehler("Ändern dürfen das nur Eltern oder wer es aufgegeben hat.", 403)
        if alt and alt["status"] == "fertig":
            raise Fehler("Fertige Tickets lassen sich nicht mehr ändern.")
        titel = wort(d, "titel", 120, True, "Der Titel")
        kat = d.get("kat")
        if kat not in KATEGORIEN:
            raise Fehler("Bitte auswählen, worum es geht.")
        eilig = zahl(d, "eilig", 0, 2, 0)
        bis = tag_(d.get("bis"))
        if gross:
            knochen, ng = zahl(d, "knochen", 0, 5, 1), 1 if d.get("nur_gross") is True else 0
        else:
            knochen, ng = (alt["knochen"], alt["nur_gross"]) if alt else (1, 0)
        wer = d.get("wer")
        if not gross and wer != (alt["wer"] if alt else None) and wer != ich["id"]:
            raise Fehler("Du kannst Tickets nur dir selbst geben.", 403)
        wer = self.wer_gueltig(wer, ng)
        werte = (titel, wort(d, "text", 2000, name="Die Beschreibung"), symbol(d.get("bild")), kat, wort(d, "raum", 40), eilig, bis, knochen, ng)
        if alt:
            self.db.execute("UPDATE ticket SET titel=?,text=?,bild=?,kat=?,raum=?,eilig=?,bis=?,knochen=?,nur_gross=?,geaendert=? WHERE id=?", (*werte, jetzt(), alt["id"]))
            if wer != alt["wer"]:
                self.db.execute("UPDATE ticket SET wer=?, status=? WHERE id=?", (wer, "angenommen" if wer else "neu", alt["id"]))
                self.notiz(alt["id"], ich["id"], "vergeben", self.name(wer))
            else:
                self.notiz(alt["id"], ich["id"], "geaendert")
            if wer != alt["wer"] or (eilig == 2 and alt["eilig"] != 2):
                self.melde_ticket(alt["id"], ich, True)
            return {"id": alt["id"]}
        tid = self.db.execute("INSERT INTO ticket(titel,text,bild,kat,raum,eilig,bis,knochen,nur_gross,wer,von,status,erstellt,geaendert) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                              (*werte, wer, ich["id"], "angenommen" if wer else "neu", jetzt(), jetzt())).lastrowid
        self.schritte_anlegen(tid, d.get("schritte"))
        self.notiz(tid, ich["id"], "erstellt")
        self.melde_ticket(tid, ich, True)
        return {"id": tid}

    def schritte_anlegen(self, tid, l):
        if l is None:
            return
        if not isinstance(l, list) or len(l) > 30:
            raise Fehler("Höchstens 30 Schritte.")
        for x in l:
            s = wort({"s": x}, "s", 140, name="Der Schritt")
            if s:
                self.db.execute("INSERT INTO schritt(ticket,text) VALUES(?,?)", (tid, s))

    def name(self, pid):
        return (self.wert("SELECT name FROM person WHERE id=?", pid) or "") if pid else ""

    def darf_pruefen(self, ich, t):
        if t["wer"] == ich["id"]:
            return False
        if ich["rolle"] == "eltern":
            return True
        macher = self.eins("SELECT rolle FROM person WHERE id=?", t["wer"]) if t["wer"] else None
        return t["von"] == ich["id"] and bool(macher) and macher["rolle"] == "eltern"

    def handeln(self, ich, d):
        t, tun, gross = self.ticket(d), d.get("tun"), ich["rolle"] == "eltern"
        mein, st = t["wer"] == ich["id"], t["status"]
        erg = {}

        def auf(status, **f):
            f.update(status=status, geaendert=jetzt())
            self.db.execute("UPDATE ticket SET " + ",".join(f"{k}=?" for k in f) + " WHERE id=?", (*f.values(), t["id"]))

        if tun == "nehmen":
            if st != "neu" or t["wer"]:
                raise Fehler("Da war jemand schneller.", 409)
            self.wer_gueltig(ich["id"], t["nur_gross"])
            auf("angenommen", wer=ich["id"])
            self.notiz(t["id"], ich["id"], "genommen")
        elif tun == "start":
            if not mein or st not in ("angenommen", "pruefen"):
                raise Fehler("Das geht gerade nicht.", 409)
            auf("arbeit")
            self.notiz(t["id"], ich["id"], "start")
        elif tun == "abgeben":
            if not (mein or gross) or st not in ("angenommen", "arbeit"):
                raise Fehler("Das geht gerade nicht.", 409)
            auf("neu", wer=None)
            self.notiz(t["id"], ich["id"], "abgegeben")
        elif tun == "warten":
            if not (mein or gross) or st != "arbeit":
                raise Fehler("Das geht gerade nicht.", 409)
            auf("angenommen")
        elif tun == "fertig":
            if not mein or st not in ("angenommen", "arbeit"):
                raise Fehler("Das geht gerade nicht.", 409)
            if gross and (t["von"] in (ich["id"], None) or not self.wert("SELECT COUNT(*) FROM person WHERE id=? AND aktiv=1", t["von"])):
                self.abschliessen(t, ich)
                erg["abgerissen"] = True
            else:
                auf("pruefen")
                self.notiz(t["id"], ich["id"], "fertig")
                for p in ([t["von"]] if gross else self.eltern()):
                    if p != ich["id"]:
                        self.melde(p, "Passt es so?", f"{ich['name']} ist fertig: {t['titel']}", t["id"], [("passt", t["id"], "Passt so")])
        elif tun == "passt":
            if st != "pruefen" or not self.darf_pruefen(ich, t):
                raise Fehler("Dieses Ticket kannst du nicht freigeben.", 403)
            kind = self.wert("SELECT rolle FROM person WHERE id=?", t["wer"]) == "kind"
            bonus, warum = (zahl(d, "bonus", 0, BONUS_MAX, 0), wort(d, "warum", 200)) if kind else (0, "")
            if not bonus:
                warum = ""
            self.abschliessen(t, ich, bonus, warum)
            if kind and (t["knochen"] or bonus):
                k = f" Du bekommst {t['knochen'] + bonus} Knochen" + (f", davon {bonus} Bonus." if bonus else ".")
                if warum:
                    k += f" {ich['name']}: „{warum}“"
            else:
                k = ""
            self.melde(t["wer"], "Gut gemacht!", f"{t['titel']} ist abgehakt." + k, t["id"])
            erg["abgerissen"] = True
        elif tun == "nochmal":
            if st != "pruefen" or not self.darf_pruefen(ich, t):
                raise Fehler("Dieses Ticket kannst du nicht zurückgeben.", 403)
            auf("arbeit")
            self.notiz(t["id"], ich["id"], "nochmal", wort(d, "text", 500))
            self.melde(t["wer"], "Noch nicht ganz: " + t["titel"], wort(d, "text", 500) or f"{ich['name']} möchte noch etwas geändert haben.", t["id"])
        elif tun == "oeffnen":
            self.nur_gross(ich)
            if st != "fertig":
                raise Fehler("Das geht gerade nicht.", 409)
            aktiv = t["wer"] and self.wert("SELECT aktiv FROM person WHERE id=?", t["wer"])
            auf("angenommen" if aktiv else "neu", wer=t["wer"] if aktiv else None, fertig=None)
            self.notiz(t["id"], ich["id"], "geoeffnet")
        elif tun == "loeschen":
            if not (gross or (t["von"] == ich["id"] and st == "neu")):
                raise Fehler("Löschen dürfen nur Eltern.", 403)
            self.ticket_weg(t)
        elif tun == "herzen":
            self.db.execute("INSERT INTO wichtig VALUES(?,?,?) ON CONFLICT(ticket,person) DO UPDATE SET herzen=excluded.herzen", (t["id"], ich["id"], zahl(d, "herzen", 0, 5)))
        elif tun == "kommentar":
            self.notiz(t["id"], ich["id"], "kommentar", wort(d, "text", 1000, True, "Der Kommentar"))
            self.db.execute("UPDATE ticket SET geaendert=? WHERE id=?", (jetzt(), t["id"]))
            for p in {t["wer"], t["von"]} - {ich["id"], None}:
                self.melde(p, f"{ich['name']} zu: {t['titel']}", wort(d, "text", 1000), t["id"])
        elif tun in ("schritt", "schritt_neu", "schritt_weg"):
            if not (gross or mein or t["von"] == ich["id"]) or st == "fertig":
                raise Fehler("Das geht gerade nicht.", 403)
            if tun == "schritt_neu":
                if self.wert("SELECT COUNT(*) FROM schritt WHERE ticket=?", t["id"]) >= 30:
                    raise Fehler("Höchstens 30 Schritte.")
                self.db.execute("INSERT INTO schritt(ticket,text) VALUES(?,?)", (t["id"], wort(d, "text", 140, True, "Der Schritt")))
            elif tun == "schritt":
                self.db.execute("UPDATE schritt SET ok=? WHERE id=? AND ticket=?", (1 if d.get("ok") is True else 0, zahl(d, "schritt", 1, 10**12), t["id"]))
            else:
                self.db.execute("DELETE FROM schritt WHERE id=? AND ticket=?", (zahl(d, "schritt", 1, 10**12), t["id"]))
        else:
            raise Fehler("Unbekannte Aktion.")
        return erg

    def ticket_weg(self, t):
        for tab in ("schritt", "verlauf", "wichtig", "helfer"):
            self.db.execute(f"DELETE FROM {tab} WHERE ticket=?", (t["id"],))
        self.db.execute("DELETE FROM bitte WHERE ticket=? OR gegen=?", (t["id"], t["id"]))
        self.db.execute("DELETE FROM ticket WHERE id=?", (t["id"],))
        self.foto_weg(t["foto"])

    def abschliessen(self, t, ich, bonus=0, warum=""):
        n = jetzt()
        self.db.execute("UPDATE ticket SET status='fertig', fertig=?, geaendert=? WHERE id=?", (n, n, t["id"]))
        self.db.execute("UPDATE schritt SET ok=1 WHERE ticket=?", (t["id"],))
        p = self.eins("SELECT * FROM person WHERE id=?", t["wer"])
        bonus = bonus if p and p["rolle"] == "kind" else 0
        self.notiz(t["id"], ich["id"], "passt", (f"Bonus: {bonus}" + (f". {warum}" if warum else "")) if bonus else "")
        if bonus:
            self.db.execute("UPDATE ticket SET bonus=?, bonus_text=? WHERE id=?", (bonus, warum, t["id"]))
        if p and p["rolle"] == "kind" and t["knochen"]:
            self.db.execute("INSERT OR IGNORE INTO konto(person,menge,grund,bild,ticket,zeit) VALUES(?,?,?,?,?,?)", (p["id"], t["knochen"], t["titel"], t["bild"], t["id"], n))
        if bonus and not self.wert("SELECT COUNT(*) FROM konto WHERE bonus_fuer=?", t["id"]):
            self.db.execute("INSERT INTO konto(person,menge,grund,bild,zeit,bonus_fuer,notiz,von) VALUES(?,?,?,?,?,?,?,?)", (p["id"], bonus, "Bonus: " + t["titel"], t["bild"], n, t["id"], warum, ich["id"]))
        if p:
            self.trophaeen_pruefen(p)
        for h in self.alle("SELECT h.person FROM helfer h JOIN person x ON x.id=h.person WHERE h.ticket=? AND h.bezahlt=0", t["id"]):
            hp = self.eins("SELECT * FROM person WHERE id=?", h["person"])
            if hp["rolle"] == "kind" and t["knochen"]:
                self.db.execute("INSERT INTO konto(person,menge,grund,bild,zeit) VALUES(?,?,?,?,?)", (hp["id"], (t["knochen"] + 1) // 2, "Geholfen: " + t["titel"], t["bild"], n))
            self.db.execute("UPDATE helfer SET bezahlt=1 WHERE ticket=? AND person=?", (t["id"], hp["id"]))
            self.trophaeen_pruefen(hp)

    def trophaeen_pruefen(self, p):
        for tr in self.trophaeen(p):
            if tr["n"] >= tr["ziel"]:
                self.db.execute("INSERT OR IGNORE INTO trophaee(person,schluessel,zeit) VALUES(?,?,?)", (p["id"], tr["k"], jetzt()))

    def trophaeen(self, p):
        q = lambda wo, *a: self.wert(f"SELECT COUNT(*) FROM ticket WHERE wer=? AND status='fertig' AND ({wo})", p["id"], *a)
        stand = {
            "erstes": lambda: q("1"), "zehn": lambda: q("1"), "legende": lambda: q("1"),
            "tonne": lambda: q("bild='1f5d1-fe0f'"), "ordnung": lambda: q("kat='aufraeumen'"), "woche": lambda: q("fertig>=?", woche_ab()),
            "sammler": lambda: self.wert("SELECT COALESCE(SUM(menge),0) FROM konto WHERE person=? AND menge>0", p["id"]),
            "feuerwehr": lambda: q("eilig=2"), "heimwerker": lambda: q("kat='kaputt'"), "wunsch": lambda: q("kat='wunsch'"),
            "puenktlich": lambda: q("bis IS NOT NULL AND date(fertig,'unixepoch','localtime')<=bis"),
            "helfer": lambda: self.wert("SELECT COUNT(*) FROM helfer WHERE person=? AND bezahlt=1", p["id"]),
            "einkauf": lambda: self.wert("SELECT COUNT(*) FROM einkauf WHERE ok_von=? AND ok=1", p["id"]),
        }
        hat = {r["schluessel"]: r["zeit"] for r in self.alle("SELECT * FROM trophaee WHERE person=?", p["id"])}
        return [{"k": k, "titel": ti, "text": tx, "bild": b, "ziel": z, "n": min(z, stand[k]()), "seit": hat.get(k)}
                for k, ti, tx, b, z, w in TROPHAEEN if w in ("alle", p["rolle"])]

    # --- Fotos ---
    def foto_weg(self, f):
        if f:
            try:
                os.remove(os.path.join(FOTOS, os.path.basename(f)))
            except OSError:
                pass

    def foto(self, ich, tid, daten):
        t = self.ticket({"id": tid})
        if not (ich["rolle"] == "eltern" or ich["id"] in (t["von"], t["wer"])):
            raise Fehler("Fotos dürfen nur Eltern oder Beteiligte ändern.", 403)
        if daten[:3] == b"\xff\xd8\xff":
            end = "jpg"
        elif daten[:8] == b"\x89PNG\r\n\x1a\n":
            end = "png"
        elif daten[:4] == b"RIFF" and daten[8:12] == b"WEBP":
            end = "webp"
        else:
            raise Fehler("Bitte ein Foto als JPG, PNG oder WebP wählen.")
        name = f"{tid}-{secrets.token_hex(8)}.{end}"
        with open(os.path.join(FOTOS, name), "wb") as f:
            f.write(daten)
        self.db.execute("UPDATE ticket SET foto=?, geaendert=? WHERE id=?", (name, jetzt(), tid))
        self.foto_weg(t["foto"])
        self.notiz(tid, ich["id"], "foto")

    # --- Belohnungen ---
    def guthaben(self, pid):
        return (self.wert("SELECT COALESCE(SUM(menge),0) FROM konto WHERE person=?", pid)
                - self.wert("SELECT COALESCE(SUM(preis),0) FROM einloesung WHERE person=? AND status='offen'", pid))

    def belohnung_speichern(self, ich, d):
        self.nur_gross(ich)
        w = (wort(d, "titel", 60, True, "Der Name"), symbol(d.get("bild")), zahl(d, "preis", 1, 999))
        if d.get("id") is not None:
            self.db.execute("UPDATE belohnung SET titel=?,bild=?,preis=? WHERE id=?", (*w, zahl(d, "id", 1, 10**9)))
        else:
            self.db.execute("INSERT INTO belohnung(titel,bild,preis) VALUES(?,?,?)", w)

    def belohnung_weg(self, ich, d):
        self.nur_gross(ich)
        self.db.execute("DELETE FROM belohnung WHERE id=?", (zahl(d, "id", 1, 10**9),))

    def einloesen(self, ich, d):
        if ich["rolle"] != "kind":
            raise Fehler("Belohnungen sind für die Kinder.", 403)
        b = self.eins("SELECT * FROM belohnung WHERE id=?", zahl(d, "id", 1, 10**9))
        if not b:
            raise Fehler("Diese Belohnung gibt es nicht mehr.", 404)
        if self.guthaben(ich["id"]) < b["preis"]:
            raise Fehler("Dafür fehlen dir noch Knochen.", 409)
        self.db.execute("INSERT INTO einloesung(person,titel,bild,preis,status,zeit) VALUES(?,?,?,?,'offen',?)", (ich["id"], b["titel"], b["bild"], b["preis"], jetzt()))
        nr = self.wert("SELECT last_insert_rowid()")
        for p in self.eltern():
            self.melde(p, f"{ich['name']} möchte einlösen", f"{b['titel']} für {b['preis']} Knochen", knoepfe=[("erlauben", nr, "Erlauben"), ("ablehnen", nr, "Heute nicht")])

    def entscheiden(self, ich, d):
        x = self.eins("SELECT * FROM einloesung WHERE id=? AND status='offen'", zahl(d, "id", 1, 10**9))
        if not x:
            raise Fehler("Das ist schon entschieden.", 409)
        ok = d.get("ok") is True
        if not (ich["rolle"] == "eltern" or (x["person"] == ich["id"] and not ok)):
            raise Fehler("Das dürfen nur Eltern.", 403)
        self.db.execute("UPDATE einloesung SET status=?, durch=? WHERE id=?", ("ja" if ok else "nein", ich["id"], x["id"]))
        if ok:
            self.db.execute("INSERT INTO konto(person,menge,grund,bild,zeit,gesehen) VALUES(?,?,?,?,?,1)", (x["person"], -x["preis"], x["titel"], x["bild"], jetzt()))
        if x["person"] != ich["id"]:
            self.melde(x["person"], "Erlaubt: " + x["titel"] if ok else "Heute leider nicht", f"{ich['name']} wünscht viel Spaß!" if ok else f"{x['titel']} geht heute nicht. Deine Knochen hast du noch.")

    # --- Wiederholungen ---
    def wdh_speichern(self, ich, d):
        self.nur_gross(ich)
        if d.get("einheit") not in ("tag", "woche", "monat"):
            raise Fehler("Bitte wählen, wie oft.")
        kat = d.get("kat") if d.get("kat") in KATEGORIEN else "anderes"
        n = tag_(d.get("naechst"))
        if not n:
            raise Fehler("Bitte den ersten Tag wählen.")
        if n < heute().isoformat():
            raise Fehler("Der erste Tag liegt in der Vergangenheit.")
        leute, ng = d.get("leute") or [], 1 if d.get("nur_gross") is True else 0
        if not isinstance(leute, list) or len(leute) > 12:
            raise Fehler("Ungültige Personen.")
        for p in leute:
            self.wer_gueltig(p, ng)
            if p is None:
                raise Fehler("Ungültige Personen.")
        s = [x for x in (wort({"s": x}, "s", 140, name="Der Schritt") for x in (d.get("schritte") or [])[:30]) if x]
        w = dict(titel=wort(d, "titel", 120, True, "Der Titel"), bild=symbol(d.get("bild")), kat=kat, raum=wort(d, "raum", 40), knochen=zahl(d, "knochen", 0, 5, 1), nur_gross=ng,
                 alle=zahl(d, "alle", 1, 60, 1), einheit=d["einheit"], tag=date.fromisoformat(n).day, naechst=n, leute=json.dumps(leute), schritte=json.dumps(s, ensure_ascii=False))
        if d.get("id") is not None:
            alt = self.eins("SELECT * FROM wdh WHERE id=?", zahl(d, "id", 1, 10**9))
            if not alt:
                raise Fehler("Diese Wiederholung gibt es nicht mehr.", 404)
            if alt["naechst"] == n:
                w["tag"] = alt["tag"]
            if alt["leute"] != w["leute"]:
                w["dran"] = 0
            self.db.execute("UPDATE wdh SET " + ",".join(k + "=?" for k in w) + " WHERE id=?", (*w.values(), alt["id"]))
        else:
            self.db.execute(f"INSERT INTO wdh({','.join(w)}) VALUES({','.join('?' * len(w))})", tuple(w.values()))
        self.faellige()

    def wdh_weg(self, ich, d):
        self.nur_gross(ich)
        i = zahl(d, "id", 1, 10**9)
        self.db.execute("DELETE FROM wdh WHERE id=?", (i,))
        self.db.execute("UPDATE ticket SET wdh=NULL WHERE wdh=?", (i,))

    def faellige(self):
        """Legt fällige Wiederholungen an. Ist das vorige Ticket noch offen, kommt kein zweites dazu."""
        neu = 0
        for w in self.alle("SELECT * FROM wdh WHERE naechst<=?", heute().isoformat()):
            tag, leute = date.fromisoformat(w["naechst"]), json.loads(w["leute"])
            # Termine im Urlaub fallen aus, ohne dass jemand seine Runde verliert.
            while tag <= heute() and self.urlaub(tag.isoformat()):
                tag = weiter(tag, w["alle"], w["einheit"], w["tag"])
            if tag > heute():
                self.db.execute("UPDATE wdh SET naechst=? WHERE id=?", (tag.isoformat(), w["id"]))
                continue
            if not self.wert("SELECT COUNT(*) FROM ticket WHERE wdh=? AND status!='fertig'", w["id"]):
                wer = leute[w["dran"] % len(leute)] if leute else None
                tid = self.db.execute("INSERT INTO ticket(titel,bild,kat,raum,status,wer,bis,knochen,nur_gross,wdh,erstellt,geaendert) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                                      (w["titel"], w["bild"], w["kat"], w["raum"], "angenommen" if wer else "neu", wer, tag.isoformat(), w["knochen"], w["nur_gross"], w["id"], jetzt(), jetzt())).lastrowid
                self.schritte_anlegen(tid, json.loads(w["schritte"]))
                self.notiz(tid, None, "wiederholung")
                w["dran"] = (w["dran"] + 1) % max(1, len(leute))
                neu += 1
            while tag <= heute():
                tag = weiter(tag, w["alle"], w["einheit"], w["tag"])
            self.db.execute("UPDATE wdh SET naechst=?, dran=? WHERE id=?", (tag.isoformat(), w["dran"], w["id"]))
        return neu

    def urlaub_noetig(self):
        u, h = self.einst("urlaub"), heute().isoformat()
        return bool(u) and (h > u["bis"] or bool(u.get("packliste")) and not u.get("gepackt") and (date.fromisoformat(u["von"]) - timedelta(days=3)).isoformat() <= h < u["von"])

    def urlaub_pflegen(self):
        """Drei Tage vorher kommt die Packliste, danach rutschen Fristen aus der Urlaubszeit auf den Tag nach der Rückkehr."""
        u = self.einst("urlaub")
        if not u:
            return
        h, von, bis = heute(), date.fromisoformat(u["von"]), date.fromisoformat(u["bis"])
        if u.get("packliste") and not u.get("gepackt") and von - timedelta(days=3) <= h < von:
            wann = jetzt()
            tid = self.db.execute("INSERT INTO ticket(titel,bild,kat,status,eilig,bis,knochen,erstellt,geaendert) VALUES(?,?,?,?,?,?,?,?,?)",
                                  ("Haus urlaubsfertig machen", "1f3d6-fe0f", "anderes", "neu", 1, (von - timedelta(days=1)).isoformat(), 2, wann, wann)).lastrowid
            self.schritte_anlegen(tid, PACKLISTE)
            self.notiz(tid, None, "wiederholung")
            self.setze("urlaub", {**u, "gepackt": True})
        if h > bis:
            self.db.execute("UPDATE ticket SET bis=? WHERE status!='fertig' AND bis BETWEEN ? AND ?", ((bis + timedelta(days=1)).isoformat(), u["von"], u["bis"]))
            self.db.execute("DELETE FROM einst WHERE k='urlaub'")

    # --- Einkaufsliste ---
    def einkauf(self, ich, d):
        tun = d.get("tun")
        if tun == "neu":
            text = re.sub(r"\s+", " ", wort(d, "text", 60, True, "Der Artikel"))
            if self.wert("SELECT COUNT(*) FROM einkauf WHERE ok=0 AND weg=0") >= 200:
                raise Fehler("Die Liste ist voll. Bitte erst etwas abhaken.")
            if self.wert("SELECT COUNT(*) FROM einkauf WHERE ok=0 AND weg=0 AND lower(text)=lower(?)", text):
                return {}
            self.db.execute("INSERT INTO einkauf(text,von,zeit) VALUES(?,?,?)", (text, ich["id"], jetzt()))
            self.db.execute("INSERT INTO einkauf_oft(k,text,n,zeit) VALUES(?,?,1,?) ON CONFLICT(k) DO UPDATE SET n=n+1, zeit=excluded.zeit", (text.lower(), text, jetzt()))
            return {}
        x = self.eins("SELECT * FROM einkauf WHERE id=? AND weg=0", zahl(d, "id", 1, 10**12))
        if not x:
            raise Fehler("Diesen Artikel gibt es nicht mehr.", 404)
        if tun == "ok":
            ok = d.get("ok") is True
            self.db.execute("UPDATE einkauf SET ok=?, ok_von=?, ok_zeit=? WHERE id=?", (int(ok), ich["id"] if ok else None, jetzt() if ok else None, x["id"]))
            if ok:
                self.trophaeen_pruefen(ich)
        elif tun == "weg":
            if not (ich["rolle"] == "eltern" or x["von"] == ich["id"] or x["ok"]):
                raise Fehler("Das hat jemand anderes aufgeschrieben.", 403)
            self.db.execute("DELETE FROM einkauf WHERE id=?" if not x["ok"] else "UPDATE einkauf SET weg=1 WHERE id=?", (x["id"],))
        elif tun == "aufraeumen":
            self.db.execute("UPDATE einkauf SET weg=1 WHERE ok=1")
        else:
            raise Fehler("Unbekannte Aktion.")
        return {}

    def einkauf_stand(self):
        liste = self.alle("SELECT id,text,von,ok,ok_von FROM einkauf WHERE weg=0 AND (ok=0 OR ok_zeit>=?) ORDER BY ok, id", jetzt() - 86400)
        offen = {x["text"].lower() for x in liste if not x["ok"]}
        oft = [r["text"] for r in self.alle("SELECT text FROM einkauf_oft WHERE n>=2 ORDER BY n DESC, zeit DESC LIMIT 24") if r["text"].lower() not in offen][:10]
        return {"liste": liste, "oft": oft}

    # --- Tauschen und Helfen ---
    def bitte_ok(self, b):
        """Gilt die Frage noch? Das Ticket muss noch bei der fragenden Person liegen."""
        t = self.eins("SELECT * FROM ticket WHERE id=?", b["ticket"])
        if not t or t["wer"] != b["von"] or t["status"] not in ("angenommen", "arbeit"):
            return False
        if b["art"] == "tausch":
            u = self.eins("SELECT * FROM ticket WHERE id=?", b["gegen"])
            return bool(u) and u["wer"] == b["an"] and u["status"] in ("angenommen", "arbeit")
        return True

    def bitte(self, ich, d):
        art = d.get("art")
        if art not in ("helfen", "uebernehmen", "tausch"):
            raise Fehler("Bitte wählen, worum du bittest.")
        t = self.ticket({"id": d.get("ticket")})
        if t["wer"] != ich["id"] or t["status"] not in ("angenommen", "arbeit"):
            raise Fehler("Nur wer ein Ticket gerade macht, kann dabei um etwas bitten.", 403)
        an = self.eins("SELECT * FROM person WHERE id=? AND aktiv=1", zahl(d, "an", 1, 10**9))
        if not an or an["id"] == ich["id"]:
            raise Fehler("Diese Person gibt es nicht.")
        if t["nur_gross"] and an["rolle"] == "kind":
            raise Fehler("Dieses Ticket ist nur für Erwachsene.")
        u = None
        if art == "tausch":
            u = self.eins("SELECT * FROM ticket WHERE id=?", zahl(d, "gegen", 1, 10**12))
            if not u or u["wer"] != an["id"] or u["status"] not in ("angenommen", "arbeit"):
                raise Fehler("Dieses Ticket gehört nicht (mehr) zu " + an["name"] + ".", 409)
            if u["nur_gross"] and ich["rolle"] == "kind":
                raise Fehler("Dieses Ticket ist nur für Erwachsene.")
        for i in [t["id"]] + ([u["id"]] if u else []):
            if self.wert("SELECT COUNT(*) FROM bitte WHERE status='offen' AND (ticket=? OR gegen=?)", i, i):
                raise Fehler("Dazu läuft schon eine Frage.", 409)
        if self.wert("SELECT COUNT(*) FROM bitte WHERE status='offen' AND von=?", ich["id"]) >= 10:
            raise Fehler("Du hast schon viele offene Fragen.")
        text = wort(d, "text", 200)
        nr = self.db.execute("INSERT INTO bitte(art,ticket,von,an,gegen,text,status,zeit) VALUES(?,?,?,?,?,?,'offen',?)", (art, t["id"], ich["id"], an["id"], u["id"] if u else None, text, jetzt())).lastrowid
        kopf, satz = {"helfen": (f"{ich['name']} braucht Hilfe", f"Hilfst du bei „{t['titel']}“?"),
                      "uebernehmen": (f"{ich['name']} möchte etwas abgeben", f"Übernimmst du „{t['titel']}“?"),
                      "tausch": (f"{ich['name']} möchte tauschen", f"„{t['titel']}“ gegen dein „{u['titel'] if u else ''}“?")}[art]
        self.melde(an["id"], kopf, satz + (f" „{text}“" if text else ""), t["id"], [("zusagen", nr, "Klar!"), ("absagen", nr, "Lieber nicht")])
        return {"id": nr}

    def antworten(self, ich, d):
        b = self.eins("SELECT * FROM bitte WHERE id=? AND status='offen'", zahl(d, "id", 1, 10**9))
        if not b:
            raise Fehler("Dazu ist schon geantwortet.", 409)
        if b["an"] != ich["id"]:
            raise Fehler("Die Frage ging an jemand anderen.", 403)
        t = self.eins("SELECT * FROM ticket WHERE id=?", b["ticket"])
        if d.get("ok") is not True:
            self.db.execute("UPDATE bitte SET status='nein' WHERE id=?", (b["id"],))
            if t:
                self.melde(b["von"], f"{ich['name']} kann gerade nicht", f"Es ging um „{t['titel']}“.", t["id"])
            return
        if not self.bitte_ok(b):
            self.db.execute("DELETE FROM bitte WHERE id=?", (b["id"],))
            raise Fehler("Das hat sich schon erledigt.", 409)
        wer = self.name(b["von"])
        if b["art"] == "helfen":
            if t["nur_gross"]:
                self.wer_gueltig(ich["id"], 1)
            self.db.execute("INSERT OR IGNORE INTO helfer(ticket,person) VALUES(?,?)", (t["id"], ich["id"]))
            self.notiz(t["id"], ich["id"], "hilft")
            self.db.execute("UPDATE ticket SET geaendert=? WHERE id=?", (jetzt(), t["id"]))
            self.melde(b["von"], f"{ich['name']} hilft dir", f"Bei „{t['titel']}“. Das zählt auch für {ich['name']}.", t["id"])
        else:
            self.wer_gueltig(ich["id"], t["nur_gross"])
            self.db.execute("UPDATE ticket SET wer=?, status='angenommen', geaendert=? WHERE id=?", (ich["id"], jetzt(), t["id"]))
            self.notiz(t["id"], ich["id"], "uebernommen", wer)
            if b["art"] == "tausch":
                u = self.eins("SELECT * FROM ticket WHERE id=?", b["gegen"])
                self.wer_gueltig(b["von"], u["nur_gross"])
                self.db.execute("UPDATE ticket SET wer=?, status='angenommen', geaendert=? WHERE id=?", (b["von"], jetzt(), u["id"]))
                self.notiz(u["id"], b["von"], "getauscht", ich["name"])
                self.melde(b["von"], f"Getauscht mit {ich['name']}", f"Du machst jetzt „{u['titel']}“.", u["id"])
            else:
                self.melde(b["von"], f"{ich['name']} übernimmt", f"„{t['titel']}“ ist nicht mehr deins.", t["id"])
        self.db.execute("UPDATE bitte SET status='ja' WHERE id=?", (b["id"],))

    def bitte_weg(self, ich, d):
        n = self.db.execute("DELETE FROM bitte WHERE id=? AND von=? AND status='offen'", (zahl(d, "id", 1, 10**9), ich["id"])).rowcount
        if not n:
            raise Fehler("Dazu ist schon geantwortet.", 409)

    def bitten_fuer(self, ich):
        return [b for b in self.alle("SELECT * FROM bitte WHERE status='offen' AND (an=? OR von=?) ORDER BY id", ich["id"], ich["id"]) if self.bitte_ok(b)]

    # --- Familienrat ---
    def rat_einst(self):
        return {**RAT_VOR, **(self.einst("rat") or {})}

    def rat(self, ich, d):
        tun = d.get("tun")
        if tun == "thema":
            if self.wert("SELECT COUNT(*) FROM rat_thema WHERE rat IS NULL") >= 40:
                raise Fehler("Die Themenliste ist voll. Bitte erst im Rat abhaken.")
            self.db.execute("INSERT INTO rat_thema(text,von,zeit) VALUES(?,?,?)", (wort(d, "text", 120, True, "Das Thema"), ich["id"], jetzt()))
            return
        if tun == "beenden":
            self.nur_gross(ich)
            w = woche_tag()
            if self.wert("SELECT COUNT(*) FROM rat WHERE woche=?", w):
                raise Fehler("Der Familienrat dieser Woche ist schon abgeschlossen.", 409)
            b = self.rat_bilanz()
            themen = self.wert("SELECT COUNT(*) FROM rat_thema WHERE rat IS NULL AND besprochen=1")
            self.db.execute("INSERT INTO rat(woche,zeit,von,notiz,bilanz) VALUES(?,?,?,?,?)", (w, jetzt(), ich["id"], wort(d, "notiz", 500, name="Die Notiz"), json.dumps({**b, "themen": themen}, ensure_ascii=False)))
            self.db.execute("UPDATE rat_thema SET rat=? WHERE rat IS NULL AND besprochen=1", (w,))
            return
        x = self.eins("SELECT * FROM rat_thema WHERE id=? AND rat IS NULL", zahl(d, "id", 1, 10**12))
        if not x:
            raise Fehler("Dieses Thema gibt es nicht mehr.", 404)
        if tun == "ok":
            self.nur_gross(ich)
            self.db.execute("UPDATE rat_thema SET besprochen=? WHERE id=?", (int(d.get("ok") is True), x["id"]))
        elif tun == "weg":
            if not (ich["rolle"] == "eltern" or x["von"] == ich["id"]):
                raise Fehler("Das Thema hat jemand anderes aufgeschrieben.", 403)
            self.db.execute("DELETE FROM rat_thema WHERE id=?", (x["id"],))
        else:
            raise Fehler("Unbekannte Aktion.")

    def rat_bilanz(self):
        w = woche_ab()
        return {"geschafft": self.wert("SELECT COUNT(*) FROM ticket WHERE status='fertig' AND fertig>=?", w), "neu": self.wert("SELECT COUNT(*) FROM ticket WHERE erstellt>=?", w),
                "knochen": self.wert("SELECT COALESCE(SUM(menge),0) FROM konto WHERE menge>0 AND zeit>=?", w), "brennt": self.wert("SELECT COUNT(*) FROM ticket WHERE status!='fertig' AND eilig=2"),
                "ueberfaellig": 0 if self.urlaub() else self.wert("SELECT COUNT(*) FROM ticket WHERE status!='fertig' AND bis IS NOT NULL AND bis<?", heute().isoformat())}

    def rat_stand(self):
        e, w = self.rat_einst(), woche_tag()
        h = self.eins("SELECT * FROM rat WHERE woche=?", w)
        if h:
            h["bilanz"] = json.loads(h["bilanz"])
        jetzt_min = datetime.now().hour * 60 + datetime.now().minute
        dran = bool(e["an"]) and not h and (heute().weekday() == e["tag"] and jetzt_min >= minuten(e["zeit"]) - 60)
        historie = []
        for r in self.alle("SELECT * FROM rat ORDER BY woche DESC LIMIT 5"):
            historie.append({"woche": r["woche"], "zeit": r["zeit"], "notiz": r["notiz"], "bilanz": json.loads(r["bilanz"]), "themen": [x["text"] for x in self.alle("SELECT text FROM rat_thema WHERE rat=? ORDER BY id", r["woche"])]})
        return {**e, "tagname": TAGE[e["tag"]], "dran": dran, "gehalten": h, "bilanz": self.rat_bilanz(), "historie": historie,
                "themen": self.alle("SELECT id,text,von,besprochen FROM rat_thema WHERE rat IS NULL ORDER BY besprochen, id"),
                "trophaeen": self.alle("SELECT t.person, t.schluessel AS k FROM trophaee t JOIN person p ON p.id=t.person WHERE p.aktiv=1 AND t.zeit>=? ORDER BY t.zeit", woche_ab())}

    def rat_faellig(self):
        e, n = self.rat_einst(), datetime.now()
        return bool(e["an"]) and n.weekday() == e["tag"] and self.einst("rat_erinnert") != heute().isoformat()

    def rat_erinnern(self):
        e = self.rat_einst()
        n = datetime.now()
        if not e["an"] or n.weekday() != e["tag"] or self.urlaub() or self.einst("rat_erinnert") == heute().isoformat():
            return
        ab = minuten(e["zeit"])
        if not ab - 30 <= n.hour * 60 + n.minute < ab + 180:
            return
        self.setze("rat_erinnert", heute().isoformat())
        if self.wert("SELECT COUNT(*) FROM rat WHERE woche=?", woche_tag()):
            return
        t = self.wert("SELECT COUNT(*) FROM rat_thema WHERE rat IS NULL")
        for p in self.alle("SELECT id FROM person WHERE aktiv=1"):
            self.melde(p["id"], "Familienrat", f"Um {e['zeit']} Uhr ist Familienrat. " + (f"{t} Themen stehen auf der Liste." if t != 1 else "Ein Thema steht auf der Liste."), art="rat")

    # --- Tickets aus Home Assistant ---
    def ha_schluessel(self, ich, d):
        self.nur_gross(ich)
        if d.get("weg") is True:
            self.db.execute("DELETE FROM einst WHERE k='hakey'")
            return {}
        k = "tk_" + secrets.token_urlsafe(30)
        self.setze("hakey", {"hash": hashlib.sha256(k.encode()).hexdigest(), "seit": jetzt()})
        return {"schluessel": k}

    def ha_pruefen(self, kopf):
        """Prüft den Zugangsschlüssel von Home Assistant. Wer ihn nicht kennt, kommt nicht weiter."""
        n, bis = self.ha_fehl
        if bis > time.time():
            raise Fehler("Zu viele falsche Schlüssel. Bitte kurz warten.", 429)
        k = self.einst("hakey")
        m = re.fullmatch(r"Bearer (tk_[A-Za-z0-9_-]{20,80})", kopf or "")
        if not (k and m and hmac.compare_digest(hashlib.sha256(m[1].encode()).hexdigest(), k["hash"])):
            n += 1
            self.ha_fehl = (n, time.time() + 60 if n % 5 == 0 else 0)
            raise Fehler("Der Schlüssel stimmt nicht.", 401)
        self.ha_fehl = (0, 0)

    def ha_ticket(self, kopf, d):
        """Home Assistant legt per Zugangsschlüssel Tickets an."""
        self.ha_pruefen(kopf)
        quelle = wort(d, "quelle", 60, name="Die Quelle")
        if d.get("tun") == "weg":
            t = self.eins("SELECT * FROM ticket WHERE quelle=? AND status!='fertig' ORDER BY id DESC", quelle) if quelle else None
            if not t:
                return {"weg": False}
            if t["status"] in ("neu", "angenommen"):
                self.ticket_weg(t)
                return {"weg": True}
            self.notiz(t["id"], None, "ha", "hat sich erledigt")
            return {"weg": False}
        titel = wort(d, "titel", 120, True, "Der Titel")
        if quelle:
            alt = self.wert("SELECT id FROM ticket WHERE quelle=? AND status!='fertig'", quelle)
            if alt:
                return {"id": alt, "doppelt": True}
        kat = d.get("kat", "anderes")
        if kat not in KATEGORIEN:
            raise Fehler("Diese Art von Ticket gibt es nicht.")
        ng = 1 if d.get("nur_gross") is True else 0
        wer = d.get("wer")
        if isinstance(wer, str) and wer.strip():
            wer = self.wert("SELECT id FROM person WHERE aktiv=1 AND lower(name)=lower(?)", wer.strip())
            if not wer:
                raise Fehler("Diese Person gibt es nicht.")
        wer = self.wer_gueltig(wer or None, ng)
        bis = d.get("bis")
        if d.get("in_tagen") is not None:
            bis = (heute() + timedelta(days=zahl(d, "in_tagen", 0, 365))).isoformat()
        bild = symbol(d["bild"]) if d.get("bild") else BILD_KAT[kat]
        w = jetzt()
        tid = self.db.execute("INSERT INTO ticket(titel,text,bild,kat,raum,status,eilig,wer,bis,knochen,nur_gross,quelle,erstellt,geaendert) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                              (titel, wort(d, "text", 2000, name="Die Beschreibung"), bild, kat, wort(d, "raum", 40), "angenommen" if wer else "neu", zahl(d, "eilig", 0, 2, 0), wer, tag_(bis),
                               zahl(d, "knochen", 0, 5, 1), ng, quelle or None, w, w)).lastrowid
        self.schritte_anlegen(tid, d.get("schritte"))
        self.notiz(tid, None, "ha")
        self.melde_ticket(tid, {"id": 0, "name": "Home Assistant"}, True)
        return {"id": tid}

    # --- Wandtablet in Strom & Wärme ---
    def tab_zaehler(self, p):
        """Kinder: ihre offenen Aufgaben. Eltern: was zum Nachschauen wartet."""
        if p["rolle"] == "eltern":
            return self.wert("SELECT COUNT(*) FROM ticket WHERE status='pruefen'")
        return self.wert("SELECT COUNT(*) FROM ticket WHERE wer=? AND status IN ('angenommen','arbeit')", p["id"])

    def tab_sitzung(self, d):
        tok = d.get("token")
        n = time.time()
        for h in [h for h, v in self.tabsitz.items() if v[1] < n]:
            del self.tabsitz[h]
        h = hashlib.sha256(tok.encode()).hexdigest() if isinstance(tok, str) and len(tok) < 100 else ""
        v = self.tabsitz.get(h)
        p = self.eins("SELECT * FROM person WHERE id=? AND aktiv=1", v[0]) if v else None
        if not p:
            self.tabsitz.pop(h, None)
            raise Fehler("Du wurdest abgemeldet.", 401)
        v[1] = n + v[2]  # Jede Anfrage verlängert die Zeit bis zum Abmelden.
        return h, p

    def tab_darf(self, p, t):
        """Kinder sehen nur ihre eigenen und noch freie Aufgaben. Eltern sehen alles."""
        if p["rolle"] == "eltern":
            return True
        return t["wer"] == p["id"] or (t["wer"] is None and t["status"] == "neu" and not t["nur_gross"])

    def tab_karte(self, p, t):
        mein = t["wer"] == p["id"]
        kann = []
        if t["status"] == "neu" and not t["wer"]:
            kann = ["nehmen"]
        elif mein and t["status"] == "angenommen":
            kann = ["start", "fertig", "schritt"]
        elif mein and t["status"] == "arbeit":
            kann = ["fertig", "schritt"]
        elif t["status"] == "pruefen" and p["rolle"] == "eltern" and self.darf_pruefen(p, t):
            kann = ["passt", "nochmal"]
        return {"id": t["id"], "titel": t["titel"], "bild": t["bild"], "kat": t["kat"], "raum": t["raum"], "status": t["status"], "wer": t["wer"],
                "wer_name": self.name(t["wer"]), "knochen": t["knochen"], "bis": t["bis"], "eilig": t["eilig"], "geaendert": t["geaendert"], "mein": mein, "kann": kann,
                "schritte": [{"id": x["id"], "text": x["text"], "ok": x["ok"]} for x in self.alle("SELECT id,text,ok FROM schritt WHERE ticket=? ORDER BY id", t["id"])]}

    def ha_tablet(self, kopf, d):
        """Das Wandtablet in Strom & Wärme fragt Tikko. Jede Regel gilt hier auf dem Server, nicht nur auf dem Bildschirm."""
        self.ha_pruefen(kopf)
        tun = d.get("tun")
        if tun == "stand":
            return {"version": VERSION, "offen": self.wert("SELECT COUNT(*) FROM ticket WHERE status!='fertig'"),
                    "nachschauen": self.wert("SELECT COUNT(*) FROM ticket WHERE status='pruefen'"),
                    "personen": [{"id": p["id"], "name": p["name"], "rolle": p["rolle"], "bild": p["bild"], "farbe": p["farbe"], "pin": bool(p["pin"])}
                                 for p in self.alle("SELECT * FROM person WHERE aktiv=1 ORDER BY id")]}
        if tun == "anmelden":
            p = self.eins("SELECT * FROM person WHERE id=? AND aktiv=1", zahl(d, "id", 1, 10**9))
            if not p:
                raise Fehler("Diese Person gibt es nicht.", 404)
            if p["rolle"] == "eltern" and not p["pin"]:
                raise Fehler(f"{p['name']} hat noch keine PIN. Bitte zuerst in Tikko eine PIN setzen.", 403)
            if not self.pin_ok(p, d.get("pin")):
                raise Fehler("Die PIN stimmt nicht.", 403)
            dauer = zahl(d, "eltern_s" if p["rolle"] == "eltern" else "kind_s", 15, 900, 60 if p["rolle"] == "eltern" else 45) + 5
            if len(self.tabsitz) >= 20:
                self.tabsitz.pop(min(self.tabsitz, key=lambda h: self.tabsitz[h][1]))
            tok = secrets.token_urlsafe(24)
            self.tabsitz[hashlib.sha256(tok.encode()).hexdigest()] = [p["id"], time.time() + dauer, dauer]
            return {"token": tok, "person": {"id": p["id"], "name": p["name"], "rolle": p["rolle"]}, "zaehler": self.tab_zaehler(p)}
        h, p = self.tab_sitzung(d)
        if tun == "abmelden":
            self.tabsitz.pop(h, None)
            return {}
        if tun == "liste":
            l = [self.tab_karte(p, t) for t in self.alle("SELECT * FROM ticket WHERE status!='fertig' ORDER BY eilig DESC, COALESCE(bis,'9999'), id")
                 if self.tab_darf(p, t)]
            return {"person": {"id": p["id"], "name": p["name"], "rolle": p["rolle"]}, "tickets": l, "zaehler": self.tab_zaehler(p)}
        if tun == "aktion":
            aktion_ = d.get("aktion")
            if aktion_ not in ("nehmen", "start", "fertig", "schritt") + (("passt", "nochmal") if p["rolle"] == "eltern" else ()):
                raise Fehler("Das geht am Wandtablet nicht.", 403)
            t = self.ticket(d)
            if not self.tab_darf(p, t):
                raise Fehler("Diese Aufgabe gehört dir nicht.", 403)
            erg = self.handeln(p, {k: d[k] for k in ("id", "schritt", "ok", "text") if k in d} | {"tun": aktion_})
            self.notiz(t["id"], p["id"], "wand")
            return {**erg, "zaehler": self.tab_zaehler(p)}
        raise Fehler("Unbekannte Aktion.")

    def aufraeumen(self):
        """Einmal am Tag: Altes wegräumen."""
        if self.einst("aufgeraeumt") == heute().isoformat():
            return
        self.setze("aufgeraeumt", heute().isoformat())
        n = jetzt()
        self.db.execute("DELETE FROM bitte WHERE (status='offen' AND zeit<?) OR (status!='offen' AND zeit<?)", (n - 14 * 86400, n - 7 * 86400))
        self.db.execute("DELETE FROM einkauf WHERE zeit<?", (n - 400 * 86400,))
        self.db.execute("DELETE FROM helfer WHERE ticket NOT IN (SELECT id FROM ticket)")

    # --- Einstellungen ---
    def einstellungen(self, ich, d):
        self.nur_gross(ich)
        if "raeume" in d:
            r = d["raeume"]
            if not isinstance(r, list) or len(r) > 30:
                raise Fehler("Höchstens 30 Räume.")
            self.setze("raeume", [x for x in dict.fromkeys(wort({"s": x}, "s", 40, name="Der Raum") for x in r) if x])
        if "urlaub" in d:
            x = d["urlaub"]
            if x is None:
                self.db.execute("DELETE FROM einst WHERE k='urlaub'")
            else:
                von, bis = tag_(x.get("von")) if isinstance(x, dict) else None, tag_(x.get("bis")) if isinstance(x, dict) else None
                if not von or not bis or bis < von:
                    raise Fehler("Bitte den ersten und den letzten Urlaubstag wählen.")
                if bis < heute().isoformat():
                    raise Fehler("Dieser Urlaub ist schon vorbei.")
                if date.fromisoformat(bis) - date.fromisoformat(von) > timedelta(days=90):
                    raise Fehler("Länger als 90 Tage geht nicht.")
                alt = self.einst("urlaub") or {}
                self.setze("urlaub", {"von": von, "bis": bis, "packliste": x.get("packliste") is True, "gepackt": bool(alt.get("gepackt")) and alt.get("von") == von})
                self.urlaub_pflegen()
        if "ruhebild" in d:
            x = d["ruhebild"] if isinstance(d["ruhebild"], dict) else {}
            if not all(isinstance(x.get(k), str) and re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", x[k]) for k in ("von", "bis")):
                raise Fehler("Bitte beide Uhrzeiten angeben.")
            self.setze("ruhebild", {"von": x["von"], "bis": x["bis"]})
        if "saison" in d:
            self.setze("saison", d["saison"] is True)
        if "rat" in d:
            x = d["rat"] if isinstance(d["rat"], dict) else {}
            if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", x.get("zeit") if isinstance(x.get("zeit"), str) else ""):
                raise Fehler("Bitte eine Uhrzeit angeben.")
            self.setze("rat", {"an": x.get("an") is True, "tag": zahl(x, "tag", 0, 6), "zeit": x["zeit"]})
        if "ziel" in d:
            z = d["ziel"] if isinstance(d["ziel"], dict) else {}
            alt = self.einst("ziel")
            self.setze("ziel", {"titel": wort(z, "titel", 60, True, "Das Ziel"), "bild": symbol(z.get("bild")), "anzahl": zahl(z, "anzahl", 1, 999), "ab": jetzt() if z.get("neu") is True else alt["ab"]})

    def gesehen(self, ich):
        self.db.execute("UPDATE konto SET gesehen=1 WHERE person=?", (ich["id"],))
        self.db.execute("UPDATE trophaee SET gesehen=1 WHERE person=?", (ich["id"],))

    # --- Ausgabe ---
    def oeffentlich(self):
        if not self.wert("SELECT COUNT(*) FROM person"):
            return {"einrichten": True, "version": VERSION}
        return {"anmelden": True, "version": VERSION, "personen": self.alle("SELECT id,name,rolle,bild,farbe,pin IS NOT NULL AS pin FROM person WHERE aktiv=1 ORDER BY id")}

    def zustand(self, ich):
        self_aus = {"rev": self.stand(), "version": VERSION, "heute": heute().isoformat(), "ich": ich["id"], "raeume": self.einst("raeume", []),
                    "urlaub": self.einst("urlaub"), "urlaub_jetzt": self.urlaub(), "ruhebild": self.einst("ruhebild", {"von": "21:30", "bis": "06:00"})}
        if ich["rolle"] == "tablet":
            self_aus["tablet"] = True
        ab, w = jetzt() - 21 * 86400, woche_ab()
        leute = self.alle("SELECT id,name,rolle,bild,farbe,thema,aktiv,dienst,ruhe_von,ruhe_bis,pin IS NOT NULL AS pin FROM person ORDER BY id")
        for p in leute:
            p["woche"] = self.wert("SELECT COUNT(*) FROM ticket WHERE wer=? AND status='fertig' AND fertig>=?", p["id"], w)
            p["offen"] = self.wert("SELECT COUNT(*) FROM ticket WHERE wer=? AND status!='fertig'", p["id"])
            if p["aktiv"]:
                p["trophaeen"] = self.trophaeen(p)
            if p["rolle"] == "kind":
                p["knochen"] = self.guthaben(p["id"])
        ts = self.alle("SELECT * FROM ticket WHERE status!='fertig' OR fertig>=? ORDER BY eilig DESC, bis IS NULL, bis, id", ab)
        sch, hz = {}, {}
        for s in self.alle("SELECT s.* FROM schritt s JOIN ticket t ON t.id=s.ticket WHERE t.status!='fertig' OR t.fertig>=? ORDER BY s.id", ab):
            sch.setdefault(s["ticket"], []).append({"id": s["id"], "text": s["text"], "ok": s["ok"]})
        for x in self.alle("SELECT * FROM wichtig WHERE herzen>0"):
            hz.setdefault(x["ticket"], {})[x["person"]] = x["herzen"]
        hf = {}
        for x in self.alle("SELECT ticket,person FROM helfer ORDER BY rowid"):
            hf.setdefault(x["ticket"], []).append(x["person"])
        for t in ts:
            t["schritte"], t["herzen"], t["pruefbar"], t["helfer"] = sch.get(t["id"], []), hz.get(t["id"], {}), t["status"] == "pruefen" and self.darf_pruefen(ich, t), hf.get(t["id"], [])
        if ich["rolle"] == "eltern":
            self_aus["update"] = self.update_stand()
            ha = self.einst("ha")
            self_aus["ha"] = {"url": ha["url"], "adresse": ha["adresse"], **self.post.stand} if ha else None
            self_aus["tablets"] = self.wert("SELECT COUNT(*) FROM sitzung WHERE person=0 AND bis>?", jetzt())
            k = self.einst("hakey")
            self_aus["hakey"] = {"seit": k["seit"]} if k else None
        z = self.einst("ziel")
        z["n"] = self.wert("SELECT COUNT(*) FROM ticket WHERE status='fertig' AND fertig>=?", z["ab"])
        wd = self.alle("SELECT * FROM wdh ORDER BY naechst, id")
        for x in wd:
            x["leute"], x["schritte"] = json.loads(x["leute"]), json.loads(x["schritte"])
        self_aus.update(saison=self.einst("saison", True), einkauf=self.einkauf_stand(), bitten=self.bitten_fuer(ich) if ich["id"] else [], rat=self.rat_stand())
        self_aus.update(personen=leute, tickets=ts, ziel=z, wdh=wd, belohnungen=self.alle("SELECT * FROM belohnung ORDER BY preis, id"),
                        einloesungen=self.alle("SELECT * FROM einloesung WHERE (status='offen' OR zeit>=?) AND (?='eltern' OR person=?) ORDER BY id DESC", ab, ich["rolle"], ich["id"]),
                        neues={"knochen": self.alle("SELECT menge,grund,bild,ticket,bonus_fuer,notiz,von FROM konto WHERE person=? AND gesehen=0 AND menge>0 ORDER BY id", ich["id"]),
                               "trophaeen": [r["schluessel"] for r in self.alle("SELECT schluessel FROM trophaee WHERE person=? AND gesehen=0", ich["id"])]})
        return self_aus

    def verlauf(self, tid):
        self.ticket({"id": tid})
        return self.alle("SELECT person,art,text,zeit FROM verlauf WHERE ticket=? ORDER BY id", tid)

    def archiv(self, q):
        m = "%" + re.sub(r"([%_\\])", r"\\\1", q[:80]) + "%"
        return self.alle("SELECT id,titel,bild,wer,fertig,raum FROM ticket WHERE status='fertig' AND (titel LIKE ? ESCAPE '\\' OR text LIKE ? ESCAPE '\\' OR raum LIKE ? ESCAPE '\\') ORDER BY fertig DESC LIMIT 200", m, m, m)

    # --- Sicherung ---
    def kopie(self, ziel):
        z = sqlite3.connect(ziel)
        try:
            self.db.backup(z)
        finally:
            z.close()

    def sichern(self):
        ziel = os.path.join(SICHERUNG, f"tikko-{heute().isoformat()}.db")
        if not os.path.exists(ziel):
            self.kopie(ziel + ".tmp")
            os.replace(ziel + ".tmp", ziel)
        for f in sorted(x for x in os.listdir(SICHERUNG) if re.fullmatch(r"tikko-\d{4}-\d\d-\d\d\.db", x))[:-14]:
            os.remove(os.path.join(SICHERUNG, f))

    def paket(self):
        tmp = os.path.join(SICHERUNG, f"export-{secrets.token_hex(4)}.db")
        try:
            self.kopie(tmp)
            c = sqlite3.connect(tmp)
            c.execute("DELETE FROM sitzung")
            c.execute("DELETE FROM einst WHERE k IN ('ha','knopf','hakey')")
            c.execute("DELETE FROM nachricht")
            c.commit()
            c.close()
            b = io.BytesIO()
            with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
                z.write(tmp, "tikko.db")
                for f in sorted(os.listdir(FOTOS)):
                    z.write(os.path.join(FOTOS, f), "fotos/" + f, zipfile.ZIP_STORED)
            return b.getvalue()
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)


APP = None
OHNE_REV = {"gesehen"}


def aktion(name, ich, d):
    a = APP
    return {"ticket": a.ticket_speichern, "tun": a.handeln, "person": a.person_speichern, "person-weg": a.person_weg, "belohnung": a.belohnung_speichern, "belohnung-weg": a.belohnung_weg,
            "einloesen": a.einloesen, "entscheiden": a.entscheiden, "wdh": a.wdh_speichern, "wdh-weg": a.wdh_weg, "einstellungen": a.einstellungen, "update": a.update, "ha": a.ha_speichern, "tablet-tun": a.tablet_tun, "tablets-weg": a.tablets_weg,
            "einkauf": a.einkauf, "bitte": a.bitte, "antworten": a.antworten, "bitte-weg": a.bitte_weg, "rat": a.rat, "ha-schluessel": a.ha_schluessel,
            "gesehen": lambda i, _: a.gesehen(i)}.get(name)


def tx(f, rev=True):
    """Führt f als eine Datenbank-Transaktion aus: ganz oder gar nicht."""
    with SPERRE:
        APP.db.execute("BEGIN IMMEDIATE")
        try:
            r = f()
            if rev:
                APP.setze("rev", APP.einst("rev", 0) + 1)
            APP.db.execute("COMMIT")
            return r
        except BaseException:
            APP.db.execute("ROLLBACK")
            raise


class Anfrage(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "Tikko"
    sys_version = ""
    timeout = 30

    def log_message(self, *a):
        pass

    def aus(self, code, daten, typ="application/json; charset=utf-8", kopf=()):
        if not isinstance(daten, bytes):
            daten = json.dumps(daten, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(daten)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'self'")
        kopf = dict(kopf)
        kopf.setdefault("Cache-Control", "no-store")
        for k, v in kopf.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(daten)

    def token(self):
        try:
            c = SimpleCookie(self.headers.get("Cookie", ""))
            return c["tikko"].value if "tikko" in c else None
        except Exception:
            return None

    def ich(self):
        with SPERRE:
            return APP.person_zu(self.token())

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        self.sicher(self.holen)

    def do_POST(self):
        self.sicher(self.senden)

    def sicher(self, f):
        try:
            f()
        except Fehler as e:
            self.aus(e.code, {"fehler": str(e)})
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            self.close_connection = True
        except Exception as e:
            print("Fehler:", type(e).__name__, e, file=sys.stderr, flush=True)
            import traceback
            traceback.print_exc()
            self.close_connection = True
            try:
                self.aus(500, {"fehler": "Da ist etwas schiefgegangen. Bitte noch einmal versuchen."})
            except OSError:
                pass

    def holen(self):
        u = urlsplit(self.path)
        p, q = u.path, {k: v[0] for k, v in parse_qs(u.query).items()}
        if p == "/api/gesund":
            return self.aus(200, {"ok": True, "version": VERSION})
        if p.startswith("/api/") or p.startswith("/foto/"):
            ich = self.ich()
            if p == "/api/zustand":
                with SPERRE:
                    if not ich:
                        return self.aus(200, APP.oeffentlich())
                    if q.get("rev") == APP.stand():
                        return self.aus(200, {"gleich": True})
                    return self.aus(200, APP.zustand(ich))
            if not ich:
                raise Fehler("Bitte anmelden.", 401)
            if p == "/api/verlauf":
                with SPERRE:
                    return self.aus(200, APP.verlauf(int(q["id"]) if q.get("id", "").isdigit() else 0))
            if p == "/api/archiv":
                with SPERRE:
                    return self.aus(200, APP.archiv(q.get("q", "")))
            if p == "/api/sicherung":
                APP.nur_gross(ich)
                with SPERRE:
                    b = APP.paket()
                return self.aus(200, b, "application/zip", {"Content-Disposition": f'attachment; filename="tikko-{heute().isoformat()}.zip"'})
            if p.startswith("/foto/"):
                n = p[6:]
                if re.fullmatch(r"\d+-[0-9a-f]{16}\.(jpg|png|webp)", n) and os.path.isfile(os.path.join(FOTOS, n)):
                    with open(os.path.join(FOTOS, n), "rb") as f:
                        return self.aus(200, f.read(), mimetypes.guess_type(n)[0] or "image/webp", {"Cache-Control": "private, max-age=31536000, immutable"})
            raise Fehler("Nicht gefunden.", 404)
        if p == "/":
            p = "/index.html"
        voll = os.path.realpath(os.path.join(WEB, p.lstrip("/")))
        if p.startswith("/img/e/") and not os.path.isfile(voll):
            voll = os.path.realpath(os.path.join(WEB, "img", "g", p[7:]))  # neue Symbole gibt es nur in 3D; ältere Geräte und Strom & Wärme fragen weiter nach /img/e/
        if "\0" in p or not voll.startswith(os.path.realpath(WEB) + os.sep) or not os.path.isfile(voll):
            return self.aus(404, "Nicht gefunden".encode(), "text/plain; charset=utf-8")
        with open(voll, "rb") as f:
            b = f.read()
        typ = {"js": "text/javascript; charset=utf-8", "css": "text/css; charset=utf-8", "html": "text/html; charset=utf-8", "webp": "image/webp", "woff2": "font/woff2",
               "webmanifest": "application/manifest+json", "png": "image/png"}.get(voll.rsplit(".", 1)[-1], "application/octet-stream")
        fest = p.startswith(("/img/", "/fonts/"))
        self.aus(200, b, typ, {"Cache-Control": "public, max-age=604800" if fest else "no-cache"})

    def koerper(self, hoechst):
        try:
            n = int(self.headers.get("Content-Length", ""))
        except ValueError:
            n = -1
        if n < 0 or n > hoechst:
            self.close_connection = True
            raise Fehler("Die Datei ist zu groß." if n > 0 else "Ungültige Anfrage.", 413 if n > 0 else 400)
        return self.rfile.read(n)

    def senden(self):
        u = urlsplit(self.path)
        roh = self.koerper(12 * 1024 * 1024 if u.path == "/api/foto" else 256 * 1024)
        # Eigener Kopf: fremde Webseiten können ihn ohne Freigabe nicht mitschicken.
        if self.headers.get("X-Tikko") != "1" and u.path not in ("/api/ha-ticket", "/api/ha-tablet"):
            raise Fehler("Ungültige Anfrage.", 400)
        ich = self.ich()
        if u.path == "/api/foto":
            if not ich:
                raise Fehler("Bitte anmelden.", 401)
            i = parse_qs(u.query).get("id", [""])[0]
            tx(lambda: APP.foto(ich, int(i) if i.isdigit() else 0, roh))
            return self.aus(200, {"ok": True})
        try:
            d = json.loads(roh or b"{}")
        except (ValueError, UnicodeDecodeError):
            raise Fehler("Ungültige Anfrage.")
        if not isinstance(d, dict):
            raise Fehler("Ungültige Anfrage.")
        name = u.path[5:] if u.path.startswith("/api/") else ""
        if name == "ha-tablet":
            return self.aus(200, {"ok": True, **tx(lambda: APP.ha_tablet(self.headers.get("Authorization", ""), d), d.get("tun") == "aktion")})
        if name == "ha-ticket":
            return self.aus(200, {"ok": True, **tx(lambda: APP.ha_ticket(self.headers.get("Authorization", ""), d))})
        if name in ("einrichten", "anmelden"):
            tok = tx(lambda: (APP.einrichten if name == "einrichten" else APP.anmelden)(d), name == "einrichten")
            return self.aus(200, {"ok": True}, kopf={"Set-Cookie": f"tikko={tok}; Path=/; HttpOnly; SameSite=Lax; Max-Age={SITZUNG_TAGE * 86400}"})
        if name == "abmelden":
            tx(lambda: APP.db.execute("DELETE FROM sitzung WHERE hash=?", (hashlib.sha256((self.token() or "").encode()).hexdigest(),)) and None, False)
            return self.aus(200, {"ok": True}, kopf={"Set-Cookie": "tikko=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"})
        if not ich:
            raise Fehler("Bitte anmelden.", 401)
        if name == "tablet":
            APP.nur_gross(ich)
            tok = tx(lambda: APP.sitzung(0))
            return self.aus(200, {"ok": True}, kopf={"Set-Cookie": f"tikko={tok}; Path=/; HttpOnly; SameSite=Lax; Max-Age={SITZUNG_TAGE * 86400}"})
        if name in ("ha-dienste", "ha-test"):
            return self.aus(200, self.ha_netz(name, ich, d))
        f = aktion(name, ich, d)
        if not f:
            raise Fehler("Nicht gefunden.", 404)
        if ich["rolle"] == "tablet" and name != "tablet-tun":
            raise Fehler("Das geht am Wandtablet nicht.", 403)
        r = tx(lambda: f(ich, d), name not in OHNE_REV) or {}
        self.aus(200, {"ok": True, **r})


    def ha_netz(self, name, ich, d):
        """Fragen an Home Assistant laufen ohne Datenbank-Sperre, damit niemand warten muss."""
        APP.nur_gross(ich)
        with SPERRE:
            ha = APP.einst("ha")
            p = APP.eins("SELECT * FROM person WHERE id=? AND aktiv=1", zahl(d, "id", 1, 10**9)) if name == "ha-test" else None
        try:
            if name == "ha-dienste":
                l = dienste(ha)
                APP.post.merke(ok=True, text="")
                return {"dienste": l}
            if not p or not p["dienst"]:
                raise Fehler("Für diese Person ist noch kein Handy gewählt.")
            APP.post.schick(ha, p["dienst"], "Wuff! Es klappt.", f"Hallo {p['name']}, ab jetzt meldet sich Tikko hier.")
            APP.post.merke(ok=True, text="")
            return {"ok": True}
        except HaFehler as e:
            APP.post.merke(ok=False, text=str(e))
            raise Fehler(str(e), 502)


def takt():
    """Jede Minute: fällige Wiederholungen anlegen, einmal am Tag sichern."""
    while True:
        try:
            with SPERRE:
                if APP.wert("SELECT COUNT(*) FROM wdh WHERE naechst<=?", heute().isoformat()):
                    tx(APP.faellige)
                if APP.urlaub_noetig():
                    tx(APP.urlaub_pflegen)
                tx(APP.rat_erinnern, False) if APP.rat_faellig() else None
                if APP.einst("aufgeraeumt") != heute().isoformat():
                    tx(APP.aufraeumen, False)
                APP.sichern()
        except Exception as e:
            print("Takt:", type(e).__name__, e, file=sys.stderr, flush=True)
        time.sleep(60)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 64


def main():
    global APP
    os.umask(0o077)
    APP = Tikko()
    APP.post = Post(APP, SPERRE, tx, Fehler)
    APP.post.start()
    threading.Thread(target=takt, daemon=True).start()
    port = int(os.environ.get("TIKKO_PORT", "8080"))
    try:
        s = Server(("", port), Anfrage)
    except PermissionError:
        print(f"Port {port} nicht erlaubt, nehme 8080.", file=sys.stderr, flush=True)
        s = Server(("", 8080), Anfrage)
    print(f"Tikko {VERSION} läuft auf Port {s.server_address[1]}", flush=True)
    s.serve_forever()


if __name__ == "__main__":
    main()
