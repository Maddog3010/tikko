import { SYM } from './symbole.js';
import { hund, schmuck } from './hund.js';
import { KATALOG } from './katalog.js';

/* ---------- Grundlagen ---------- */
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const ic = (n, g = 18, w = 2) => { const voll = n.endsWith('!'); return `<svg class="ic" width="${g}" height="${g}" viewBox="0 0 24 24" aria-hidden="true" ${voll ? 'fill="currentColor"' : `fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"`}>${SYM[n]}</svg>`; };
const merke = { les(k) { try { return localStorage.getItem('tikko.' + k); } catch { return null; } }, setz(k, v) { try { localStorage.setItem('tikko.' + k, v); } catch { /* privater Modus */ } } };
/* Optik: gilt pro Gerät (localStorage), nicht pro Person. */
const ALT = new Set('1f319 1f321-fe0f 1f326-fe0f 1f333 1f337 1f33b 1f33f 1f343 1f34e 1f355 1f35e 1f366 1f36a 1f372 1f373 1f37d-fe0f 1f37f 1f381 1f382 1f383 1f384 1f388 1f389 1f392 1f3a1 1f3a2 1f3a7 1f3a8 1f3ac 1f3ae 1f3af 1f3b2 1f3b8 1f3c6 1f3ca 1f3d6-fe0f 1f3e0 1f3eb 1f408 1f415 1f420 1f431 1f436 1f438 1f439 1f43c 1f451 1f455 1f45f 1f466 1f467 1f468 1f468-200d-1f9b0 1f468-200d-1f9b2 1f469 1f469-200d-1f9b0 1f474 1f475 1f476 1f47d 1f489 1f48c 1f4a1 1f4a7 1f4a8 1f4ac 1f4b6 1f4b8 1f4bb 1f4c4 1f4c5 1f4da 1f4dd 1f4de 1f4e6 1f4ee 1f4f1 1f4f7 1f4fa 1f50b 1f50c 1f511 1f512 1f525 1f527 1f528 1f52a 1f5a8-fe0f 1f5bc-fe0f 1f5d1-fe0f 1f697 1f6aa 1f6b2 1f6b4 1f6bd 1f6bf 1f6c1 1f6cb-fe0f 1f6cd-fe0f 1f6cf-fe0f 1f6d2 1f6e0-fe0f 1f6f4 1f6f5 1f916 1f91d 1f947 1f95b 1f977 1f981 1f984 1f989 1f98a 1f996 1f9b4 1f9b7 1f9d1 1f9d4 1f9e6 1f9ea 1f9ef 1f9f0 1f9f8 1f9f9 1f9fa 1f9fc 1f9fd 1fa7a 1fa84 1fa91 1fa9c 1fa9f 1faa3 1faab 1fab4 23f0 2615 267b-fe0f 26bd 26fa 2702-fe0f 2708-fe0f 2709-fe0f 2744-fe0f 2764-fe0f 2b50'.split(' '));      // Symbole, die es auch flach gibt
const HINTERGRUENDE = [['glut', 'Glut'], ['aurora', 'Aurora'], ['abend', 'Abend'], ['ruhig', 'Ruhig']];
const OPT = { glas: false, bg: 'glut', spar: 'auto', ruhe: false };
const optikLesen = () => { OPT.glas = merke.les('optik') === 'glas'; OPT.bg = HINTERGRUENDE.some(h => h[0] === merke.les('bg')) ? merke.les('bg') : 'glut'; OPT.spar = ['an', 'aus'].includes(merke.les('spar')) ? merke.les('spar') : 'auto'; OPT.ruhe = merke.les('ruhe') === '1'; };
optikLesen();
const schwach = () => matchMedia('(prefers-reduced-transparency: reduce)').matches || !(CSS.supports('backdrop-filter', 'blur(1px)') || CSS.supports('-webkit-backdrop-filter', 'blur(1px)')) || (navigator.hardwareConcurrency || 8) <= 2 || (navigator.deviceMemory || 8) <= 2;
const ruhigQ = matchMedia('(prefers-reduced-motion: reduce)'), hellQ = matchMedia('(prefers-color-scheme: light)');
const ruhig = () => ruhigQ.matches || OPT.ruhe;
hellQ.addEventListener?.('change', () => { if (S) zeichne(); });
const bildpfad = c => OPT.glas || !ALT.has(c) ? `/img/g/${c}.webp` : `/img/e/${c}.webp`;
const em = (c, g, faul) => `<img class="em" src="${esc(bildpfad(c))}" width="${g}" height="${g}" alt="" draggable="false"${faul ? ' loading="lazy" decoding="async"' : ''}>`;
let S = null;                       // Zustand vom Server
const A0 = () => ({ seite: 'start', person: null, suche: '', trophaee: null, ek: '', th: '', rn: '' });
let A = A0();
let M = [];                         // Dialoge, oberster zuletzt
let beschaeftigt = false, feiert = false;

const KAT = [['kaputt', 'Kaputt', '1f527'], ['besorgen', 'Besorgen', '1f6d2'], ['aufraeumen', 'Aufräumen', '1f9f9'], ['wunsch', 'Wunsch', '2b50'], ['termin', 'Termin', '1f4c5'], ['anderes', 'Anderes', '1f4ac']];
const SPALTEN = [['neu', 'Neu'], ['angenommen', 'Angenommen'], ['arbeit', 'In Arbeit'], ['pruefen', 'Nachschauen'], ['fertig', 'Erledigt']];
const EILIG = ['Hat Zeit', 'Diese Woche', 'Brennt'];
const FARBEN = ['#4C93FF', '#FF5FA8', '#A57BFF', '#2CCB93', '#FF8A3D', '#F2C335', '#35C9DC', '#FF5A5A'];
const GESICHTER = '1f468 1f469 1f467 1f466 1f9d1 1f475 1f474 1f476 1f9d4 1f468-200d-1f9b0 1f469-200d-1f9b0 1f468-200d-1f9b2 1f436 1f431 1f98a 1f43c 1f981 1f984 1f916 1f47d 1f438 1f989 1f996 1f977'.split(' ');
// Das Symbol wird aus dem Titel geraten, bis jemand selbst eines wählt.
const RATEN = [['müll|tonne|abfall|gelber sack|wertstoff', '1f5d1-fe0f'], ['weihnachtsbaum|tannenbaum|christbaum', '1f384'], ['geschenk', '1f381'], ['plätzchen|keks', '1f36a'], ['kuchen|torte|geburtstag', '1f382'], ['wasserhahn|tropf|wasser|undicht', '1f4a7'],
  ['lampe|licht|birne|leuchte', '1f4a1'], ['batterie|akku', '1faab'], ['rauchmelder|feuerlösch', '1f9ef'], ['steckdose|strom|kabel|ladegerät', '1f50c'], ['dusche', '1f6bf'], ['toilette|klo\\b|wc', '1f6bd'], ['badewanne|bad ', '1f6c1'], ['rad\\b|fahrrad|kette', '1f6b2'],
  ['auto|reifen|tüv|tanken', '1f697'], ['brief|post|wunschzettel|karte', '1f48c'], ['paket', '1f4e6'], ['wäsche|waschen|bügel', '1f9fa'], ['spül|geschirr', '1f37d-fe0f'], ['staub|saug|fegen|aufräum|kehr', '1f9f9'], ['putz|wisch', '1f9fd'], ['blume|pflanze|gieß', '1fab4'],
  ['rasen|hecke|garten|laub|baum', '1f333'], ['heizung|thermostat|temperatur', '1f321-fe0f'], ['filter|lüft|abzug', '1f4a8'], ['schlüssel', '1f511'], ['tür', '1f6aa'], ['fenster', '1fa9f'], ['bett|bezieh', '1f6cf-fe0f'], ['schrank|regal|aufbau|montier', '1f9f0'], ['hund|gassi', '1f415'], ['katze', '1f408'], ['hamster|meerschwein|kaninchen', '1f439'],
  ['einkauf|kaufen|besorgen|milch|brot', '1f6d2'], ['zahnarzt|zahn', '1f9b7'], ['arzt|impf|apotheke', '1fa7a'], ['friseur', '2702-fe0f'], ['schule|hausaufgabe|lernen', '1f392'], ['buch|bücher|bücherei', '1f4da'], ['anruf|telefon', '1f4de'], ['rechnung|bezahl|überweis', '1f4b6'], ['steuer|formular|antrag|unterschr', '1f4c4'],
  ['drucker', '1f5a8-fe0f'], ['computer|pc\\b|laptop|update', '1f4bb'], ['handy', '1f4f1'], ['fernseher|tv\\b', '1f4fa'], ['kochen|essen|mittag|abendbrot', '1f372'], ['tisch', '1f37d-fe0f'], ['spielzeug|spielsachen', '1f9f8'], ['zimmer', '1f9f8'], ['schuh', '1f45f'], ['schnee|winter|streuen', '2744-fe0f'], ['urlaub|koffer|reise', '2708-fe0f']];
/* Katalog: Namen und Suchwörter in Kleinschrift, ohne Umlaut-Probleme */
const klein = x => String(x).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ß/g, 'ss').replace(/ae/g, 'a').replace(/oe/g, 'o').replace(/ue/g, 'u');
const NAMEN = new Map(), WOERTER = [];
for (const [, l] of KATALOG) for (const [c, n, t] of l) { NAMEN.set(c, n); WOERTER.push([c, klein(n + ' ' + t).split(/[^a-z0-9]+/).filter(Boolean), klein(n + ' ' + t)]); }
/* Passende Symbole zu einem Titel: ganzes Wort (3), Wortanfang (1), Titelwort beginnt mit Symbolwort wie bei Fahrrädern (2) */
function passend(titel, n = 8, min = 1) {
  const tw = klein(titel).split(/[^a-z0-9]+/).filter(w => w.length >= 3); if (!tw.length) return [];
  return WOERTER.map(([c, ws]) => { let pk = 0; for (const t of tw) for (const w of ws) { const z = w === t ? 3 : w.length >= 4 && t.startsWith(w) ? 2 : t.length >= 4 && w.startsWith(t) ? 1 : 0; if (z > pk) pk = z; } return [c, pk]; }).filter(x => x[1] >= min).sort((a, b) => b[1] - a[1]).slice(0, n).map(x => x[0]);
}
const rate = (titel, kat) => { const t = ' ' + titel.toLowerCase() + ' '; return (RATEN.find(([m]) => new RegExp(m).test(t)) || [])[1] || passend(titel, 1, 2)[0] || KAT.find(k => k[0] === kat)?.[2] || '1f4ac'; };

const wm = g => `<span class="wm" style="font-size:${g}px" role="img" aria-label="Tikko">Tikk<svg viewBox="0 0 60 60" aria-hidden="true"><circle cx="30" cy="30" r="23.5" fill="none" stroke="#F5222F" stroke-width="13" stroke-linecap="round" stroke-dasharray="122 200" transform="rotate(-28 30 30)"/><path d="M21 27l9 10L55 8" fill="none" stroke="#F5222F" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/></svg></span>`;
const muster = `<svg class="muster" viewBox="0 0 700 220" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">${[70, 40, 100, 130, 40, 100, 70, 40, 130, 70, 40, 100, 70].map((y, j) => { const x = 20 + j * 52; return `<path d="M${x} 220V${y + 40}L${x + 26} ${y + 12}V${y}"/><circle cx="${x + 26}" cy="${y - 5}" r="5"/>`; }).join('')}</svg>`;

/* ---------- Server ---------- */
async function ruf(pfad, daten, roh) {
  let r;
  try {
    r = await fetch(pfad, daten === undefined ? { cache: 'no-store' } : { method: 'POST', headers: { 'X-Tikko': '1', ...(roh ? {} : { 'Content-Type': 'application/json' }) }, body: roh ? daten : JSON.stringify(daten) });
  } catch { throw new Error('Keine Verbindung zu Tikko. Läuft der Server, und bist du im Heimnetz?'); }
  let j; try { j = await r.json(); } catch { throw new Error('Tikko hat unerwartet geantwortet.'); }
  if (!r.ok) { if (r.status === 401) lade(true); throw new Error(j.fehler || 'Das hat nicht geklappt.'); }
  return j;
}
async function tu(name, daten = {}) {
  if (beschaeftigt) return null;
  beschaeftigt = true;
  try { const r = await ruf('/api/' + name, daten); await lade(true); return r; }
  catch (e) { toast(e.message, true); return null; }
  finally { beschaeftigt = false; }
}
let ladeNr = 0, startTicket = +new URLSearchParams(location.search).get('t') || null;
if (location.search) history.replaceState(null, '', '/');
async function lade(ganz) {
  const n = ++ladeNr;
  try {
    const z = await ruf('/api/zustand' + (!ganz && S?.rev ? '?rev=' + encodeURIComponent(S.rev) : ''));
    if (n !== ladeNr) return;
    document.body.classList.remove('weg');
    if (z.gleich) return;
    const vorher = S; S = z;
    if (vorher?.version && vorher.version !== z.version) return location.reload();
    if (!S.ich && !S.tablet) { M = []; if (!S.einrichten && !vorher?.anmelden) L = { wer: null, pin: '', fehler: '' }; }
    if (S.ich) { const w = merke.les('version'); if (w && w !== S.version && gross()) toast(`Tikko wurde auf ${S.version} aktualisiert.`); merke.setz('version', S.version); }
    zeichne(); neues();
    if (S.ich && startTicket) { const t = startTicket; startTicket = null; if (ticket(t)) zeigTicket(t); }
  } catch (e) { if (n === ladeNr) { document.body.classList.add('weg'); if (!S) $('#app').innerHTML = `<div class="mitte">${hund('schlaf', 170)}<h1>Keine Verbindung</h1><p>${esc(e.message)}</p><button class="btn rot" data-a="neu-laden">Noch einmal versuchen</button></div>`; } }
}
let toastUhr;
function toast(t, schlecht) { const x = $('#toast'); x.innerHTML = `<div class="${schlecht ? 'schlecht' : ''}">${esc(t)}</div>`; clearTimeout(toastUhr); toastUhr = setTimeout(() => { x.innerHTML = ''; }, schlecht ? 5200 : 2600); }

/* ---------- Ableitungen ---------- */
const ich = () => S.personen.find(p => p.id === S.ich);
const person = id => S.personen.find(p => p.id === id);
const leute = () => S.personen.filter(p => p.aktiv);
const gross = () => ich()?.rolle === 'eltern';
const ticket = id => S.tickets.find(t => t.id === id);
const tagObj = s => new Date(s + 'T12:00:00');
const tageBis = s => Math.round((tagObj(s) - tagObj(S.heute)) / 864e5);
const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const kurz = s => tagObj(s).toLocaleDateString('de-DE', { weekday: 'short', day: 'numeric', month: 'numeric' }).replace(',', '');
function frist(t) {
  if (t.status === 'fertig') { const d = iso(new Date(t.fertig * 1000)), n = tageBis(d); return n === 0 ? 'heute' : n === -1 ? 'gestern' : kurz(d); }
  if (!t.bis) return t.eilig === 2 ? 'Brennt' : t.raum || (t.eilig === 1 ? 'diese Woche' : 'hat Zeit');
  const n = tageBis(t.bis);
  return n < -1 ? `${-n} Tage drüber` : n === -1 ? 'seit gestern' : n === 0 ? 'heute' : n === 1 ? 'morgen' : kurz(t.bis);
}
const heiss = t => t.status !== 'fertig' && t.status !== 'pruefen' && (t.eilig === 2 || (!S.urlaub_jetzt && t.bis && tageBis(t.bis) < 0));
const rang = t => (t.eilig === 2 ? -1000 : 0) + (t.bis ? tageBis(t.bis) : 400) + (t.status === 'arbeit' ? -1 : 0) - t.eilig * 5;
const meine = () => S.tickets.filter(t => t.wer === S.ich && ['angenommen', 'arbeit'].includes(t.status)).sort((a, b) => rang(a) - rang(b));
const freie = () => S.tickets.filter(t => t.status === 'neu' && (gross() || !t.nur_gross)).sort((a, b) => rang(a) - rang(b));
const zuPruefen = () => S.tickets.filter(t => t.pruefbar);
const stimmung = () => [...meine(), ...freie()].some(heiss) ? 'knurrt' : meine().length || freie().length || zuPruefen().length ? 'wach' : 'schlaf';
const mz = (n, e, m) => `${n} ${n === 1 ? e : m}`;

/* ---------- Bausteine ---------- */
const av0 = (p, g) => p ? `<span class="av" style="--c:${esc(p.farbe)};width:${g}px;height:${g}px" title="${esc(p.name)}">${em(p.bild, Math.round(g * .84))}</span>` : `<span class="av frei" style="width:${g}px;height:${g}px"></span>`;
/* Glas-Optik: Wer diese Woche etwas geschafft hat, bekommt einen Ring um das Gesicht. */
const av = (p, g = 28) => { if (!OPT.glas || !p || g < 36 || !p.woche) return av0(p, g); const a = p.woche / (p.woche + (p.offen || 0)); return `<span class="avr" style="--c:${esc(p.farbe)};--fo:${a.toFixed(2)};width:${g}px;height:${g}px" title="${esc(p.name)}: ${p.woche} diese Woche geschafft">${av0(p, g - 9)}</span>`; };
function ring(p, g) {
  const r = g / 2 - 4, u = 2 * Math.PI * r, ges = p.woche + p.offen, a = ges ? p.woche / ges : 0;
  return `<span class="ring" style="width:${g}px;height:${g}px"><svg width="${g}" height="${g}" aria-hidden="true"><circle class="grund" cx="${g / 2}" cy="${g / 2}" r="${r}"/>${a ? `<circle cx="${g / 2}" cy="${g / 2}" r="${r}" fill="none" stroke="${esc(p.farbe)}" stroke-width="5" stroke-linecap="round" stroke-dasharray="${u * a} ${u}" transform="rotate(-90 ${g / 2} ${g / 2})"/>` : ''}</svg>${av(p, g - 18)}</span>`;
}
const kn = (n, g = 18) => `<span class="kn">${em('1f9b4', g)}${esc(n)}</span>`;
const balken = (a, f) => `<div class="balken"><i style="width:${Math.max(0, Math.min(100, a * 100))}%;background:${f}"></i></div>`;
const herzen = (n, g = 14) => `<span class="herzen" aria-label="${n} von 5 Herzen">${[0, 1, 2, 3, 4].map(i => ic(i < n ? 'heart!' : 'heart', g)).join('')}</span>`;
const herzZahl = t => Math.max(0, ...Object.values(t.herzen));
const btn = (a, text, art = '', mehr = '') => `<button type="button" class="btn ${art}" data-a="${a}" ${mehr}>${text}</button>`;

