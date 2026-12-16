import os,sys,subprocess,tempfile,time,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ha_attrappe as ha; ha.start(8127)
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d=tempfile.mkdtemp(); P='8123'; U=d+'/u'; LF=d+'/lauf'; os.makedirs(U); os.makedirs(LF)
def stand(**k): json.dump(k,open(U+'/status.json','w'))
stand(auto=True)
srv=subprocess.Popen([sys.executable,H+'/server.py'],env={**os.environ,'TIKKO_DATEN':d,'TIKKO_PORT':P,'TIKKO_UPDATE':U,'TIKKO_LAUF':LF,'TZ':'Europe/Berlin'}); time.sleep(1)
B=f'http://127.0.0.1:{P}'; O=os.environ.get('BILDER','/tmp/b'); os.makedirs(O,exist_ok=True); fehler=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    def seite(w,h,**k):
        c=b.new_context(viewport={'width':w,'height':h},locale='de-DE',timezone_id='Europe/Berlin',**k); s=c.new_page()
        s.on('console',lambda m:fehler.append(m.text) if m.type=='error' else None); s.on('pageerror',lambda x:fehler.append(str(x))); s.goto(B); return s
    n=[0]
    def bild(s,name): n[0]+=1; s.wait_for_timeout(250); s.screenshot(path=f'{O}/{n[0]:02d}-{name}.png')
    def pin(s,name,z):
        s.click(f'.gesichter button:has-text("{name}")')
        if z:
            for x in z: s.click(f'.tasten [data-v="{x}"]')
            s.click('.tasten .ok')
        s.wait_for_selector('.huelle')
    a=seite(1440,900); a.wait_for_selector('.ep'); a.click('text=Tikko starten'); a.wait_for_selector('text=braucht eine PIN'); 
    a.fill('[data-f="e.0.pin"]','1234'); a.fill('[data-f="e.1.pin"]','5678'); bild(a,'einrichten'); a.click('text=Tikko starten'); a.wait_for_selector('.huelle'); bild(a,'start-pc')
    # neues Ticket mit geratenem Symbol, Schritten, Knochen
    a.click('.top .neu'); a.click('.tiles [data-v=anderes]'); a.fill('[data-f="f.titel"]','Restmüll rausstellen'); assert '1f5d1' in a.get_attribute('.titelz .kachel img','src')
    a.click('.werw button:has-text("Tim")'); a.click('[data-a="mehr-felder"]'); a.click('.seg [data-k=knochen][data-v="3"]'); a.fill('[data-f="f.schritte"]','Sack zubinden\nTonne an die Straße'); bild(a,'formular'); a.click('.dlgf .rot'); a.wait_for_selector('text=Ticket ist aufgegeben')
    a.click('.side [data-s=board]'); bild(a,'board')
    k=a.locator('.tk:has-text("Lampe im Flur")'); k.drag_to(a.locator('[data-spalte=arbeit]')); a.wait_for_selector('[data-spalte=arbeit] .tk:has-text("Lampe")')
    a.click('.tk:has-text("Wasserhahn") .tkauf'); a.wait_for_selector('.verl p'); a.click('.hak >> nth=0'); a.wait_for_selector('.hak.on'); a.fill('[data-f="m.kommentar"]','Dichtung ist <b>besorgt</b>'); a.keyboard.press('Enter'); a.wait_for_selector('.bu'); a.click('.wahlh [data-v="4"]'); a.wait_for_timeout(300); bild(a,'ticket'); a.keyboard.press('Escape')
    # Wiederholung
    a.click('.tabs [data-s=wdh]'); a.click('text=Erste Wiederholung'); a.fill('[data-f="f.titel"]','Blumen gießen im Flur'); a.click('.werw button:has-text("Lena")'); a.click('.werw button:has-text("Tim")'); bild(a,'wdh-form'); a.click('.dlgf .rot'); a.wait_for_selector('.rr'); bild(a,'wdh')
    # Kind am Handy
    t=seite(390,844,has_touch=True,is_mobile=True,device_scale_factor=2); bild(t,'wer'); t.click('.gesichter button:has-text("Papa")'); t.click('.tasten [data-v="1"]'); bild(t,'pin')
    for x in '111': t.click(f'.tasten [data-v="{x}"]')
    t.click('.tasten .ok'); t.wait_for_selector('text=Die PIN stimmt nicht'); t.click('.zurueck'); pin(t,'Tim',''); bild(t,'kind-start')
    t.click('.li:has-text("Restmüll"),.held [data-a=ticket]'); t.wait_for_selector('.dlg'); bild(t,'kind-ticket'); t.keyboard.press('Escape')
    t.evaluate("window.scrollTo(0,0)"); tid=t.evaluate("(async()=>{const z=await (await fetch('/api/zustand')).json();return z.tickets.find(t=>t.titel.startsWith('Restm')).id})()")
    t.click('.side [data-s=board]'); bild(t,'kind-board'); t.click(f'.tk[data-id="{tid}"] .tkauf'); t.click('.dlgf button:has-text("Schon fertig")'); t.wait_for_selector('text=schaut noch jemand nach'); t.keyboard.press('Escape')
    # Papa gibt frei, Animation
    a.click('.side [data-s=start]'); a.wait_for_selector('text=Bitte nachschauen',timeout=8000); bild(a,'start-pruefen'); a.click('.li:has-text("Restmüll")'); a.click('button:has-text("Passt so!")'); a.wait_for_selector('.abr'); a.wait_for_timeout(750); a.screenshot(path=f'{O}/anim1.png'); a.wait_for_timeout(1400); a.screenshot(path=f'{O}/anim2.png')
    t.wait_for_selector('.abr',timeout=9000); t.wait_for_selector('.gold',timeout=9000); bild(t,'trophaee'); t.click('.gold button'); t.wait_for_timeout(400)
    t.click('.side [data-s=preise]'); bild(t,'kind-preise')
    a.wait_for_selector('.abr',state='detached',timeout=6000); a.click('.side [data-s=einkauf]'); a.fill('[data-f="ek"]','Milch'); a.keyboard.press('Enter'); a.wait_for_selector('.hak:has-text("Milch")'); a.fill('[data-f="ek"]','Brot'); a.keyboard.press('Enter'); a.wait_for_selector('.hak:has-text("Brot")'); a.click('.hak:has-text("Milch")'); a.wait_for_selector('.hak.on:has-text("Milch")'); bild(a,'einkauf')
    a.click('.side [data-s=rat]'); a.fill('[data-f="th"]','Taschengeld'); a.keyboard.press('Enter'); a.wait_for_selector('.hak:has-text("Taschengeld")'); bild(a,'rat')
    a.click('.side [data-s=board]'); a.click('.tk:has-text("Restmüll") .tkauf'); a.wait_for_selector('.dlg')
    if a.locator('text=Tauschen oder helfen').count(): a.click('text=Tauschen oder helfen'); a.wait_for_selector('.werw'); bild(a,'bitte')
    a.keyboard.press('Escape'); a.keyboard.press('Escape'); assert a.locator('#saison').count()==1
    a.click('.side [data-s=mehr]'); a.wait_for_selector('text=Tickets aus Home Assistant'); a.click('text=Schlüssel erzeugen'); a.wait_for_selector('textarea.code'); assert 'Bearer tk_' in a.input_value('textarea.code'); bild(a,'hakey'); a.click('.dlgf .rot'); a.wait_for_selector('.dlg',state='detached'); bild(a,'einstellungen3')
    a.click('.side [data-s=preise]'); bild(a,'trophaeen'); a.click('.side [data-s=mehr]'); bild(a,'einstellungen')
    a.click('[data-a=thema][data-v=hell]'); a.wait_for_selector('body.hell'); a.click('.side [data-s=start]'); bild(a,'hell-start'); a.click('.side [data-s=board]'); bild(a,'hell-board')
    m=seite(390,844,has_touch=True,is_mobile=True,device_scale_factor=2); pin(m,'Mama','5678'); bild(m,'mama-handy'); m.click('.side .plus'); bild(m,'handy-form'); 
    for s in (t,m): 
        assert s.evaluate('document.documentElement.scrollWidth<=innerWidth'),'zu breit'
    w=seite(1280,800); pin(w,'Mama','5678'); w.click('.side [data-s=board]'); bild(w,'tablet-board')
    # Belohnung, Foto, neue Person, Archiv
    a.click('.side [data-s=preise]'); a.click('text=Belohnung anlegen'); a.fill('[data-f="f.titel"]','Eis essen'); a.fill('[data-f="f.preis"]','2'); a.click('.dlgf .rot'); a.wait_for_selector('.li:has-text("Eis essen")')
    t.wait_for_selector('text=2 einlösen',timeout=9000); t.click('text=2 einlösen'); t.click('text=Ja, einlösen'); t.wait_for_selector('text=müssen noch bestätigen'); a.click('.side [data-s=start]'); a.wait_for_selector('text=Tim möchte: Eis essen',timeout=9000); bild(a,'antrag'); a.click('text=Erlauben'); t.wait_for_selector('text=Erlaubt, viel Spaß',timeout=9000)
    m.keyboard.press('Escape'); m.click('.side .plus'); m.click('.tiles [data-v=kaputt]'); m.fill('[data-f="f.titel"]','Fahrrad quietscht'); m.set_input_files('[data-foto=neu]',H+'/web/img/icon-512.png'); m.wait_for_selector('text=Foto ist dabei'); m.click('.dlgf .rot'); m.wait_for_selector('.dlg',state='detached'); m.click('.side [data-s=board]'); m.click('.tk:has-text("quietscht") .tkauf'); m.wait_for_selector('.dfoto img'); m.wait_for_selector('.verl p'); bild(m,'foto'); m.click('text=Löschen'); m.click('.frage .dlgf .rot'); m.wait_for_selector('.dlg',state='detached'); assert not m.locator('.tk:has-text("quietscht")').count()
    a.click('.side [data-s=mehr]'); a.click('text=Person hinzufügen'); a.fill('[data-f="f.name"]','Oma <i>'); a.wait_for_timeout(4500); assert a.input_value('[data-f="f.name"]')=='Oma <i>'; a.click('.dlgf .rot'); a.wait_for_selector('.li:has-text("Oma <i>")')
    # Updates
    a.click('text=Jetzt suchen'); a.wait_for_selector('text=Suche nach Updates'); assert os.listdir(LF)==['update-suchen']; os.remove(LF+'/update-suchen')
    stand(auto=True,zustand='neu',geprueft=int(time.time()),neu={'version':'1.2.0','punkte':['Nachrichten aufs Handy über Home Assistant','Ruhezeiten <b>und</b> Urlaub']}); a.wait_for_selector('text=Version 1.2.0 ist da',timeout=9000); a.locator('text=Jetzt einspielen').scroll_into_view_if_needed(); bild(a,'update')
    a.click('.schalter:has-text("nachts")'); a.wait_for_timeout(500); assert os.listdir(LF)==['update-auto-aus'],os.listdir(LF)
    stand(auto=False,zustand='fehler',meldung='GitHub ist nicht erreichbar.'); a.wait_for_selector('.warn',timeout=9000); assert not a.is_checked('[data-f="u.auto"]')
    t.click('.side [data-s=mehr]'); t.wait_for_timeout(300); assert not t.locator('text=Jetzt suchen').count(); assert t.evaluate("fetch('/api/update',{method:'POST',headers:{'X-Tikko':'1'},body:'{\"tun\":\"suchen\"}'}).then(r=>r.status)")==403
    a.click('.side [data-s=board]'); a.click('text=Ganzes Archiv'); a.wait_for_selector('.dlg .li'); a.click('.dlg .li'); a.wait_for_selector('.weg'); bild(a,'archiv')
    # Version 2: Home Assistant, Ruhezeit, Urlaub, Wandtablet
    a.keyboard.press('Escape'); a.keyboard.press('Escape'); a.click('.side [data-s=mehr]'); a.click('text=Mit Home Assistant verbinden'); a.fill('[data-f="f.url"]','http://127.0.0.1:8127'); a.fill('[data-f="f.token"]','falsch'); a.click('.dlgf .rot'); a.wait_for_selector('.dlg .warn'); bild(a,'ha'); a.fill('[data-f="f.token"]','geheim'); a.click('.dlgf .rot'); a.wait_for_selector('text=Jetzt jeder Person')
    a.click('.habox .li:has-text("Papa")'); a.wait_for_selector('option[value=mobile_app_iphone_papa]',state='attached'); a.select_option('.dlg select','mobile_app_iphone_papa'); a.locator('.dlg select').scroll_into_view_if_needed(); bild(a,'person-handy'); a.click('.dlgf .rot'); a.wait_for_selector('.habox .li:has-text("Iphone papa, Ruhe 22:00 bis 06:30")'); a.click('.habox .li:has-text("Papa")'); a.click('text=Testnachricht schicken'); a.wait_for_selector('text=Schau aufs Handy'); assert ha.POST; a.keyboard.press('Escape')
    a.click('text=Urlaub eintragen'); a.click('.dlgf .rot'); a.wait_for_selector('text=Schöne Zeit'); a.locator('.habox').scroll_into_view_if_needed(); bild(a,'einstellungen2'); a.click('.side [data-s=board]'); a.click('.tabs [data-s=wdh]'); a.wait_for_selector('.pause'); bild(a,'wdh-urlaub'); a.click('.side [data-s=start]'); a.wait_for_selector('.urlb'); bild(a,'start-urlaub')
    lid=a.evaluate("(async()=>(await (await fetch('/api/zustand')).json()).tickets[0].id)()"); a.goto(B+f'/?t={lid}'); a.wait_for_selector('.dlg.ticket'); a.keyboard.press('Escape')
    for titel,wer in (('Weihnachtsbaum holen','Papa'),('Geschenke einpacken','Mama'),('Plätzchen backen','Lena'),('Regal anbringen','Papa')): a.click('.top .neu'); a.click('.tiles [data-v=anderes]'); a.fill('[data-f="f.titel"]',titel); a.click(f'.werw button:has-text("{wer}")'); a.click('.dlgf .rot'); a.wait_for_selector('.dlg',state='detached')
    w.click('.side [data-s=mehr]'); w.click('text=Dieses Gerät als Wandtablet'); w.click('text=Umschalten'); w.wait_for_selector('.wandw'); bild(w,'wand'); w.click('.wandw button:has-text("Einkauf")'); w.wait_for_selector('.dlg .werw'); w.click('.dlg .werw button >> nth=0'); w.fill('[data-f="m.ekt"]','Eier'); w.keyboard.press('Enter'); w.wait_for_selector('.dlg .hak:has-text("Eier")'); bild(w,'wand-einkauf'); w.keyboard.press('Escape')
    for gr in ((1280,800),(1280,736),(960,600),(1920,1200),(800,1280)):
        w.set_viewport_size({'width':gr[0],'height':gr[1]}); w.wait_for_timeout(350); x=w.evaluate("()=>({h:document.documentElement.scrollHeight<=innerHeight,b:document.documentElement.scrollWidth<=innerWidth,s:[...document.querySelectorAll('.wsp')].filter(e=>e.scrollHeight>e.clientHeight+1).length,f:document.querySelector('footer').getBoundingClientRect().bottom<=innerHeight})"); print(gr,x); w.screenshot(path=f'{O}/wand-{gr[0]}.png')
    w.set_viewport_size({'width':1280,'height':800}); w.wait_for_timeout(300)
    w.click('.wfrei >> nth=0'); w.wait_for_selector('.gesichter'); bild(w,'wand-wer'); w.click('.dlg .gesichter button:has-text("Lena")'); w.wait_for_selector('text=Gehört jetzt Lena'); w.click('.wsp:has-text("Lena") .li >> nth=0'); w.click('.dlgf button:has-text("Schon fertig")'); w.wait_for_selector('.li:has-text("Passt es so?")'); w.click('.li:has-text("Passt es so?")'); w.click('.dlg .gesichter button:has-text("Mama")'); 
    for x in '1111': w.click(f'.pinbox [data-v="{x}"]')
    w.click('.pinbox .ok'); w.wait_for_selector('.pinbox .fehler:has-text("stimmt nicht")'); bild(w,'wand-pin')
    for x in '5678': w.click(f'.pinbox [data-v="{x}"]')
    w.click('.pinbox .ok'); w.wait_for_selector('.abr'); w.wait_for_selector('.abr',state='detached',timeout=8000)
    w.click('.wandw .neu, .wandw [data-a=wneu]'); w.click('.werw button:has-text("Tim")'); w.click('.tiles [data-v=kaputt]'); w.fill('[data-f="f.titel"]','Licht im Keller'); bild(w,'wand-neu'); w.click('.dlgf .rot'); w.wait_for_selector('.wfrei:has-text("Licht im Keller")')
    w.evaluate("fetch('/api/zustand')"); a.evaluate("fetch('/api/einstellungen',{method:'POST',headers:{'X-Tikko':'1'},body:JSON.stringify({ruhebild:{von:'00:00',bis:'23:59'}})})"); w.wait_for_timeout(5000); w.clock.install(); w.reload(); w.wait_for_selector('.wandw'); w.clock.fast_forward(62000); w.wait_for_selector('.ruhe'); w.screenshot(path=f'{O}/ruhe.png'); w.click('.ruhe'); w.wait_for_selector('.wandw')
    w.click('.wlogo'); w.click('.dlg .gesichter button:has-text("Mama")')
    for x in '5678': w.click(f'.pinbox [data-v="{x}"]')
    w.click('.pinbox .ok'); w.wait_for_selector('.huelle')
    b.close()
finally: srv.terminate()
print('Konsole:',fehler)
