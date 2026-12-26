"""Prüft Einkaufsliste, Tauschen und Helfen, Familienrat, Tickets aus Home Assistant und den Umzug einer 2.0.0-Datenbank."""
import http.client, io, json, os, sqlite3, subprocess, sys, tempfile, time, zipfile
from datetime import date, datetime, timedelta
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H, H + '/tests']
D, PORT, DM = tempfile.mkdtemp(), 8128, tempfile.mkdtemp()
os.environ['TIKKO_DATEN'] = DM
import server
n = 0
def gleich(a, b, was):
    global n; n += 1
    assert a == b, f'{was}: {a!r} statt {b!r}'
def los(daten, port):
    p = subprocess.Popen([sys.executable, H + '/server.py'], env={**os.environ, 'TIKKO_DATEN': daten, 'TIKKO_PORT': str(port)}, stdout=subprocess.DEVNULL); time.sleep(.8); return p
class K:
    def __init__(s, port=PORT): s.c, s.port = None, port
    def r(s, m, pfad, d=None, kopf=None, roh=None):
        h = http.client.HTTPConnection('127.0.0.1', s.port, timeout=20); k = {'X-Tikko': '1'} if kopf is None else dict(kopf)
        if s.c: k['Cookie'] = s.c
        h.request(m, pfad, roh if roh is not None else json.dumps(d) if d is not None else None, k); a = h.getresponse(); b = a.read()
        if a.getheader('Set-Cookie'): s.c = a.getheader('Set-Cookie').split(';')[0]
        try: return a.status, json.loads(b)
        except ValueError: return a.status, b
    def p(s, name, **d): return s.r('POST', '/api/' + name, d)
    def z(s): return s.r('GET', '/api/zustand')[1]
    def t(s, i): return next((t for t in s.z()['tickets'] if t['id'] == i), None)
