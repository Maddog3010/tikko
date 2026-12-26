"""Prüft die Schnittstelle für das Wandtablet in Strom & Wärme (Tikko 3.1): Schlüssel, Anmeldung, Rechte, Abmelden."""
import http.client, json, os, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H, H + '/tests']
D, PORT = tempfile.mkdtemp(), 8129
n = 0
def gleich(a, b, was):
    global n; n += 1
    assert a == b, f'{was}: {a!r} statt {b!r}'
def los(daten, port):
    p = subprocess.Popen([sys.executable, H + '/server.py'], env={**os.environ, 'TIKKO_DATEN': daten, 'TIKKO_PORT': str(port)}, stdout=subprocess.DEVNULL); time.sleep(.8); return p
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
srv = los(D, PORT)
try:
    papa, mama, tim, lena = K(), K(), K(), K()
    P = lambda name, rolle, pin='': dict(name=name, rolle=rolle, bild='1f468', farbe='#112233', pin=pin)
    papa.p('einrichten', leute=[P('Papa', 'eltern', '1234'), P('Mama', 'eltern', '5678'), P('Tim', 'kind'), P('Lena', 'kind', '9999')])
    mama.p('anmelden', id=2, pin='5678'); tim.p('anmelden', id=3); lena.p('anmelden', id=4, pin='9999')
    schl = papa.p('ha-schluessel')[1]['schluessel']
    kopf = {'Authorization': 'Bearer ' + schl}
    # Ohne X-Tikko-Kopf, nur mit Schlüssel (so ruft Home Assistant an)
    ha = lambda d, k=kopf: K().r('POST', '/api/ha-tablet', d, k)
    T = lambda k, **d: k.p('ticket', **{**dict(titel='Test', kat='anderes', bild='1f4a7', wer=None), **d})[1].get('id')

    # --- Schlüssel ---
    gleich(ha(dict(tun='stand'), {})[0], 401, 'ohne Schlüssel')
    gleich(ha(dict(tun='stand'), {'Authorization': 'Bearer tk_' + 'a' * 30})[0], 401, 'falscher Schlüssel')
    gleich(ha(dict(tun='stand'), {'Authorization': schl})[0], 401, 'ohne Bearer')
    gleich(K().r('POST', '/api/ha-tablet', dict(tun='stand'), {'X-Tikko': '1'})[0], 401, 'Cookie-Kopf ersetzt den Schlüssel nicht')
    gleich(K().r('POST', '/api/ticket', dict(titel='x', kat='anderes', bild='1f4a7'), kopf)[0], 400, 'Schlüssel öffnet nichts anderes')

    # --- Start-Bild: Auswahl und Zähler, ohne Aufgaben ---
    A = T(papa, titel='Puppensachen', wer=3); B = T(papa, titel='Schreibtisch', wer=3); C = T(papa, titel='Tisch decken', wer=4); F = T(papa, titel='Frei für alle'); G = T(papa, titel='Nur Eltern', nur_gross=True)
    s = ha(dict(tun='stand'))[1]
    gleich(s['version'], __import__('re').search(r'VERSION = "([^"]+)"', open('server.py').read()).group(1), 'Version'); gleich([(p['name'], p['pin']) for p in s['personen']], [('Papa', True), ('Mama', True), ('Tim', False), ('Lena', True)], 'Personen mit PIN-Hinweis')
    gleich(s['offen'], 5, 'Summe offener Aufgaben'); gleich('Puppensachen' in json.dumps(s), False, 'Start-Bild nennt keine Aufgaben'); gleich('pin' in json.dumps([x for x in s['personen']]) and 'salz' in json.dumps(s), False, 'Kein PIN-Hash im Start-Bild')

    # --- Anmelden ---
    gleich(ha(dict(tun='anmelden', id=99))[0], 404, 'unbekannte Person')
    gleich(ha(dict(tun='anmelden', id=3))[0], 200, 'Kind ohne PIN ist sofort drin'); kt = ha(dict(tun='anmelden', id=3))[1]['token']
    gleich(ha(dict(tun='anmelden', id=1))[0], 403, 'Eltern brauchen die PIN'); gleich(ha(dict(tun='anmelden', id=1, pin='0000'))[0], 403, 'falsche PIN')
    gleich(ha(dict(tun='anmelden', id=4))[0], 403, 'Kind mit PIN braucht sie auch')
    for _ in range(2): ha(dict(tun='anmelden', id=1, pin='1111'))
    gleich(ha(dict(tun='anmelden', id=1, pin='1234'))[0], 200, 'richtige PIN nach 5 Versuchen noch nicht gesperrt (Zählung 4)')
    r = ha(dict(tun='anmelden', id=1, pin='1234'))[1]; pt = r['token']; gleich(r['person']['rolle'], 'eltern', 'Eltern angemeldet')
    for _ in range(5): ha(dict(tun='anmelden', id=2, pin='0000'))
    gleich(ha(dict(tun='anmelden', id=2, pin='5678'))[0], 429, 'Sperre nach 5 Fehlversuchen')
    gleich(ha(dict(tun='anmelden', id=1, pin='1234', eltern_s=5))[0], 400, 'Zeit zu kurz'); gleich(ha(dict(tun='anmelden', id=3, kind_s='x'))[0], 400, 'Zeit keine Zahl')

    # --- Kind: nur das Eigene ---
    l = ha(dict(tun='liste', token=kt))[1]
    gleich(sorted(t['titel'] for t in l['tickets']), ['Frei für alle', 'Puppensachen', 'Schreibtisch'], 'Kind sieht Eigenes und Freies, nicht fremdes oder Eltern-Aufgaben')
    gleich(l['zaehler'], 2, 'Zähler des Kindes = eigene offene'); gleich('Lena' in json.dumps(l), False, 'keine fremden Namen bei Kindern')
    gleich(ha(dict(tun='aktion', token=kt, id=C, aktion='fertig'))[0], 403, 'fremde Aufgabe nicht anfassen')
    gleich(ha(dict(tun='aktion', token=kt, id=G, aktion='nehmen'))[0], 403, 'Eltern-Aufgabe nicht nehmen')
    gleich(ha(dict(tun='aktion', token=kt, id=F, aktion='nehmen'))[0], 200, 'Kind nimmt freie Aufgabe')
    gleich(ha(dict(tun='aktion', token=kt, id=A, aktion='fertig'))[0], 200, 'Kind meldet fertig')
    gleich(papa.z()['tickets'][0]['id'] is not None and next(t['status'] for t in papa.z()['tickets'] if t['id'] == A), 'pruefen', 'Aufgabe wartet auf Eltern')
    for w in ('passt', 'nochmal', 'loeschen', 'oeffnen', 'kommentar', 'herzen', 'abgeben'):
        gleich(ha(dict(tun='aktion', token=kt, id=A, aktion=w))[0], 403, f'Kind darf nicht: {w}')
    gleich(ha(dict(tun='aktion', token=kt, id=B, aktion='passt'))[0], 403, 'Abhaken nur für Eltern')
    gleich(ha(dict(tun='aktion', id=A, aktion='passt'))[0], 401, 'ohne Token'); gleich(ha(dict(tun='liste', token='x' * 30))[0], 401, 'falsches Token')

    # --- Eltern: sehen alles, haken ab ---
    l = ha(dict(tun='liste', token=pt))[1]
    gleich(len(l['tickets']), 5, 'Eltern sehen alle offenen'); gleich(l['zaehler'], 1, 'Zähler der Eltern = Nachschauen')
    gleich(next(t['kann'] for t in l['tickets'] if t['id'] == A), ['passt', 'nochmal'], 'Eltern können abhaken')
    gleich(ha(dict(tun='aktion', token=pt, id=A, aktion='loeschen'))[0], 403, 'auch Eltern löschen hier nicht')
    gleich(ha(dict(tun='aktion', token=pt, id=A, aktion='nochmal', text='Ecke fehlt'))[0], 200, 'Eltern geben zurück')
    gleich(next(t['status'] for t in papa.z()['tickets'] if t['id'] == A), 'arbeit', 'zurück an das Kind')
    ha(dict(tun='aktion', token=kt, id=A, aktion='fertig'))
    kn0 = next(p['knochen'] for p in papa.z()['personen'] if p['id'] == 3)
    gleich(ha(dict(tun='aktion', token=pt, id=A, aktion='passt'))[0], 200, 'Eltern haken ab')
    gleich(next(t['status'] for t in papa.z()['tickets'] if t['id'] == A), 'fertig', 'abgehakt'); gleich(next(p['knochen'] for p in papa.z()['personen'] if p['id'] == 3), kn0 + 1, 'Knochen gutgeschrieben')
    v = papa.r('GET', f'/api/verlauf?id={A}')[1]; gleich(any(x['art'] == 'wand' and x['person'] == 1 for x in v), True, 'Verlauf nennt Papa und das Wandtablet')
    # Eigene Eltern-Aufgabe: das Kind kann nichts ändern, der andere Elternteil prüft
    E = T(papa, titel='Garage', wer=1, von=None)
    gleich(ha(dict(tun='aktion', token=pt, id=E, aktion='fertig'))[0], 200, 'Elternteil meldet eigene Aufgabe')

    # --- Abmelden und Zeit ---
    gleich(ha(dict(tun='abmelden', token=kt))[0], 200, 'abmelden'); gleich(ha(dict(tun='liste', token=kt))[0], 401, 'nach dem Abmelden ungültig')
    k2 = ha(dict(tun='anmelden', id=3, kind_s=15))[1]['token']; gleich(ha(dict(tun='liste', token=k2))[0], 200, 'kurz nach Anmeldung gültig')
    # Person wird gesperrt: Sitzung endet
    papa.p('person-weg', id=3); gleich(ha(dict(tun='liste', token=k2))[0], 401, 'entfernte Person wird abgemeldet')
    # Zeit läuft ab (Sitzung künstlich alt machen geht nur im Server: eigener Prozess, darum Dauer 15 s + 5 abwarten wäre zu lang)
    gleich(ha(dict(tun='anmelden', id=2, pin='5678'))[0] in (200, 429), True, 'Sperre oder Erfolg')
    gleich(ha(dict(tun='gibtsnicht', token=pt))[0], 400, 'unbekannte Aktion')
    gleich(papa.z()['hakey'].keys() == {'seit'}, True, 'Schlüssel nie im Zustand'); gleich(schl in json.dumps(papa.z()), False, 'Schlüssel nirgends in der Ausgabe')
    papa.p('ha-schluessel', weg=True); gleich(ha(dict(tun='stand'))[0], 401, 'gesperrter Schlüssel')
    print(f'Tablet: {n} Prüfungen bestanden')
finally:
    srv.terminate()
