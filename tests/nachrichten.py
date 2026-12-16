"""Prüft Nachrichten, Ruhezeiten, Urlaub und Wandtablet."""
import http.client, json, os, sqlite3, subprocess, sys, tempfile, time
from datetime import date, datetime, timedelta
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H, H + '/tests']
import ha_attrappe as ha, nachrichten as n
D, PORT, HA = tempfile.mkdtemp(), 8125, 8126
ha.start(HA)
for a, e in ((('22:00', '06:30', 23 * 60), True), (('22:00', '06:30', 390), False), (('22:00', '06:30', 389), True), (('08:00', '09:00', 500), True), (('08:00', '09:00', 600), False), (('', '', 5), False), (('08:00', '08:00', 480), False)): assert n.ruht(*a) is e, a
srv = subprocess.Popen([sys.executable, H + '/server.py'], env={**os.environ, 'TIKKO_DATEN': D, 'TIKKO_PORT': str(PORT)}); time.sleep(.8)
class K:
    c = None
    def r(s, m, p, d=None):
        h = http.client.HTTPConnection('127.0.0.1', PORT, timeout=20); h.request(m, p, json.dumps(d) if d is not None else None, {'X-Tikko': '1', **({'Cookie': s.c} if s.c else {})}); a = h.getresponse(); b = json.loads(a.read())
        if a.getheader('Set-Cookie'): s.c = a.getheader('Set-Cookie').split(';')[0]
        return a.status, b
    def p(s, n, **d): return s.r('POST', '/api/' + n, d)
    def z(s): return s.r('GET', '/api/zustand')[1]
    def t(s, i): return next((t for t in s.z()['tickets'] if t['id'] == i), None)
def warte(f, was, zeit=20):
    e = time.time() + zeit
    while time.time() < e:
        if f(): return f()
        time.sleep(.1)
    raise AssertionError(was + f' {ha.POST}')
def post(dienst, teil): return [d for s, d in ha.POST if s == 'mobile_app_' + dienst and teil in d['title'] + d['message']]
def db(sql, *a):
    c = sqlite3.connect(D + '/tikko.db', timeout=10); r = c.execute(sql, a).fetchall(); c.commit(); c.close(); return r