srv = los(D, PORT)
try:
    papa, mama, tim, lena, fremd, wand = K(), K(), K(), K(), K(), K()
    P = lambda name, rolle, pin='': dict(name=name, rolle=rolle, bild='1f468', farbe='#112233', pin=pin)
    papa.p('einrichten', leute=[P('Papa', 'eltern', '1234'), P('Mama', 'eltern', '5678'), P('Tim', 'kind'), P('Lena', 'kind', '9999')])
    mama.p('anmelden', id=2, pin='5678'); tim.p('anmelden', id=3); lena.p('anmelden', id=4, pin='9999')
    kn = lambda k, i: next(p['knochen'] for p in k.z()['personen'] if p['id'] == i)
    T = lambda k, **d: k.p('ticket', **{**dict(titel='Test', kat='anderes', bild='1f4a7', wer=None), **d})[1].get('id')
    tun = lambda k, i, w, **d: k.p('tun', id=i, tun=w, **d)

    # --- Einkaufsliste ---
    ek = lambda k: [(x['text'], x['ok']) for x in k.z()['einkauf']['liste']]
    gleich(fremd.p('einkauf', tun='neu', text='Milch')[0], 401, 'Einkauf braucht Anmeldung')
    gleich(tim.p('einkauf', tun='neu', text='  Milch ')[0], 200, 'Kind schreibt auf'); tim.p('einkauf', tun='neu', text='milch'); gleich(ek(lena), [('Milch', 0)], 'Doppeltes wird ignoriert')
    for d in (dict(text=''), dict(text='x' * 61), dict(text=5), dict(tun='quatsch', id=1)): gleich(tim.p('einkauf', **{'tun': 'neu', **d})[0], 400, d)
    gleich(papa.p('einkauf', tun='ok', id=999)[0], 404, 'unbekannter Artikel')
    mid = lena.z()['einkauf']['liste'][0]['id']; gleich(lena.p('einkauf', tun='weg', id=mid)[0], 403, 'fremden Artikel nicht löschen'); gleich(tim.p('einkauf', tun='weg', id=mid)[0], 200, 'eigenen löschen'); gleich(ek(lena), [], 'weg')
    papa.p('einkauf', tun='neu', text='Brot'); lena.p('einkauf', tun='neu', text='Butter'); bid = papa.z()['einkauf']['liste'][0]['id']
    gleich(lena.p('einkauf', tun='ok', id=bid, ok=True)[0], 200, 'abhaken'); gleich(sorted(ek(tim)), [('Brot', 1), ('Butter', 0)], 'Abgehakt unten'); gleich(ek(tim)[-1][0], 'Brot', 'Abgehakte stehen unten')
    gleich(tim.p('einkauf', tun='weg', id=bid)[0], 200, 'Abgehaktes weg'); tim.p('einkauf', tun='aufraeumen'); gleich(ek(tim), [('Butter', 0)], 'aufgeräumt')
    papa.p('einkauf', tun='neu', text='Brot'); gleich('Brot' in tim.z()['einkauf']['oft'], False, 'Brot erst einmal gewünscht, noch kein Vorschlag')
    b2 = next(x['id'] for x in papa.z()['einkauf']['liste'] if x['text'] == 'Brot'); papa.p('einkauf', tun='ok', id=b2, ok=True); gleich('Brot' in tim.z()['einkauf']['oft'], True, 'Oft Gebrauchtes wird vorgeschlagen')
    papa.p('einkauf', tun='ok', id=b2, ok=False); gleich(next(x['ok'] for x in papa.z()['einkauf']['liste'] if x['id'] == b2), 0, 'wieder aufmachen')
    for i in range(25): lena.p('einkauf', tun='neu', text=f'Ding {i}')
    for x in lena.z()['einkauf']['liste']:
        if x['text'].startswith('Ding'): lena.p('einkauf', tun='ok', id=x['id'], ok=True)
    gleich('einkauf' in lena.z()['neues']['trophaeen'], True, 'Trophäe Einkaufs-Ass'); gleich(papa.z()['personen'][0]['trophaeen'][-1]['k'], 'einkauf', 'Trophäe auch für Eltern möglich')
    # Wandtablet schreibt mit
    w2 = K(); gleich(papa.p('tablet')[0], 200, 'Tablet-Sitzung'); w2.c = papa.c; papa.p('anmelden', id=1, pin='1234')
    gleich(w2.p('einkauf', tun='neu', text='Käse')[0], 403, 'Tablet nur über tablet-tun'); gleich(w2.p('tablet-tun', als=3, tun='einkauf_neu', text='Käse')[0], 200, 'Tablet schreibt auf')
    kid = next(x['id'] for x in w2.z()['einkauf']['liste'] if x['text'] == 'Käse'); gleich(w2.p('tablet-tun', als=3, tun='einkauf_ok', id=kid, ok=True)[0], 200, 'Tablet hakt ab'); gleich(w2.p('bitte', ticket=1)[0], 403, 'Tablet kann nicht bitten')

    # --- Tauschen und Helfen ---
    A = T(papa, titel='Müll', wer=3, knochen=4); B = T(papa, titel='Bad putzen', wer=4, knochen=2); C = T(papa, titel='Tonne', wer=3); Dd = T(papa, titel='Staub', wer=4)
    bitte = lambda k, **d: k.p('bitte', **d)
    gleich(bitte(lena, ticket=A, art='helfen', an=3)[0], 403, 'nur wer es macht, darf bitten'); gleich(bitte(tim, ticket=A, art='quatsch', an=4)[0], 400, 'Art'); gleich(bitte(tim, ticket=A, art='helfen', an=3)[0], 400, 'nicht sich selbst')
    gleich(bitte(tim, ticket=A, art='helfen', an=99)[0], 400, 'Person gibt es nicht'); gleich(bitte(tim, ticket=A, art='helfen', an=4, text='x' * 201)[0], 400, 'Text zu lang')
    r = bitte(tim, ticket=A, art='helfen', an=4, text='Sackgriff ist kaputt'); gleich(r[0], 200, 'Hilfe erbitten'); b1 = r[1]['id']
    gleich(bitte(tim, ticket=A, art='uebernehmen', an=1)[0], 409, 'nur eine Frage pro Ticket'); gleich([x['id'] for x in lena.z()['bitten']], [b1], 'Lena sieht die Frage'); gleich(tim.z()['bitten'][0]['an'], 4, 'Tim sieht seine Frage'); gleich(papa.z()['bitten'], [], 'Papa sieht fremde Fragen nicht')
    gleich(tim.p('antworten', id=b1, ok=True)[0], 403, 'nicht für sich selbst zusagen'); gleich(papa.p('antworten', id=b1, ok=True)[0], 403, 'nicht für andere zusagen')
    gleich(lena.p('antworten', id=b1, ok=True)[0], 200, 'Lena sagt zu'); gleich(tim.t(A)['helfer'], [4], 'Helferin am Ticket'); gleich(lena.p('antworten', id=b1, ok=True)[0], 409, 'nicht zweimal antworten'); gleich(lena.z()['bitten'], [], 'Frage erledigt')
    tun(tim, A, 'fertig'); gleich(kn(lena, 4), 0, 'noch kein Lohn'); tun(papa, A, 'passt')
    gleich((kn(tim, 3), kn(lena, 4)), (4, 2), 'Helfer bekommt die Hälfte'); gleich([k['grund'] for k in []], [], '')
    tun(papa, A, 'oeffnen'); tun(tim, A, 'fertig'); tun(papa, A, 'passt'); gleich((kn(tim, 3), kn(lena, 4)), (4, 2), 'kein doppelter Lohn für Hilfe')
    # Übernehmen
    r = bitte(tim, ticket=C, art='uebernehmen', an=4); gleich(r[0], 200, 'Abgeben'); lena.p('antworten', id=r[1]['id'], ok=True); gleich((tim.t(C)['wer'], tim.t(C)['status']), (4, 'angenommen'), 'Lena hat es jetzt')
    gleich([x['art'] for x in lena.r('GET', f'/api/verlauf?id={C}')[1]][-1], 'uebernommen', 'im Verlauf')
    # Tauschen
    gleich(bitte(tim, ticket=B, art='tausch', an=4, gegen=Dd)[0], 403, 'fremdes Ticket tauschen'); X = T(papa, titel='Fenster', wer=3)
    gleich(bitte(tim, ticket=X, art='tausch', an=4, gegen=A)[0], 409, 'Ticket gehört Lena nicht (fertig)'); gleich(bitte(tim, ticket=X, art='tausch', an=4)[0], 400, 'Gegenstück fehlt')
    r = bitte(tim, ticket=X, art='tausch', an=4, gegen=Dd); gleich(r[0], 200, 'Tausch anbieten'); lena.p('antworten', id=r[1]['id'], ok=True); gleich((tim.t(X)['wer'], tim.t(Dd)['wer']), (4, 3), 'getauscht')
    # Nein, zurückziehen, veraltet
    Y = T(papa, titel='Keller', wer=3); r = bitte(tim, ticket=Y, art='uebernehmen', an=4); lena.p('antworten', id=r[1]['id'], ok=False); gleich(tim.t(Y)['wer'], 3, 'Absage ändert nichts'); gleich(tim.z()['bitten'], [], 'Absage erledigt die Frage')
    r = bitte(tim, ticket=Y, art='helfen', an=4); gleich(lena.p('bitte-weg', id=r[1]['id'])[0], 409, 'nur der Fragende zieht zurück'); gleich(tim.p('bitte-weg', id=r[1]['id'])[0], 200, 'zurückziehen')
    r = bitte(tim, ticket=Y, art='uebernehmen', an=4); tun(tim, Y, 'abgeben'); gleich(lena.z()['bitten'], [], 'veraltete Frage verschwindet'); gleich(lena.p('antworten', id=r[1]['id'], ok=True)[0], 409, 'veraltet')
    # Nur für Erwachsene
    G = T(papa, titel='Steckdose', wer=1, nur_gross=True); gleich(bitte(papa, ticket=G, art='helfen', an=3)[0], 400, 'Kind darf bei Erwachsenen-Ticket nicht helfen'); gleich(bitte(papa, ticket=G, art='helfen', an=2)[0], 200, 'Mama darf')
    H2 = T(mama, titel='Tür', wer=4); gleich(bitte(tim, ticket=H2, art='helfen', an=2)[0], 403, 'nicht bei fremdem Ticket')
    # Löschen räumt auf
    Z = T(papa, titel='Weg damit', wer=3); r = bitte(tim, ticket=Z, art='helfen', an=4); papa.p('tun', id=Z, tun='loeschen'); gleich(lena.z()['bitten'], [], 'Frage verschwindet mit dem Ticket')
    gleich(sqlite3.connect(D + '/tikko.db').execute('SELECT COUNT(*) FROM bitte WHERE ticket=?', (Z,)).fetchone()[0], 0, 'Frage ist auch aus der Datenbank weg')

    # --- Familienrat ---
    heute = date.today(); gleich(tim.p('rat', tun='thema', text='Urlaub planen')[0], 200, 'Kind schlägt Thema vor'); gleich(lena.p('rat', tun='thema', text='')[0], 400, 'Thema fehlt')
    th = lambda k: [(x['text'], x['besprochen']) for x in k.z()['rat']['themen']]; gleich(th(lena), [('Urlaub planen', 0)], 'Thema sichtbar'); t1 = tim.z()['rat']['themen'][0]['id']
    gleich(lena.p('rat', tun='weg', id=t1)[0], 403, 'fremdes Thema'); gleich(tim.p('rat', tun='ok', id=t1, ok=True)[0], 403, 'Kind hakt nicht ab'); gleich(papa.p('rat', tun='ok', id=t1, ok=True)[0], 200, 'Eltern haken ab')
    papa.p('rat', tun='thema', text='Taschengeld'); gleich(tim.p('rat', tun='beenden')[0], 403, 'Kind beendet nicht')
    gleich(papa.z()['rat']['gehalten'], None, 'noch offen'); gleich(papa.p('rat', tun='beenden', notiz='Alle einverstanden')[0], 200, 'Rat beenden'); gleich(papa.p('rat', tun='beenden')[0], 409, 'nur einmal pro Woche')
    r = tim.z()['rat']; gleich((r['gehalten']['notiz'], r['historie'][0]['themen'], th(tim)), ('Alle einverstanden', ['Urlaub planen'], [('Taschengeld', 0)]), 'Besprochenes ist archiviert, Offenes bleibt'); gleich(r['historie'][0]['bilanz']['themen'], 1, 'Bilanz')
    gleich(tim.p('einstellungen', rat=dict(an=True, tag=2, zeit='19:00'))[0], 403, 'Kind ändert Rat-Zeit nicht'); gleich(papa.p('einstellungen', rat=dict(an=True, tag=7, zeit='19:00'))[0], 400, 'Tag'); gleich(papa.p('einstellungen', rat=dict(an=True, tag=2, zeit='25:00'))[0], 400, 'Zeit')
    gleich(papa.p('einstellungen', rat=dict(an=False, tag=2, zeit='19:00'))[0], 200, 'Rat einstellen'); gleich((papa.z()['rat']['tagname'], papa.z()['rat']['zeit'], papa.z()['rat']['an']), ('Mittwoch', '19:00', False), 'Einstellung gilt')
    gleich(tim.p('einstellungen', saison=False)[0], 403, 'Kind schaltet Jahreszeiten nicht'); papa.p('einstellungen', saison=False); gleich(tim.z()['saison'], False, 'Jahreszeiten aus'); papa.p('einstellungen', saison=True); gleich(tim.z()['saison'], True, 'Jahreszeiten an')

    # --- Tickets aus Home Assistant ---
    gleich(tim.p('ha-schluessel')[0], 403, 'Kind erzeugt keinen Schlüssel'); gleich(papa.z()['hakey'], None, 'noch kein Schlüssel'); r = papa.p('ha-schluessel'); schl = r[1]['schluessel']; gleich(schl.startswith('tk_'), True, 'Schlüssel')
    gleich(list(papa.z()['hakey']), ['seit'], 'Schlüssel nie im Zustand'); gleich(schl in json.dumps([papa.z(), tim.z()]), False, 'Schlüssel nirgends in der Ausgabe'); gleich('hakey' in tim.z(), False, 'Kinder sehen nichts')
    ha = lambda kopf, d: K().r('POST', '/api/ha-ticket', d, kopf)
    gut = {'Authorization': 'Bearer ' + schl}
    gleich(ha({}, dict(titel='x'))[0], 401, 'ohne Schlüssel'); gleich(ha({'Authorization': 'Bearer tk_' + 'a' * 30}, dict(titel='x'))[0], 401, 'falscher Schlüssel'); gleich(ha({'Authorization': schl}, dict(titel='x'))[0], 401, 'ohne Bearer')
    gleich(fremd.r('GET', '/api/zustand', None, gut)[1].get('anmelden'), True, 'Schlüssel öffnet nichts anderes'); gleich(K().r('POST', '/api/ticket', dict(titel='x', kat='anderes', bild='1f4a7'), gut)[0], 400, 'Schlüssel gilt nur für ha-ticket')
    r = ha(gut, dict(titel='Wäsche aufhängen', quelle='waschmaschine', bild='1f9fa', wer='lena', in_tagen=1, schritte=['Körbe', 'Wäscheständer'], raum='Keller')); gleich(r[0], 200, 'Ticket von Home Assistant'); i = r[1]['id']
    t = tim.t(i); gleich((t['wer'], t['status'], t['von'], t['quelle'], t['bis'], len(t['schritte']), t['bild']), (4, 'angenommen', None, 'waschmaschine', (heute + timedelta(days=1)).isoformat(), 2, '1f9fa'), 'Felder')
    gleich(ha(gut, dict(titel='Noch einmal', quelle='waschmaschine'))[1], {'ok': True, 'id': i, 'doppelt': True}, 'kein Doppeltes, solange offen')
    gleich(tim.r('GET', f'/api/verlauf?id={i}')[1][0]['art'], 'ha', 'Verlauf nennt Home Assistant')
    for d in (dict(titel=''), dict(), dict(titel='x', kat='quatsch'), dict(titel='x', wer='Opa'), dict(titel='x', bild='../x'), dict(titel='x', eilig=9), dict(titel='x', in_tagen=-1), dict(titel='x', bis='morgen'), dict(titel='x', nur_gross=True, wer='Tim'), dict(titel='x' * 121), dict(titel='x', quelle='q' * 61)): gleich(ha(gut, d)[0], 400, d)
    tun(lena, i, 'start'); tun(lena, i, 'fertig'); tun(papa, i, 'passt'); r = ha(gut, dict(titel='Wäsche aufhängen', quelle='waschmaschine')); gleich(r[1].get('doppelt'), None, 'nach Erledigung kommt wieder ein neues'); j = r[1]['id']
    gleich(ha(gut, dict(tun='weg', quelle='waschmaschine'))[1], {'ok': True, 'weg': True}, 'erledigt sich von selbst'); gleich(tim.t(j), None, 'Ticket ist weg')
    k = ha(gut, dict(titel='Briefkasten', quelle='post', wer='Tim', eilig=2, kat='besorgen'))[1]['id']; tun(tim, k, 'start'); gleich(ha(gut, dict(tun='weg', quelle='post'))[1]['weg'], False, 'angefangenes bleibt'); gleich(tim.t(k) is not None, True, 'bleibt')
    gleich(ha(gut, dict(tun='weg', quelle='gibtsnicht'))[1]['weg'], False, 'unbekannt'); gleich(ha(gut, dict(titel='Frei', kat='wunsch'))[1].get('id') > 0, True, 'ohne Quelle immer neu')
    zip_ = zipfile.ZipFile(io.BytesIO(papa.r('GET', '/api/sicherung')[1])); db = D + '/export.db'; open(db, 'wb').write(zip_.read('tikko.db')); gleich(sqlite3.connect(db).execute("SELECT COUNT(*) FROM einst WHERE k='hakey'").fetchone()[0], 0, 'Schlüssel nicht in der Sicherung')
    schl2 = papa.p('ha-schluessel')[1]['schluessel']; gleich(ha(gut, dict(titel='alt'))[0], 401, 'alter Schlüssel ungültig'); gleich(ha({'Authorization': 'Bearer ' + schl2}, dict(titel='neu'))[0], 200, 'neuer Schlüssel'); papa.p('ha-schluessel', weg=True); gleich(ha({'Authorization': 'Bearer ' + schl2}, dict(titel='x'))[0], 401, 'Schlüssel gelöscht')
    schl3 = papa.p('ha-schluessel')[1]['schluessel']; gleich(ha({'Authorization': 'Bearer ' + schl3}, dict(titel='x3'))[0], 200, 'Erfolg setzt die Zählung zurück'); gleich([ha({'Authorization': 'Bearer tk_' + 'b' * 30}, dict(titel='x'))[0] for _ in range(6)], [401, 401, 401, 401, 401, 429], 'Sperre nach zu vielen Fehlversuchen')
    gleich(ha({'Authorization': 'Bearer ' + schl3}, dict(titel='x'))[0], 429, 'auch der richtige Schlüssel muss kurz warten')

    # --- Erinnerung und Nachrichten (im Programm selbst) ---
    server.APP = a = server.Tikko(); a.post = server.Post(a, server.SPERRE, server.tx, server.Fehler)
    a.db.execute("INSERT INTO person(name,rolle,bild,farbe,pin,salz,dienst,ruhe_von,ruhe_bis) VALUES('Papa','eltern','1f468','#111111','x','00','mobile_app_papa','','')"); a.db.execute("INSERT INTO person(name,rolle,bild,farbe,dienst,ruhe_von,ruhe_bis) VALUES('Tim','kind','1f466','#222222','mobile_app_tim','','')")
    a.setze("ha", {"url": "http://x", "token": "t", "adresse": ""}); jetzt = datetime.now()
    a.setze("rat", {"an": True, "tag": jetzt.weekday(), "zeit": (jetzt - timedelta(minutes=10)).strftime("%H:%M") if jetzt.hour * 60 + jetzt.minute > 10 else "00:00"})
    gleich(a.rat_faellig(), True, 'Erinnerung fällig'); server.tx(a.rat_erinnern, False); post = a.alle("SELECT person,titel,text FROM nachricht ORDER BY person")
    gleich([(x['titel'], x['text']) for x in post], [('Familienrat', f"Um {a.rat_einst()['zeit']} Uhr ist Familienrat. 0 Themen stehen auf der Liste.")] * 2, 'Erinnerung an alle'); gleich(a.rat_faellig(), False, 'nur einmal am Tag')
    a.db.execute("DELETE FROM nachricht"); a.setze("rat_erinnert", ""); a.setze("urlaub", {"von": heute.isoformat(), "bis": heute.isoformat(), "packliste": False, "gepackt": True}); server.tx(a.rat_erinnern, False); gleich(a.alle("SELECT * FROM nachricht"), [], 'im Urlaub keine Erinnerung')
    a.db.execute("DELETE FROM einst WHERE k='urlaub'"); a.setze("rat", {"an": True, "tag": (jetzt.weekday() + 1) % 7, "zeit": "18:00"}); gleich(a.rat_faellig(), False, 'am falschen Tag keine Erinnerung')
    a.db.execute("INSERT INTO rat(woche,zeit) VALUES(?,?)", (server.woche_tag(), 1)); a.setze("rat", {"an": True, "tag": jetzt.weekday(), "zeit": "00:00"}); a.setze("rat_erinnert", ""); server.tx(a.rat_erinnern, False); gleich(a.alle("SELECT * FROM nachricht"), [], 'nach dem Rat keine Erinnerung')

    # --- Umzug einer 2.0.0-Datenbank ---
    DA = tempfile.mkdtemp(); c = sqlite3.connect(DA + '/tikko.db'); c.executescript(open(H + '/tests/alt-2.0.0.sql', encoding='utf-8').read()); c.commit(); c.close()
    alt = los(DA, 8129)
    try:
        old = K(8129); gleich(old.p('anmelden', id=1, pin='1234')[0], 200, 'alte Datenbank: Anmeldung'); z = old.z()
        gleich((z['version'], [p['name'] for p in z['personen']], len(z['wdh']), len(z['belohnungen'])), (server.VERSION, ['Papa', 'Mama', 'Tim', 'Lena'], 1, 5), 'alte Daten sind da')
        gleich({'Altes Ticket', 'Blumen', 'Garage aufräumen', 'Fertiges'} <= {t['titel'] for t in z['tickets']}, True, 'alte Tickets'); gleich(z['einkauf'], {'liste': [], 'oft': []}, 'neue Tabellen leer'); gleich(z['rat']['themen'], [], 'Rat leer')
        gleich(all('quelle' in t for t in z['tickets']), True, 'neue Spalte'); gleich(old.p('einkauf', tun='neu', text='Salz')[0], 200, 'Neues geht'); nt = old.p('ticket', titel='Neu', kat='anderes', bild='1f4a7', wer=1)[1]['id']; gleich(old.p('bitte', ticket=nt, art='helfen', an=2)[0], 200, 'Hilfe in alter Datenbank')
    finally:
        alt.terminate(); alt.wait()
    alt = los(DA, 8129)
    try: gleich(K(8129).p('anmelden', id=1, pin='1234')[0], 200, 'Neustart ändert nichts')
    finally: alt.terminate(); alt.wait()
    print(f'{n} Prüfungen bestanden')
finally:
    srv.terminate(); srv.wait()