function karte(t, fuss, klasse = '') {
  const p = person(t.wer), ok = t.schritte.filter(s => s.ok).length;
  const f = fuss || `<span class="wer">${av(p, 24)}${p ? esc(p.name) : 'noch frei'}</span><span class="${heiss(t) ? 'heiss' : ''}">${t.eilig === 2 && t.status !== 'fertig' ? ic('flame!', 14) : ''}${esc(frist(t))}</span>`;
  return `<article class="tk ${klasse} ${heiss(t) ? 'ishot' : ''} ${t.status === 'fertig' ? 'isok' : ''}" style="--pf:${esc(p?.farbe || '#8B909B')}" data-id="${t.id}" ${klasse.includes('zieh') ? 'draggable="true"' : ''}>
<button type="button" class="tkauf" data-a="ticket" data-id="${t.id}"><span class="kachel">${em(t.bild, 38)}</span><span class="tt">${esc(t.titel)}</span>
<span class="tz">${t.schritte.length ? `<span>${ic('check', 13, 3)}${ok}/${t.schritte.length}</span>` : ''}${t.foto ? ic('camera', 14) : ''}${herzZahl(t) ? `<span class="hz1">${ic('heart!', 13)}${herzZahl(t)}</span>` : ''}${t.nur_gross ? `<span title="Nur für Erwachsene">${ic('lock', 14)}</span>` : ''}</span></button>
<div class="perf"></div><div class="tf">${f}</div></article>`;
}
const zeile = (t, rechts = ic('chevron-right', 18), unter) => `<button type="button" class="li ${heiss(t) ? 'ishot' : ''}" style="--c:${esc(person(t.wer)?.farbe || '#8B909B')}" data-a="ticket" data-id="${t.id}">${em(t.bild, 38)}<span class="lit"><b>${esc(t.titel)}</b><small>${esc(unter ?? frist(t))}</small></span>${rechts}</button>`;

/* ---------- Seiten ---------- */
const NAV = [['start', 'home', 'Start'], ['board', 'layout-kanban', 'Tickets'], ['einkauf', 'shopping-cart', 'Einkauf'], ['rat', 'users', 'Familienrat'], ['preise', 'trophy', 'Trophäen'], ['mehr', 'settings', 'Einstellungen']];
const NAV3D = { start: '1f3e0', board: '1f4cb', einkauf: '1f6d2', rat: '1f46a', preise: '1f3c6', mehr: '2699-fe0f' };
const kopf = (h, s, rechts = '') => `<header class="top"><div><h1>${h}</h1><p>${s}</p></div><div class="tr">${rechts}${btn('neu', ic('plus', 18, 2.6) + '<span>Neues Ticket</span>', 'rot neu')}</div></header>`;

function zeichne() {
  schmuck.art = S.saison ? saison().schmuck : null;
  const th = S.ich ? ich().thema : null, k = document.body.classList;
  k.toggle('hell', th === 'hell' || (th === 'auto' && hellQ.matches)); k.toggle('wand', !!S.tablet);
  k.toggle('glas', OPT.glas); k.toggle('spar', OPT.glas && (OPT.spar === 'an' || (OPT.spar === 'auto' && schwach()))); k.toggle('ruhe', ruhig()); document.body.dataset.bg = OPT.bg;
  document.querySelector('meta[name=theme-color]').content = k.contains('hell') ? (OPT.glas ? '#E9EDF5' : '#E9EBEF') : OPT.glas ? '#0B0B10' : '#0E0F12';
  const fokus = fokusMerken();
  if (S.einrichten) $('#app').innerHTML = einrichtung();
  else if (S.tablet) $('#app').innerHTML = W.schlaf ? wandRuhe() : wand();
  else if (!S.ich) $('#app').innerHTML = anmeldung();
  else {
    const z = zuPruefen().length + bitten().length + (gross() ? S.einloesungen.filter(e => e.status === 'offen').length : 0);
    const ro = document.querySelector('.cols')?.scrollLeft;
    $('#app').innerHTML = `<div class="huelle"><nav class="side" aria-label="Bereiche"><span class="marke"><img src="/img/kopf.webp" alt="" width="48" height="48">${wm(23)}</span>
${NAV.map(([s, i, n]) => { const an = A.seite === s || (s === 'board' && A.seite === 'wdh'); return `<button type="button" class="${an ? 'on' : ''}" data-a="seite" data-s="${s}" ${an ? 'aria-current="page"' : ''} title="${n}" aria-label="${n}">${OPT.glas ? em(NAV3D[s], 38) : ic(i, 23)}${s === 'start' && z ? `<i class="punkt">${z}</i>` : s === 'rat' && S.rat.dran ? '<i class="punkt">!</i>' : ''}</button>`; }).join('')}
<button type="button" class="plus" data-a="neu" aria-label="Neues Ticket">${ic('plus', 24, 2.6)}</button><button type="button" class="ichk" data-a="abmelden-frage" aria-label="Person wechseln" title="Person wechseln">${av(ich(), 44)}</button></nav>
<main>${{ start: gross() ? start : startKind, board, wdh: wdhSeite, einkauf: einkaufSeite, rat: ratSeite, preise, mehr }[A.seite]()}</main></div>`;
    if (ro) document.querySelector('.cols')?.scrollTo(ro, 0);
  }
  // Formulare hängen nicht am Server-Stand: nicht neu zeichnen, während jemand tippt.
  if (!M.length || !(S.ich || S.tablet) || LIVE.includes(M.at(-1).typ)) zeichneModal(false);
  if (!M.length || LIVE.includes(M.at(-1)?.typ)) fokusSetzen(fokus);
  schnee();
}
const LIVE = ['ticket', 'archiv', 'wticket', 'weinkauf'];
function fokusMerken() { const e = document.activeElement; if (!e?.dataset?.f && !e?.dataset?.a) return null; let s = null; try { s = [e.selectionStart, e.selectionEnd]; } catch { /* kein Textfeld */ } return { f: e.dataset.f, a: e.dataset.a, id: e.dataset.id, v: e.dataset.v, s }; }
function fokusSetzen(x) {
  if (!x) return;
  const q = x.f ? `[data-f="${x.f}"]` : `[data-a="${x.a}"]` + (x.id ? `[data-id="${x.id}"]` : '') + (x.v ? `[data-v="${CSS.escape(x.v)}"]` : '');
  const e = (M.length ? $('#modal') : document).querySelector(q); if (!e || e === document.activeElement) return;
  e.focus({ preventScroll: true }); if (x.s?.[0] != null) try { e.setSelectionRange(...x.s); } catch { /* Datumsfeld */ }
}

const gruss = () => { const h = new Date().getHours(), [, m, d] = S.heute.split('-').map(Number), fest = S.saison && ({ 1224: 'Frohe Weihnachten', 1225: 'Frohe Weihnachten', 1226: 'Frohe Weihnachten', 1231: 'Guten Rutsch', 101: 'Frohes neues Jahr' })[m * 100 + d]; return fest ? fest : h < 5 ? 'Gute Nacht' : h < 11 ? 'Guten Morgen' : h < 18 ? 'Hallo' : 'Guten Abend'; };
function spruch(m) {
  const f = freie().length, me = meine(), d = new Date().getDate();
  if (m === 'knurrt') { const t = [...me, ...freie()].find(heiss); return t.wer ? `Grrr! „${t.titel}“ wartet auf dich.` : `Grrr! „${t.titel}“ brennt, und keiner ist dran.`; }
  if (m === 'schlaf') return ['Alles erledigt. Ich leg mich hin.', 'Nichts offen. Zeit fürs Körbchen.', 'Zzz … weck mich, wenn was ist.'][d % 3];
  if (zuPruefen().length) return `Schaust du mal nach? ${zuPruefen().length === 1 ? 'Ein Ticket wartet' : zuPruefen().length + ' Tickets warten'} auf dein Okay.`;
  if (me.length) return ['Los geht’s! Eins nach dem anderen.', `${mz(me.length, 'Ticket', 'Tickets')} für dich. Das schaffst du.`, 'Schnapp dir das oberste, ich pass auf.'][d % 3];
  return `${f === 1 ? 'Ein Ticket ist' : f + ' Tickets sind'} noch frei. Wer schnappt zu?`;
}
const hundKarte = () => { const m = stimmung(); return `<section class="pn hundk ${m}">${hund(m, 118)}<p class="blase">${esc(spruch(m))}</p></section>`; };
function held() {
  const t = meine()[0];
  if (!t) return '';
  const w = person(t.von), b = t.eilig === 2 ? `${ic('flame!', 16)} Brennt` : heiss(t) ? 'Überfällig' : t.status === 'arbeit' ? 'In Arbeit' : 'Als Nächstes';
  return `<section class="held ${heiss(t) ? 'rotheld' : ''}">${muster}<div class="hglanz"></div><div class="hc"><span class="pill">${b}</span><h2>${esc(t.titel)}</h2><p>${w && w.id !== S.ich ? `${av(w, 26)} ${esc(w.name)} wünscht es sich` : t.wdh ? `${ic('repeat', 17)} Kommt immer wieder` : t.quelle ? `${ic('home', 17)} Von Home Assistant` : ''}${t.bis ? `<span>${ic('calendar', 17)} ${esc(frist(t))}</span>` : ''}</p>
<div class="hb">${t.status === 'arbeit' ? btn('tun', 'Fertig melden', 'weiss', `data-tun="fertig" data-id="${t.id}"`) : btn('tun', 'Ich fang an', 'weiss', `data-tun="start" data-id="${t.id}"`)}${btn('ticket', 'Ticket öffnen', 'rand', `data-id="${t.id}"`)}</div></div><div class="h3d">${em(t.bild, 150)}</div><div class="hperf"></div><div class="hstub"><small>Nr.</small>${t.id}</div></section>`;
}
const abschnitt = (t, inhalt, k = '') => `<section class="pn ${k}"><h3>${t}</h3>${inhalt}</section>`;
const freiBox = n => { const f = freie(); return abschnitt('Wer nimmt das?', f.length ? `<div class="fr">${f.slice(0, n).map(t => karte(t, `${btn('tun', 'Nehm ich', 'nimm', `data-tun="nehmen" data-id="${t.id}"`)}${!gross() && t.knochen ? kn('+' + t.knochen, 17) : ''}`, 'hoch')).join('')}</div>${f.length > n ? btn('seite', `Alle ${f.length} ansehen`, 'leise', 'data-s="board"') : ''}` : `<p class="leer">Gerade ist nichts frei.</p>`); };
const pruefBox = () => zuPruefen().length ? abschnitt('Bitte nachschauen', zuPruefen().map(t => zeile(t, btnP(t), `${person(t.wer)?.name || ''} ist fertig. Passt es so?`)).join('')) : '';
const btnP = () => `<span class="btn nimm mini">Ansehen</span>`;
const antraege = () => { const l = S.einloesungen.filter(e => e.status === 'offen'); return l.length && gross() ? abschnitt('Belohnung bestätigen', l.map(e => { const p = person(e.person); return `<div class="rq">${av(p, 44)}<div><b>${esc(p.name)} möchte: ${esc(e.titel)}</b><small>${e.preis} Knochen</small></div></div><div class="zwei">${btn('entscheiden', 'Erlauben', 'rot', `data-id="${e.id}" data-ok="1"`)}${btn('entscheiden', 'Heute nicht', 'rand2', `data-id="${e.id}"`)}</div>`; }).join('')) : ''; };
const zielBox = () => { const z = S.ziel, da = z.n >= z.anzahl; return abschnitt('Unser Familienziel', `<div class="rq">${em(z.bild, 54)}<div><b>${esc(z.titel)}</b><small>${da ? 'Geschafft! Das habt ihr euch verdient.' : `${z.n} von ${z.anzahl} Tickets, alle zählen mit`}</small>${balken(z.n / z.anzahl, '#2CCB93')}</div></div>${da && gross() ? btn('ziel', 'Neues Ziel aussuchen', 'rot breit') : ''}`); };
const ringe = () => abschnitt(`Diese Woche geschafft: ${leute().reduce((a, p) => a + p.woche, 0)}`, `<div class="ringe">${leute().map(p => `<div>${ring(p, 70)}<b>${esc(p.name)}</b><small>${p.offen ? `${p.woche} von ${p.woche + p.offen}` : p.woche ? 'alles fertig' : 'nichts offen'}</small></div>`).join('')}</div>`);
const demnaechst = () => { const l = S.tickets.filter(t => t.bis && t.wer !== S.ich && ['neu', 'angenommen', 'arbeit'].includes(t.status) && tageBis(t.bis) <= 14).sort((a, b) => a.bis < b.bis ? -1 : 1).slice(0, 4); return l.length ? abschnitt('Demnächst bei den anderen', l.map(t => zeile(t, av(person(t.wer), 28))).join('')) : ''; };

const urlaubBox = () => { const u = S.urlaub; if (!u) return ''; const n = tageBis(u.von); return `<section class="pn urlb">${em('1f3d6-fe0f', 58)}<div><b>${S.urlaub_jetzt ? 'Schönen Urlaub!' : n === 1 ? 'Morgen geht’s los!' : `Noch ${n} Tage bis zum Urlaub`}</b><small>${esc(kurz(u.von))} bis ${esc(kurz(u.bis))}${S.urlaub_jetzt ? '. Wiederkehrende Tickets pausieren.' : ''}</small></div></section>`; };
function start() {
  const m = meine(), rest = m.slice(1), b = m.filter(heiss).length;
  const s = !m.length ? 'Für dich ist gerade nichts offen.' : b ? `${b === 1 ? 'Ein Ticket ist' : b + ' Tickets sind'} dringend${m.length > b ? `, ${m.length - b === 1 ? 'ein weiteres hat' : m.length - b + ' weitere haben'} Zeit` : ''}.` : `${m.length === 1 ? 'Ein Ticket wartet' : m.length + ' Tickets warten'} auf dich.`;
  return kopf(`${gruss()}, ${esc(ich().name)}`, s) + `<div class="g"><div class="sp">${ratBox()}${bittenBox()}${held()}${pruefBox()}${freiBox(6)}${rest.length ? abschnitt('Deine weiteren Tickets', `<div class="zweisp">${rest.map(t => zeile(t)).join('')}</div>`) : ''}</div><div class="sp">${hundKarte()}${urlaubBox()}${antraege()}${ringe()}${zielBox()}${demnaechst()}</div></div>`;
}
function startKind() {
  const p = ich(), m = meine(), ziel = S.belohnungen.find(b => b.preis > p.knochen), letzte = S.belohnungen.filter(b => b.preis <= p.knochen).pop();
  return kopf(`${gruss()}, ${esc(p.name)}`, m.length ? `${m.length === 1 ? 'Ein Ticket wartet' : m.length + ' Tickets warten'} auf dich.` : 'Such dir ein Ticket aus!') + `<div class="g"><div class="sp">
<button type="button" class="knheld" data-a="seite" data-s="preise">${em('1f9b4', 104)}<span><b>${p.knochen}</b><span>Knochen</span></span><span class="knz">${ziel ? `Noch ${ziel.preis - p.knochen} bis: ${esc(ziel.titel)}${balken(p.knochen / ziel.preis, '#fff')}` : letzte ? 'Du kannst dir jede Belohnung holen!' : ''}</span></button>
${ratBox()}${bittenBox()}${held()}${m.length > 1 ? abschnitt('Deine Tickets', `<div class="zweisp">${m.slice(1).map(t => zeile(t, t.knochen ? kn('+' + t.knochen, 17) : undefined)).join('')}</div>`) : ''}${freiBox(6)}${pruefBox()}</div><div class="sp">${hundKarte()}${urlaubBox()}${zielBox()}${ringe()}</div></div>`;
}

const passt = t => (!A.person || t.wer === A.person) && (!A.suche || (t.titel + ' ' + t.text + ' ' + t.raum).toLowerCase().includes(A.suche.toLowerCase()));
function board() {
  const offen = S.tickets.filter(t => t.status !== 'fertig').length;
  return kopf('Tickets', mz(offen, 'offenes Ticket', 'offene Tickets'), `<label class="such">${ic('search', 17)}<input type="search" data-f="suche" placeholder="Suchen" value="${esc(A.suche)}" aria-label="Tickets durchsuchen"></label>`) +
    tabs() + `<div class="filter"><button type="button" class="${A.person ? '' : 'on'}" data-a="filter" data-v="alle">Alle</button>${leute().map(p => `<button type="button" class="${A.person === p.id ? 'on' : ''}" data-a="filter" data-v="${p.id}">${av(p, 24)}${esc(p.name)}</button>`).join('')}</div>
<div class="cols">${SPALTEN.map(([s, n]) => { let l = S.tickets.filter(t => t.status === s && passt(t)); l = s === 'fertig' ? l.sort((a, b) => b.fertig - a.fertig) : l.sort((a, b) => rang(a) - rang(b)); return `<section class="col c-${s}" data-spalte="${s}"><h2>${n}<span>${l.length}</span></h2><div class="cl">${l.slice(0, s === 'fertig' ? 8 : 99).map(t => karte(t, '', 'hoch zieh')).join('') || `<p class="leer">${{ neu: 'Nichts Neues', angenommen: 'Nichts geplant', arbeit: 'Niemand arbeitet', pruefen: 'Nichts zu prüfen', fertig: 'Noch nichts geschafft' }[s]}</p>`}${s === 'fertig' ? btn('archiv', 'Ganzes Archiv', 'leise') : ''}</div></section>`; }).join('')}</div>`;
}

const tabs = () => `<div class="seg tabs">${[['board', 'layout-kanban', 'Board'], ['wdh', 'repeat', 'Immer wieder']].map(([v, i, n]) => `<button type="button" class="${A.seite === v ? 'on' : ''}" data-a="seite" data-s="${v}" aria-pressed="${A.seite === v}">${ic(i, 17)} ${n}</button>`).join('')}</div>`;

/* Immer wieder */
const regel = w => { const e = { tag: ['jeden Tag', 'Tage'], woche: ['jede Woche', 'Wochen'], monat: ['jeden Monat', 'Monate'] }[w.einheit]; return w.alle === 1 ? e[0] : `alle ${w.alle} ${e[1]}`; };
function weiter(d, w) { const n = new Date(d); if (w.einheit === 'tag') n.setDate(n.getDate() + w.alle); else if (w.einheit === 'woche') n.setDate(n.getDate() + 7 * w.alle); else { n.setDate(1); n.setMonth(n.getMonth() + w.alle); n.setDate(Math.min(w.tag, new Date(n.getFullYear(), n.getMonth() + 1, 0).getDate())); } return n; }
function kw(d) { const t = new Date(d); t.setDate(t.getDate() + 3 - (t.getDay() + 6) % 7); const j = new Date(t.getFullYear(), 0, 4, 12); return 1 + Math.round(((t - j) / 864e5 - 3 + (j.getDay() + 6) % 7) / 7); }
function wdhSeite() {
  const mo = tagObj(S.heute); mo.setDate(mo.getDate() - (mo.getDay() + 6) % 7);
  const w4 = [0, 1, 2, 3].map(i => { const d = new Date(mo); d.setDate(d.getDate() + 7 * i); return d; });
  const reihe = w => {
    const z = [[], [], [], []]; let d = tagObj(w.naechst), i = w.dran, n = 0;
    while (n++ < 60) { const k = Math.floor((d - mo) / 6048e5 + 1e-6); if (k > 3) break; const u = S.urlaub, frei = u && iso(d) >= u.von && iso(d) <= u.bis; if (k >= 0) z[k].push(frei ? { pause: 1 } : w.leute.length ? person(w.leute[i % w.leute.length]) : null); if (!frei) i++; d = weiter(d, w); }
    for (const t of S.tickets.filter(t => t.wdh === w.id && t.bis)) { const k = Math.floor((tagObj(t.bis) - mo) / 6048e5 + 1e-6); if (k >= 0 && k < 4) z[k].unshift({ ...(person(t.wer) || { name: 'frei' }), ok: t.status === 'fertig' }); }
    return `<button type="button" class="rr" data-a="wdh" data-id="${w.id}" ${gross() ? '' : 'disabled'}><span class="r0">${em(w.bild, 44)}<span><b>${esc(w.titel)}</b><small>${regel(w)}, wieder ${esc(frist({ bis: w.naechst }))}</small></span></span>${z.map(l => `<span class="ce">${l.slice(0, 2).map(p => p?.pause ? '<small class="pause">Pause</small>' : `<span class="${p?.ok ? 'cok' : ''}">${av(p?.bild ? p : null, 34)}${p?.ok ? ic('check', 14, 4) : ''}</span>`).join('')}${l.length > 2 ? `<small>+${l.length - 2}</small>` : ''}</span>`).join('')}</button>`;
  };
  return kopf('Kommt immer wieder', 'Tikko legt diese Tickets von selbst an und wechselt durch.', gross() ? btn('wdh', ic('repeat', 18) + '<span>Neu einrichten</span>', 'rand2') : '') + tabs() +
    (S.wdh.length ? `<section class="pn tafel"><div class="rh"><span></span>${w4.map((d, i) => `<span><b>KW ${kw(d)}</b>${i ? 'ab ' + d.toLocaleDateString('de-DE', { day: 'numeric', month: 'numeric' }) : 'diese Woche'}</span>`).join('')}</div>${S.wdh.map(reihe).join('')}</section>`
      : `<div class="mitte">${hund('wach', 160)}<h2>Noch nichts eingerichtet</h2><p>Müll, Blumen, Filter: Einmal einrichten, und Tikko erinnert euch im richtigen Rhythmus.</p>${gross() ? btn('wdh', 'Erste Wiederholung einrichten', 'rot') : ''}</div>`);
}

