"""Prüft die Regeln des Servers über echte Anfragen."""
import http.client, io, json, os, sqlite3, subprocess, sys, tempfile, time, zipfile
from datetime import date, timedelta
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, H)
import server
D, PORT = tempfile.mkdtemp(), 8124
def los(): 
    p = subprocess.Popen([sys.executable, H + '/server.py'], env={**os.environ, 'TIKKO_DATEN': D, 'TIKKO_PORT': str(PORT)}, stdout=subprocess.DEVNULL); time.sleep(.8); return p
class K:
    def __init__(s): s.c = None
    def r(s, m, pfad, d=None, kopf=None, roh=None):
        h = http.client.HTTPConnection('127.0.0.1', PORT, timeout=20); k = {'X-Tikko': '1'} if kopf is None else kopf
        if s.c: k = {**k, 'Cookie': s.c}
        h.request(m, pfad, roh if roh is not None else json.dumps(d) if d is not None else None, k); a = h.getresponse(); b = a.read()
        if a.getheader('Set-Cookie'): s.c = a.getheader('Set-Cookie').split(';')[0]
        try: return a.status, json.loads(b)
        except ValueError: return a.status, b
    def p(s, n, **d): return s.r('POST', '/api/' + n, d)
    def z(s): return s.r('GET', '/api/zustand')[1]
    def t(s, i): return next((t for t in s.z()['tickets'] if t['id'] == i), None)
n = 0
def gleich(a, b, was):
    global n; n += 1
    assert a == b, f'{was}: {a!r} statt {b!r}'
