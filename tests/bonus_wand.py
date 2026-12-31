"""Bonus-Knochen am Wandtablet in Tikko (3.4): Auswahl vor Gesicht und PIN, Konto stimmt."""
import http.client, json, os, sqlite3, subprocess, sys, tempfile, time
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D, PORT = tempfile.mkdtemp(), 8134
def api(c, pfad, d):
    h = http.client.HTTPConnection('127.0.0.1', PORT); k = {'X-Tikko': '1'}
    if c[0]: k['Cookie'] = c[0]
    h.request('POST', '/api/' + pfad, json.dumps(d), k); a = h.getresponse(); b = json.loads(a.read() or b'{}')
    if a.getheader('Set-Cookie'): c[0] = a.getheader('Set-Cookie').split(';')[0]
    return b
srv = subprocess.Popen([sys.executable, H + '/server.py'], env={**os.environ, 'TIKKO_DATEN': D, 'TIKKO_PORT': str(PORT)}, stdout=subprocess.DEVNULL); time.sleep(.8)
try:
    P = lambda name, rolle, pin='': dict(name=name, rolle=rolle, bild='1f468', farbe='#112233', pin=pin)
    pc, tc = [None], [None]
    api(pc, 'einrichten', dict(leute=[P('Papa', 'eltern', '1234'), P('Mama', 'eltern', '5678'), P('Tim', 'kind')])); api(pc, 'anmelden', dict(id=1, pin='1234')); api(tc, 'anmelden', dict(id=3))
    t = api(pc, 'ticket', dict(titel='Zimmer aufräumen', kat='anderes', bild='1f4a7', wer=3, knochen=2))['id']; api(tc, 'tun', dict(id=t, tun='fertig'))
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        x = b.new_context(viewport=dict(width=1280, height=800)); x.add_cookies([dict(name=pc[0].split('=')[0], value=pc[0].split('=', 1)[1], url=f'http://127.0.0.1:{PORT}')])
        w = x.new_page(); w.goto(f'http://127.0.0.1:{PORT}/'); w.wait_for_selector('.side', timeout=8000)
        w.click('.side [data-s=mehr]'); w.click('text=Dieses Gerät als Wandtablet'); w.click('text=Umschalten'); w.wait_for_selector('.wandw')
        w.click('.li:has-text("Passt es so?")'); w.wait_for_selector('.bonusb')
        assert w.locator('.bchips button').count() == 6, 'Chips'
        w.click('.bchips button[data-v="4"]'); w.fill('.bonusb input', 'Prima Arbeit'); w.click('.dlg .gesichter button:has-text("Mama")')
        for c in '5678': w.click(f'.pinbox [data-v="{c}"]')
        w.click('.pinbox .ok'); w.wait_for_selector('.abr'); html = w.content(); assert '4 Bonus-Knochen' in html and 'Prima Arbeit' in html, 'Feier'
        b.close()
    z = sqlite3.connect(D + '/tikko.db').execute('SELECT SUM(menge), COUNT(*) FROM konto WHERE person=3').fetchone()
    assert z == (6, 2), z
    print('Wandtablet-Bonus: bestanden')
finally:
    srv.terminate(); srv.wait()