/* Trophäen und Belohnungen */
function laden() {
  const p = ich();
  return abschnitt('Belohnungen', `<p class="unter">Du hast ${kn(p.knochen, 20)}</p>` + (S.belohnungen.map(b => { const ok = p.knochen >= b.preis; return `<div class="rw ${ok ? 'ja' : ''}">${em(b.bild, 46)}<div><b>${esc(b.titel)}</b>${ok ? '<small>Das geht schon</small>' : balken(p.knochen / b.preis, '#A57BFF') + `<small>noch ${b.preis - p.knochen}</small>`}</div>${ok ? btn('einloesen', `${em('1f9b4', 17)} ${b.preis} einlösen`, 'weiss', `data-id="${b.id}"`) : kn(b.preis, 17)}</div>`; }).join('') || '<p class="leer">Deine Eltern haben noch keine Belohnungen angelegt.</p>'))
    + (S.einloesungen.length ? abschnitt('Deine Wünsche', S.einloesungen.slice(0, 8).map(e => `<div class="rq">${em(e.bild, 38)}<div><b>${esc(e.titel)}</b><small>${{ offen: 'Mama oder Papa müssen noch bestätigen', ja: 'Erlaubt, viel Spaß!', nein: 'Diesmal nicht. Die Knochen hast du noch.' }[e.status]}</small></div>${e.status === 'offen' ? btn('entscheiden', 'Zurückziehen', 'leise', `data-id="${e.id}"`) : ''}</div>`).join('')) : '');
}
function preise() {
  const p = person(A.trophaee) || ich(), t = p.trophaeen;
  const regal = abschnitt(p.id === S.ich ? 'Dein Regal' : `Regal von ${esc(p.name)}`, `<div class="filter">${leute().map(x => `<button type="button" class="${x.id === p.id ? 'on' : ''}" data-a="regal" data-v="${x.id}">${av(x, 24)}${esc(x.name)}</button>`).join('')}</div><div class="trs">${t.map(x => `<div class="tro ${x.seit ? 'hat' : ''}">${em(x.bild, 54)}<b>${esc(x.titel)}</b><small>${esc(x.text)}</small>${x.seit ? `<small class="got">${ic('check', 15, 3)} geschafft</small>` : balken(x.n / x.ziel, '#F5222F') + `<small>${x.n} von ${x.ziel}</small>`}</div>`).join('')}</div>`);
  const pokal = pokalBox();
  const kinder = leute().filter(x => x.rolle === 'kind');
  const verwalten = gross() && kinder.length ? abschnitt('Belohnungen der Kinder', `<p class="unter">${kinder.map(k => `<span class="wer">${av(k, 28)}${kn(k.knochen, 17)}</span>`).join('')}</p>${S.belohnungen.map(b => `<button type="button" class="li" data-a="belohnung" data-id="${b.id}">${em(b.bild, 36)}<span class="lit"><b>${esc(b.titel)}</b></span>${kn(b.preis, 17)}</button>`).join('')}${btn('belohnung', ic('plus', 17) + ' Belohnung anlegen', 'leise')}`) : '';
  return kopf(gross() ? 'Trophäen' : 'Belohnungen', gross() ? 'Euer Regal, die Belohnungen der Kinder und das gemeinsame Ziel.' : 'Knochen sammeln, Belohnungen holen, Trophäen gewinnen.') + `<div class="g"><div class="sp">${gross() ? '' : laden()}${regal}</div><div class="sp">${antraege()}${gross() ? pokal : ''}${zielBox()}${gross() ? btn('ziel', 'Familienziel ändern', 'rand2') : ''}${verwalten}</div></div>`;
}

/* Einkauf */
function einkaufSeite() {
  const l = S.einkauf.liste, offen = l.filter(x => !x.ok), im = l.filter(x => x.ok);
  const reihe = x => `<div class="stp"><button type="button" class="hak ${x.ok ? 'on' : ''}" data-a="ek-ok" data-id="${x.id}" data-ok="${x.ok ? '' : 1}" aria-pressed="${!!x.ok}"><i>${x.ok ? ic('check', 15, 3.4) : ''}</i><span>${esc(x.text)}</span></button>${av(person(x.ok ? x.ok_von : x.von), 26)}${gross() || x.von === S.ich || x.ok ? `<button type="button" class="nur" data-a="ek-weg" data-id="${x.id}" aria-label="${esc(x.text)} entfernen">${ic('x', 17)}</button>` : ''}</div>`;
  const m = offen.length ? 'wach' : 'froh';
  return kopf('Einkaufsliste', offen.length ? `${offen.length === 1 ? 'Ein Artikel fehlt' : offen.length + ' Artikel fehlen'} noch.` : 'Alles besorgt. Nichts fehlt.') + `<div class="g"><div class="sp">${abschnitt('Das fehlt', `<form class="zeilef" data-form="einkauf"><input data-f="ek" value="${esc(A.ek)}" maxlength="60" placeholder="Was fehlt? Zum Beispiel: Milch" aria-label="Neuer Artikel" autocomplete="off" enterkeyhint="done"><button class="btn rot" aria-label="Aufschreiben">${ic('plus', 18, 2.6)}<span>Aufschreiben</span></button></form>${offen.map(reihe).join('') || '<p class="leer">Nichts auf der Liste.</p>'}`)}${im.length ? abschnitt('Schon im Wagen', im.map(reihe).join('') + btn('ek-aufraeumen', 'Abgehakte wegräumen', 'leise')) : ''}</div><div class="sp"><section class="pn hundk ${m}">${hund(m, 118)}<p class="blase">${offen.length ? (offen.length === 1 ? 'Wuff! Ein Artikel fehlt noch.' : `Wuff! ${offen.length} Artikel fehlen noch.`) : 'Alles da. Du kannst dich hinlegen.'}</p></section>${S.einkauf.oft.length ? abschnitt('Oft gebraucht', `<div class="chips wahlc">${S.einkauf.oft.map(t => `<button type="button" data-a="ek-neu" data-v="${esc(t)}">${ic('plus', 15, 2.6)} ${esc(t)}</button>`).join('')}</div>`) : ''}</div></div>`;
}

/* Tauschen und Helfen */
const bitten = () => S.bitten.filter(b => b.an === S.ich);
const BITTE = { helfen: 'braucht Hilfe', uebernehmen: 'möchte etwas abgeben', tausch: 'möchte tauschen' };
const bittenBox = () => { const l = bitten(); return l.length ? abschnitt('Jemand braucht dich', l.map(b => { const v = person(b.von), t = ticket(b.ticket), u = ticket(b.gegen); return `<div class="rq">${av(v, 44)}<div><b>${esc(v?.name)} ${BITTE[b.art]}</b><small>${esc({ helfen: `Hilfst du bei „${t?.titel}“?`, uebernehmen: `Übernimmst du „${t?.titel}“?`, tausch: `„${t?.titel}“ gegen dein „${u?.titel}“?` }[b.art])}${b.text ? ` Dazu: „${esc(b.text)}“` : ''}</small></div></div><div class="zwei">${btn('antworten', 'Klar!', 'rot', `data-id="${b.id}" data-ok="1"`)}${btn('antworten', 'Lieber nicht', 'rand2', `data-id="${b.id}"`)}</div>`; }).join('')) : ''; };
const frageZeile = t => { const q = S.bitten.find(b => b.von === S.ich && b.ticket === t.id); return q ? `<p class="helfer">${ic('arrows-exchange', 17)} <span>Gefragt: ${esc(person(q.an)?.name)}. ${{ helfen: 'Hilfe', uebernehmen: 'Übernehmen', tausch: 'Tausch' }[q.art]}, wartet auf Antwort.</span>${btn('bitte-weg', 'Zurückziehen', 'leise mini', `data-id="${q.id}"`)}</p>` : ''; };

/* Familienrat */
const TAGE = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'];
const naechsterRat = () => { const r = S.rat, h = tagObj(S.heute); let n = (r.tag - (h.getDay() + 6) % 7 + 7) % 7; if (n === 0 && r.gehalten) n = 7; h.setDate(h.getDate() + n); return h; };
function pokalBox() {
  const el = leute().filter(x => x.rolle === 'eltern').sort((a, b) => b.woche - a.woche);
  return el.length > 1 ? `<section class="pokal"><img src="/img/kopf.webp" alt="" width="104" height="104"><div><small>Maddog der Woche</small><b>${!el[0].woche ? 'Noch niemand' : el[0].woche === el[1].woche ? 'Gleichstand!' : esc(el[0].name)}</b><span>${el[0].woche ? `${el.map(x => `${esc(x.name)} ${x.woche}`).join(', ')}. Bis Sonntag ist alles drin.` : 'Das erste Ticket holt den Pokal.'}</span></div></section>` : '';
}
const ratBox = () => { const r = S.rat; return r.dran && !r.gehalten ? `<section class="pn ratb">${ic('users', 34)}<div><b>Heute ist Familienrat, ${esc(r.zeit)} Uhr</b><small>${mz(r.themen.length, 'Thema steht', 'Themen stehen')} auf der Liste.</small></div>${btn('seite', 'Zum Rat', 'rot', 'data-s="rat"')}</section>` : ''; };
function ratSeite() {
  const r = S.rat, b = r.bilanz, g = gross(), kinder = leute().some(p => p.rolle === 'kind');
  const kopfz = !r.an ? 'Der Familienrat ist ausgeschaltet' : r.gehalten ? 'Diese Woche ist der Familienrat durch' : r.dran ? 'Heute ist Familienrat!' : `Nächster Familienrat: ${kurz(iso(naechsterRat()))}, ${r.zeit} Uhr`;
  const unter = !r.an ? (g ? 'Unter Einstellungen schaltet ihr ihn wieder ein.' : 'Eltern können ihn in den Einstellungen einschalten.') : r.gehalten ? (r.gehalten.notiz ? `„${r.gehalten.notiz}“` : 'Bis nächste Woche!') : `${mz(r.themen.length, 'Thema', 'Themen')} auf der Liste. ${r.dran ? 'Hakt Thema für Thema ab.' : 'Schreib auf, was dir einfällt.'}`;
  const zahlen = [[b.geschafft, 'geschafft', ''], [b.neu, 'neu aufgegeben', ''], ...(kinder ? [[b.knochen, 'Knochen verteilt', '']] : []), [b.brennt, b.brennt === 1 ? 'brennt noch' : 'brennen noch', b.brennt ? 'heiss' : ''], [b.ueberfaellig, 'überfällig', b.ueberfaellig ? 'heiss' : '']];
  const tro = r.trophaeen.map(x => { const p = person(x.person), t = p?.trophaeen?.find(y => y.k === x.k); return t ? `<div class="rq">${av(p, 40)}${em(t.bild, 38)}<div><b>${esc(t.titel)}</b><small>${esc(p.name)}: ${esc(t.text)}</small></div></div>` : ''; }).join('');
  const wu = S.tickets.filter(t => t.kat === 'wunsch' && t.status !== 'fertig').sort((a, b) => herzZahl(b) - herzZahl(a)).slice(0, 5);
  const datum = z => new Date(z * 1000).toLocaleDateString('de-DE', { weekday: 'short', day: 'numeric', month: 'numeric' });
  return kopf('Familienrat', 'Rückblick, Wünsche und Themen für die ganze Familie.') + `<div class="g"><div class="sp"><section class="pn ratk ${r.dran && !r.gehalten ? 'heute' : ''}">${hund(r.gehalten ? 'froh' : r.dran ? 'wach' : 'schlaf', 100)}<div><b>${esc(kopfz)}</b><small>${esc(unter)}</small></div></section>
${abschnitt('Diese Woche in Zahlen', `<div class="zahlen">${zahlen.map(([n, t, k]) => `<div class="${k}"><b>${n}</b><small>${t}</small></div>`).join('')}</div>`)}${ringe()}${pokalBox()}${tro ? abschnitt('Neue Trophäen', tro) : ''}
${abschnitt('Wünsche', wu.length ? wu.map(t => zeile(t, herzZahl(t) ? herzen(herzZahl(t), 15) : ic('chevron-right', 18), `${person(t.von)?.name || 'Jemand'} wünscht sich das`)).join('') : '<p class="leer">Gerade wünscht sich niemand etwas.</p>')}</div>
<div class="sp">${abschnitt('Themen für den Rat', `<form class="zeilef" data-form="thema"><input data-f="th" value="${esc(A.th)}" maxlength="120" placeholder="Was soll besprochen werden?" aria-label="Neues Thema" autocomplete="off" enterkeyhint="done"><button class="btn rand2" aria-label="Thema aufschreiben">${ic('plus', 18)}</button></form>${r.themen.map(x => `<div class="stp"><button type="button" class="hak ${x.besprochen ? 'on' : ''}" ${g ? `data-a="th-ok" data-id="${x.id}" data-ok="${x.besprochen ? '' : 1}"` : 'disabled'} aria-pressed="${!!x.besprochen}"><i>${x.besprochen ? ic('check', 15, 3.4) : ''}</i><span>${esc(x.text)}</span></button>${av(person(x.von), 26)}${g || x.von === S.ich ? `<button type="button" class="nur" data-a="th-weg" data-id="${x.id}" aria-label="Thema entfernen">${ic('x', 17)}</button>` : ''}</div>`).join('') || '<p class="leer">Noch nichts aufgeschrieben.</p>'}${g && r.themen.length ? '<p class="text unterm">Eltern haken ab, was besprochen ist.</p>' : ''}`)}
${g && !r.gehalten ? abschnitt('Rat abschließen', `<div class="feld" style="margin:0 0 12px"><span class="fn">Notiz für das Protokoll</span><textarea data-f="rn" rows="2" maxlength="500" placeholder="Zum Beispiel: Ab Montag räumt jeder sein Zimmer selbst auf." aria-label="Notiz">${esc(A.rn)}</textarea></div>${btn('rat-ende', 'Familienrat abschließen', 'rot breit')}`) : ''}
${r.historie.length ? abschnitt('Frühere Räte', r.historie.map(h => `<div class="rq"><div><b>${esc(datum(h.zeit))}: ${mz(h.bilanz.geschafft, 'Ticket', 'Tickets')} geschafft</b><small>${h.themen.length ? esc(h.themen.join(', ')) : 'Keine Themen'}${h.notiz ? `. „${esc(h.notiz)}“` : ''}</small></div></div>`).join('')) : ''}</div></div>`;
}

/* Jahreszeiten */
function saison() {
  const [, m, d] = S.heute.split('-').map(Number), t = m * 100 + d;
  if (t >= 1201 || t <= 106) return { teile: 'schnee', schmuck: 'muetze' };
  if (m <= 2) return { teile: 'schnee', schmuck: 'schal' };
  if (m <= 5) return { teile: 'blueten', schmuck: 'blume' };
  if (m <= 8) return { teile: 'funken', schmuck: 'brille' };
  return { teile: 'blaetter', schmuck: 'blatt' };
}
let schneeArt = null;
function schnee() {
  const el = $('#saison'); if (!el) return;
  const s = S.saison && !ruhig() && (S.ich || S.tablet) && !(S.tablet && W.schlaf) ? saison() : null, art = s ? s.teile + (S.tablet ? 't' : '') : null;
  if (art === schneeArt) return; schneeArt = art;
  el.className = s ? 'sa-' + s.teile : ''; if (!s) { el.innerHTML = ''; return; }
  const r = (i, a, b) => a + ((i * 7919 + 13) % 997) / 997 * (b - a);
  el.innerHTML = Array.from({ length: S.tablet ? 9 : 16 }, (_, i) => `<i style="left:${r(i, 2, 98).toFixed(1)}%;--g:${r(i + 3, 6, 15).toFixed(1)}px;--d:${r(i + 5, 12, 24).toFixed(1)}s;--v:-${r(i + 9, 0, 24).toFixed(1)}s;--x:${r(i + 11, -70, 70).toFixed(0)}px;--c:${i % 3}"></i>`).join('');
}

