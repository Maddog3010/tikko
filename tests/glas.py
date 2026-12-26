"""Prüft Tikko 3.3: Symbolkatalog, 3D-Bilder, Glas-Optik pro Gerät, Darstellung in den Einstellungen, Symbolsuche."""
import http.client, json, os, re, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H, H + '/tests']
D, PORT = tempfile.mkdtemp(), 8131
n = 0
def gleich(a, b, was):
    global n; n += 1
    assert a == b, f'{was}: {a!r} statt {b!r}'
def wahr(a, was): gleich(bool(a), True, was)
class K:
    def __init__(s): s.c = None
    def r(s, m, pfad, d=None):
        h = http.client.HTTPConnection('127.0.0.1', PORT, timeout=20); k = {'X-Tikko': '1'}
        if s.c: k['Cookie'] = s.c
        h.request(m, pfad, json.dumps(d) if d is not None else None, k); a = h.getresponse(); b = a.read()
        if a.getheader('Set-Cookie'): s.c = a.getheader('Set-Cookie').split(';')[0]
        try: return a.status, json.loads(b)
        except ValueError: return a.status, b
    def p(s, name, **d): return s.r('POST', '/api/' + name, d)
    def z(s): return s.r('GET', '/api/zustand')[1]

# --- Dateien: Katalog, 3D-Bilder, Alt-Liste ---
kat = open(H + '/web/katalog.js', encoding='utf-8').read()
KAT = json.loads(re.search(r'KATALOG = (.*);\n', kat, re.S).group(1))
codes = [z[0] for _, l in KAT for z in l]
gleich(len(KAT), 12, 'zwölf Bereiche'); gleich(len(codes), len(set(codes)), 'kein Symbol doppelt'); wahr(len(codes) >= 400, 'mehr als vierhundert Symbole')
gleich([c for c in codes if not os.path.isfile(f'{H}/web/img/g/{c}.webp')], [], 'jedes Katalogsymbol hat ein 3D-Bild')
wahr(all(z[1] for _, l in KAT for z in l), 'jedes Symbol hat einen deutschen Namen')
js = open(H + '/web/tikko.js', encoding='utf-8').read()
alt = set(re.search(r"const ALT = new Set\('([^']*)'", js).group(1).split(' '))
gleich(alt, {f[:-5] for f in os.listdir(H + '/web/img/e')}, 'ALT in tikko.js ist genau der flache Bestand')
gleich([c for c in alt if not os.path.isfile(f'{H}/web/img/g/{c}.webp')], [], 'jedes flache Symbol gibt es auch in 3D')
wahr(os.path.getsize(H + '/web/glas.css') > 5000, 'glas.css vorhanden')
wahr('/glas.css' in open(H + '/web/index.html').read(), 'index.html lädt glas.css')
wahr('MIT' in open(H + '/LIZENZEN.txt', encoding='utf-8').read() and 'CLDR' in open(H + '/LIZENZEN.txt', encoding='utf-8').read(), 'Lizenzen genannt')