try:
    papa, mama, tim, wand, wild = K(), K(), K(), K(), K()
    P = lambda name, rolle, pin='': dict(name=name, rolle=rolle, bild='1f468', farbe='#112233', pin=pin)
    papa.p('einrichten', leute=[P('Papa', 'eltern', '1234'), P('Mama', 'eltern', '5678'), P('Tim', 'kind')]); mama.p('anmelden', id=2, pin='5678'); tim.p('anmelden', id=3)
    assert papa.p('ha-dienste')[0] == 502
    assert tim.p('ha', url='http://x', token='y')[0] == 403 and tim.p('ha-dienste')[0] == 403
    assert papa.p('ha', url='file:///etc/passwd', token='x')[0] == 400
    papa.p('ha', url=f'http://127.0.0.1:{HA}', token='falsch'); r = papa.p('ha-dienste'); assert r[0] == 502 and 'Zugangsschlüssel' in r[1]['fehler'], r
    assert papa.p('ha', url=f'http://127.0.0.1:{HA}/', token='geheim', adresse='http://192.168.2.77')[0] == 200
    assert papa.p('ha-dienste')[1]['dienste'][:3] == ['mobile_app_iphone_mama', 'mobile_app_iphone_papa', 'mobile_app_pixel_tim']
    assert 'geheim' not in json.dumps([papa.z(), tim.z()]), 'Schlüssel verlässt den Server nicht'; assert 'ha' not in tim.z()
    papa.p('ha', url='http://127.0.0.1:1', token=''); assert db("SELECT v FROM einst WHERE k='ha'")[0][0].count('geheim') == 1 and ':1"' not in db("SELECT v FROM einst WHERE k='ha'")[0][0], 'Schlüssel wandert nicht zu neuer Adresse'
    for i, d in ((1, 'iphone_papa'), (2, 'iphone_mama'), (3, 'pixel_tim')): assert papa.p('person', id=i, dienst='mobile_app_' + d, ruhe_von='', ruhe_bis='')[0] == 200
    assert papa.p('ha-test', id=1)[0] == 200 and post('iphone_papa', 'Wuff')
    warte(lambda: ha.STROEME, 'Strom'); warte(lambda: papa.z()['ha']['strom'], 'Strom im Zustand')
    T = lambda k, **d: k.p('ticket', **{**dict(titel='Test', kat='anderes', bild='1f4a7', wer=None), **d})[1]['id']
    # Zuteilung, Knopf "Passt so"
    i = T(papa, titel='Müll', wer=3, knochen=3); m = warte(lambda: post('pixel_tim', 'Müll'), 'Zuteilung')[0]; assert m['data']['url'] == f'http://192.168.2.77/?t={i}'; assert not post('iphone_papa', 'Müll')
    tim.p('tun', id=i, tun='fertig'); m = warte(lambda: post('iphone_mama', 'Müll'), 'Prüfen Mama')[0]; kn = m['data']['actions'][0]['action']; warte(lambda: post('iphone_papa', 'Müll'), 'Prüfen Papa')
    ha.druecke(kn[:-1] + ('0' if kn[-1] != '0' else '1')); ha.druecke('TIKKO_passt_1_3_' + 'a' * 20); ha.druecke('ETWAS_ANDERES'); ha.druecke(None); time.sleep(.6); assert tim.t(i)['status'] == 'pruefen', 'gefälschter Knopf'
    ha.druecke(kn); warte(lambda: tim.t(i)['status'] == 'fertig', 'Knopf Passt'); warte(lambda: post('pixel_tim', '3 Knochen'), 'Lohnnachricht'); ha.druecke(kn); warte(lambda: post('iphone_mama', 'ging nicht mehr'), 'zweimal gedrückt')
    # Brennt: alle, Kinder nur wenn erlaubt; Knopf "Nehm ich"
    i = T(mama, titel='Rohrbruch', eilig=2, nur_gross=True); m = warte(lambda: post('iphone_papa', 'Rohrbruch'), 'Brennt')[0]; assert m['data']['priority'] == 'high'; assert not post('pixel_tim', 'Rohrbruch')
    ha.druecke(m['data']['actions'][0]['action']); warte(lambda: papa.t(i)['wer'] == 1, 'Nehm ich')
    # Belohnung
    b = [x for x in papa.z()['belohnungen']][0]; papa.p('belohnung', id=b['id'], titel='Zocken', bild='1f3ae', preis=2); tim.p('einloesen', id=b['id']); m = warte(lambda: post('iphone_papa', 'Zocken'), 'Antrag')[0]; ha.druecke(m['data']['actions'][0]['action']); warte(lambda: post('pixel_tim', 'Erlaubt'), 'Erlaubt')
    # Ruhezeit: Kind wartet, Eltern bekommen nur "Brennt"
    j = datetime.now(); hm = lambda d: (j + timedelta(minutes=d)).strftime('%H:%M')
    assert tim.p('person', id=3, ruhe_von='', ruhe_bis='')[0] == 200
    for x in (1, 3): papa.p('person', id=x, ruhe_von=hm(-30), ruhe_bis=hm(30))
    tim.p('person', id=3, ruhe_von='', ruhe_bis=''); assert next(p for p in papa.z()['personen'] if p['id'] == 3)['ruhe_von'] == hm(-30), 'Kind ändert Ruhezeit nicht'
    ha.POST.clear(); T(mama, titel='Leise eins', wer=1); T(mama, titel='Leise zwei', wer=1); T(mama, titel='Feuer', eilig=2); warte(lambda: post('iphone_papa', 'Feuer'), 'Brennt nachts'); time.sleep(.5); assert not post('iphone_papa', 'Leise') and not post('pixel_tim', 'Feuer'), ha.POST
    papa.p('person', id=1, ruhe_von=hm(-90), ruhe_bis=hm(-1)); db("DELETE FROM einst WHERE k='morgenpost'"); i = T(papa, titel='Heute fällig', wer=1, bis=date.today().isoformat())
    m = warte(lambda: post('iphone_papa', 'Guten Morgen'), 'Morgenpost')[0]; assert all(x in m['message'] for x in ('Leise eins', 'Leise zwei', 'Heute: Heute fällig')), m; time.sleep(.5); assert len([1 for s, d in ha.POST if s.endswith('papa')]) == 2, ha.POST
    # HA weg: später noch einmal
    ha.AUS.set(); mama.p('tun', id=T(papa, titel='Später', wer=2), tun='start'); warte(lambda: papa.z()['ha']['ok'] is False, 'Fehler sichtbar'); ha.AUS.clear(); db('UPDATE nachricht SET naechst=0 WHERE gehalten=0'); T(papa, titel='Anstoß', wer=2); warte(lambda: post('iphone_mama', 'Später'), 'nachgeholt')
    # Urlaub
    h = date.today(); iso = lambda d: (h + timedelta(d)).isoformat(); u = lambda **k: papa.p('einstellungen', urlaub=k)
    assert u(von=iso(3), bis=iso(1))[0] == 400 and u(von=iso(-9), bis=iso(-1))[0] == 400 and tim.p('einstellungen', urlaub=None)[0] == 403
    assert u(von=iso(2), bis=iso(9), packliste=True)[0] == 200; pk = [t for t in papa.z()['tickets'] if 'urlaubsfertig' in t['titel']]; assert len(pk) == 1 and len(pk[0]['schritte']) == 6 and pk[0]['bis'] == iso(1); u(von=iso(2), bis=iso(8), packliste=True); assert len([t for t in papa.z()['tickets'] if 'urlaubsfertig' in t['titel']]) == 1
    u(von=iso(0), bis=iso(8)); assert papa.z()['urlaub_jetzt'] is True
    papa.p('wdh', titel='Blumen', bild='1fab4', kat='anderes', alle=1, einheit='tag', naechst=iso(0), leute=[1, 3]); z = papa.z(); assert z['wdh'][0]['naechst'] == iso(1) and z['wdh'][0]['dran'] == 0 and not [t for t in z['tickets'] if t['wdh']], 'pausiert'
    i = T(papa, titel='Frist', bis=iso(0)); db("UPDATE einst SET v=? WHERE k='urlaub'", json.dumps({'von': iso(-5), 'bis': iso(-1)})); db('UPDATE ticket SET bis=? WHERE id=?', iso(-2), i)
    # Wandtablet
    wand.p('anmelden', id=1, pin='1234'); assert tim.p('tablet')[0] == 403; assert wand.p('tablet')[0] == 200; z = wand.z(); assert z['tablet'] and z['ich'] == 0 and 'ha' not in z and 'update' not in z, z.keys()
    for x in ('ticket', 'tun', 'person', 'einstellungen', 'belohnung', 'gesehen', 'person-weg'): assert wand.p(x, id=1)[0] == 403, x
    assert wand.r('GET', '/api/sicherung')[0] == 403
    i = wand.p('tablet-tun', als=1, tun='neu', ticket=dict(titel='Vom Tablet', kat='kaputt', bild='1f527', knochen=5, nur_gross=True, wer=3))[1]['id']; t = wand.t(i); assert (t['knochen'], t['nur_gross'], t['wer'], t['von']) == (1, 0, None, 1), t
    assert wand.p('tablet-tun', als=3, id=i, tun='nehmen')[0] == 200 and wand.p('tablet-tun', als=3, id=i, tun='fertig')[0] == 200; assert wand.p('tablet-tun', als=1, id=i, tun='passt')[0] == 403 and wand.p('tablet-tun', als=1, id=i, tun='passt', pin='9999')[0] == 403 and wand.p('tablet-tun', als=3, id=i, tun='passt')[0] == 403
    assert wand.p('tablet-tun', als=1, id=i, tun='loeschen', pin='1234')[0] == 403; assert wand.p('tablet-tun', als=1, id=i, tun='passt', pin='1234')[1]['abgerissen']; assert papa.p('tablet-tun', als=3, id=i, tun='nehmen')[0] == 403
    assert papa.z()['tablets'] == 1; papa.p('tablets-weg'); assert 'anmelden' in wand.z()
    # Urlaub vorbei: der Takt läuft jede Minute
    warte(lambda: papa.z()['urlaub'] is None, 'Urlaub vorbei', 70); assert next(t for t in papa.z()['tickets'] if t['titel'] == 'Frist')['bis'] == iso(0)
    papa.p('ha', weg=True); assert papa.z()['ha'] is None
    print('Nachrichten, Ruhezeiten, Urlaub, Wandtablet: bestanden')
finally: srv.terminate()