/* Einstellungen */
function haBox() {
  if (!gross()) return '';
  const h = S.ha, mit = leute().filter(p => p.dienst);
  return abschnitt('Nachrichten aufs Handy', !h ? `<p class="text">Tikko schickt Nachrichten über die Home-Assistant-App. Dafür einmal verbinden, eine Automation brauchst du nicht.</p>${btn('ha', 'Mit Home Assistant verbinden', 'rot breit')}`
    : `<div class="rq"><i class="lampe ${h.ok === false ? 'aus' : 'an'}"></i><div><b>${h.ok === false ? 'Es klemmt gerade' : 'Verbunden'}</b><small>${esc(h.ok === false ? h.text : h.url)}${h.ok !== false && h.strom === false ? '. Knöpfe in Nachrichten gehen gerade nicht: Der Zugangsschlüssel muss von einem Administrator sein.' : ''}</small></div>${btn('ha', 'Ändern', 'rand2')}</div>
${leute().map(p => `<button type="button" class="li" style="--c:${esc(p.farbe)}" data-a="person" data-id="${p.id}">${av(p, 36)}<span class="lit"><b>${esc(p.name)}</b><small>${p.dienst ? esc(geraet(p.dienst)) + (p.ruhe_von && p.ruhe_von !== p.ruhe_bis ? `, Ruhe ${p.ruhe_von} bis ${p.ruhe_bis}` : '') : 'bekommt keine Nachrichten'}</small></span>${ic('pencil', 18)}</button>`).join('')}${mit.length ? '' : '<p class="warn">Tippe auf eine Person und wähle ihr Handy aus.</p>'}`, 'habox');
}
const ratEin = () => gross() ? abschnitt('Familienrat', `<label class="schalter"><input type="checkbox" data-f="rat.an" ${S.rat.an ? 'checked' : ''}><span>Am Familienrat-Tag alle erinnern</span></label><div class="feld" style="margin:6px 0 0"><span class="fn">Wann?</span><div class="oft"><select data-f="rat.tag" aria-label="Wochentag">${TAGE.map((n, i) => `<option value="${i}" ${S.rat.tag === i ? 'selected' : ''}>${n}</option>`).join('')}</select><input type="time" data-f="rat.zeit" value="${esc(S.rat.zeit)}" aria-label="Uhrzeit"></div></div>`) : '';
const saisonEin = () => gross() ? abschnitt('Jahreszeiten', `<label class="schalter"><input type="checkbox" data-f="s.an" ${S.saison ? 'checked' : ''}><span>Die Bulldogge trägt, was zur Jahreszeit passt, und draußen schneit oder blüht es</span></label>`) : '';
const haTicketBox = () => gross() ? abschnitt('Tickets aus Home Assistant', S.hakey ? `<div class="rq">${ic('key', 26)}<div><b>Schlüssel ist eingerichtet</b><small>Eingerichtet am ${esc(kurz(iso(new Date(S.hakey.seit * 1000))))}. Angezeigt wird er nur beim Erzeugen.</small></div></div><div class="zwei" style="margin-top:12px">${btn('hakey', 'Neuer Schlüssel', 'rand2')}${btn('hakey-weg', 'Zugang sperren', 'rand2')}</div>` : `<p class="text">Home Assistant kann Tickets anlegen, zum Beispiel „Wäsche aufhängen“, wenn die Waschmaschine fertig ist. Dafür bekommt es einen eigenen Schlüssel. Mit demselben Schlüssel zeigt das Wandtablet von Strom &amp; Wärme die Aufgaben der Familie.</p>${btn('hakey', 'Schlüssel erzeugen', 'rand2 breit')}`) : '';
const geraet = d => { const t = d.replace(/^mobile_app_/, '').replaceAll('_', ' '); return t.charAt(0).toUpperCase() + t.slice(1); };
const urlaubEin = () => gross() ? abschnitt('Urlaub', S.urlaub ? `<div class="rq">${em('1f3d6-fe0f', 46)}<div><b>${esc(kurz(S.urlaub.von))} bis ${esc(kurz(S.urlaub.bis))}</b><small>Wiederkehrende Tickets pausieren, Fristen warten.</small></div></div><div class="zwei">${btn('urlaub', 'Ändern', 'rand2')}${btn('urlaub-weg', 'Absagen', 'rand2')}</div>` : `<p class="text">Solange ihr weg seid, pausieren wiederkehrende Tickets, und nichts wird überfällig.</p>${btn('urlaub', 'Urlaub eintragen', 'rand2 breit')}`) : '';
const tabletBox = () => gross() ? abschnitt('Wandtablet', `<p class="text">Zeigt die ganze Familie auf einen Blick, ohne Anmeldung. Öffne Tikko am Tablet, melde dich dort an und tippe hier:</p>${btn('tablet', 'Dieses Gerät als Wandtablet nutzen', 'rand2 breit')}<div class="feld" style="margin:16px 0 0"><span class="fn">Ruhebild</span><div class="oft"><input type="time" data-f="r.von" value="${esc(S.ruhebild.von)}" aria-label="Ruhebild ab"><span>bis</span><input type="time" data-f="r.bis" value="${esc(S.ruhebild.bis)}" aria-label="Ruhebild bis"></div><small>In dieser Zeit zeigt das Tablet nach einer Minute nur Uhr und Bulldogge.</small></div>${S.tablets ? btn('tablets-weg', `${mz(S.tablets, 'Wandtablet', 'Wandtablets')} abmelden`, 'leise') : ''}`) : '';
function updateBox() {
  const u = S.update; if (!gross() || !u) return '';
  const l = u.wartet || ['sucht', 'laeuft'].includes(u.zustand), wann = u.geprueft ? `${frist({ status: 'fertig', fertig: u.geprueft })}, ${new Date(u.geprueft * 1000).toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' })}` : 'noch nie';
  const liste = p => `<ul class="neu">${p.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`;
  const kopfz = u.zustand === 'laeuft' ? 'Update wird eingespielt …' : l ? 'Suche nach Updates …' : u.neu ? `Version ${esc(u.neu.version)} ist da` : u.zustand === 'aktuell' ? 'Tikko ist aktuell' : `Version ${esc(S.version)}`;
  return abschnitt('Updates', `<div class="rq">${hund(u.zustand === 'fehler' ? 'wach' : u.neu || l ? 'wach' : 'froh', 62)}<div><b>${kopfz}</b><small>${u.zustand === 'laeuft' ? 'Das dauert etwa eine Minute. Tikko lädt sich danach selbst neu.' : `Installiert: ${esc(S.version)}. Zuletzt gesucht: ${esc(wann)}`}</small></div></div>${u.zustand === 'fehler' && u.meldung ? `<p class="warn">${esc(u.meldung)}</p>` : ''}${u.neu ? liste(u.neu.punkte) : `<details class="text"><summary>Neu in ${esc(S.version)}</summary>${liste(u.punkte)}</details>`}
<label class="schalter"><input type="checkbox" data-f="u.auto" ${u.auto ? 'checked' : ''}><span>Neue Versionen nachts automatisch einspielen</span></label><div class="zwei">${u.neu ? btn('update', 'Jetzt einspielen', 'rot', `data-v="einspielen" ${l ? 'disabled' : ''}`) : ''}${btn('update', `${ic('refresh', 17)} Jetzt suchen`, 'rand2', `data-v="suchen" ${l ? 'disabled' : ''}`)}</div>`);
}
function darstellung() {
  const th = ich().thema, sp = OPT.spar, hg = { glut: 'Rot und Blau', aurora: 'Grün und Violett', abend: 'Gold und Rot', ruhig: 'Einfarbig' };
  const knopf = (a, v, an, text) => `<button type="button" class="${an ? 'on' : ''}" data-a="${a}" data-v="${v}" aria-pressed="${an}">${text}</button>`;
  return abschnitt('Darstellung', `<div class="feld"><span class="fn">Optik</span><div class="optik">${[['klassisch', 'Klassisch', 'So wie bisher: schlicht und schnell.'], ['glas', 'Glas', 'Milchglas, farbige 3D-Symbole, runde Knöpfe.']].map(([v, n, u]) => `<button type="button" class="${(v === 'glas') === OPT.glas ? 'on' : ''}" data-a="optik" data-v="${v}" aria-pressed="${(v === 'glas') === OPT.glas}"><b>${n}</b><small>${u}</small></button>`).join('')}</div><small>Das gilt nur für dieses Gerät. Ein Wandtablet kann also Glas haben und der alte Laptop klassisch bleiben. Stell es am Gerät selbst ein, bevor du es zum Wandtablet machst.</small></div>
<div class="feld"><span class="fn">Helligkeit</span><div class="seg">${[['auto', 'Automatisch'], ['dunkel', 'Dunkel'], ['hell', 'Hell']].map(([v, n]) => knopf('thema', v, th === v || (v === 'dunkel' && !['auto', 'hell'].includes(th)), n)).join('')}</div></div>
${OPT.glas ? `<div class="feld"><span class="fn">Hintergrund</span><div class="bgw">${HINTERGRUENDE.map(([v, n]) => `<button type="button" class="bg-${v} ${OPT.bg === v ? 'on' : ''}" data-a="bg" data-v="${v}" aria-pressed="${OPT.bg === v}" aria-label="${n}: ${hg[v]}"><span>${n}</span></button>`).join('')}</div></div>
<div class="feld"><span class="fn">Sparmodus</span><div class="seg">${[['auto', 'Automatisch'], ['an', 'An'], ['aus', 'Aus']].map(([v, n]) => knopf('spar', v, sp === v, n)).join('')}</div><small>Ohne Unschärfe hinter den Karten. Hilft auf älteren Tablets. Automatisch schaltet er sich bei schwachen Geräten selbst ein.</small></div>` : ''}
${schalter('o.ruhe', OPT.ruhe, 'Weniger Bewegung: keine Animationen und kein Schnee oder Blütenregen')}`);
}
function mehr() {
  const p = ich();
  return kopf('Einstellungen', gross() ? 'Profil, Familie und Haus.' : 'Dein Profil.') + `<div class="g gleich"><div class="sp">${abschnitt('Dein Profil', `<div class="rq">${av(p, 64)}<div><b class="gr">${esc(p.name)}</b><small>${p.rolle === 'eltern' ? 'Elternteil' : 'Kind'}</small></div>${btn('person', 'Bearbeiten', 'rand2', `data-id="${p.id}"`)}</div>${btn('abmelden-frage', ic('logout', 18) + ' Person wechseln', 'rand2 breit')}`)}
${darstellung()}${haBox()}${haTicketBox()}${urlaubEin()}${ratEin()}${saisonEin()}${tabletBox()}${abschnitt('Tikko als App', '<p class="text"><b>iPhone und iPad:</b> in Safari auf Teilen tippen, dann „Zum Home-Bildschirm“.</p><p class="text"><b>Android:</b> im Browser-Menü „Zum Startbildschirm hinzufügen“.</p>')}</div><div class="sp">${gross() ? abschnitt('Familie', leute().map(x => `<button type="button" class="li" style="--c:${esc(x.farbe)}" data-a="person" data-id="${x.id}">${av(x, 40)}<span class="lit"><b>${esc(x.name)}</b><small>${x.rolle === 'eltern' ? 'Elternteil' : 'Kind'}${x.pin ? '' : ', ohne PIN'}</small></span>${ic('pencil', 18)}</button>`).join('') + btn('person', ic('plus', 17) + ' Person hinzufügen', 'leise')) +
    abschnitt('Räume', `<div class="chips">${S.raeume.map(r => `<span>${esc(r)}<button type="button" data-a="raum-weg" data-v="${esc(r)}" aria-label="${esc(r)} entfernen">${ic('x', 15)}</button></span>`).join('')}</div><form class="zeilef" data-form="raum"><input data-f="raum" maxlength="40" placeholder="Neuer Raum" aria-label="Neuer Raum"><button class="btn rand2">Hinzufügen</button></form>`) +
    abschnitt('Sicherung', `<p class="text">Tikko sichert die Datenbank jede Nacht selbst und behält 14 Tage. Für eine Kopie samt Fotos außerhalb des Servers:</p><a class="btn rand2 breit" href="/api/sicherung" download>${ic('download', 18)} Sicherung herunterladen</a>`) : ''}${updateBox()}<p class="ver">Tikko ${esc(S.version)}, by Maddog3010</p></div></div>`;
}

/* ---------- Wandtablet ---------- */
const W = { schlaf: false, zuletzt: Date.now() };
const uhr = () => new Date().toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' });
function wand() {
  const l = leute(), hoch = innerHeight, platz = Math.max(1, Math.floor((hoch - 440) / 66)), f = S.tickets.filter(t => t.status === 'neu').sort((a, b) => rang(a) - rang(b)), nf = Math.max(2, Math.floor((innerWidth - 150) / 290));
  const li = (t, unter) => `<button type="button" class="li ${heiss(t) ? 'ishot' : ''}" style="--c:${esc(person(t.wer)?.farbe || '#8B909B')}" data-a="wticket" data-id="${t.id}">${em(t.bild, 34)}<span class="lit"><b>${esc(t.titel)}</b><small>${esc(unter || frist(t))}</small></span></button>`;
  const s = l.map(p => { const offen = S.tickets.filter(t => t.wer === p.id && ['angenommen', 'arbeit'].includes(t.status)).sort((a, b) => rang(a) - rang(b)), pr = S.tickets.filter(t => t.status === 'pruefen' && t.wer === p.id), alle = [...offen.map(t => [t]), ...pr.map(t => [t, 'Passt es so?'])], z = alle.length > platz ? alle.slice(0, Math.max(1, platz - 1)) : alle;
    return `<section class="wsp" style="--c:${esc(p.farbe)}">${p.rolle === 'kind' ? kn(p.knochen, 18) : ''}${ring(p, Math.min(92, hoch * .11))}<h2>${esc(p.name)}</h2><small>${p.woche ? `${p.woche} diese Woche geschafft` : 'diese Woche noch nichts'}</small><div>${z.map(x => li(...x)).join('')}${alle.length > z.length ? `<p class="leer">und ${alle.length - z.length} weitere</p>` : ''}${alle.length ? '' : `<div class="wok">${em('1f3c6', 50)}Alles erledigt</div>`}</div></section>`; }).join('');
  return `<div class="wandw"><header><b class="wuhr">${uhr()}</b><span class="wdat">${new Date().toLocaleDateString('de-DE', { weekday: 'long' })}<br>${new Date().toLocaleDateString('de-DE', { day: 'numeric', month: 'long' })}</span><button type="button" class="wlogo" data-a="wende" aria-label="Wandtablet beenden"><img src="/img/kopf.webp" alt="" width="58" height="58">${wm(44)}</button><span class="wsum">${hund([...S.tickets].some(heiss) ? 'knurrt' : S.tickets.some(t => t.status !== 'fertig') ? 'wach' : 'froh', 62)}<span><b>${leute().reduce((a, p) => a + p.woche, 0)} geschafft</b>diese Woche</span></span>${btn('weinkauf', ic('shopping-cart', 20) + ' Einkauf' + (S.einkauf.liste.some(x => !x.ok) ? `<span class="kz">${S.einkauf.liste.filter(x => !x.ok).length}</span>` : ''), 'rand2 gross')}${btn('wneu', ic('plus', 20, 2.6) + ' Neues Ticket', 'rot gross')}</header>
<div class="wspn" style="--n:${l.length}">${s}</div><footer><h2>${S.urlaub_jetzt ? 'Schönen<br>Urlaub!' : 'Wer<br>nimmt das?'}</h2>${f.slice(0, nf).map(t => `<button type="button" class="wfrei ${heiss(t) ? 'ishot' : ''}" data-a="wticket" data-id="${t.id}">${em(t.bild, 50)}<span><b>${esc(t.titel)}</b><i class="btn nimm mini">Nehm ich</i></span></button>`).join('') || '<p class="leer">Gerade ist nichts frei. Gut gemacht!</p>'}</footer></div>`;
}
const wandRuhe = () => { const o = S.tickets.filter(t => t.status !== 'fertig'), b = o.filter(t => t.eilig === 2).length; return `<button type="button" class="ruhe" data-a="wach" aria-label="Aufwecken"><b>${uhr()}</b><span>${new Date().toLocaleDateString('de-DE', { weekday: 'long', day: 'numeric', month: 'long' })}</span>${hund('schlaf', Math.min(230, innerHeight * .3))}<small>${o.length ? mz(o.length, 'offenes Ticket', 'offene Tickets') + (b ? `, ${b === 1 ? 'eins brennt' : b + ' brennen'}` : '') : 'Alles erledigt'}</small></button>`; };
const inZeit = (v, b) => { const j = uhr(); return v === b ? false : v < b ? j >= v && j < b : j >= v || j < b; };
setInterval(() => {
  if (!S?.tablet) return;
  const still = Date.now() - W.zuletzt > 60000, nacht = inZeit(S.ruhebild.von, S.ruhebild.bis), schlaf = nacht && still;
  if (still && M.length && Date.now() - W.zuletzt > 120000) { M = []; zeichneModal(false); }
  if (schlaf !== W.schlaf) { W.schlaf = schlaf; zeichne(); } else { const u = document.querySelector('.wuhr,.ruhe>b'); if (u && u.textContent !== uhr()) u.textContent = uhr(); }
}, 1000);
for (const x of ['pointerdown', 'keydown']) document.addEventListener(x, () => { W.zuletzt = Date.now(); }, true);
let wandUhr; addEventListener('resize', () => { if (S?.tablet) { clearTimeout(wandUhr); wandUhr = setTimeout(zeichne, 200); } });
async function wandTun(d) {
  const t = ticket(d.id), p = person(t?.wer), r = await tu('tablet-tun', d); if (!r) return false;
  if (r.abgerissen) { M = []; zeichneModal(false); const b = p?.rolle === 'kind' ? d.bonus || 0 : 0; await abreissen(t, p, p?.rolle === 'kind' ? t.knochen + b : 0, { n: b, text: d.warum, von: person(d.als)?.name }); }
  else if (d.tun !== 'schritt') { M = []; zeichneModal(false); toast({ nehmen: `Gehört jetzt ${person(d.als).name}. Viel Erfolg!`, start: 'Viel Erfolg!', fertig: 'Super! Jetzt schaut noch jemand nach.' }[d.tun] || 'Erledigt.'); }
  return true;
}

/* ---------- Anmeldung und Einrichtung ---------- */
let L = { wer: null, pin: '', fehler: '' };
let E = null;
const SPONSOR_URL = 'https://github.com/sponsors/Maddog3010';
const sponsor = () => `<a class="spo" href="${SPONSOR_URL}" target="_blank" rel="noopener noreferrer">${ic('heart', 22, 2.2)}<span><b>Tikko ist kostenlos und ohne Werbung.</b><small>Es gefällt euch? Unterstützt Maddog3010 auf GitHub Sponsors.</small></span><i>Sponsor werden</i></a>`;
function anmeldung() {
  const p = S.personen.find(x => x.id === L.wer);
  return `<div class="login">${muster}<div class="lbox"><img src="/img/logo.webp" alt="Maddog3010" width="170" height="170">${wm(62)}${p ? `<button type="button" class="zurueck" data-a="wer-zurueck">${ic('chevron-left', 20)} Andere Person</button>${av(p, 84)}<h1>Hallo ${esc(p.name)}</h1><form data-form="pin"><div class="pinp ${L.fehler ? 'nein' : ''}" aria-hidden="true">${Array.from({ length: Math.max(4, L.pin.length) }, (_, i) => `<i class="${i < L.pin.length ? 'on' : ''}"></i>`).join('')}</div><input class="pinf" data-f="pin" type="password" inputmode="numeric" autocomplete="current-password" maxlength="8" value="${esc(L.pin)}" aria-label="PIN">
<p class="fehler" role="alert">${esc(L.fehler)}</p><div class="tasten">${['1', '2', '3', '4', '5', '6', '7', '8', '9', 'weg', '0', 'ok'].map(x => `<button type="button" data-a="taste" data-v="${x}" class="${x === 'ok' ? 'ok' : ''}" aria-label="${x === 'weg' ? 'Löschen' : x === 'ok' ? 'Anmelden' : x}">${x === 'weg' ? ic('chevron-left', 24) : x === 'ok' ? ic('check', 24, 3) : x}</button>`).join('')}</div></form>` : `<h1>Wer bist du?</h1><div class="gesichter">${S.personen.map(x => `<button type="button" data-a="wer" data-id="${x.id}">${av(x, 92)}<b>${esc(x.name)}</b></button>`).join('')}</div>${L.fehler ? `<p class="fehler" role="alert">${esc(L.fehler)}</p>` : ''}${p ? '' : sponsor()}`}</div></div>`;
}
async function anmelden() {
  if (beschaeftigt) return; beschaeftigt = true;
  try { await ruf('/api/anmelden', { id: L.wer, pin: L.pin }); A = A0(); L = { wer: null, pin: '', fehler: '' }; await lade(true); }
  catch (e) { L.pin = ''; L.fehler = e.message; zeichne(); $('.pinf')?.focus(); }
  finally { beschaeftigt = false; }
}
function einrichtung() {
  E ||= { leute: [['Papa', 'eltern', '1f468'], ['Mama', 'eltern', '1f469'], ['Lena', 'kind', '1f467'], ['Tim', 'kind', '1f466']].map(([name, rolle, bild], i) => ({ name, rolle, bild, farbe: FARBEN[i], pin: '' })), beispiele: true, fehler: '' };
  return `<div class="login">${muster}<div class="lbox breitbox"><img src="/img/logo.webp" alt="Maddog3010" width="130" height="130">${wm(56)}<h1>Wer gehört zur Familie?</h1><p>Die Namen sind Vorschläge, ändere sie einfach. Auf das Gesicht tippen wechselt es. Eltern brauchen eine PIN, bei Kindern ist sie freiwillig.</p><form data-form="einrichten"><div class="el">${E.leute.map((p, i) => `<div class="ep"><button type="button" data-a="e-bild" data-i="${i}" aria-label="Gesicht wechseln">${av(p, 58)}</button><input data-f="e.${i}.name" value="${esc(p.name)}" maxlength="24" placeholder="Name" aria-label="Name"><div class="seg">${[['eltern', 'Elternteil'], ['kind', 'Kind']].map(([v, n]) => `<button type="button" class="${p.rolle === v ? 'on' : ''}" data-a="e-rolle" data-i="${i}" data-v="${v}" ${i === 0 && v === 'kind' ? 'disabled' : ''}>${n}</button>`).join('')}</div><input data-f="e.${i}.pin" value="${esc(p.pin)}" inputmode="numeric" maxlength="8" autocomplete="off" placeholder="${p.rolle === 'eltern' ? 'PIN (4 bis 8 Ziffern)' : 'PIN (freiwillig)'}" aria-label="PIN für ${esc(p.name)}">${i ? `<button type="button" class="nur" data-a="e-weg" data-i="${i}" aria-label="${esc(p.name)} entfernen">${ic('trash', 19)}</button>` : '<span></span>'}</div>`).join('')}</div>${E.leute.length < 12 ? btn('e-neu', ic('plus', 17) + ' Noch jemand', 'leise') : ''}<label class="schalter"><input type="checkbox" data-f="e.beispiele" ${E.beispiele ? 'checked' : ''}><span>Ein paar Beispiel-Tickets anlegen, damit nicht alles leer ist</span></label><p class="fehler" role="alert">${esc(E.fehler)}</p><button class="btn rot gross">Tikko starten</button></form></div></div>`;
}