srv = los()
try:
    papa, mama, tim, lena, fremd = K(), K(), K(), K(), K()
    P = lambda name, rolle, pin='': dict(name=name, rolle=rolle, bild='1f468', farbe='#112233', pin=pin)
    gleich(fremd.r('GET', '/api/zustand')[1]['einrichten'], True, 'leer')
    gleich(papa.p('einrichten', leute=[P('Papa', 'eltern')])[0], 400, 'Eltern ohne PIN'); gleich(papa.p('einrichten', leute=[P('X', 'kind')])[0], 400, 'Kind zuerst')
    gleich('einrichten' in fremd.z(), True, 'Fehlversuch hinterlässt nichts')
    gleich(papa.p('einrichten', leute=[P('Papa', 'eltern', '1234'), P('Mama', 'eltern', '5678'), P('Tim', 'kind'), P('Lena', 'kind', '9999')])[0], 200, 'Einrichten')
    gleich(fremd.p('einrichten', leute=[P('Y', 'eltern', '1234')])[0], 409, 'zweites Einrichten')
    gleich([('pin' in p, 'salz' in p, p['pin']) for p in fremd.z()['personen']][2], (True, False, 0), 'keine PIN-Daten öffentlich')
    for k, i, pin in ((mama, 2, '5678'), (tim, 3, None), (lena, 4, '9999')): gleich(k.p('anmelden', id=i, pin=pin)[0], 200, 'anmelden')
    for pfad in ('/api/verlauf?id=1', '/api/archiv', '/api/sicherung', '/foto/1-0123456789abcdef.jpg'): gleich(fremd.r('GET', pfad)[0], 401, pfad)
    gleich(fremd.p('ticket', titel='x')[0], 401, 'fremd schreibt'); gleich(papa.r('POST', '/api/ticket', {'titel': 'x'}, {})[0], 400, 'ohne eigenen Kopf')
    for pfad in ('/../server.py', '/%2e%2e/server.py', '/img/../../server.py', '//etc/passwd'): gleich(fremd.r('GET', pfad)[0], 404, pfad)
    T = lambda k, **d: k.p('ticket', **{**dict(titel='Test', kat='anderes', bild='1f4a7', wer=None), **d})
    # Kind legt an: Knochen bleiben 1, nicht für andere
    i = T(tim, knochen=5, nur_gross=True)[1]['id']; gleich((tim.t(i)['knochen'], tim.t(i)['nur_gross']), (1, 0), 'Kind setzt keine Knochen'); gleich(T(tim, wer=4)[0], 403, 'Kind verteilt nicht')
    gleich(tim.p('ticket', id=i, titel='Neu', kat='wunsch', bild='1f4a7', wer=None, knochen=5)[0], 200, 'eigenes ändern'); gleich(tim.t(i)['knochen'], 1, 'weiter 1'); gleich(lena.p('ticket', id=i, titel='Neu', kat='wunsch', bild='1f4a7')[0], 403, 'fremdes ändern')
    # Ablauf Kind
    tun = lambda k, i, w, **d: k.p('tun', id=i, tun=w, **d)
    j = T(papa, knochen=5, schritte=['a', 'b'])[1]['id']; gleich(tun(tim, j, 'nehmen')[0], 200, 'nehmen'); gleich(tun(lena, j, 'nehmen')[0], 409, 'schon weg'); gleich(tun(lena, j, 'fertig')[0], 409, 'fremdes fertig')
    gleich(tun(tim, j, 'fertig')[1], {'ok': True}, 'Kind fertig ohne Abreißen'); gleich(tim.t(j)['status'], 'pruefen', 'wartet'); gleich(tun(tim, j, 'passt')[0], 403, 'selbst freigeben'); gleich(tun(lena, j, 'passt')[0], 403, 'Geschwister')
    gleich(tun(mama, j, 'nochmal', text='Ecke')[0], 200, 'nochmal'); tun(tim, j, 'fertig'); gleich(tun(mama, j, 'passt')[1]['abgerissen'], True, 'passt')
    kn = lambda k, i=3: next(p['knochen'] for p in k.z()['personen'] if p['id'] == i)
    gleich(kn(tim), 5, 'Knochen'); gleich(tim.z()['neues']['knochen'][0]['menge'], 5, 'Neuigkeit'); gleich('erstes' in tim.z()['neues']['trophaeen'], True, 'Trophäe'); tim.p('gesehen'); gleich(tim.z()['neues'], {'knochen': [], 'trophaeen': []}, 'gesehen')
    gleich(tun(tim, j, 'oeffnen')[0], 403, 'Kind öffnet'); tun(papa, j, 'oeffnen'); tun(tim, j, 'fertig'); tun(papa, j, 'passt'); gleich(kn(tim), 5, 'kein doppelter Lohn')
    # Wunsch des Kindes an Erwachsene
    j = T(tim)[1]['id']; tun(papa, j, 'nehmen'); gleich(tun(papa, j, 'fertig')[1], {'ok': True}, 'Kind prüft'); gleich(tim.t(j)['pruefbar'], True, 'Tim darf'); gleich(tun(tim, j, 'passt')[0], 200, 'Tim gibt frei')
    j = T(papa, wer=1)[1]['id']; gleich(tun(papa, j, 'fertig')[1].get('abgerissen'), True, 'eigenes direkt fertig')
    j = T(papa, nur_gross=True)[1]['id']; gleich(tun(tim, j, 'nehmen')[0], 400, 'nur Erwachsene'); gleich(T(papa, nur_gross=True, wer=3)[0], 400, 'Kind eingeteilt'); gleich(tun(tim, j, 'loeschen')[0], 403, 'Kind löscht')
    for d in (dict(titel=''), dict(titel='x' * 121), dict(kat='q'), dict(bild='../../x'), dict(eilig=7), dict(knochen=6), dict(knochen=True), dict(bis='2026-13-01'), dict(wer=99), dict(titel=5)): gleich(T(papa, **d)[0], 400, d)
    # Belohnung
    b = papa.z()['belohnungen'][0]['id']; gleich(tim.p('einloesen', id=b)[0], 409, 'zu wenig'); papa.p('belohnung', titel='Klein', bild='1f37f', preis=3); b = next(x['id'] for x in tim.z()['belohnungen'] if x['titel'] == 'Klein')
    gleich(tim.p('einloesen', id=b)[0], 200, 'einlösen'); gleich(kn(tim), 2, 'reserviert'); gleich(tim.p('einloesen', id=b)[0], 409, 'nicht doppelt'); e = papa.z()['einloesungen'][0]['id']; gleich(lena.z()['einloesungen'], [], 'Lena sieht es nicht')
    gleich(tim.p('entscheiden', id=e, ok=True)[0], 403, 'selbst erlauben'); gleich(papa.p('entscheiden', id=e, ok=True)[0], 200, 'erlauben'); gleich(kn(tim), 2, 'abgebucht'); gleich(mama.p('entscheiden', id=e, ok=False)[0], 409, 'schon entschieden')
    tim.p('einloesen', id=b); gleich(tim.p('belohnung', titel='Gratis', bild='1f37f', preis=1)[0], 403, 'Kind legt Belohnung an')
    # Wiederholungen
    W = lambda **d: papa.p('wdh', **{**dict(titel='Blumen', bild='1fab4', kat='anderes', alle=1, einheit='woche', naechst=date.today().isoformat(), leute=[3, 4], schritte=['x']), **d})
    gleich(W()[0], 200, 'wdh'); z = papa.z(); w = z['wdh'][0]; gleich((w['naechst'], w['dran']), ((date.today() + timedelta(7)).isoformat(), 1), 'nächste Woche, Lena'); t = [x for x in z['tickets'] if x['wdh'] == w['id']]; gleich((len(t), t[0]['wer'], len(t[0]['schritte'])), (1, 3, 1), 'Ticket für Tim')
    gleich(tim.p('wdh', titel='x')[0], 403, 'Kind'); gleich(W(naechst='2020-01-01')[0], 400, 'Vergangenheit')
    db = sqlite3.connect(D + '/tikko.db'); db.execute("UPDATE wdh SET naechst=?", ((date.today() - timedelta(30)).isoformat(),)); db.commit(); db.close(); srv.terminate(); srv.wait(); srv = los(); time.sleep(.5)
    z = papa.z(); gleich(len([x for x in z['tickets'] if x['wdh'] == w['id']]), 1, 'kein Stau, Anmeldung übersteht Neustart'); gleich(z['wdh'][0]['naechst'] > date.today().isoformat(), True, 'wieder in der Zukunft')
    gleich(server.weiter(date(2026, 1, 31), 1, 'monat', 31), date(2026, 2, 28), 'Februar'); gleich(server.weiter(date(2026, 2, 28), 1, 'monat', 31), date(2026, 3, 31), 'März'); gleich(server.weiter(date(2026, 12, 31), 2, 'monat', 31), date(2027, 2, 28), 'Jahreswechsel')
    # Foto
    jpg = b'\xff\xd8\xff' + b'0' * 500; gleich(papa.r('POST', f'/api/foto?id={i}', roh=b'<svg onload=1>')[0], 400, 'kein Bild'); gleich(tim.r('POST', f'/api/foto?id={i}', roh=jpg)[0], 200, 'Foto'); f = tim.t(i)['foto']; gleich(lena.r('GET', '/foto/' + f)[1], jpg, 'Foto lesen'); gleich(fremd.r('GET', '/foto/' + f)[0], 401, 'Foto fremd')
    gleich(lena.r('POST', f'/api/foto?id={i}', roh=jpg)[0], 403, 'Lena unbeteiligt'); tun(papa, i, 'loeschen'); gleich(os.listdir(D + '/fotos'), [], 'Foto mit gelöscht')
    # Personen und Sicherung
    gleich(tim.p('person', id=3, rolle='eltern', name='Chef')[0], 200, 'Profil'); gleich([(p['name'], p['rolle']) for p in tim.z()['personen'] if p['id'] == 3], [('Tim', 'kind')], 'Rolle bleibt'); gleich(tim.p('person', id=1, pin='0000')[0], 403, 'fremde PIN'); gleich(papa.p('person', id=1, pin='0000', pin_alt='9')[0], 403, 'alte PIN'); gleich(papa.p('person', id=1, pin_weg=True)[0], 200, 'PIN bleibt'); gleich(next(p['pin'] for p in papa.z()['personen'] if p['id'] == 1), 1, 'Eltern behalten PIN')
    gleich(tim.r('GET', '/api/sicherung')[0], 403, 'Kind sichert'); s, b = papa.r('GET', '/api/sicherung'); zf = zipfile.ZipFile(io.BytesIO(b)); open('/tmp/x.db', 'wb').write(zf.read('tikko.db')); gleich(sqlite3.connect('/tmp/x.db').execute('SELECT COUNT(*) FROM sitzung').fetchone()[0], 0, 'ohne Sitzungen'); gleich(len([x for x in os.listdir(D + '/sicherung') if x.endswith('.db')]), 1, 'Nachtsicherung')
    papa.p('person-weg', id=4); gleich('anmelden' in lena.z(), True, 'Lena abgemeldet'); gleich(papa.z()['wdh'][0]['leute'], [3], 'aus Reihenfolge'); gleich(papa.p('person-weg', id=1)[0], 400, 'sich selbst'); papa.p('person', id=2, rolle='kind'); gleich(papa.p('person', id=1, rolle='kind')[0], 400, 'letzter Elternteil')
    r = papa.z()['rev']; gleich(papa.r('GET', '/api/zustand?rev=' + r)[1], {'gleich': True}, 'unverändert')
    for _ in range(4): gleich(fremd.p('anmelden', id=1, pin='1111')[0], 403, 'falsch')
    gleich(fremd.p('anmelden', id=1, pin='1234')[0], 429, 'gesperrt'); gleich(papa.p('abmelden')[0], 200, 'ab'); gleich('anmelden' in papa.z(), True, 'abgemeldet')
    gleich(papa.r('POST', '/api/anmelden', roh=b'[1]')[0], 400, 'kein Objekt'); gleich(papa.r('POST', '/api/anmelden', roh=b'{kaputt')[0], 400, 'kaputt')
    print(f'{n} Prüfungen bestanden')
finally: srv.terminate()
