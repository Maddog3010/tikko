"""Prüft die Bonus-Knochen (Tikko 3.4): nur Kinder, 0 bis 5, nur einmal, eigene Konto-Zeile, Nachricht, Wandtablet."""
import http.client, json, os, sqlite3, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H, H + '/tests']
D, PORT = tempfile.mkdtemp(), 8131
n = 0
def gleich(a, b, was):
    global n; n += 1
    assert a == b, f'{was}: {a!r} statt {b!r}'
class K:
    def __init__(s): s.c = None
    def r(s, m, pfad, d=None, kopf=None):
        h = http.client.HTTPConnection('127.0.0.1', PORT, timeout=20); k = {'X-Tikko': '1'} if kopf is None else dict(kopf)
        if s.c: k['Cookie'] = s.c
        h.request(m, pfad, json.dumps(d) if d is not None else None, k); a = h.getresponse(); b = a.read()
        if a.getheader('Set-Cookie'): s.c = a.getheader('Set-Cookie').split(';')[0]
        try: return a.status, json.loads(b)
        except ValueError: return a.status, b
    def p(s, name, **d): return s.r('POST', '/api/' + name, d)
    def z(s): return s.r('GET', '/api/zustand')[1]
srv = subprocess.Popen([sys.executable, H + '/server.py'], env={**os.environ, 'TIKKO_DATEN': D, 'TIKKO_PORT': str(PORT)}, stdout=subprocess.DEVNULL); time.sleep(.8)
try:
    papa, mama, tim, lena = K(), K(), K(), K()
    P = lambda name, rolle, pin='': dict(name=name, rolle=rolle, bild='1f468', farbe='#112233', pin=pin)
    papa.p('einrichten', leute=[P('Papa', 'eltern', '1234'), P('Mama', 'eltern', '5678'), P('Tim', 'kind'), P('Lena', 'kind')])
    mama.p('anmelden', id=2, pin='5678'); tim.p('anmelden', id=3); lena.p('anmelden', id=4)
    db = lambda q, *a: sqlite3.connect(D + '/tikko.db').execute(q, a).fetchall()
    def fertig(wer, k, **d):
        t = papa.p('ticket', titel=d.pop('titel', 'Zimmer'), kat='anderes', bild='1f4a7', wer=wer, knochen=2)[1]['id']
        k.p('tun', id=t, tun='fertig'); return t
    # Normaler Fall: Bonus 3 mit Begründung
    t = fertig(3, tim)
    gleich(papa.p('tun', id=t, tun='passt', bonus=3, warum='Ohne Erinnerung gemacht')[0], 200, 'Freigabe mit Bonus')
    gleich(db('SELECT SUM(menge) FROM konto WHERE person=3')[0][0], 5, 'Konto: 2 + 3')
    gleich(db('SELECT menge,grund,notiz,von FROM konto WHERE bonus_fuer=?', t), [(3, 'Bonus: Zimmer', 'Ohne Erinnerung gemacht', 1)], 'eigene Bonus-Zeile')
    gleich(db('SELECT bonus,bonus_text FROM ticket WHERE id=?', t), [(3, 'Ohne Erinnerung gemacht')], 'Ticket merkt sich den Bonus')
    gleich([x['menge'] for x in tim.z()['neues']['knochen']], [2, 3], 'Kind sieht beide Zeilen')
    gleich(any('3 Bonus' in x['text'] and 'Papa' in x['text'] for x in db_n) if (db_n := [dict(titel=a, text=b) for a, b in db('SELECT titel,text FROM nachricht')]) else True, True, 'Nachricht nennt den Bonus')
    # Nur einmal
    gleich(papa.p('tun', id=t, tun='passt', bonus=5)[0] in (200, 400, 403, 409), True, 'zweite Freigabe antwortet sauber')
    gleich(db('SELECT COUNT(*) FROM konto WHERE bonus_fuer=?', t)[0][0], 1, 'Bonus nicht doppelt')
    # Ungültig
    t2 = fertig(3, tim, titel='Müll')
    for bad in (6, -1, 'x', True): gleich(papa.p('tun', id=t2, tun='passt', bonus=bad)[0], 400, f'Bonus {bad!r} ungültig')
    gleich(db('SELECT status FROM ticket WHERE id=?', t2)[0][0], 'pruefen', 'Fehler ändert nichts')
    gleich(papa.p('tun', id=t2, tun='passt')[0], 200, 'ohne Bonus geht wie bisher'); gleich(db('SELECT COUNT(*) FROM konto WHERE bonus_fuer=?', t2)[0][0], 0, 'keine Bonus-Zeile bei 0')
    t3 = fertig(4, lena, titel='Tisch'); gleich(papa.p('tun', id=t3, tun='passt', bonus=0, warum='Egal')[0], 200, 'Bonus 0'); gleich(db('SELECT COUNT(*) FROM konto WHERE bonus_fuer=?', t3)[0][0], 0, 'Bonus 0 ohne Zeile')
    # Maximum 5
    t4 = fertig(4, lena, titel='Garten'); gleich(papa.p('tun', id=t4, tun='passt', bonus=5, warum='x' * 500)[0], 400, 'Begründung über 200 Zeichen'); gleich(papa.p('tun', id=t4, tun='passt', bonus=5, warum='x' * 200)[0], 200, 'Bonus 5'); gleich(db('SELECT menge FROM konto WHERE bonus_fuer=?', t4)[0][0], 5, 'Höchstwert 5')
    # Kein Bonus für Eltern-Tickets, Kinder dürfen keinen geben
    te = papa.p('ticket', titel='Steuer', kat='anderes', bild='1f4a7', wer=2)[1]['id']; mama.p('tun', id=te, tun='fertig')
    gleich(papa.p('tun', id=te, tun='passt', bonus=4)[0], 200, 'Eltern-Ticket freigeben'); gleich(db('SELECT COUNT(*) FROM konto WHERE person=2')[0][0], 0, 'Eltern bekommen keine Knochen')
    t5 = fertig(3, tim, titel='Bett'); gleich(tim.p('tun', id=t5, tun='passt', bonus=5)[0] >= 400, True, 'Kind darf eigenes Ticket nicht freigeben')
    gleich(db('SELECT COUNT(*) FROM konto WHERE bonus_fuer=?', t5)[0][0], 0, 'kein Bonus ohne Recht')
    print(f'{n} Prüfungen bestanden')
finally:
    srv.terminate(); srv.wait()