/* ---------- Dialoge ---------- */
const auf = (typ, d = {}) => { M.push({ typ, ...d }); zeichneModal(true); };
const zu = () => { M.pop(); zeichneModal(false); };
function zeichneModal(neu) {
  const m = M.at(-1), box = $('#modal');
  if (!m || !(S.ich || S.tablet)) { box.innerHTML = ''; document.body.classList.remove('zu'); return; }
  const rolle = box.querySelector('.dlg')?.dataset.typ === m.typ && !neu ? box.querySelector('.dlgi').scrollTop : 0;
  const inhalt = DLG[m.typ](m);
  if (!inhalt) { M.pop(); return zeichneModal(false); }
  box.innerHTML = `<div class="schleier ${neu ? 'rein' : ''}" data-a="schleier"><div class="dlg ${m.typ}" role="dialog" aria-modal="true" aria-label="${esc(inhalt.titel)}" data-typ="${m.typ}"><div class="dlgk"><h2>${esc(inhalt.titel)}</h2><button type="button" class="nur" data-a="zu" aria-label="Schließen">${ic('x', 24)}</button></div><div class="dlgi">${inhalt.html}</div>${inhalt.fuss ? `<div class="dlgf">${inhalt.fuss}</div>` : ''}</div></div>`;
  box.querySelector('.dlgi').scrollTop = rolle; document.body.classList.add('zu');
  if (neu) ((matchMedia('(pointer:fine)').matches && box.querySelector('[data-auto]')) || box.querySelector('[data-a="zu"]')).focus({ preventScroll: true });
}
const feld = (n, html, hilfe = '') => `<div class="feld"><span class="fn">${n}</span>${html}${hilfe ? `<small>${hilfe}</small>` : ''}</div>`;
const wahl = (f, l, w) => `<div class="seg">${l.map(([v, n]) => `<button type="button" class="${String(w) === String(v) ? 'on' : ''}" data-a="setz" data-k="${f}" data-v="${esc(v)}" aria-pressed="${String(w) === String(v)}">${n}</button>`).join('')}</div>`;
const bildBtn = (m, c) => `<button type="button" class="${m.von.bild === c ? 'on' : ''}" data-a="bild" data-v="${c}" title="${esc(NAMEN.get(c) || 'Symbol')}" aria-label="${esc(NAMEN.get(c) || 'Symbol')}">${em(c, 40, 1)}</button>`;
const zuletztGelesen = () => { try { return JSON.parse(merke.les('zuletzt') || '[]').filter(c => typeof c === 'string' && (NAMEN.has(c) || ALT.has(c))); } catch { return []; } };
const zuletzt = c => merke.setz('zuletzt', JSON.stringify([c, ...zuletztGelesen().filter(x => x !== c)].slice(0, 14)));
function bildListe(m) {
  const raster = l => `<div class="raster">${l.map(c => bildBtn(m, c)).join('')}</div>`, q = klein(m.bq || '').trim();
  if (q) {
    const ws = q.split(/\s+/), l = WOERTER.filter(([, , t]) => ws.every(w => t.includes(w))).map(x => x[0]);
    return l.length ? raster(l) : `<p class="leer">Dazu gibt es kein Symbol. Versuch ein kürzeres Wort, zum Beispiel „Rad“ statt „Fahrradschlauch“.</p>`;
  }
  const kat = m.bk === 'alle' ? KATALOG : KATALOG.filter(k => k[0] === m.bk), pt = passend(m.von.titel || '', 8), zl = zuletztGelesen();
  return (m.bk === 'alle' && pt.length ? `<h3>Passend zum Titel</h3>${raster(pt)}` : '') + (m.bk === 'alle' && zl.length ? `<h3>Zuletzt benutzt</h3>${raster(zl)}` : '') + kat.map(([n, l]) => `<h3>${esc(n)}<small>${l.length}</small></h3>${raster(l.map(x => x[0]))}`).join('');
}
const bildWahl = b => `<button type="button" class="kachel gross" data-a="bildwahl" aria-label="Symbol ändern">${em(b, 46)}<i>${ic('pencil', 13)}</i></button>`;
const werWahl = (f, w, ng) => `<div class="werw"><button type="button" class="${w == null ? 'on' : ''}" data-a="setz" data-k="${f}" data-v="">${av(null, 46)}<span>Frei</span></button>${leute().filter(p => (gross() || p.id === S.ich) && !(ng && p.rolle === 'kind')).map(p => `<button type="button" class="${w === p.id ? 'on' : ''}" data-a="setz" data-k="${f}" data-v="${p.id}">${av(p, 46)}<span>${esc(p.name)}</span></button>`).join('')}</div>`;
const schalter = (f, an, text) => `<label class="schalter"><input type="checkbox" data-f="${f}" ${an ? 'checked' : ''}><span>${text}</span></label>`;
const VERL = { erstellt: 'hat das Ticket erstellt', genommen: 'hat es genommen', start: 'hat angefangen', abgegeben: 'hat es abgegeben', fertig: 'ist fertig', passt: 'hat es freigegeben', nochmal: 'möchte noch etwas geändert haben', geoeffnet: 'hat es wieder geöffnet', geaendert: 'hat es geändert', foto: 'hat ein Foto hinzugefügt', hilft: 'hilft dabei', wand: 'hat das am Wandtablet in Strom &amp; Wärme gemacht' };