srv = subprocess.Popen([sys.executable, H + '/server.py'], env={**os.environ, 'TIKKO_DATEN': D, 'TIKKO_PORT': str(PORT), 'TZ': 'Europe/Berlin'}, stdout=subprocess.DEVNULL); time.sleep(.9)
try:
    papa, tim = K(), K()
    P = lambda name, rolle, pin='': dict(name=name, rolle=rolle, bild='1f468', farbe='#4C93FF', pin=pin)
    papa.p('einrichten', leute=[P('Papa', 'eltern', '1234'), P('Tim', 'kind')]); tim.p('anmelden', id=2)
    neu = next(c for c in codes if c not in alt)
    # --- Server: neue Symbole, Rückgriff auf 3D, Helligkeit ---
    gleich(papa.p('ticket', titel='Mit neuem Symbol', kat='anderes', bild=neu, wer=None)[0], 200, 'neues 3D-Symbol wird angenommen')
    gleich(papa.p('ticket', titel='x', kat='anderes', bild='ffff-ffff', wer=None)[0], 400, 'Symbol ohne Bild wird abgelehnt')
    gleich(papa.p('ticket', titel='x', kat='anderes', bild='../server', wer=None)[0], 400, 'Pfad als Symbol wird abgelehnt')
    s, b = papa.r('GET', f'/img/e/{neu}.webp'); gleich((s, b[:4]), (200, b'RIFF'), 'altes Verzeichnis liefert für neue Symbole das 3D-Bild')
    gleich(papa.r('GET', '/img/e/ffff-ffff.webp')[0], 404, 'unbekanntes Bild bleibt 404')
    gleich(papa.r('GET', '/img/e/../../server.py')[0], 404, 'kein Ausbruch aus dem Web-Ordner')
    for t in ('auto', 'hell', 'dunkel'):
        gleich(papa.p('person', id=1, thema=t)[0], 200, f'Helligkeit {t}'); gleich(next(x for x in papa.z()['personen'] if x['id'] == 1)['thema'], t, f'{t} gespeichert')
    papa.p('person', id=1, thema='quatsch'); gleich(next(x for x in papa.z()['personen'] if x['id'] == 1)['thema'], 'dunkel', 'ungültige Helligkeit ändert nichts')

    R = papa.p('ticket', titel='Ringtest', kat='anderes', bild='1f4a7', wer=2)[1]['id']
    for k, w in ((tim, 'start'), (tim, 'fertig'), (papa, 'passt')): k.p('tun', id=R, tun=w)
    gleich(next(x for x in papa.z()['personen'] if x['id'] == 2)['woche'], 1, 'Tim hat diese Woche eins geschafft')
    papa.p('ticket', titel='Noch offen', kat='anderes', bild='1f4a7', wer=2)

    # --- Browser ---
    from playwright.sync_api import sync_playwright
    B = f'http://127.0.0.1:{PORT}'; fehler = []; O = os.environ.get('BILDER', '/tmp/bg'); os.makedirs(O, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        def seite(w, h, **k):
            c = b.new_context(viewport={'width': w, 'height': h}, locale='de-DE', **k); s = c.new_page()
            s.on('console', lambda m: fehler.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None); s.on('pageerror', lambda x: fehler.append(str(x))); s.goto(B); return s
        def pin(s, name, z=''):
            s.click(f'.gesichter button:has-text("{name}")')
            for x in z: s.click(f'.tasten [data-v="{x}"]')
            if z: s.click('.tasten .ok')
            s.wait_for_selector('.huelle')
        def warte(s, js, was=''):
            for _ in range(80):
                if s.evaluate(js): return
                s.wait_for_timeout(100)
            raise AssertionError('Zeit abgelaufen: ' + (was or js))
        a = seite(1280, 800); pin(a, 'Papa', '1234')
        gleich(a.evaluate("document.body.classList.contains('glas')"), False, 'Standard ist Klassisch')
        wahr('/img/e/' in a.get_attribute('.side .ichk img', 'src') or '/img/g/' in a.get_attribute('.side .ichk img', 'src'), 'Gesicht hat ein Bild')
        wahr(a.locator('.side [data-s=start] svg.ic').count() == 1 and a.locator('.side [data-s=start] img').count() == 0, 'klassisch: Linien-Symbol in der Leiste')
        a.click('.side [data-s=mehr]'); a.wait_for_selector('.optik')
        gleich(a.locator('.bgw').count(), 0, 'Hintergrund erst in der Glas-Optik'); gleich(a.locator('.optik .on b').inner_text(), 'Klassisch', 'Klassisch ist gewählt')
        # Glas einschalten
        a.click('.optik [data-v=glas]'); a.wait_for_selector('.bgw')
        gleich(a.evaluate("document.body.classList.contains('glas')"), True, 'Glas an'); gleich(a.evaluate("localStorage.getItem('tikko.optik')"), 'glas', 'pro Gerät gemerkt')
        gleich(a.locator('.side [data-a=seite] img').count(), 6, 'sechs 3D-Symbole in der Leiste'); gleich(a.locator('.side [data-a=seite] svg.ic').count(), 0, 'keine Linien-Symbole mehr')
        wahr(all('/img/g/' in x for x in a.eval_on_selector_all('.side [data-a=seite] img', 'e=>e.map(i=>i.src)')), 'Leiste nutzt /img/g/')
        warte(a, "[...document.querySelectorAll('img.em')].every(i=>i.complete)"); gleich(a.evaluate("[...document.querySelectorAll('img.em')].filter(i=>!i.naturalWidth).length"), 0, 'alle Bilder laden')
        a.click('.seg [data-a=spar][data-v=aus]'); wahr(a.evaluate("getComputedStyle(document.querySelector('.pn')).backdropFilter").startswith('blur'), 'Glas hat Unschärfe')
        a.reload(); a.wait_for_selector('.huelle'); gleich(a.evaluate("document.body.classList.contains('glas')"), True, 'Glas bleibt nach dem Neuladen')
        # Hintergründe
        a.click('.side [data-s=mehr]'); a.wait_for_selector('.bgw')
        for v in ('aurora', 'abend', 'ruhig', 'glut'):
            a.click(f'.bgw [data-v={v}]'); gleich(a.evaluate("document.body.dataset.bg"), v, f'Hintergrund {v}')
        # Helligkeit
        a.click('.seg [data-a=thema][data-v=hell]'); warte(a, "document.body.classList.contains('hell')"); gleich(a.evaluate("getComputedStyle(document.body).getPropertyValue('--tx').trim()"), '#17181c', 'hell: dunkle Schrift')
        a.screenshot(path=f'{O}/glas-hell-einstellungen.png')
        a.click('.seg [data-a=thema][data-v=auto]'); a.emulate_media(color_scheme='dark'); a.wait_for_timeout(300); gleich(a.evaluate("document.body.classList.contains('hell')"), False, 'Automatisch: Gerät dunkel')
        a.emulate_media(color_scheme='light'); a.wait_for_timeout(300); gleich(a.evaluate("document.body.classList.contains('hell')"), True, 'Automatisch: Gerät hell, ohne Neuladen')
        a.emulate_media(color_scheme='dark')
        a.click('.seg [data-a=thema][data-v=dunkel]')
        # Sparmodus
        a.click('.seg [data-a=spar][data-v=an]'); wahr(a.evaluate("document.body.classList.contains('spar')"), 'Sparmodus an'); gleich(a.evaluate("getComputedStyle(document.querySelector('.pn')).backdropFilter"), 'none', 'Sparmodus ohne Unschärfe')
        a.click('.seg [data-a=spar][data-v=aus]'); gleich(a.evaluate("document.body.classList.contains('spar')"), False, 'Sparmodus aus')
        a.click('.seg [data-a=spar][data-v=auto]')
        # Weniger Bewegung
        a.check('[data-f="o.ruhe"]'); wahr(a.evaluate("document.body.classList.contains('ruhe')"), 'weniger Bewegung an'); gleich(a.evaluate("getComputedStyle(document.querySelector('.huelle')).animationName"), 'none', 'keine Animation')
        a.uncheck('[data-f="o.ruhe"]')
        # Symbolwahl: Passend zum Titel, Suche, Bereiche, Zuletzt benutzt
        a.click('.top .neu'); a.click('.tiles [data-v=kaputt]'); a.fill('[data-f="f.titel"]', 'Fahrrad Kette ölen'); a.click('[data-a=bildwahl]'); a.wait_for_selector('.bildliste')
        wahr('Passend zum Titel' in a.inner_text('.bildliste'), 'Vorschläge zum Titel'); wahr(a.locator('.bildliste h3:has-text("Passend") + .raster button[title*="Fahrrad"]').count() >= 1, 'Fahrrad wird vorgeschlagen')
        gleich(a.locator('.bildliste h3').count() >= 13, True, 'alle Bereiche untereinander')
        for q in ('schlüssel', 'schluessel', 'fußball', 'fussball'): a.fill('[data-f="m.bq"]', q); a.wait_for_timeout(150); wahr(a.locator('.bildliste button').count() >= 1, f'Suche nach {q} findet etwas (Umlaut und ß)')
        a.fill('[data-f="m.bq"]', 'xqzxqz'); a.wait_for_timeout(200); wahr('kein Symbol' in a.inner_text('.bildliste'), 'Suche ohne Treffer sagt es')
        gleich(a.evaluate("document.activeElement.dataset.f"), 'm.bq', 'Fokus bleibt im Suchfeld')
        a.fill('[data-f="m.bq"]', ''); a.click('.bkat [data-v="Tiere"]'); gleich(a.locator('.bildliste h3').count(), 1, 'ein Bereich'); a.click('.bkat [data-v=alle]')
        a.fill('[data-f="m.bq"]', 'rad'); a.wait_for_timeout(200); wahr(a.locator('.bildliste button').count() >= 2, 'Suche findet Treffer')
        code = a.eval_on_selector('.bildliste button', 'b=>b.dataset.v'); a.click('.bildliste button >> nth=0'); a.wait_for_selector('.titelz .kachel img')
        gleich(a.get_attribute('.titelz .kachel img', 'src'), f'/img/g/{code}.webp' if code not in alt else f'/img/g/{code}.webp', 'gewähltes Symbol steht im Formular')
        a.click('.dlgf .rot'); a.wait_for_selector('.dlg', state='detached')
        t = next(x for x in papa.z()['tickets'] if x['titel'] == 'Fahrrad Kette ölen'); gleich(t['bild'], code, 'Ticket hat das gewählte Symbol')
        a.click('.top .neu'); a.click('.tiles [data-v=kaputt]'); a.fill('[data-f="f.titel"]', 'Etwas anderes'); a.click('[data-a=bildwahl]'); a.wait_for_selector('.bildliste')
        wahr('Zuletzt benutzt' in a.inner_text('.bildliste') and a.locator('.bildliste h3:has-text("Zuletzt") + .raster button').first.get_attribute('data-v') == code, 'Zuletzt benutzt zeigt das Symbol'); a.keyboard.press('Escape'); a.keyboard.press('Escape')
        # Symbol raten aus dem Katalog: "Gießkanne" hat nur dort ein Symbol
        a.click('.top .neu'); a.click('.tiles [data-v=kaputt]'); a.fill('[data-f="f.titel"]', 'Fahrradschlauch flicken'); a.wait_for_timeout(200); wahr(a.get_attribute('.titelz .kachel img', 'src') != '/img/g/1f4ac.webp', 'Symbol wird geraten'); a.keyboard.press('Escape')
        # Karten, Ring, Seiten
        a.wait_for_timeout(800)
        while a.locator('.fs').count(): a.click('.fs'); a.wait_for_timeout(400)
        a.click('.side [data-s=rat]'); a.wait_for_selector('.pn'); a.click('.side [data-s=start]'); a.wait_for_selector('.avr'); wahr(a.locator('.avr').count() >= 1, 'Ring ums Gesicht bei Tim')
        gleich(a.evaluate("getComputedStyle(document.querySelector('.avr'), '::before').backgroundImage.startsWith('conic-gradient')"), True, 'der Ring ist ein Kreisdiagramm')
        gleich(a.evaluate("document.querySelector('.avr').style.getPropertyValue('--fo')"), '0.50', 'Ring zeigt die Hälfte (1 von 2)')
        a.click('.side [data-s=board]'); a.wait_for_selector('.tk'); wahr(a.evaluate("getComputedStyle(document.querySelector('.tk')).borderTopColor") != 'rgba(0, 0, 0, 0)', 'Karte hat einen Rand')
        wahr(a.evaluate("document.querySelector('.tk').style.getPropertyValue('--pf')") != '', 'Karte kennt die Farbe der Person')
        a.screenshot(path=f'{O}/glas-board.png')
        # Klassisch zurück: alte Symbole flach
        a.click('.side [data-s=mehr]'); a.click('.optik [data-v=klassisch]'); a.wait_for_timeout(200); gleich(a.evaluate("document.body.classList.contains('glas')"), False, 'Klassisch wieder an')
        wahr(a.locator('.side [data-s=start] svg.ic').count() == 1, 'Linien-Symbole zurück'); warte(a, "[...document.querySelectorAll('img.em')].every(i=>i.complete)"); gleich(a.evaluate("[...document.querySelectorAll('img.em')].filter(i=>!i.naturalWidth).length"), 0, 'klassisch: alle Bilder laden')
        wahr(any('/img/e/' in x for x in a.eval_on_selector_all('img.em', 'e=>e.map(i=>i.src)')), 'klassisch nutzt weiter die flachen Symbole')
        # Handy: Glas ohne Seitwärts-Scrollen
        m = seite(390, 844, has_touch=True, is_mobile=True, device_scale_factor=2); m.evaluate("localStorage.setItem('tikko.optik','glas')"); m.reload(); pin(m, 'Tim'); m.wait_for_timeout(900)
        while m.locator('.fs').count(): m.click('.fs'); m.wait_for_timeout(400)
        for s in ('start', 'board', 'einkauf', 'rat', 'preise', 'mehr'):
            m.click(f'.side [data-s={s}]'); m.wait_for_timeout(300)
            gleich(m.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), True, f'Handy {s}: kein Seitwärts-Scrollen')
            if s in ('start', 'board', 'mehr'): m.screenshot(path=f'{O}/glas-handy-{s}.png')
        gleich(m.evaluate("(()=>{const r=[...document.querySelectorAll('.side > *')].map(e=>e.getBoundingClientRect());return r.every(x=>x.right<=innerWidth+1&&x.left>=-1)})()"), True, 'Handy: Leiste passt in die Breite')
        # Wandtablet in Glas: alles auf einen Bildschirm, nichts läuft über
        w = seite(1280, 800); pin(w, 'Papa', '1234'); w.evaluate("localStorage.setItem('tikko.optik','glas')"); w.evaluate("fetch('/api/tablet',{method:'POST',headers:{'Content-Type':'application/json','X-Tikko':'1'},body:'{}'})"); w.wait_for_timeout(400); w.reload(); w.wait_for_selector('.wandw')
        for (bw, bh) in ((1280, 800), (1024, 600), (800, 1280), (1920, 1080)):
            w.set_viewport_size({'width': bw, 'height': bh}); w.wait_for_timeout(500)
            gleich(w.evaluate("document.documentElement.scrollHeight <= innerHeight + 1 && document.documentElement.scrollWidth <= innerWidth + 1"), True, f'Wandtablet {bw}x{bh}: kein Scrollen')
        wahr(w.evaluate("document.body.classList.contains('glas')"), 'Wandtablet in Glas'); w.screenshot(path=f'{O}/glas-wand.png')
        gleich(a.evaluate("[...document.querySelectorAll('img.em')].length > 0"), True, 'Bilder vorhanden')
        b.close()
    gleich(fehler, [], 'keine Fehler in der Konsole')
finally:
    srv.terminate()
print(f'Glas-Optik und Symbolkatalog: {n} Prüfungen bestanden')
