"""Bonus-Knochen im Browser (Tikko 3.4): Auswahl im Dialog, Summe, Knopf, Feier beim Kind."""
import http.client, json, os, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D, PORT = tempfile.mkdtemp(), 8133
def api(c, pfad, d):
    h = http.client.HTTPConnection('127.0.0.1', PORT); k = {'X-Tikko': '1'}
    if c[0]: k['Cookie'] = c[0]
    h.request('POST', '/api/' + pfad, json.dumps(d), k); a = h.getresponse(); b = json.loads(a.read() or b'{}')
    if a.getheader('Set-Cookie'): c[0] = a.getheader('Set-Cookie').split(';')[0]
    return b
srv = subprocess.Popen([sys.executable, H + '/server.py'], env={**os.environ, 'TIKKO_DATEN': D, 'TIKKO_PORT': str(PORT)}, stdout=subprocess.DEVNULL); time.sleep(.8)
fehler = []
def ok(b, was):
    if not b: fehler.append(was)
try:
    P = lambda name, rolle, pin='': dict(name=name, rolle=rolle, bild='1f468', farbe='#112233', pin=pin)
    pc, tc = [None], [None]
    api(pc, 'einrichten', dict(leute=[P('Papa', 'eltern', '1234'), P('Tim', 'kind')])); api(pc, 'anmelden', dict(id=1, pin='1234')); api(tc, 'anmelden', dict(id=2))
    t = api(pc, 'ticket', dict(titel='Zimmer aufräumen', kat='anderes', bild='1f4a7', wer=2, knochen=2))['id']; api(tc, 'tun', dict(id=t, tun='fertig'))
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        def seite(c, w=1000, h=900):
            x = b.new_context(viewport=dict(width=w, height=h)); x.add_cookies([dict(name=c[0].split('=')[0], value=c[0].split('=', 1)[1], url=f'http://127.0.0.1:{PORT}')]); p = x.new_page(); p.goto(f'http://127.0.0.1:{PORT}/'); p.wait_for_selector('.kachel, .tf, .nimm, body', timeout=8000); time.sleep(.8); return p
        p = seite(pc)
        p.get_by_text('Zimmer aufräumen').first.click(); time.sleep(.6)
        ok(p.locator('.bonusb').count() == 1, 'Bonus-Feld im Dialog')
        ok(p.locator('.bchips button').count() == 6, 'sechs Chips (keiner, +1 bis +5)')
        ok(p.locator('.bonusb input').count() == 0, 'ohne Bonus keine Begründung')
        p.locator('.bchips button[data-v="3"]').click(); time.sleep(.3)
        ok('+3 Bonus' in p.locator('.modal, dialog, body').first.inner_text() or 'Passt so! (+3 Bonus)' in p.content(), 'Knopf nennt Bonus')
        ok('= 5 Knochen' in p.inner_text('body'), 'Summe 2 + 3 = 5')
        p.fill('.bonusb input', 'Ganz allein gemacht'); time.sleep(.2); p.screenshot(path='/tmp/bonus-dialog.png')
        ok(p.input_value('.bonusb input') == 'Ganz allein gemacht', 'Text bleibt beim Tippen stehen')
        p.locator('.bchips button[data-v="3"]').click(); time.sleep(.3)
        ok(p.locator('.bonusb input').count() == 0, 'zweiter Klick nimmt den Bonus zurück')
        p.locator('.bchips button[data-v="2"]').click(); time.sleep(.2); p.fill('.bonusb input', 'Ganz allein gemacht')
        p.get_by_role('button', name='Passt so!').first.click(); time.sleep(1.2)
        k = seite(tc)
        txt = k.inner_text('body'); html = k.content()
        ok('Bonus' in html and 'Ganz allein gemacht' in html, 'Kind sieht Bonus und Begründung in der Feier')
        k.screenshot(path='/tmp/bonus-kind.png'); p.screenshot(path='/tmp/bonus-eltern.png')
        b.close()
    print('Fehler:', fehler if fehler else 'keine'); sys.exit(1 if fehler else 0)
finally:
    srv.terminate(); srv.wait()