/* Bonus-Knochen: Eltern legen beim Nachschauen etwas obendrauf (nur wenn ein Kind das Ticket gemacht hat). */
const BONUS_MAX = 5;
const bonusDaten = () => { const m = oben(); return m?.bonus ? { bonus: m.bonus, warum: (m.warum || '').trim() } : {}; };
const bonusBox = (m, t, p) => p?.rolle === 'kind' ? `<section class="bonusb"><h3>${em('1f9b4', 26)} Bonus-Knochen? <small>freiwillig</small></h3><p>Besonders gut gemacht? Dann lege etwas obendrauf.</p><div class="bchips">${Array.from({ length: BONUS_MAX + 1 }, (_, i) => `<button type="button" class="${(m.bonus || 0) === i ? 'on' : ''}" data-a="bonus" data-v="${i}" aria-pressed="${(m.bonus || 0) === i}">${i ? '+' + i : 'keiner'}</button>`).join('')}</div>${m.bonus ? `<input data-f="m.warum" value="${esc(m.warum || '')}" maxlength="200" placeholder="Warum? ${esc(p.name)} liest es" aria-label="Warum?"><p class="bsum">${esc(p.name)} bekommt <b>${t.knochen}</b> + <b>${m.bonus} Bonus</b> = <b>${t.knochen + m.bonus} Knochen</b></p>` : ''}</section>` : '';
const DLG = {
  ticket(m) {
    const t = ticket(m.id) || m.alt; if (!t) return null;
    const p = person(t.wer), w = person(t.von), mein = t.wer === S.ich, g = gross(), aend = t.status !== 'fertig' && (g || t.von === S.ich), sd = t.status !== 'fertig' && (aend || mein), id = `data-id="${t.id}"`;
    const k = [];
    if (t.status === 'neu' && (g || !t.nur_gross)) k.push(btn('tun', 'Nehm ich', 'rot gross', `data-tun="nehmen" ${id}`));
    if (mein && t.status === 'angenommen') k.push(btn('tun', 'Schon fertig', 'rand2 gross', `data-tun="fertig" ${id}`), btn('tun', 'Ich fang an', 'rot gross', `data-tun="start" ${id}`));
    if (mein && t.status === 'arbeit') k.push(btn('tun', 'Fertig melden', 'rot gross', `data-tun="fertig" ${id}`));
    if (mein && t.status === 'pruefen') k.push(btn('tun', 'Doch noch nicht fertig', 'rand2 gross', `data-tun="start" ${id}`));
    if (t.pruefbar) k.push(btn('nochmal', 'Noch nicht ganz', 'rand2 gross', id), btn('tun', 'Passt so!' + (m.bonus && p?.rolle === 'kind' ? ` (+${m.bonus} Bonus)` : ''), 'rot gross', `data-tun="passt" ${id}`));
    if (t.status === 'fertig' && g && ticket(t.id)) k.push(btn('tun', 'Wieder öffnen', 'rand2 gross', `data-tun="oeffnen" ${id}`));
    const st = SPALTEN.findIndex(s => s[0] === t.status);
    return { titel: t.titel, fuss: k.join(''), html: `<div class="dk ${heiss(t) ? 'rotheld' : ''}">${muster}<div class="hglanz"></div>${t.foto ? `<a class="dfoto" href="/foto/${esc(t.foto)}" target="_blank" rel="noopener"><img src="/foto/${esc(t.foto)}" alt="Foto zum Ticket"></a>` : em(t.bild, 124)}<span class="pill">${t.eilig === 2 ? ic('flame!', 15) + ' Brennt' : esc(SPALTEN[st][1])}</span><span class="nr">Nr. ${t.id}</span></div>
<ol class="weg">${SPALTEN.map(([, n], i) => `<li class="${i <= st ? 'on' : ''}"><i></i>${n}</li>`).join('')}</ol>
<div class="duo"><div>${av(p, 40)}<p><small>macht es</small>${p ? esc(p.name) : 'noch frei'}</p></div><div>${w ? av(w, 40) : `<span class="av tik">${ic(t.quelle ? 'home' : 'repeat', 20)}</span>`}<p><small>${w ? 'wünscht es sich' : 'von selbst'}</small>${w ? esc(w.name) : t.quelle ? 'Home Assistant' : 'Immer wieder'}</p></div></div>
${t.helfer.length ? `<p class="helfer">${ic('users', 17)} <span>Hilft dabei: ${t.helfer.map(h => esc(person(h)?.name)).join(', ')}</span>${t.helfer.map(h => av(person(h), 26)).join('')}</p>` : ''}${frageZeile(t)}
<div class="infos">${t.bis ? `<span class="${heiss(t) ? 'heiss' : ''}">${ic('calendar', 17)} ${esc(frist(t))}</span>` : ''}${t.raum ? `<span>${ic('map-pin', 17)} ${esc(t.raum)}</span>` : ''}${t.knochen && (!p || p.rolle === 'kind') ? `<span>${em('1f9b4', 18)} ${t.knochen}${p ? '' : ' für Kinder'}</span>` : ''}${t.nur_gross ? `<span>${ic('lock', 17)} nur Erwachsene</span>` : ''}</div>
${t.pruefbar ? bonusBox(m, t, p) : ''}${t.text ? `<p class="text umbruch">${esc(t.text)}</p>` : ''}
${t.schritte.length || sd ? `<h3>Schritte${t.schritte.length ? ` <small>${t.schritte.filter(s => s.ok).length} von ${t.schritte.length}</small>` : ''}</h3>${t.schritte.map(s => `<div class="stp"><button type="button" class="hak ${s.ok ? 'on' : ''}" data-a="schritt" ${id} data-v="${s.id}" data-ok="${s.ok ? '' : 1}" ${sd ? '' : 'disabled'} aria-pressed="${!!s.ok}"><i>${s.ok ? ic('check', 15, 3.4) : ''}</i><span>${esc(s.text)}</span></button>${aend ? `<button type="button" class="nur" data-a="schritt-weg" ${id} data-v="${s.id}" aria-label="Schritt löschen">${ic('x', 17)}</button>` : ''}</div>`).join('')}${sd ? `<form class="zeilef" data-form="schritt" ${id}><input data-f="m.schritt" value="${esc(m.schritt)}" maxlength="140" placeholder="Schritt dazu" aria-label="Schritt dazu"><button class="btn rand2" aria-label="Schritt hinzufügen">${ic('plus', 18)}</button></form>` : ''}` : ''}
<h3>Wie wichtig ist es?</h3><div class="hzl">${Object.entries(t.herzen).filter(([x]) => +x !== S.ich).map(([x, n]) => `<div>${av(person(+x), 26)}${herzen(n, 18)}</div>`).join('')}<div>${av(ich(), 26)}<span class="herzen wahlh">${[1, 2, 3, 4, 5].map(i => `<button type="button" data-a="herz" ${id} data-v="${i}" aria-label="${i} von 5 Herzen">${ic(i <= (t.herzen[S.ich] || 0) ? 'heart!' : 'heart', 24)}</button>`).join('')}</span></div></div>
<h3>Verlauf</h3><div class="verl">${(m.verlauf || []).map(v => { const x = person(v.person), z = new Date(v.zeit * 1000), wann = `${esc(frist({ status: 'fertig', fertig: v.zeit }))}, ${z.toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' })}`; return v.art === 'kommentar' || v.text && (v.art === 'nochmal' || v.art === 'passt') ? `<div class="bu ${v.person === S.ich ? 'ich' : ''}">${av(x, 30)}<div><small>${esc(x?.name)}, ${wann}</small>${esc(v.text)}</div></div>` : `<p>${x ? `<b>${esc(x.name)}</b> ${v.art === 'vergeben' ? (v.text ? 'gibt es an ' + esc(v.text) : 'hat es freigegeben für alle') : v.art === 'uebernommen' ? 'hat es von ' + esc(v.text) + ' übernommen' : v.art === 'getauscht' ? 'hat mit ' + esc(v.text) + ' getauscht' : (v.art === 'passt' && v.person === t.wer ? 'hat es erledigt' : VERL[v.art]) || ''}` : v.art === 'ha' ? (v.text ? 'Home Assistant meldet: ' + esc(v.text) : 'Home Assistant hat das Ticket angelegt') : 'Tikko hat das Ticket angelegt'} <small>${wann}</small></p>`; }).join('')}</div>
<form class="zeilef" data-form="kommentar" ${id}><input data-f="m.kommentar" value="${esc(m.kommentar)}" maxlength="1000" placeholder="Kommentar schreiben" aria-label="Kommentar"><button class="btn rand2" aria-label="Senden">${ic('send', 18)}</button></form>
<div class="mehrk">${aend || mein ? `<label class="btn leise">${ic('camera', 17)} ${t.foto ? 'Foto ersetzen' : 'Foto'}<input type="file" accept="image/*" data-foto="${t.id}" hidden></label>` : ''}${aend ? btn('bearbeiten', ic('pencil', 17) + ' Ändern', 'leise', id) : ''}${mein && ['angenommen', 'arbeit'].includes(t.status) && !S.bitten.some(b => b.von === S.ich && b.ticket === t.id) ? btn('bitte', ic('arrows-exchange', 17) + ' Tauschen oder helfen', 'leise', id) : ''}${['angenommen', 'arbeit'].includes(t.status) && (mein || g) ? btn('tun', ic('arrow-back-up', 17) + ' Abgeben', 'leise', `data-tun="abgeben" ${id}`) : ''}${(g || t.von === S.ich && t.status === 'neu') && ticket(t.id) ? btn('loeschen', ic('trash', 17) + ' Löschen', 'leise', id) : ''}</div>` };
  },
  form(m) {
    const f = m.f, g = gross();
    return { titel: f.id ? 'Ticket ändern' : 'Neues Ticket', fuss: btn('speichern', f.id ? 'Speichern' : 'Ticket abschicken', 'rot gross breit'), html: `
${feld('Was ist los?', `<div class="tiles">${KAT.map(([v, n, b]) => `<button type="button" class="${f.kat === v ? 'on' : ''}" data-a="setz" data-k="kat" data-v="${v}">${em(b, 38)}${n}</button>`).join('')}</div>`)}
${feld('Was genau?', `<div class="titelz">${bildWahl(f.bild)}<input data-f="f.titel" data-auto value="${esc(f.titel)}" maxlength="120" placeholder="Zum Beispiel: Wasserhahn tropft" enterkeyhint="done" aria-label="Titel"></div>`)}
${feld('Wie eilig?', `<div class="seg">${EILIG.map((n, i) => `<button type="button" class="${f.eilig === i ? 'on' : ''} ${i === 2 ? 'brennt' : ''}" data-a="setz" data-k="eilig" data-v="${i}">${i === 2 ? ic('flame!', 15) : ''} ${n}</button>`).join('')}</div>`)}
${feld('Wo?', `<div class="chips wahlc">${S.raeume.concat(f.raum && !S.raeume.includes(f.raum) ? [f.raum] : []).map(r => `<button type="button" class="${f.raum === r ? 'on' : ''}" data-a="setz" data-k="raum" data-v="${f.raum === r ? '' : esc(r)}">${esc(r)}</button>`).join('')}</div>`)}
${feld('Wer macht es?', werWahl('wer', f.wer, f.nur_gross))}
${m.mehr || f.id ? `${feld('Bis wann?', `<div class="chips wahlc">${[['', 'Egal'], [S.heute, 'Heute'], [plus(1), 'Morgen'], [samstag(), 'Samstag']].map(([v, n]) => `<button type="button" class="${(f.bis || '') === v ? 'on' : ''}" data-a="setz" data-k="bis" data-v="${v}">${n}</button>`).join('')}<input type="date" data-f="f.bis" value="${esc(f.bis || '')}" aria-label="Datum"></div>`)}
${g ? feld('Knochen für Kinder', wahl('knochen', [0, 1, 2, 3, 4, 5].map(n => [n, n]), f.knochen), '1 für Kleines, 5 für Großes. Eltern bekommen Trophäen statt Knochen.') + schalter('f.nur_gross', f.nur_gross, 'Nur für Erwachsene, zum Beispiel bei Strom, Leiter oder Chemie') : ''}
${feld('Beschreibung', `<textarea data-f="f.text" maxlength="2000" rows="3" aria-label="Beschreibung">${esc(f.text)}</textarea>`)}
${f.id ? '' : feld('Schritte', `<textarea data-f="f.schritte" rows="3" placeholder="Ein Schritt pro Zeile" aria-label="Schritte">${esc(f.schritte)}</textarea>`)}` : btn('mehr-felder', `${ic('plus', 17)} Datum, ${g ? 'Knochen, ' : ''}Schritte, Beschreibung`, 'leise')}
${f.id ? '' : `<div class="mehrk"><label class="btn rand2">${ic('camera', 18)} ${m.foto ? 'Foto ist dabei' : 'Foto dazu'}<input type="file" accept="image/*" data-foto="neu" hidden></label></div>`}` };
  },
  bild(m) { return { titel: 'Symbol aussuchen', html: `<div class="bkopf"><label class="such">${ic('search', 18)}<input type="search" data-f="m.bq" value="${esc(m.bq)}" maxlength="40" placeholder="Symbol suchen, zum Beispiel Fahrrad" aria-label="Symbol suchen" autocomplete="off" enterkeyhint="search"></label>
<div class="bkat" role="tablist">${['alle', ...KATALOG.map(k => k[0])].map(n => `<button type="button" class="${m.bk === n && !m.bq ? 'on' : ''}" data-a="bkat" data-v="${esc(n)}">${n === 'alle' ? 'Alle' : esc(n)}</button>`).join('')}</div></div><div class="bildliste">${bildListe(m)}</div>` }; },
  wdh(m) {
    const f = m.f;
    return { titel: f.id ? 'Wiederholung ändern' : 'Kommt immer wieder', fuss: (f.id ? btn('wdh-weg', ic('trash', 18), 'rand2 gross', 'aria-label="Wiederholung löschen"') : '') + btn('wdh-speichern', 'Speichern', 'rot gross breit'), html: `
${feld('Was?', `<div class="titelz">${bildWahl(f.bild)}<input data-f="f.titel" data-auto value="${esc(f.titel)}" maxlength="120" placeholder="Zum Beispiel: Blumen gießen" aria-label="Titel"></div>`)}
${feld('Wie oft?', `<div class="oft"><span>Alle</span><input type="number" data-f="f.alle" min="1" max="60" value="${esc(f.alle)}" aria-label="Anzahl">${wahl('einheit', [['tag', 'Tage'], ['woche', 'Wochen'], ['monat', 'Monate']], f.einheit)}</div>`)}
${feld('Das nächste Mal am', `<input type="date" data-f="f.naechst" min="${S.heute}" value="${esc(f.naechst)}" aria-label="Nächstes Datum">`)}
${feld('Wer ist dran?', `<div class="werw">${leute().filter(p => !(f.nur_gross && p.rolle === 'kind')).map(p => { const i = f.leute.indexOf(p.id); return `<button type="button" class="${i >= 0 ? 'on' : ''}" data-a="wdh-wer" data-v="${p.id}">${av(p, 46)}<span>${esc(p.name)}</span>${i >= 0 && f.leute.length > 1 ? `<i class="punkt">${i + 1}</i>` : ''}</button>`; }).join('')}</div>`, f.leute.length > 1 ? 'Tikko wechselt in dieser Reihenfolge durch.' : f.leute.length ? 'Mehrere antippen, dann wechselt Tikko durch.' : 'Niemand gewählt: Das Ticket ist frei, und jeder kann es nehmen.')}
${feld('Wo?', `<div class="chips wahlc">${S.raeume.map(r => `<button type="button" class="${f.raum === r ? 'on' : ''}" data-a="setz" data-k="raum" data-v="${f.raum === r ? '' : esc(r)}">${esc(r)}</button>`).join('')}</div>`)}
${feld('Art', `<div class="chips wahlc">${KAT.map(([v, n]) => `<button type="button" class="${f.kat === v ? 'on' : ''}" data-a="setz" data-k="kat" data-v="${v}">${n}</button>`).join('')}</div>`)}
${feld('Knochen für Kinder', wahl('knochen', [0, 1, 2, 3, 4, 5].map(n => [n, n]), f.knochen))}${schalter('f.nur_gross', f.nur_gross, 'Nur für Erwachsene')}
${feld('Schritte', `<textarea data-f="f.schritte" rows="3" placeholder="Ein Schritt pro Zeile" aria-label="Schritte">${esc(f.schritte)}</textarea>`)}` };
  },
  person(m) {
    const f = m.f, selbst = f.id === S.ich, hat = person(f.id)?.pin;
    return { titel: f.id ? (selbst ? 'Dein Profil' : f.name || 'Person') : 'Neue Person', fuss: (f.id && !selbst ? btn('person-weg', ic('trash', 18), 'rand2 gross', 'aria-label="Person entfernen"') : '') + btn('person-speichern', 'Speichern', 'rot gross breit'), html: `<div class="pv">${av(f, 96)}</div>
${gross() ? feld('Name', `<input data-f="f.name" value="${esc(f.name)}" maxlength="24" aria-label="Name">`) + feld('Rolle', wahl('rolle', [['eltern', 'Elternteil'], ['kind', 'Kind']], f.rolle)) : ''}
${feld('Gesicht', `<div class="raster">${GESICHTER.map(b => `<button type="button" class="${f.bild === b ? 'on' : ''}" data-a="setz" data-k="bild" data-v="${b}" aria-label="Gesicht">${em(b, 42)}</button>`).join('')}</div>`)}
${feld('Farbe', `<div class="farben">${FARBEN.map(c => `<button type="button" class="${f.farbe.toUpperCase() === c ? 'on' : ''}" style="background:${c}" data-a="setz" data-k="farbe" data-v="${c}" aria-label="Farbe"></button>`).join('')}</div>`)}
${gross() && f.id ? (S.ha ? feld('Handy für Nachrichten', `<select data-f="f.dienst" aria-label="Handy">${['', ...new Set([...(m.dienste || []), ...(f.dienst ? [f.dienst] : [])])].map(d => `<option value="${esc(d)}" ${d === f.dienst ? 'selected' : ''}>${d ? esc(geraet(d)) + (d.startsWith('mobile_app_') ? '' : ' (ohne Knöpfe)') : 'Keine Nachrichten'}</option>`).join('')}</select>${m.dienste || m.dfehler ? '' : '<small>Handys werden geladen …</small>'}${m.dfehler ? `<small>${esc(m.dfehler)}</small>` : ''}${person(f.id)?.dienst ? btn('ha-test', 'Testnachricht schicken', 'leise', `data-id="${f.id}"`) : ''}`, m.dienste && !m.dienste.some(d => d.startsWith('mobile_app_')) ? 'Auf dem Handy fehlt noch die Home-Assistant-App.' : '') : '') + feld('Ruhezeit', `<div class="oft"><input type="time" data-f="f.ruhe_von" value="${esc(f.ruhe_von)}" aria-label="Ruhe ab"><span>bis</span><input type="time" data-f="f.ruhe_bis" value="${esc(f.ruhe_bis)}" aria-label="Ruhe bis"></div>`, f.rolle === 'eltern' ? 'Nachrichten warten bis zum Morgen. Nur „Brennt“ kommt sofort.' : 'Nachrichten warten bis zum Morgen, auch „Brennt“.') : ''}
${selbst && hat ? feld('Alte PIN', '<input data-f="f.pin_alt" value="' + esc(f.pin_alt) + '" type="password" inputmode="numeric" maxlength="8" autocomplete="off" aria-label="Alte PIN" placeholder="Nur nötig, wenn du die PIN änderst">') : ''}${feld(hat ? 'Neue PIN' : 'PIN', `<input data-f="f.pin" value="${esc(f.pin)}" type="password" inputmode="numeric" maxlength="8" autocomplete="new-password" aria-label="PIN" placeholder="${hat ? 'Leer lassen, wenn sie bleiben soll' : f.rolle === 'kind' ? 'Freiwillig, 4 bis 8 Ziffern' : '4 bis 8 Ziffern'}">`)}${hat && f.rolle === 'kind' ? schalter('f.pin_weg', f.pin_weg, 'PIN entfernen') : ''}` };
  },
  ha(m) { const f = m.f; return { titel: 'Mit Home Assistant verbinden', fuss: (S.ha ? btn('ha-weg', ic('trash', 18), 'rand2 gross', 'aria-label="Verbindung trennen"') : '') + btn('ha-speichern', 'Verbinden', 'rot gross breit'), html: `
${feld('Adresse von Home Assistant', `<input data-f="f.url" data-auto value="${esc(f.url)}" inputmode="url" autocapitalize="off" autocomplete="off" placeholder="http://192.168.2.10:8123" aria-label="Adresse">`)}
${feld('Zugangsschlüssel', `<input data-f="f.token" type="password" value="${esc(f.token)}" autocomplete="off" placeholder="${S.ha ? 'Leer lassen, wenn er bleiben soll' : 'Langer Text, der mit ey beginnt'}" aria-label="Zugangsschlüssel">`)}
<ol class="neu"><li>In Home Assistant unten links auf deinen Namen tippen, dann oben auf „Sicherheit“.</li><li>Ganz unten bei „Langlebige Zugangstoken“ auf „Token erstellen“, Name „Tikko“.</li><li>Den langen Text kopieren und hier einfügen.</li></ol><p class="text">Nimm dafür ein Konto mit Administratorrechten, sonst funktionieren die Knöpfe in den Nachrichten nicht. Der Schlüssel bleibt auf deinem Tikko-Server und steckt in keiner heruntergeladenen Sicherung.</p>${m.fehler ? `<p class="warn" role="alert">${esc(m.fehler)}</p>` : ''}` }; },
  urlaub(m) { const f = m.f; return { titel: 'Urlaub', fuss: btn('urlaub-speichern', 'Speichern', 'rot gross breit'), html: feld('Wann seid ihr weg?', `<div class="oft"><input type="date" data-f="f.von" value="${esc(f.von)}" aria-label="Erster Tag"><span>bis</span><input type="date" data-f="f.bis" min="${S.heute}" value="${esc(f.bis)}" aria-label="Letzter Tag"></div>`, 'Fristen in dieser Zeit rutschen auf den Tag nach eurer Rückkehr.') + schalter('f.packliste', f.packliste, 'Drei Tage vorher das Ticket „Haus urlaubsfertig machen“ anlegen') }; },
  wticket(m) {
    const t = ticket(m.id); if (!t) return null;
    const p = person(t.wer), st = t.status, darf = st === 'pruefen' ? leute().filter(x => x.id !== t.wer && (x.rolle === 'eltern' || x.id === t.von && p?.rolle === 'eltern')) : st === 'neu' ? leute().filter(x => !(t.nur_gross && x.rolle === 'kind')) : [];
    const frag = { neu: 'Wer nimmt das?', pruefen: 'Passt es so? Wer gibt es frei?' }[st];
    const f = st === 'angenommen' ? btn('wtun', 'Schon fertig', 'rand2 gross', `data-tun="fertig" data-als="${t.wer}"`) + btn('wtun', 'Ich fang an', 'rot gross', `data-tun="start" data-als="${t.wer}"`) : st === 'arbeit' ? btn('wtun', 'Fertig!', 'rot gross', `data-tun="fertig" data-als="${t.wer}"`) : '';
    return { titel: t.titel, fuss: f, html: `<div class="wtk">${em(t.bild, 96)}<div>${p ? `<p>${av(p, 40)} <b>${esc(p.name)}</b></p>` : ''}<p class="${heiss(t) ? 'heiss' : ''}">${t.eilig === 2 ? ic('flame!', 18) : ic('calendar', 18)} ${t.bis || t.eilig === 2 ? esc(frist(t)) : EILIG[t.eilig]}</p>${t.raum ? `<p>${ic('map-pin', 18)} ${esc(t.raum)}</p>` : ''}</div></div>${t.text ? `<p class="text umbruch">${esc(t.text)}</p>` : ''}
${t.schritte.map(s => `<div class="stp"><button type="button" class="hak ${s.ok ? 'on' : ''}" data-a="wtun" data-tun="schritt" data-als="${t.wer || ''}" data-v="${s.id}" data-ok="${s.ok ? '' : 1}" ${t.wer && st !== 'fertig' ? '' : 'disabled'}><i>${s.ok ? ic('check', 15, 3.4) : ''}</i><span>${esc(s.text)}</span></button></div>`).join('')}
${st === 'pruefen' ? bonusBox(m, t, p) : ''}${frag ? `<h3>${frag}</h3><div class="gesichter">${darf.map(x => `<button type="button" data-a="wwer" data-id="${x.id}">${av(x, 76)}<b>${esc(x.name)}</b></button>`).join('')}</div>` : ''}` };
  },
  wpin(m) { const p = person(m.als); return { titel: `PIN von ${p.name}`, html: `<div class="pinbox">${av(p, 76)}<div class="pinp">${Array.from({ length: Math.max(4, m.pin.length) }, (_, i) => `<i class="${i < m.pin.length ? 'on' : ''}"></i>`).join('')}</div><p class="fehler" role="alert">${esc(m.fehler || '')}</p><div class="tasten">${['1', '2', '3', '4', '5', '6', '7', '8', '9', 'weg', '0', 'ok'].map(x => `<button type="button" data-a="wtaste" data-v="${x}" class="${x === 'ok' ? 'ok' : ''}" aria-label="${x === 'weg' ? 'Löschen' : x === 'ok' ? 'Bestätigen' : x}">${x === 'weg' ? ic('chevron-left', 24) : x === 'ok' ? ic('check', 24, 3) : x}</button>`).join('')}</div></div>` }; },
  wneu(m) { const f = m.f; return { titel: 'Neues Ticket', fuss: btn('wneu-senden', 'Ticket abschicken', 'rot gross breit'), html: `
${feld('Wer bist du?', `<div class="werw">${leute().map(p => `<button type="button" class="${m.f.als === p.id ? 'on' : ''}" data-a="setz" data-k="als" data-v="${p.id}">${av(p, 46)}<span>${esc(p.name)}</span></button>`).join('')}</div>`)}
${feld('Was ist los?', `<div class="tiles sechs">${KAT.map(([v, n, b]) => `<button type="button" class="${f.kat === v ? 'on' : ''}" data-a="setz" data-k="kat" data-v="${v}">${em(b, 38)}${n}</button>`).join('')}</div>`)}
${feld('Was genau?', `<div class="titelz">${bildWahl(f.bild)}<input data-f="f.titel" value="${esc(f.titel)}" maxlength="120" placeholder="Zum Beispiel: Wasserhahn tropft" aria-label="Titel"></div>`)}
${feld('Wie eilig?', `<div class="seg">${EILIG.map((n, i) => `<button type="button" class="${f.eilig === i ? 'on' : ''} ${i === 2 ? 'brennt' : ''}" data-a="setz" data-k="eilig" data-v="${i}">${i === 2 ? ic('flame!', 15) : ''} ${n}</button>`).join('')}</div>`)}
${feld('Wo?', `<div class="chips wahlc">${S.raeume.map(r => `<button type="button" class="${f.raum === r ? 'on' : ''}" data-a="setz" data-k="raum" data-v="${f.raum === r ? '' : esc(r)}">${esc(r)}</button>`).join('')}</div>`)}` }; },
  wende() { return { titel: 'Wandtablet beenden', html: `<p class="text">Wer sich anmeldet, beendet die Familienansicht auf diesem Gerät.</p><div class="gesichter">${leute().filter(p => p.rolle === 'eltern').map(p => `<button type="button" data-a="wende-wer" data-id="${p.id}">${av(p, 76)}<b>${esc(p.name)}</b></button>`).join('')}</div>` }; },
  bitte(m) {
    const t = ticket(m.id), f = m.f; if (!t) return null;
    const andere = leute().filter(p => p.id !== S.ich && !(t.nur_gross && p.rolle === 'kind')), an = person(f.an);
    const seine = S.tickets.filter(x => x.wer === f.an && ['angenommen', 'arbeit'].includes(x.status) && x.id !== t.id && !(x.nur_gross && !gross()) && !S.bitten.some(b => b.ticket === x.id || b.gegen === x.id));
    return { titel: 'Tauschen oder helfen', fuss: btn('bitte-senden', 'Fragen', 'rot gross breit'), html: `<div class="wtk">${em(t.bild, 56)}<div><b>${esc(t.titel)}</b></div></div>
${feld('Was brauchst du?', wahl('art', [['helfen', 'Hilf mir'], ['uebernehmen', 'Übernimm du'], ['tausch', 'Tauschen']], f.art), { helfen: 'Ihr macht es zusammen. Wer hilft, bekommt die Hälfte der Knochen.', uebernehmen: 'Das Ticket gehört danach der anderen Person.', tausch: 'Ihr tauscht je ein Ticket.' }[f.art])}
${feld('Wen fragst du?', `<div class="werw">${andere.map(p => `<button type="button" class="${f.an === p.id ? 'on' : ''}" data-a="setz" data-k="an" data-v="${p.id}">${av(p, 46)}<span>${esc(p.name)}</span></button>`).join('')}</div>`)}
${f.art === 'tausch' && an ? feld(`Gegen welches Ticket von ${esc(an.name)}?`, seine.length ? seine.map(x => `<button type="button" class="li ${f.gegen === x.id ? 'on' : ''}" style="--c:${esc(an.farbe)}" data-a="setz" data-k="gegen" data-v="${x.id}">${em(x.bild, 34)}<span class="lit"><b>${esc(x.titel)}</b><small>${esc(frist(x))}</small></span></button>`).join('') : `<p class="leer">${esc(an.name)} hat gerade nichts zum Tauschen.</p>`) : ''}
${feld('Noch etwas dazu?', `<input data-f="f.text" value="${esc(f.text)}" maxlength="200" placeholder="Zum Beispiel: Ich schaffe es vor dem Training nicht" aria-label="Nachricht dazu">`)}` };
  },
  hakey(m) {
    const yaml = `rest_command:\n  tikko_ticket:\n    url: "${location.origin}/api/ha-ticket"\n    method: POST\n    content_type: "application/json"\n    headers:\n      Authorization: "Bearer ${m.key}"\n    payload: >-\n      {{ {"tun": tun | default("neu"), "titel": titel | default(""), "quelle": quelle | default(""), "wer": wer | default(""), "kat": kat | default("anderes"), "eilig": eilig | default(0)} | tojson }}\n\nautomation:\n  - alias: Waschmaschine fertig\n    triggers:\n      - trigger: state\n        entity_id: sensor.waschmaschine\n        to: "idle"\n    actions:\n      - action: rest_command.tikko_ticket\n        data:\n          titel: "Wäsche aufhängen"\n          quelle: "waschmaschine"\n          wer: "Lena"\n`;
    return { titel: 'Schlüssel für Home Assistant', fuss: btn('zu', 'Fertig, ich habe ihn kopiert', 'rot gross breit'), html: `<p class="warn">Der Schlüssel wird nur jetzt angezeigt. Kopiere ihn, bevor du das Fenster schließt.</p>${feld('Schlüssel', `<input readonly data-sel value="${esc(m.key)}" aria-label="Schlüssel">`)}<h3>So sieht es in Home Assistant aus</h3><p class="text">Das kommt in die Datei configuration.yaml, danach startet ihr Home Assistant neu. Der Schlüssel steckt schon drin. Die Automation ist nur ein Beispiel.</p><textarea class="code" readonly rows="15" data-sel aria-label="Beispiel für Home Assistant">${esc(yaml)}</textarea><p class="text" style="margin-top:12px">Mit <b>quelle</b> merkt sich Tikko, woher ein Ticket kommt: Solange es offen ist, kommt kein zweites dazu. Schickt Home Assistant <b>tun: weg</b> mit derselben Quelle, verschwindet ein noch nicht angefangenes Ticket wieder.</p>` };
  },
  weinkauf(m) {
    const l = S.einkauf.liste, f = m.f;
    return { titel: 'Einkaufsliste', html: feld('Wer bist du?', `<div class="werw">${leute().map(p => `<button type="button" class="${f.als === p.id ? 'on' : ''}" data-a="setz" data-k="als" data-v="${p.id}">${av(p, 46)}<span>${esc(p.name)}</span></button>`).join('')}</div>`)
      + `<form class="zeilef" data-form="wek"><input data-f="m.ekt" value="${esc(m.ekt)}" maxlength="60" placeholder="Was fehlt?" aria-label="Neuer Artikel" autocomplete="off"><button class="btn rot" aria-label="Aufschreiben">${ic('plus', 18, 2.6)}</button></form>`
      + (S.einkauf.oft.length ? `<div class="chips wahlc" style="margin:12px 0">${S.einkauf.oft.slice(0, 6).map(t => `<button type="button" data-a="wek-neu" data-v="${esc(t)}">${ic('plus', 15, 2.6)} ${esc(t)}</button>`).join('')}</div>` : '')
      + `<div style="margin-top:14px">${l.map(x => `<div class="stp"><button type="button" class="hak ${x.ok ? 'on' : ''}" data-a="wek-ok" data-id="${x.id}" data-ok="${x.ok ? '' : 1}" aria-pressed="${!!x.ok}"><i>${x.ok ? ic('check', 15, 3.4) : ''}</i><span>${esc(x.text)}</span></button></div>`).join('') || '<p class="leer">Nichts auf der Liste.</p>'}</div>` };
  },
  belohnung(m) { const f = m.f; return { titel: f.id ? 'Belohnung ändern' : 'Neue Belohnung', fuss: (f.id ? btn('belohnung-weg', ic('trash', 18), 'rand2 gross', 'aria-label="Belohnung löschen"') : '') + btn('belohnung-speichern', 'Speichern', 'rot gross breit'), html: feld('Was gibt es?', `<div class="titelz">${bildWahl(f.bild)}<input data-f="f.titel" data-auto value="${esc(f.titel)}" maxlength="60" placeholder="Zum Beispiel: Filmabend aussuchen" aria-label="Name"></div>`) + feld('Wie viele Knochen kostet es?', `<input type="number" data-f="f.preis" min="1" max="999" value="${esc(f.preis)}" aria-label="Preis">`, 'Ein Ticket bringt 1 bis 5 Knochen.') }; },
  ziel(m) { const f = m.f; return { titel: 'Familienziel', fuss: btn('ziel-speichern', 'Speichern', 'rot gross breit'), html: feld('Was macht ihr zusammen?', `<div class="titelz">${bildWahl(f.bild)}<input data-f="f.titel" data-auto value="${esc(f.titel)}" maxlength="60" aria-label="Ziel"></div>`) + feld('Nach wie vielen Tickets?', `<input type="number" data-f="f.anzahl" min="1" max="999" value="${esc(f.anzahl)}" aria-label="Anzahl">`) + schalter('f.neu', f.neu, 'Von vorn zählen') }; },
  nochmal(m) { return { titel: 'Was fehlt noch?', fuss: btn('nochmal-senden', 'Zurückgeben', 'rot gross breit'), html: feld('Kurz und freundlich', `<textarea data-f="m.text" data-auto rows="3" maxlength="500" placeholder="Zum Beispiel: Die Ecke hinter der Tür noch" aria-label="Was fehlt noch">${esc(m.text)}</textarea>`) }; },
  frage(m) { return { titel: m.titel, html: `<p class="text">${esc(m.text)}</p>`, fuss: btn('zu', 'Abbrechen', 'rand2 gross') + btn('ja', m.ja, 'rot gross') }; },
  archiv(m) { return { titel: 'Archiv', html: `<label class="such">${ic('search', 17)}<input type="search" data-f="m.q" data-auto value="${esc(m.q)}" placeholder="Was habt ihr schon geschafft?" aria-label="Archiv durchsuchen"></label>` + (m.liste ? m.liste.map(t => `<button type="button" class="li" style="--c:${esc(person(t.wer)?.farbe || '#8B909B')}" data-a="ticket" data-id="${t.id}">${em(t.bild, 34)}<span class="lit"><b>${esc(t.titel)}</b><small>${new Date(t.fertig * 1000).toLocaleDateString('de-DE')}${t.raum ? ', ' + esc(t.raum) : ''}</small></span>${av(person(t.wer), 28)}</button>`).join('') || '<p class="leer">Nichts gefunden.</p>' : '<p class="leer">Wird geladen …</p>') }; },
};
const plus = n => { const d = tagObj(S.heute); d.setDate(d.getDate() + n); return iso(d); };
const samstag = () => plus((6 - tagObj(S.heute).getDay() + 7) % 7 || 7);
const frage = (titel, text, ja, dann) => auf('frage', { titel, text, ja, dann });
async function zeigTicket(id) {
  const m = { id, verlauf: null }; const alt = M.at(-1)?.liste?.find(t => t.id === id); if (!ticket(id) && alt) m.alt = { text: '', kat: 'anderes', schritte: [], herzen: {}, status: 'fertig', eilig: 0, ...alt };
  auf('ticket', m); verlaufLaden(oben());
}
async function verlaufLaden(m) { try { m.verlauf = await ruf('/api/verlauf?id=' + m.id); if (M.at(-1) === m) { const f = fokusMerken(); zeichneModal(false); fokusSetzen(f); } } catch { /* Ticket ist weg */ } }
async function archivLaden(m) { const q = m.q; try { const l = await ruf('/api/archiv?q=' + encodeURIComponent(q)); if (q === m.q) { m.liste = l; if (M.at(-1) === m) { const f = fokusMerken(); zeichneModal(false); fokusSetzen(f); } } } catch (e) { toast(e.message, true); } }

/* ---------- Fotos ---------- */
async function verkleinern(datei) {
  const url = URL.createObjectURL(datei);
  try {
    const b = await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('Dieses Bild kann ich nicht lesen.')); i.src = url; });
    const s = Math.min(1, 1600 / Math.max(b.naturalWidth, b.naturalHeight)), c = document.createElement('canvas'); c.width = Math.round(b.naturalWidth * s); c.height = Math.round(b.naturalHeight * s);
    const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(b, 0, 0, c.width, c.height);
    return await new Promise((ok, no) => c.toBlob(r => r ? ok(r) : no(new Error('Das Foto ließ sich nicht umwandeln.')), 'image/jpeg', .85));
  } finally { URL.revokeObjectURL(url); }
}

/* ---------- Feiern ---------- */
const warte = ms => new Promise(r => setTimeout(r, ms));
function funken(n, knochen) { return Array.from({ length: n }, (_, i) => { const a = Math.random() * 6.28, r = 120 + Math.random() * 170; return `<span class="fk ${knochen ? '' : 'fu'}" style="--x:${Math.cos(a) * r | 0}px;--y:${Math.sin(a) * r - 60 | 0}px;--r:${Math.random() * 500 - 250 | 0}deg;animation-delay:${.55 + i * .02}s;${knochen ? '' : `background:${FARBEN[i % 8]}`}">${knochen ? em('1f9b4', 40) : ''}</span>`; }).join(''); }
/* Bonus-Zeile der Feier: bon = { n, text, von }; n = Bonus-Knochen, die in menge schon enthalten sind. */
const bonusZeile = bon => bon?.n ? `<span class="bonz"><b>${mz(bon.n, 'Bonus-Knochen', 'Bonus-Knochen')} dabei</b>${bon.text ? `<i>${bon.von ? esc(bon.von) + ': ' : ''}„${esc(bon.text)}“</i>` : ''}</span>` : '';
async function abreissen(x, p, menge, bon) {
  if (ruhig()) return toast(menge ? `Geschafft! ${mz(menge, 'Knochen', 'Knochen')} für ${p?.name || 'dich'}${bon?.n ? `, davon ${bon.n} Bonus` : ''}.` : 'Geschafft!');
  feiert = true;
  $('#feier').innerHTML = `<div class="fs" data-a="feier-zu"><div class="abr"><div class="abr1">${em(x.bild, 84)}<b>${esc(x.titel)}</b></div><div class="abr2" style="--c:${esc(p?.farbe || '#2CCB93')}">${av(p, 34)}<b>${esc(p?.name || 'Geschafft')}</b></div>${funken(menge ? menge * 2 : 22, !!menge)}</div><div class="abrh">${hund('froh', 190)}<p>${menge ? `${kn('+' + menge, 28)}` : 'Geschafft!'}${bonusZeile(bon)}</p></div></div>`;
  navigator.vibrate?.([30, 120, 50]);
  for (let i = 0; i < 28 && feiert; i++) await warte(100);
  $('#feier').innerHTML = ''; feiert = false;
}
async function neues() {
  if (!S.ich || S.tablet || feiert || !S.neues) return;
  const { knochen, trophaeen } = S.neues; if (!knochen.length && !trophaeen.length) return;
  S.neues = { knochen: [], trophaeen: [] }; const p = ich();
  ruf('/api/gesehen', {}).catch(() => { });
  const l = [];
  for (const k of knochen) {
    if (!k.bonus_fuer) { l.push({ ...k, bonus: 0 }); continue; }
    const m = l.find(x => x.ticket === k.bonus_fuer);
    if (m) { m.bonus = k.menge; m.notiz = k.notiz; m.von = k.von; } else l.push({ ...k, grund: k.grund.replace(/^Bonus: /, ''), menge: 0, bonus: k.menge });
  }
  const bon = l.length === 1 ? { n: l[0].bonus, text: l[0].notiz, von: person(l[0].von)?.name } : { n: l.reduce((a, k) => a + k.bonus, 0) };
  const ges = l.reduce((a, k) => a + k.menge + k.bonus, 0);
  if (l.length === 1) await abreissen({ ...l[0], titel: l[0].grund }, p, ges, bon);
  else if (l.length) await abreissen({ bild: '1f389', titel: `${l.length} Tickets freigegeben` }, p, ges, bon);
  for (const k of trophaeen) {
    const t = p.trophaeen.find(x => x.k === k); if (!t) continue;
    feiert = true;
    $('#feier').innerHTML = `<div class="fs gold" data-a="feier-zu">${em(t.bild, 170)}<h2>Neue Trophäe!</h2><b>${esc(t.titel)}</b><p>${esc(t.text)}. Stark, ${esc(p.name)}!</p><button type="button" class="btn weiss gross" data-a="feier-zu">Ins Regal stellen</button></div>`;
    $('#feier button').focus();
    while (feiert) await warte(100);
    $('#feier').innerHTML = '';
  }
}

/* ---------- Bedienung ---------- */
/* Glas-Optik: kleines Konfetti, aber nur wenn jemand ein Ticket abgibt, nicht bei jedem Tipp. */
function konfetti() {
  if (ruhig()) return; const b = $('#feier'); if (!b) return; const f = ['#FF4654', '#FFD35A', '#46D9B0', '#7AA2FF', '#FF9EC7', '#fff'];
  const e = document.createElement('div'); e.className = 'konf'; e.setAttribute('aria-hidden', 'true');
  e.innerHTML = Array.from({ length: 26 }, (_, i) => `<i style="--x:${((i * 37) % 100) - 50}vw;--r:${(i * 83) % 360}deg;--d:${(.9 + (i % 5) * .12).toFixed(2)}s;background:${f[i % 6]}"></i>`).join('');
  b.append(e); setTimeout(() => e.remove(), 1900);
}
async function ticketTun(id, tun, mehr = {}) {
  const t = ticket(id), p = person(t?.wer);
  const r = await tu('tun', { id, tun, ...mehr }); if (!r) return false;
  const m = M.at(-1); if (m?.typ === 'ticket' && m.id === id) { if (['loeschen'].includes(tun) || r.abgerissen) zu(); else verlaufLaden(m); }
  if (r.abgerissen) { const kind = p?.rolle === 'kind', b = kind ? mehr.bonus || 0 : 0; await abreissen(t, p, kind ? t.knochen + b : 0, { n: b, text: mehr.warum, von: ich()?.name }); neues(); }
  else if (tun === 'nehmen') toast('Gehört dir. Viel Erfolg!');
  else if (tun === 'fertig') { if (OPT.glas) konfetti(); toast(gross() ? `${person(t.von)?.name || 'Jemand'} schaut noch nach.` : 'Super! Jetzt schaut noch jemand nach.'); }
  else if (tun === 'nochmal') toast('Zurückgegeben.');
  return true;
}
const leer = () => ({ titel: '', text: '', bild: '1f4ac', kat: '', raum: '', eilig: 0, wer: null, bis: null, knochen: 1, nur_gross: false, schritte: '' });
const zeilen = s => s.split('\n').map(x => x.trim()).filter(Boolean);
const ganz = v => { const n = Number(v); return Number.isInteger(n) ? n : -1; };
const oben = () => M.at(-1);
const neuZ = () => { const f = fokusMerken(); zeichneModal(false); fokusSetzen(f); };

const AKT = {
  ha: () => auf('ha', { f: { url: S.ha?.url || 'http://homeassistant.local:8123', token: '' } }),
  async 'ha-speichern'() { const m = oben(); if (!await tu('ha', { url: m.f.url.trim(), token: m.f.token.trim(), adresse: location.origin })) return; try { const r = await ruf('/api/ha-dienste', {}); zu(); toast(r.dienste.some(d => d.startsWith('mobile_app_')) ? 'Verbunden! Jetzt jeder Person ein Handy zuordnen.' : 'Verbunden, aber es ist noch kein Handy mit der Home-Assistant-App angemeldet.'); } catch (e) { m.fehler = e.message; m.f.token = ''; neuZ(); } lade(true); },
  'ha-weg': () => frage('Verbindung trennen?', 'Tikko schickt dann keine Nachrichten mehr.', 'Trennen', async () => { if (await tu('ha', { weg: true })) zu(); }),
  async 'ha-test'(d) { try { await ruf('/api/ha-test', { id: +d.id }); toast('Ist unterwegs. Schau aufs Handy.'); } catch (e) { toast(e.message, true); } },
  urlaub: () => auf('urlaub', { f: { von: S.urlaub?.von || plus(7), bis: S.urlaub?.bis || plus(14), packliste: S.urlaub ? S.urlaub.packliste : true } }),
  async 'urlaub-speichern'() { if (await tu('einstellungen', { urlaub: { ...oben().f, packliste: !!oben().f.packliste } })) { zu(); toast('Eingetragen. Schöne Zeit!'); } }, 'urlaub-weg': () => tu('einstellungen', { urlaub: null }),
  tablet: () => frage('Als Wandtablet nutzen?', 'Du wirst auf diesem Gerät abgemeldet. Zurück geht es mit einem Tipp auf das Tikko-Logo und deiner PIN.', 'Umschalten', () => tu('tablet')), 'tablets-weg': () => tu('tablets-weg'),
  wach() { W.schlaf = false; W.zuletzt = Date.now(); zeichne(); }, wende: () => auf('wende'), wticket: d => auf('wticket', { id: +d.id }),
  wneu: () => auf('wneu', { auto: true, f: { als: null, titel: '', bild: '1f4ac', kat: '', raum: '', eilig: 0 } }),
  async 'wneu-senden'() { const f = oben().f; if (!f.als) return toast('Tippe erst auf dein Gesicht.', true); if (!f.kat) return toast('Bitte auswählen, was los ist.', true); if (await tu('tablet-tun', { als: f.als, tun: 'neu', ticket: f })) { zu(); toast('Ticket ist aufgegeben.'); } },
  wtun(d) { const t = ticket(oben().id); wandTun({ id: t.id, als: +d.als, tun: d.tun, ...(d.tun === 'schritt' ? { schritt: +d.v, ok: !!d.ok } : {}) }); },
  wwer(d) { const t = ticket(oben().id), p = person(+d.id); if (t.status === 'neu') return wandTun({ id: t.id, als: p.id, tun: 'nehmen' }); const bd = bonusDaten(), kind = person(t.wer)?.rolle === 'kind', b = kind ? bd.bonus || 0 : 0; if (!p.pin) return wandTun({ id: t.id, als: p.id, tun: 'passt', ...bd }); auf('wpin', { als: p.id, pin: '', dann: async pin => { const r = await ruf('/api/tablet-tun', { id: t.id, als: p.id, tun: 'passt', pin, ...bd }); M = []; await lade(true); zeichneModal(false); if (r.abgerissen) abreissen(t, person(t.wer), kind ? t.knochen + b : 0, { n: b, text: bd.warum, von: p.name }); } }); },
  'wende-wer'(d) { const p = person(+d.id); auf('wpin', { als: p.id, pin: '', dann: async pin => { await ruf('/api/anmelden', { id: p.id, pin }); M = []; await lade(true); } }); },
  async wtaste(d) { const m = oben(); if (d.v !== 'ok') { m.fehler = ''; m.pin = d.v === 'weg' ? m.pin.slice(0, -1) : (m.pin + d.v).slice(0, 8); return neuZ(); } if (beschaeftigt) return; beschaeftigt = true; try { await m.dann(m.pin); } catch (e) { m.pin = ''; m.fehler = e.message; neuZ(); } finally { beschaeftigt = false; } },
  bitte(d) { auf('bitte', { id: +d.id, f: { art: 'helfen', an: null, gegen: null, text: '' } }); },
  async 'bitte-senden'() { const m = oben(), f = m.f; if (!f.an) return toast('Wen möchtest du fragen?', true); if (f.art === 'tausch' && !f.gegen) return toast('Gegen welches Ticket möchtest du tauschen?', true); if (await tu('bitte', { ticket: m.id, art: f.art, an: f.an, gegen: f.art === 'tausch' ? f.gegen : undefined, text: f.text })) { zu(); toast(`Gefragt. ${person(f.an).name} bekommt Bescheid.`); if (oben()?.typ === 'ticket') verlaufLaden(oben()); } },
  async antworten(d) { const b = S.bitten.find(x => x.id === +d.id); if (await tu('antworten', { id: +d.id, ok: !!d.ok })) toast(!d.ok ? 'Okay, abgesagt.' : b?.art === 'helfen' ? 'Danke, dass du hilfst!' : 'Das Ticket gehört jetzt dir.'); },
  async 'bitte-weg'(d) { if (await tu('bitte-weg', { id: +d.id })) { toast('Zurückgezogen.'); if (oben()?.typ === 'ticket') verlaufLaden(oben()); } },
  'ek-ok': d => tu('einkauf', { tun: 'ok', id: +d.id, ok: !!d.ok }), 'ek-weg': d => tu('einkauf', { tun: 'weg', id: +d.id }), 'ek-neu': d => tu('einkauf', { tun: 'neu', text: d.v }), 'ek-aufraeumen': () => tu('einkauf', { tun: 'aufraeumen' }),
  weinkauf: () => auf('weinkauf', { f: { als: null }, ekt: '' }),
  'wek-ok'(d) { const als = oben().f.als; if (!als) return toast('Tippe erst auf dein Gesicht.', true); tu('tablet-tun', { als, tun: 'einkauf_ok', id: +d.id, ok: !!d.ok }); },
  'wek-neu'(d) { const als = oben().f.als; if (!als) return toast('Tippe erst auf dein Gesicht.', true); tu('tablet-tun', { als, tun: 'einkauf_neu', text: d.v }); },
  'th-ok': d => tu('rat', { tun: 'ok', id: +d.id, ok: !!d.ok }), 'th-weg': d => tu('rat', { tun: 'weg', id: +d.id }),
  'rat-ende': () => frage('Familienrat abschließen?', 'Besprochene Themen wandern ins Protokoll, offene bleiben für nächste Woche.', 'Abschließen', async () => { if (await tu('rat', { tun: 'beenden', notiz: A.rn })) { A.rn = ''; toast('Bis nächste Woche!'); } }),
  async hakey() { const neu = async () => { const r = await tu('ha-schluessel', {}); if (r?.schluessel) auf('hakey', { key: r.schluessel }); }; if (S.hakey) frage('Neuen Schlüssel erzeugen?', 'Der alte Schlüssel funktioniert dann nicht mehr. In Home Assistant muss er ausgetauscht werden.', 'Neu erzeugen', neu); else neu(); },
  'hakey-weg': () => frage('Zugang sperren?', 'Home Assistant kann dann keine Tickets mehr anlegen, und das Wandtablet von Strom & Wärme zeigt kein Tikko mehr.', 'Sperren', () => tu('ha-schluessel', { weg: true })),
  'neu-laden': () => lade(true), seite(d) { A.seite = d.s; A.trophaee = null; zeichne(); scrollTo(0, 0); }, filter(d) { A.person = d.v === 'alle' ? null : +d.v; zeichne(); }, regal(d) { A.trophaee = +d.v; zeichne(); },
  neu: () => auf('form', { f: leer(), auto: true }), ticket: d => zeigTicket(+d.id), zu, schleier(d, e, ziel) { if (e.target === ziel && !['form', 'wdh', 'person', 'belohnung', 'ha', 'wneu', 'bitte', 'hakey', 'weinkauf'].includes(oben().typ)) zu(); },
  tun: d => ticketTun(+d.id, d.tun, d.tun === 'passt' ? bonusDaten() : {}), bonus(d) { const m = oben(); m.bonus = +d.v === m.bonus ? 0 : +d.v; neuZ(); }, ja: async () => { const f = oben().dann; zu(); await f(); },
  bearbeiten(d) { const t = ticket(+d.id); auf('form', { f: { id: t.id, titel: t.titel, text: t.text, bild: t.bild, kat: t.kat, raum: t.raum, eilig: t.eilig, wer: t.wer, bis: t.bis, knochen: t.knochen, nur_gross: !!t.nur_gross } }); },
  loeschen: d => frage('Ticket löschen?', 'Das Ticket verschwindet samt Schritten, Kommentaren und Foto. Das lässt sich nicht rückgängig machen.', 'Löschen', () => ticketTun(+d.id, 'loeschen')),
  nochmal: d => auf('nochmal', { id: +d.id, text: '' }), async 'nochmal-senden'() { const m = oben(); if (await ticketTun(m.id, 'nochmal', { text: m.text })) { zu(); if (oben()?.typ === 'ticket') verlaufLaden(oben()); } },
  schritt: d => ticketTun(+d.id, 'schritt', { schritt: +d.v, ok: !!d.ok }), 'schritt-weg': d => ticketTun(+d.id, 'schritt_weg', { schritt: +d.v }),
  herz: d => ticketTun(+d.id, 'herzen', { herzen: ticket(+d.id)?.herzen[S.ich] === +d.v ? 0 : +d.v }),
  setz(d) { const m = oben(), k = d.k; let v = d.v; if (['eilig', 'knochen'].includes(k)) v = +v; if (k === 'wer') v = v ? +v : null; if (['als', 'an', 'gegen'].includes(k)) v = +v; if (k === 'an' || (k === 'art' && v !== 'tausch')) m.f.gegen = null; if (k === 'bis') v = v || null; m.f[k] = v; if (k === 'kat' && m.auto) m.f.bild = rate(m.f.titel, v); neuZ(); },
  'mehr-felder'() { oben().mehr = true; neuZ(); }, bildwahl() { auf('bild', { von: oben().f, bk: 'alle', bq: '' }); }, bild(d) { const b = d.v; zuletzt(b); M.pop(); oben().f.bild = b; oben().auto = false; zeichneModal(false); },
  async speichern() {
    const m = oben(), f = m.f, d = { ...f, nur_gross: !!f.nur_gross }; if (f.schritte !== undefined) d.schritte = zeilen(f.schritte); if (!f.kat) return toast('Bitte auswählen, was los ist.', true); if (!f.titel.trim()) { toast('Wie heißt das Ticket?', true); return $('[data-f="f.titel"]').focus(); }
    const r = await tu('ticket', d); if (!r) return;
    if (m.foto) try { await ruf('/api/foto?id=' + r.id, m.foto, true); lade(true); } catch (e) { toast('Das Ticket ist da, aber das Foto nicht: ' + e.message, true); }
    const i = M.indexOf(m); if (i >= 0) M.splice(i, 1); zeichneModal(false); toast(f.id ? 'Gespeichert.' : 'Ticket ist aufgegeben.'); if (f.id && oben()?.typ === 'ticket') verlaufLaden(oben());
  },
  wdh(d) { const w = S.wdh.find(x => x.id === +d.id); auf('wdh', { auto: !w, f: w ? { ...w, nur_gross: !!w.nur_gross, schritte: w.schritte.join('\n'), leute: [...w.leute] } : { titel: '', bild: '1f4ac', kat: 'anderes', raum: '', knochen: 1, nur_gross: false, alle: 1, einheit: 'woche', naechst: S.heute, leute: [], schritte: '' } }); },
  'wdh-wer'(d) { const f = oben().f, i = f.leute.indexOf(+d.v); i >= 0 ? f.leute.splice(i, 1) : f.leute.push(+d.v); neuZ(); },
  async 'wdh-speichern'() { const f = oben().f; if (await tu('wdh', { id: f.id, titel: f.titel, bild: f.bild, kat: f.kat, raum: f.raum, knochen: f.knochen, nur_gross: !!f.nur_gross, alle: ganz(f.alle), einheit: f.einheit, naechst: f.naechst, leute: f.leute, schritte: zeilen(f.schritte) })) { zu(); toast('Gespeichert.'); } },
  'wdh-weg'() { const id = oben().f.id; frage('Wiederholung löschen?', 'Tikko legt dieses Ticket nicht mehr an. Bereits angelegte Tickets bleiben.', 'Löschen', async () => { if (await tu('wdh-weg', { id })) zu(); }); },
  person(d) { const p = person(+d.id); auf('person', { f: p ? { id: p.id, name: p.name, rolle: p.rolle, bild: p.bild, farbe: p.farbe, ...(gross() ? { dienst: p.dienst, ruhe_von: p.ruhe_von, ruhe_bis: p.ruhe_bis } : {}) } : { name: '', rolle: 'kind', bild: '1f467', farbe: FARBEN[leute().length % 8] } }); if (p && gross() && S.ha) { const m = oben(); ruf('/api/ha-dienste', {}).then(r => { m.dienste = r.dienste; }, e => { m.dfehler = e.message; }).then(() => { if (oben() === m) neuZ(); }); } },
  async 'person-speichern'() { const f = { ...oben().f }; if (!f.pin) delete f.pin; if (await tu('person', f)) { zu(); toast('Gespeichert.'); } },
  'person-weg'() { const f = oben().f; frage(`${f.name} entfernen?`, 'Offene Tickets werden wieder frei. Erledigte Tickets bleiben im Archiv.', 'Entfernen', async () => { if (await tu('person-weg', { id: f.id })) zu(); }); },
  thema: d => tu('person', { id: S.ich, thema: d.v }),
  optik(d) { merke.setz('optik', d.v); optikLesen(); schneeArt = null; zeichne(); }, bg(d) { merke.setz('bg', d.v); optikLesen(); zeichne(); }, spar(d) { merke.setz('spar', d.v); optikLesen(); zeichne(); },
  bkat(d) { oben().bk = d.v; oben().bq = ''; neuZ(); },
  belohnung(d) { const b = S.belohnungen.find(x => x.id === +d.id); auf('belohnung', { f: b ? { ...b } : { titel: '', bild: '1f389', preis: 10 } }); },
  async 'belohnung-speichern'() { const f = oben().f; if (await tu('belohnung', { ...f, preis: ganz(f.preis) })) { zu(); toast('Gespeichert.'); } }, 'belohnung-weg': async () => { if (await tu('belohnung-weg', { id: oben().f.id })) zu(); },
  einloesen(d) { const b = S.belohnungen.find(x => x.id === +d.id); frage(`${b.titel}?`, `Das kostet ${b.preis} Knochen. Mama oder Papa bestätigen es noch.`, 'Ja, einlösen', async () => { if (await tu('einloesen', { id: b.id })) toast('Gewünscht! Jetzt muss es noch jemand bestätigen.'); }); },
  async entscheiden(d) { if (await tu('entscheiden', { id: +d.id, ok: !!d.ok })) toast(d.ok ? 'Erlaubt.' : 'Okay. Die Knochen bleiben auf dem Konto.'); },
  ziel: () => auf('ziel', { f: { titel: S.ziel.titel, bild: S.ziel.bild, anzahl: S.ziel.anzahl, neu: S.ziel.n >= S.ziel.anzahl } }), async 'ziel-speichern'() { const f = oben().f; if (await tu('einstellungen', { ziel: { ...f, anzahl: ganz(f.anzahl) } })) { zu(); toast('Gespeichert.'); } },
  update: d => tu('update', { tun: d.v }),
  'raum-weg': d => tu('einstellungen', { raeume: S.raeume.filter(r => r !== d.v) }), archiv() { const m = { q: '' }; auf('archiv', m); archivLaden(oben()); },
  'abmelden-frage': () => frage('Person wechseln?', `${ich().name} wird auf diesem Gerät abgemeldet.`, 'Abmelden', () => tu('abmelden')),
  wer(d) { const p = S.personen.find(x => x.id === +d.id); L = { wer: p.id, pin: '', fehler: '' }; if (p.pin) { zeichne(); if (matchMedia('(pointer:fine)').matches) $('.pinf').focus(); } else anmelden(); },
  'wer-zurueck'() { L = { wer: null, pin: '', fehler: '' }; zeichne(); }, taste(d) { L.fehler = ''; if (d.v === 'ok') return anmelden(); L.pin = d.v === 'weg' ? L.pin.slice(0, -1) : (L.pin + d.v).slice(0, 8); zeichne(); },
  'e-bild'(d) { const p = E.leute[d.i]; p.bild = GESICHTER[(GESICHTER.indexOf(p.bild) + 1) % GESICHTER.length]; zeichne(); }, 'e-rolle'(d) { E.leute[d.i].rolle = d.v; zeichne(); }, 'e-weg'(d) { E.leute.splice(d.i, 1); zeichne(); },
  'e-neu'() { E.leute.push({ name: '', rolle: 'kind', bild: GESICHTER[(E.leute.length) % GESICHTER.length], farbe: FARBEN[E.leute.length % 8], pin: '' }); zeichne(); }, 'feier-zu'() { feiert = false; },
};
document.addEventListener('focusin', e => { if (e.target.dataset?.sel !== undefined) e.target.select(); });
document.addEventListener('click', e => { const z = e.target.closest('[data-a]'); if (!z || z.disabled) return; AKT[z.dataset.a]?.(z.dataset, e, z); });

let suchUhr;
document.addEventListener('input', e => {
  const k = e.target.dataset.f; if (!k) return; const v = e.target.type === 'checkbox' ? e.target.checked : e.target.value, m = oben();
  if (k === 'u.auto') { tu('update', { tun: v ? 'auto-an' : 'auto-aus' }); return; }
  if (k === 'o.ruhe') { merke.setz('ruhe', v ? '1' : '0'); optikLesen(); schneeArt = null; zeichne(); return; }
  if (k === 'm.bq') { m.bq = v; const l = $('.bildliste'); if (l) l.innerHTML = bildListe(m); document.querySelectorAll('.bkat .on').forEach(x => x.classList.toggle('on', !v)); return; }
  if (['ek', 'th', 'rn'].includes(k)) { A[k] = v; return; }
  if (k === 'suche') { A.suche = v; zeichne(); } else if (k === 'pin') { L.pin = v.replace(/\D/g, ''); L.fehler = ''; zeichne(); }
  else if (k.startsWith('e.')) { const [, i, n] = k.split('.'); if (i === 'beispiele') E.beispiele = v; else E.leute[i][n] = v; }
  else if (k === 'm.q') { m.q = v; clearTimeout(suchUhr); suchUhr = setTimeout(() => archivLaden(m), 200); } else if (k.startsWith('m.')) m[k.slice(2)] = v;
  else if (k.startsWith('f.')) { const n = k.slice(2); m.f[n] = n === 'bis' ? v || null : v; if (n === 'titel' && m.auto) { const b = rate(v, m.f.kat); if (b !== m.f.bild) { m.f.bild = b; $('.titelz .kachel img').src = bildpfad(b); } } if (n === 'nur_gross') { if (m.f.nur_gross) { if (person(m.f.wer)?.rolle === 'kind') m.f.wer = null; if (m.f.leute) m.f.leute = m.f.leute.filter(p => person(p).rolle === 'eltern'); } neuZ(); } }
});
document.addEventListener('change', async e => {
  if (e.target.dataset.f?.startsWith('r.')) { const von = $('[data-f="r.von"]').value, bis = $('[data-f="r.bis"]').value; if (von && bis) tu('einstellungen', { ruhebild: { von, bis } }); return; }
  if (e.target.dataset.f?.startsWith('rat.')) { const zeit = $('[data-f="rat.zeit"]').value; if (zeit) tu('einstellungen', { rat: { an: $('[data-f="rat.an"]').checked, tag: +$('[data-f="rat.tag"]').value, zeit } }); return; }
  if (e.target.dataset.f === 's.an') { tu('einstellungen', { saison: e.target.checked }); return; }
  const z = e.target.dataset.foto; if (!z || !e.target.files[0]) return;
  try { const b = await verkleinern(e.target.files[0]); if (z === 'neu') { oben().foto = b; neuZ(); } else { await ruf('/api/foto?id=' + z, b, true); await lade(true); if (oben()?.typ === 'ticket') verlaufLaden(oben()); toast('Foto ist dabei.'); } } catch (f) { toast(f.message, true); }
});
document.addEventListener('submit', async e => {
  e.preventDefault(); const f = e.target.dataset, m = oben();
  if (f.form === 'pin') anmelden();
  if (f.form === 'einkauf') { const t = A.ek.trim(); if (t) { A.ek = ''; if (!await tu('einkauf', { tun: 'neu', text: t })) A.ek = t; zeichne(); $('[data-f="ek"]')?.focus(); } }
  if (f.form === 'thema') { const t = A.th.trim(); if (t) { A.th = ''; if (!await tu('rat', { tun: 'thema', text: t })) A.th = t; zeichne(); $('[data-f="th"]')?.focus(); } }
  if (f.form === 'wek') { const t = (m.ekt || '').trim(); if (!t) return; if (!m.f.als) return toast('Tippe erst auf dein Gesicht.', true); m.ekt = ''; if (!await tu('tablet-tun', { als: m.f.als, tun: 'einkauf_neu', text: t })) m.ekt = t; neuZ(); $('[data-f="m.ekt"]')?.focus(); }
  if (f.form === 'raum') { const i = e.target.querySelector('input'), v = i.value.trim(); if (v && await tu('einstellungen', { raeume: [...S.raeume, v] })) $('[data-f="raum"]')?.focus(); }
  if (f.form === 'schritt' && m.schritt?.trim()) { const t = m.schritt; m.schritt = ''; if (!await ticketTun(+f.id, 'schritt_neu', { text: t })) m.schritt = t; neuZ(); $('[data-f="m.schritt"]')?.focus(); }
  if (f.form === 'kommentar' && m.kommentar?.trim()) { const t = m.kommentar; m.kommentar = ''; if (!await ticketTun(+f.id, 'kommentar', { text: t })) m.kommentar = t; neuZ(); }
  if (f.form === 'einrichten') { if (beschaeftigt) return; beschaeftigt = true; try { await ruf('/api/einrichten', E); await lade(true); } catch (x) { E.fehler = x.message; zeichne(); } finally { beschaeftigt = false; } }
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') { if (feiert) feiert = false; else if (M.length) zu(); }
  if (e.key === 'Enter' && e.target.matches?.('[data-f="f.titel"]')) { e.preventDefault(); const k = { form: 'speichern', wdh: 'wdh-speichern', belohnung: 'belohnung-speichern', ziel: 'ziel-speichern' }[oben()?.typ]; if (k) AKT[k](); }
  if (e.key === 'Tab' && M.length) { const l = [...$('#modal').querySelectorAll('button:not([disabled]),input:not([hidden]),textarea,a[href]')].filter(x => x.offsetParent); if (!l.length) return; if (e.shiftKey && document.activeElement === l[0]) { e.preventDefault(); l.at(-1).focus(); } else if (!e.shiftKey && document.activeElement === l.at(-1)) { e.preventDefault(); l[0].focus(); } }
});

/* Ziehen auf dem Board */
let zieh = null;
document.addEventListener('dragstart', e => { const k = e.target.closest?.('.zieh'); if (!k) return; zieh = +k.dataset.id; e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', k.dataset.id); requestAnimationFrame(() => k.classList.add('weg2')); });
document.addEventListener('dragend', () => { zieh = null; document.querySelectorAll('.weg2,.drueber').forEach(x => x.classList.remove('weg2', 'drueber')); });
document.addEventListener('dragover', e => { const s = e.target.closest?.('[data-spalte]'); if (!zieh || !s) return; e.preventDefault(); document.querySelectorAll('.drueber').forEach(x => x !== s && x.classList.remove('drueber')); s.classList.add('drueber'); });
document.addEventListener('drop', async e => {
  const s = e.target.closest?.('[data-spalte]'); if (!zieh || !s) return; e.preventDefault();
  const id = zieh, t = ticket(id), ziel = s.dataset.spalte; zieh = null; if (!t || t.status === ziel) return zeichne();
  const weg = { 'neu>angenommen': ['nehmen'], 'neu>arbeit': ['nehmen', 'start'], 'angenommen>neu': ['abgeben'], 'arbeit>neu': ['abgeben'], 'angenommen>arbeit': ['start'], 'arbeit>angenommen': ['warten'], 'angenommen>pruefen': ['fertig'], 'arbeit>pruefen': ['fertig'], 'angenommen>fertig': ['fertig'], 'arbeit>fertig': ['fertig'], 'pruefen>fertig': ['passt'], 'pruefen>arbeit': [t.wer === S.ich ? 'start' : 'nochmal'], 'fertig>angenommen': ['oeffnen'] }[t.status + '>' + ziel];
  if (!weg) { toast('Dahin lässt sich das Ticket nicht ziehen.', true); return zeichne(); }
  for (const w of weg) if (!await ticketTun(id, w)) break;
});

/* ---------- Los ---------- */
lade(true);
setInterval(() => { if (!document.hidden && !beschaeftigt && S && !S.einrichten && !(S.anmelden && L.wer) && !zieh && !feiert) lade(false); }, 4000);
document.addEventListener('visibilitychange', () => { if (!document.hidden) lade(false); });
