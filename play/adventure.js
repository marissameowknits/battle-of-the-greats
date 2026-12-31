// the adventure: a torn book, a map for every chapter, and pages to travel through
const CH = [
  {name: 'Sand and marble', land: 'sand', m: 'map0', at: [[150, 540], [350, 420], [545, 560], [740, 440], [930, 560], [1120, 390]], nodes: [{who: 'cleo', name: 'CLEOPATRA'}, {who: 'rames', name: 'RAMESSES'}, {walk: 1}, {who: 'spart', name: 'SPARTACUS'}, {who: 'caesar', name: 'CAESAR'}, {who: 'nero', name: 'NERO', boss: 1}],
    say: 'The Narrator tore this page first. Egypt and Rome are full of holes where people used to be.'},
  {name: 'Snow and sails', land: 'snow', m: 'map1', at: [[160, 530], [390, 410], [615, 550], [850, 430], [1100, 470]], nodes: [{who: 'joan', name: ['JO', 'AN', 'OF', 'ARC']}, {who: 'tomoe', name: ['TO', 'MOE', 'GO', 'ZEN']}, {walk: 1}, {who: 'musa', name: ['MAN', 'SA', 'MU', 'SA']}, {who: 'beard2', name: 'BLACKBEARD', boss: 1}],
    say: 'Kings, soldiers and one pirate. He wrote a war over all of them so nobody would ask who was missing.'},
  {name: 'Iron and thunder', land: 'storm', m: 'map3', at: [[170, 540], [390, 400], [620, 545], [850, 420], [1110, 500]], nodes: [{who: 'sunt', name: ['SU', 'N', 'TZ', 'U']}, {who: 'alex', name: 'ALEXANDER'}, {ride: 1}, {who: 'boud', name: 'BOUDICA'}, {who: 'wuze', name: ['WU', 'ZE', 'TI', 'AN'], boss: 1}],
    say: 'Generals, a rebel queen and an emperor. He keeps a storm over this page, because every one of them fought back.'},
  {name: 'Paint and lightning', land: 'city', m: 'map4', at: [[170, 420], [400, 545], [630, 420], [860, 550], [1100, 420]], nodes: [{who: 'shak', name: 'SHAKESPEARE'}, {who: 'curi', name: ['MA', 'RIE', 'CU', 'RIE']}, {walk: 1}, {who: 'frid', name: ['FRI', 'DA', 'KAH', 'LO']}, {who: 'tesl', name: ['NI', 'KO', 'LA', 'TESLA'], boss: 1}],
    say: 'People who made things he could not have made up. He crossed them out first and studied them later.'},
  {name: 'The last pages', land: 'night', m: 'map2', at: [[190, 520], [470, 410], [770, 520], [1080, 400]], nodes: [{who: 'leo', name: 'LEONARDO'}, {who: 'neil', name: 'ARMSTRONG'}, {walk: 1}, {who: 'curac', name: ['NO', 'ONE', 'ASK', 'ED'], boss: 1}],
    say: 'His own shelves. Every book here has a name scratched out, and his chair is at the end.'}
];
const nodeOf = a => CH[a.c].nodes[a.i], step_ = a => { let n = 0; for (let c = 0; c <= a.c && c < CH.length; c++) CH[c].nodes.forEach((q, i) => { if (q.who && (c < a.c || i < a.i)) n++; }); return n; };
const face_ = (w, z = 54) => { const q = ATLAS.ui['f_' + w], k = z / q[2]; return `background:url(ui_0.webp?v=${V}) ${-q[0] * k}px ${-q[1] * k}px/${2048 * k}px auto;width:${z}px;height:${z}px`; };
const cutUp = (t, n = 4) => { const a = []; let i = 0; for (let k = 0; k < n; k++) { let l = Math.round(t.length * (k + 1) / n) - i; a.push(t.slice(i, i + l)); i += l; } return a; };

// ---------- the map ----------
let map = null, ride = null;
async function showMap(news = '') {
  mode = 'load'; lv = null; ride = null; const c = adv.c, nd = nodeOf(adv), pic = CH[c].m; $('#menu').hidden = $('#road').hidden = true; $('#load').hidden = false; $('#load h1').textContent = `Chapter ${c + 1}`; $('#lt').textContent = CH[c].name; $('#top').style.visibility = 'hidden';
  only(['fx', 'ui', 'ink', 'march_harr', 'march_' + adv.who, pic]);
  try { await need([...sheets('fx'), ...sheets('ui'), ...sheets('march_harr'), ...sheets('march_' + adv.who), ...sheets('ink'), [pic, pic + '.jpg']]); } catch (e) { $('#lt').textContent = `A drawing did not load (${e.message}). Check your connection, then tap here.`; $('#load').onclick = () => { $('#load').onclick = null; showMap(news); }; return; }
  $('#load').hidden = true; $('#top').style.visibility = ''; $('#pad').style.display = 'none'; $('#pause').hidden = $('#leave').hidden = true; $('#mapui').hidden = false;
  map = {t: clock, from: Math.max(0, adv.i - (adv.moved ? 0 : 1))}; adv.moved = true; motes = []; mode = 'map';
  $('#mh').textContent = `Chapter ${c + 1}: ${CH[c].name}`;
  $('#mt').textContent = news || (adv.i === 0 ? CH[c].say : nd.walk ? 'The people you freed can’t stay here. Harriet knows the road out.' : nd.ride ? 'The storm is closing in. Alexander is lending you his horse, Bucephalus.' : nd.who === 'curac' ? 'The last door. He is writing on the other side of it.' : `The Narrator has ${FULL[nd.who]} chained behind an ink gate here. ${adv.found ? 'The locks are already broken.' : 'Four ink locks hold it shut. Break them all.'}`);
  $('#mw').innerHTML = adv.free.map(w => `<button data-w="${w}" aria-label="Play as ${FULL[w]}" title="${FULL[w]}"><i style="${face_(w)}"></i></button>`).join(''); $('#mwl').textContent = `You are ${FULL[adv.who]}${adv.free.length > 1 ? '. Tap a face to change' : ''}`; $('#mw').hidden = $('#mwl').hidden = !!(nd.walk || nd.ride);
  for (const b of $('#mw').children) { b.classList.toggle('now', b.dataset.w === adv.who); b.onclick = () => { adv.who = b.dataset.w; Save.set(adv); need(sheets('march_' + adv.who)).catch(() => 0); Snd.play('swing'); for (const q of $('#mw').children) q.classList.toggle('now', q === b); $('#mwl').textContent = `You are ${FULL[adv.who]}`; }; }
  $('#mgo').textContent = nd.walk ? 'Walk them home' : nd.ride ? 'Ride' : adv.found ? `Fight ${NAME[nd.who]}` : nd.who === 'curac' ? 'Open the door' : 'Enter the page';
  $('#mgo').onclick = () => { Snd.start(); if (nd.walk) { const last = [...adv.free].reverse().find(w => w !== 'harr'); setOut(false, last, [...adv.free].reverse().filter(w => w !== 'harr'), b => { adv.boost = b; onward(); showMap(); }); } else if (nd.ride) startRide(b => { adv.boost = b; onward(); showMap(); }); else if (adv.found) fight_(); else startLevel(); };
  $('#mback').onclick = () => { Snd.music(false); $('#say').textContent = HELLO; menu(); }; Snd.music(true, 'road', true); sized();
}
function onward() { let q; do { adv.i++; adv.found = false; adv.moved = false; if (adv.i >= CH[adv.c].nodes.length) { adv.c++; adv.i = 0; adv.moved = true; } q = adv.c < CH.length && nodeOf(adv); } while (q && q.who && q.who !== 'curac' && adv.free.includes(q.who)); if (adv.c < CH.length) Save.set(adv); }
function fight_() { const nd = nodeOf(adv); adv.boss = !!nd.boss; boost = adv.boost || 0; $('#mapui').hidden = true; begin(adv.who, nd.who); }
function fought(won, them) {      // back from the fight
  if (!won) { showMap(`“And ${NAME[adv.who]} was mine,” the Narrator wrote. Cross it out and try again.`); return; }
  adv.boost = 0; if (them === 'curac') { Save.set(null); const l = [...adv.free].reverse().filter(w => w !== 'harr'); setOut(true, them, l); return; }
  if (!adv.free.includes(them)) adv.free.push(them); Save.flag('free-' + them, 1); const c = adv.c; onward();
  showMap(adv.c !== c ? `${FULL[them]} is free. ${CH[adv.c].say}` : `${FULL[them]} is free and walks with you now. You can play as ${WHO[them][2] === 'She' ? 'her' : 'him'}.`);
}
function drawMap(dpr) {
  const C = CH[adv.c], im = IMG[C.m], vh = portrait ? 640 : 720, vw = portrait ? Math.min(1280, vh * VA) : 1280, u = calm ? 1 : ease(clamp((clock - map.t - 20) / 70, 0, 1)), a = C.at[map.from], b = C.at[adv.i], mx = a[0] + (b[0] - a[0]) * u, my = a[1] + (b[1] - a[1]) * u - 40 * Math.sin(Math.PI * u) * (map.from === adv.i ? 0 : 1);
  const side = portrait ? 1 : .69, vx = portrait ? clamp((map.vx === undefined ? b[0] : map.vx) - vw / 2, 0, 1280 - vw) : 0, tx = portrait ? mx : 640; map.vx = map.vx === undefined ? tx : map.vx + (tx - map.vx) * .1; const vy = clamp(my - vh * .62, 0, 720 - vh), s = portrait ? W / vw * dpr : Math.min(W * side / 1280, H / 720) * dpr, oy = portrait ? 0 : (H * dpr - 720 * s) / 2;
  cx.setTransform(1, 0, 0, 1, 0, 0); cx.clearRect(0, 0, cv.width, cv.height); cx.setTransform(s, 0, 0, s, -vx * s, oy - vy * s); cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high'; if (im) cx.drawImage(im, 0, 0, 1280, 720);
  const P_ = C.at; for (let i = 0; i < P_.length - 1; i++) { const p = P_[i], q = P_[i + 1], done = i < adv.i - 1 || i === adv.i - 1 && u > .98, n = Math.floor(Math.hypot(q[0] - p[0], q[1] - p[1]) / 24); for (let k = 2; k < n - 1; k++) { const t = k / n, x = p[0] + (q[0] - p[0]) * t, y = p[1] + (q[1] - p[1]) * t - 26 * Math.sin(Math.PI * t), g = done || i === adv.i - 1 && t < u; cx.save(); cx.translate(x, y); cx.rotate(Math.atan2(q[1] - p[1], q[0] - p[0]) + .1 * Math.sin(k * 5)); cx.fillStyle = g ? '#e9892c' : '#5a4028'; cx.fillRect(-7, -3, 14, 6); cx.restore(); } }
  P_.forEach((p, i) => {
    const nd = C.nodes[i], done = i < adv.i, now = i === adv.i, r = now ? 46 + 3 * Math.sin(clock * .08) : 38; if (now) glow('fire', p[0], p[1], 130, .6 + .15 * Math.sin(clock * .08));
    cx.save(); cx.shadowColor = '#000a'; cx.shadowBlur = 10; cx.shadowOffsetY = 5; cx.fillStyle = done ? '#ffc45a' : now ? '#ff9a3a' : '#2c1044'; cx.beginPath(); for (let z = 0; z < 26; z++) { const q = r + 7 + 2.6 * Math.sin(z * 2.6 + i), a_ = z * Math.PI / 13; cx.lineTo(p[0] + q * Math.cos(a_), p[1] + q * Math.sin(a_)); } cx.closePath(); cx.fill(); cx.restore();
    if (nd.walk || nd.ride) { cx.fillStyle = '#1c0c12'; cx.beginPath(); cx.arc(p[0], p[1], r, 0, 7); cx.fill(); part('ink', 'flame' + Math.floor(clock / 8) % 3, p[0], p[1] + 14, 1.2 * 1.1); }
    else if (done || now) medal(nd.who + (done || nd.who === 'curac' ? '' : '_ink'), p[0], p[1], r, 0); else { cx.fillStyle = '#160620'; cx.beginPath(); cx.arc(p[0], p[1], r, 0, 7); cx.fill(); write('?', p[0], p[1] + 15, 44, 'Title', '#8a4ad8', 'center'); }
    const t = nd.walk ? 'The road home' : nd.ride ? 'The ride' : done || now ? (nd.who === 'curac' ? 'The Narrator' : NAME[nd.who]) : ''; if (t) { cx.font = '23px Title'; const w = cx.measureText(t).width; strip(cx, p[0] - w / 2 - 12, p[1] + r + 12, w + 24, 32, done ? '#c4a878' : '#1c0c12', i); write(t, p[0], p[1] + r + 36, 23, 'Title', done ? '#2a1216' : '#ffd98a', 'center'); }
  });
  const walking = u > .02 && u < .98, k = walking ? Math.floor(clock / 5) % 8 : 0, fx_ = mx - 88; cx.fillStyle = '#05020866'; cx.beginPath(); cx.ellipse(fx_, my + 34, 34, 7, 0, 0, 7); cx.fill(); { if (adv.who !== 'harr') pose_('march_harr', 'walk' + (k + 3) % 8, fx_ - 44, my + 32, .36, .6); pose_('march_' + adv.who, 'walk' + k, fx_, my + 34, .38, .6); glow('gold', fx_ + 20, my - 20, 90, .4); }
  if (portrait) shade(vx, vy, vw, vh, .55);
}

// ---------- pages to travel through ----------
const Q_ = .64, REACH = .76, ROOM = {      // every room pushes its pieces into the level, starting at x
  walk: (o, x, s) => { foe_(o, 'blot', x + 380); if (o.hard > 2) foe_(o, 'blot', x + 500); if (s) bit(o, x + 540, 70); return 640; },
  ledge: (o, x, s) => { ledge(o, x + 170, 118, 0); ledge(o, x + 420, 226, 1); foe_(o, 'blot', x + 520); if (s) bit(o, x + 590, 300); else lamp(o, x + 590, 290); return 800; },
  pit: (o, x, s) => { pit(o, x + 260, 170); foe_(o, 'nib', x + 350); foe_(o, 'blot', x + 620); if (s) bit(o, x + 345, 215); return 760; },
  twin: (o, x, s) => { pit(o, x + 220, 150); pit(o, x + 560, 160); hand_(o, x + 465); if (s) bit(o, x + 465, 285); foe_(o, 'nib', x + 700); return 880; },
  long: (o, x, s) => { pit(o, x + 230, 560); ledge(o, x + 300, 74, 0); ledge(o, x + 540, 150, 0); foe_(o, 'nib', x + 520); if (s) bit(o, x + 640, 235); else lamp(o, x + 640, 225); return 980; },
  guard: (o, x, s) => { foe_(o, 'scr', x + 430); if (o.hard > 5) foe_(o, 'blot', x + 300); if (s) bit(o, x + 600, 70); return 760; },
  hands: (o, x, s) => { hand_(o, x + 220); hand_(o, x + 420); hand_(o, x + 620); ledge(o, x + 640, 120, 0); if (s) bit(o, x + 740, 268); return 900; },
  wolves: (o, x, s) => { foe_(o, 'wolf', x + 470); if (o.hard > 11) foe_(o, 'wolf', x + 700); ledge(o, x + 250, 112, 0); if (s) bit(o, x + 640, 90); return 880; },
  bolts: (o, x, s) => { o.zones.push([x + 130, x + 760]); foe_(o, 'blot', x + 480); if (s) bit(o, x + 450, 90); lamp(o, x + 700, 80); return 880; },
  well: (o, x, s) => { foe_(o, 'well', x + 560); ledge(o, x + 230, 116, 0); if (s) bit(o, x + 700, 80); return 840; },
  drift: (o, x, s) => { pit(o, x + 210, 580); o.ledges.push({x0: x + 400, x1: x + 600, h: 78, k: 0, bx: x + 400, bh: 78, ax: 150, ah: 0, sp: .017, t: x}); if (s) bit(o, x + 500, 245); else lamp(o, x + 500, 235); return 1000; },
  lift: (o, x, s) => { ledge(o, x + 520, 330, 0); o.ledges.push({x0: x + 250, x1: x + 450, h: 170, k: 0, bx: x + 250, bh: 170, ax: 0, ah: 130, sp: .02, t: x}); foe_(o, 'nib', x + 760); if (s) bit(o, x + 620, 410); lamp(o, x + 560, 60); return 940; },
  tower: (o, x, s) => { ledge(o, x + 330, 112, 0); ledge(o, x + 90, 218, 0); ledge(o, x + 330, 322, 0); foe_(o, o.hard > 3 ? 'scr' : 'blot', x + 640); if (s) bit(o, x + 430, 398); lamp(o, x + 190, 290); return 860; }
};
const ledge = (o, x, h, k) => o.ledges.push({x0: x, x1: x + (k ? 320 : 200), h, k}), pit = (o, x, w) => o.pits.push([x, x + w]), bit = (o, x, y) => o.bits.push({x, y, got: 0}), lamp = (o, x, y) => o.lamps.push({x, y, got: 0}), hand_ = (o, x) => o.foes.push({k: 'hand', x, x0: x, y: 0, hp: 10, n: 0, st: 'wait', face: -1}), foe_ = (o, k, x) => o.foes.push({k, x, x0: x, y: k === 'nib' ? 215 : 0, vy: 0, vx: 0, hp: {blot: 8, nib: 5, scr: 30, wolf: 16, well: 20}[k], n: Math.floor(Math.random() * 60), st: 'walk', face: -1, hurt: 0});
const ROUTE = ['walk ledge* pit hands* walk long* pit*', 'ledge pit* guard long* twin ledge* walk*', 'walk tower* twin guard* pit ledge* hands*', 'hands long* ledge guard* twin tower* walk pit*', 'pit guard* tower long* twin* hands guard* ledge', 'ledge* twin guard long* walk tower* hands* pit', 'long* hands tower* guard twin* ledge walk guard*', 'guard pit* long ledge* hands tower* guard* twin', 'twin* guard tower* long pit guard* hands ledge*',
  'walk wolves* pit bolts* ledge wolves long* guard pit*', 'pit wolves* tower* bolts twin* guard wolves ledge* hands', 'bolts* long wolves* hands* bolts guard tower* pit wolves', 'wolves twin* bolts* guard tower* wolves long bolts* hands guard',
  'walk drift* well* ledge pit* lift* guard well', 'well* drift lift* hands twin* well ledge* drift guard', 'lift* wolves drift* well tower* guard drift long* well', 'drift well* lift* bolts drift* guard well lift* twin',
  'twin* guard tower* drift guard* hands ledge* well', 'tower* drift long* wolves twin* lift guard* pit', 'guard* drift twin* wolves tower* bolts lift guard* long well'].map(r => r.split(' '));
function build(k) { const o = {ledges: [], pits: [], bits: [], lamps: [], foes: [], zones: [], hard: k}; let x = 520; for (const r of ROUTE[k % ROUTE.length]) x += ROOM[r.replace('*', '')](o, x, r.endsWith('*')); o.len = x + 560; o.gate = x + 230; return o; }
async function startLevel() {
  const nd = nodeOf(adv), land = CH[adv.c].land, k = step_(adv), who = adv.who, pal = who === 'harr' ? [...adv.free].reverse().find(w => w !== 'harr') : 'harr', extra = more(who), march = [pal, nd.who].filter(w => w && w !== 'curac').map(w => 'march_' + w), land_ = [land + '_s', ...['a', 'b', 'g', 'c', 'l0', 'l1'].map(q => land + '_' + q)];
  mode = 'load'; $('#mapui').hidden = true; $('#load').hidden = false; $('#load h1').textContent = nd.who === 'curac' ? 'The last door' : FULL[nd.who]; $('#lt').textContent = nd.who === 'curac' ? 'Four locks on his own door' : 'Break the four ink locks'; $('#top').style.visibility = 'hidden';
  only(['fx', 'ui', 'ink', who, ...extra, ...march, ...land_]);
  try { await need([...sheets('fx'), ...sheets('ui'), ...march.flatMap(sheets), ...sheets('ink'), ...sheets(who), ...extra.flatMap(sheets), ...land_.map((q, i) => [q, q + (i ? '.webp' : '.jpg')])]); } catch (e) { $('#lt').textContent = `A drawing did not load (${e.message}). Check your connection, then tap here.`; $('#load').onclick = () => { $('#load').onclick = null; startLevel(); }; return; }
  const o = build(k), t = Array.isArray(nd.name) ? nd.name : cutUp(nd.name); o.bits.sort((a, b) => a.x - b.x).slice(0, 4).forEach((b, i) => { b.t = t[i]; b.i = i; }); o.bits.length = 4; const full = [6, 5, 4][level];
  lv = {...o, nd, k, land, pal, name: t, full, life: full, cam: 400, dx: 0, n: 0, shots: [], trail: [], safe: 300, globs: [], zaps: [], zapN: 60, end: 0, tip: '', tipN: 0, seen: {}, p: {who, sheet: who, x: 300, y: 0, vx: 0, vy: 0, face: 1, st: 'idle', n: 0, an: 'idle0', gauge: 60, inv: 60, mv: null, hit: null, queued: ''}};
  fx = []; bits = []; words = []; shots = []; motes = []; shake = flash = hold = 0; stage = land; for (const q in tap) tap[q] = 0; $('#load').hidden = true; $('#top').style.visibility = ''; $('#pause').hidden = false; $('#pad').style.display = touch ? 'block' : 'none'; mode = 'level'; sized(); Snd.music(true, TUNE[land]);
  hint('start', nd.who === 'curac' ? 'Four ink locks hold his last door shut. Smash them.' : `Four ink locks keep ${NAME[nd.who]} chained. Run into each one to smash it.`);
}
const TUNE = {sand: 'nile', snow: 'castle', storm: 'bamboo', city: 'casa', night: 'throne'};
const SEEN = {};      // every tip is shown in two pages, then never again
function hint(id, t) { if (lv.seen[id] || SEEN[id] > 1) return; lv.seen[id] = 1; if (id !== 'start') SEEN[id] = (SEEN[id] || 0) + 1; lv.tip = t; lv.tipN = 300; }
const wet = x => lv.pits.some(q => x > q[0] + 14 && x < q[1] - 14), ouch = (d, from) => {
  const p = lv.p; if (p.inv > 0 || p.st === 'gone' || lv.end) return; lv.life -= d; p.inv = 80; p.st = 'hurt'; p.n = 0; p.mv = null; p.vx = p.x < from ? -7 : 7; p.vy = p.y > 0 ? p.vy : 6; if (p.vy > 0) p.y = Math.max(p.y, 1); shake = 10; hold = 5; Snd.play('kick'); fx.push({k: 'ink', n: 0, x: p.x, y: FLOOR - p.y - 110, s: 1}); scatter(p.x, FLOOR - p.y - 110, 'ink', 12, p.vx < 0 ? -1 : 1);
  if (navigator.vibrate) try { navigator.vibrate(45); } catch (e) { /* no vibration here */ } if (lv.life <= 0) { lv.life = lv.full; back('The ink put your lantern out. Harriet lit it again.'); }
};
function back(t) { const p = lv.p; p.x = lv.safe; p.y = 0; p.vx = p.vy = 0; p.st = 'idle'; p.inv = 100; p.mv = null; flash = 12; lv.trail = []; lv.shots = []; if (t) { lv.tip = t; lv.tipN = 220; } }
function strikeFoe(q, d, dir, big) {
  q.hp -= d; q.hurt = 12; q.vx = q.k === 'well' ? 0 : dir * (q.k === 'scr' ? 5 : 9); hold = d > 10 ? 6 : 3; shake = Math.max(shake, d > 10 ? 9 : 4); const y = FLOOR - q.y - ({scr: 130, hand: 110, nib: 0, wolf: 70, well: 70}[q.k] || 50); fx.push({k: 'burst', n: 0, x: q.x, y, s: .5 + d * .03}); scatter(q.x, y, 'ink', 6 + d, dir); Snd.play(d > 10 ? 'slash' : 'punch'); if (q.st === 'wind' || q.st === 'run') { q.st = 'walk'; q.n = 0; } lv.p.gauge = Math.min(100, lv.p.gauge + 6);
  if (q.hp <= 0) { q.dead = 1; fx.push({k: 'ink', n: 0, x: q.x, y, s: q.k === 'scr' ? 1.8 : 1.2}); scatter(q.x, y, 'ink', 22, dir); Snd.play('burn'); if (big) say(big, q.x, y - 70); if (q.k === 'scr' && lv.life < lv.full) lv.lamps.push({x: q.x, y: 60, got: 0}); }
}
function levelTick() {
  const p = lv.p, was = lv.cam; if (hold > 0) { hold--; return; } lv.n++; if (lv.tipN > 0) lv.tipN--; if (shake > 0) shake--; if (flash > 0) flash--;
  for (const f of fx) f.n++; fx = fx.filter(f => f.n < 21); for (const w of words) w.n++; words = words.filter(w => w.n < 34);
  for (const b of bits) { b.n++; b.x += b.vx; b.y += b.vy; b.vy += .6; b.a += b.va; if (b.y > FLOOR + 10) { b.y = FLOOR + 10; b.vx *= .5; b.vy = 0; b.va = 0; } } bits = bits.filter(b => b.n < 60);
  if (lv.end) { lv.end++; p.st = 'idle'; p.vx = 0; p.an = lv.end < 20 ? 'idle0' : 'win' + (1 + Math.floor(lv.end / 10) % 4); if (lv.end === 96) { adv.found = true; Save.set(adv); $('#pause').hidden = true; $('#pad').style.display = 'none'; lv = null; fx = []; bits = []; words = []; motes = []; Snd.music(false); fight_(); } return; }
  const c = window.paperFight.bot ? window.paperFight.bot() : mine(); drift_(p); move_(p, c); storm_(p); foes_(p); things_(p);
  const vw = Math.min(1280, 720 * VA); lv.cam += (clamp(p.x + p.face * vw * .10, vw / 2, lv.len - vw / 2) - lv.cam) * .1; lv.dx = lv.cam - was; camX = 640;
  lv.trail.push([p.x, p.y, p.face, Math.abs(p.vx) > .6]); if (lv.trail.length > 34) lv.trail.shift();
}
function move_(p, c) {
  p.n++; if (p.inv > 0) p.inv--; p.gauge = Math.min(100, p.gauge + .06); const ground = p.y <= floorAt(p) && p.vy <= 0;
  if (p.st === 'hurt') { p.an = p.n < 12 ? 'hit0' : 'hit1'; p.vx *= .9; if (p.n > 22) { p.st = 'idle'; p.n = 0; } }
  else if (p.st === 'dash') { p.an = 'dash0'; p.vx = p.face * 13 * (1 - p.n / 30); if (p.n > 13) { p.st = 'idle'; p.n = 0; } }
  else if (p.st === 'move') {
    const m = p.mv; let q = p.n, i = 0; while (i < m.f.length - 1 && q > m.f[i][1]) q -= m.f[i++][1]; p.an = m.f[i][0]; if (ground) p.vx *= .86; else p.vx = clamp(p.vx + c.x * .25, -7, 7);
    for (const k of ['power', 'slash', 'kick', 'punch']) if (c[k]) p.queued = k === 'punch' && p.mvName === 'punch' ? 'punch2' : k;
    if (m.arc && p.n === m.on) fx.push({k: 'arc', n: 0, x: p.x + p.face * 50, y: FLOOR - p.y - 175, d: p.face, s: .8});
    if (m.box && p.n > m.on && p.n <= m.off) { const b = m.box, x0 = p.x + p.face * b[0] * REACH, x1 = p.x + p.face * (b[1] + 26) * REACH, lo = p.y + b[2] * REACH - 40, hi = p.y + b[3] * REACH + 14; for (const e of lv.foes) if (!e.dead && !p.hit.includes(e) && e.st !== 'wait' && e.x > Math.min(x0, x1) - 34 && e.x < Math.max(x0, x1) + 34 && top_(e) > lo && e.y - (e.k === 'nib' ? 30 : 0) < hi) { p.hit.push(e); strikeFoe(e, m.dmg, p.face, m.dmg > 10 ? 'slash' : 'crack'); } }
    if (m.shoot === p.n) { const k = WHO[p.who][4], low = ['asp', 'fire', 'keg', 'hare'].includes(k), arc = {rock: 5, skull: 5, mace: 4}[k] || 0; lv.shots.push({k, x: p.x + p.face * 70, y: p.y + (low ? k === 'asp' ? 24 : 0 : 138), vx: p.face * (k === 'arrow' ? 19 : 12), vy: arc, g: arc ? .4 : 0, d: p.face, n: 0}); Snd.play(k === 'fire' ? 'burn' : 'cast'); }
    if (p.queued && p.hit.length && m.next.includes(p.queued) && p.n > m.on + 5) { hit_(p, p.queued); return; } if (p.n >= m.len) { p.st = 'idle'; p.n = 0; p.mv = null; }
  } else {
    if (c.x) p.face = Math.sign(c.x); const act = c.power ? 'power' : c.slash ? 'slash' : c.kick ? (c.down && ground ? 'low' : 'kick') : c.punch ? 'punch' : '';
    if (act && (ground || act !== 'power') && hit_(p, ground ? act : 'air')) { /* started */ }
    else if (c.dash && ground) { p.st = 'dash'; p.n = 0; p.face = Math.sign(c.dash); p.inv = Math.max(p.inv, 9); Snd.play('jump'); }
    else if (c.up && (ground || p.n < 0)) { p.vy = 19.4; p.y += 1; p.n = 0; Snd.play('jump'); fx.push({k: 'dust', n: 0, x: p.x, y: FLOOR - p.y + 6, s: .7}); }
    else if (c.down && ground && p.y > 0) { p.y -= 3; p.vy = -2; }
    if (ground) { p.vx = Math.abs(c.x) > .3 ? Math.sign(c.x) * 6.1 : p.vx * .6; p.an = c.down && p.y <= 0 ? 'crouch1' : Math.abs(c.x) > .3 ? 'walk' + Math.floor(lv.n / 4) % 8 : 'idle' + Math.floor(lv.n / 9) % 8; } else { p.vx = clamp(p.vx + c.x * .7, -6.6, 6.6); if (!c.x) p.vx *= .94; p.an = p.vy > 4 ? 'jump0' : p.vy > -5 ? 'jump1' : 'jump2'; }
  }
  p.x = clamp(p.x + p.vx, 60, lv.len - 60); const y0 = p.y, fl = floorAt(p); if (p.y > fl || p.vy > 0) { p.y += p.vy; p.vy = Math.max(-19, p.vy - .95); const f2 = floorAt(p, y0); if (p.vy <= 0 && p.y <= f2) { p.y = f2; if (p.vy < -5) { Snd.play('land'); fx.push({k: 'dust', n: 0, x: p.x, y: FLOOR - p.y + 6, s: .7}); } p.vy = 0; if (p.st === 'move' && p.mvName === 'air') { p.st = 'idle'; p.mv = null; } } } else { p.y = fl; p.vy = 0; }
  if (p.y === 0 && !wet(p.x) && !wet(p.x - 90) && !wet(p.x + 90) && p.st !== 'hurt') lv.safe = p.x;
  if (p.y < -90) { scatter(p.x, FLOOR, 'ink', 24, 1); Snd.play('ink'); lv.life--; if (lv.life <= 0) { lv.life = lv.full; back('The ink put your lantern out. Harriet lit it again.'); } else back('Ink burns. Jump over it.'); shake = 10; }
}
const floorAt = (p, from = p.y) => { let f = wet(p.x) ? -400 : 0; for (const l of lv.ledges) if (p.x > l.x0 - 16 && p.x < l.x1 + 16 && from >= l.h - 1 && l.h > f) f = l.h; return f; }, top_ = e => e.y + ({blot: 95, nib: 34, scr: 215, hand: 190, wolf: 125, well: 150}[e.k]);
function hit_(p, m) { if (m === 'power') { if (p.gauge < 25) { hint('power', 'Hits fill your power. A quarter is enough for one shot.'); return false; } p.gauge -= 25; m = 'cast'; } else Snd.play('swing'); p.mv = MV[m]; p.mvName = m; p.st = 'move'; p.n = 0; p.hit = []; p.queued = ''; if (p.y <= 0 && m !== 'cast') p.vx = p.face * (m === 'slash' ? 5 : 3); return true; }
function drift_(p) {      // pages that move, and carry you
  for (const l of lv.ledges) { if (!l.sp) continue; const on = p.vy <= 0 && Math.abs(p.y - l.h) < 2 && p.x > l.x0 - 16 && p.x < l.x1 + 16, a = lv.n * l.sp + l.t, w = l.x1 - l.x0, x = l.bx + l.ax * Math.sin(a), h = l.bh + l.ah * Math.sin(a); if (on) { p.x += x - l.x0; p.y = h; } l.x0 = x; l.x1 = x + w; l.h = h; if (Math.abs(l.bx + 100 - p.x) < 420) hint(l.ax ? 'drift' : 'lift', l.ax ? 'This page drifts. Wait until it comes close, then jump on.' : 'This page rises and falls. Ride it up.'); }
}
function storm_(p) {      // lightning: the ground glows first, then it lands
  const z = lv.zones.find(q => p.x > q[0] - 60 && p.x < q[1] + 60); if (z) hint('bolts', 'Where the ground glows, lightning lands. Keep moving.');
  if (z && --lv.zapN <= 0 && !lv.end) { lv.zapN = [96, 74, 56][level]; lv.zaps.push({x: clamp(p.x + p.vx * 34 + rnd(-40, 40), z[0], z[1]), n: 0, i: Math.floor(rnd(0, 3))}); }
  for (const q of lv.zaps) { q.n++; if (q.n === 46) { Snd.play('zap'); shake = 12; flash = 6; scatter(q.x, FLOOR - 10, 'fire', 12, 1); for (const e of lv.foes) if (!e.dead && e.k !== 'hand' && Math.abs(e.x - q.x) < 70) strikeFoe(e, 20, Math.sign(e.x - q.x) || 1); } if (q.n > 46 && q.n < 54 && Math.abs(p.x - q.x) < 48) ouch(1, q.x); } lv.zaps = lv.zaps.filter(q => q.n < 66);
}
function foes_(p) {
  const near_ = e => Math.abs(e.x - p.x);
  for (const e of lv.foes) {
    if (near_(e) > 1100 || e.dead) continue; e.n++; if (e.hurt > 0) { e.hurt--; e.vx *= .86; e.x += e.vx; if (e.k !== 'hand') continue; } const to = Math.sign(p.x - e.x) || 1, d = near_(e);
    if (e.k === 'blot') { hintNear(e, d, 'blot', touch ? 'Ink creatures. Punch, kick or slash them.' : 'Ink creatures. J, K and L hit them.'); const on = d < 430 && Math.abs(p.y) < 200; if (on) e.face = to; else if (Math.abs(e.x - e.x0) > 90) e.face = Math.sign(e.x0 - e.x); const nx = e.x + e.face * (on ? 2.5 + lv.k * .055 : 1.1); if (!wet(nx + e.face * 30)) e.x = nx; else e.face *= -1; if (e.y > 0 || e.vy > 0) { e.y += e.vy; e.vy -= .9; if (e.y <= 0) { e.y = 0; e.vy = 0; } } else if (on && d < 190 && e.n % 70 === 0) e.vy = 11; if (d < 52 && p.y < e.y + 80) ouch(1, e.x); }
    if (e.k === 'nib') { if (e.st === 'walk') { e.y = 225 + 22 * Math.sin(e.n * .06); if (d < 520) { e.face = to; e.x += to * 1.5; } if (d < 270 && e.n > 80) { e.st = 'wind'; e.n = 0; Snd.play('quill'); } } else if (e.st === 'wind') { e.x += 2.4 * Math.sin(e.n * 1.6); if (e.n > 26) { e.st = 'dive'; e.n = 0; e.dx = clamp((p.x - e.x) / 20, -11, 11); e.dy = -(e.y - Math.max(70, p.y + 80)) / 20; e.face = Math.sign(e.dx) || e.face; } } else if (e.st === 'dive') { e.x += e.dx; e.y += e.n < 20 ? e.dy : 4.5; if (e.n > 50 || e.y > 226) { e.st = 'walk'; e.n = 0; } } if (d < 46 && Math.abs(e.y - p.y - 100) < 92) ouch(1, e.x); }
    if (e.k === 'scr') {
      hintNear(e, d, 'scr', 'A scribe. When he raises the quill, step back or jump over it.'); if (e.st === 'walk') { if (d < 560) { e.face = to; const nx = e.x + to * 1.9; if (d > 118 && !wet(nx + to * 30)) e.x = nx; if (d < 135 && e.n > 46 && Math.abs(p.y) < 150) { e.st = 'wind'; e.n = 0; Snd.play('quill'); } } }
      else if (e.st === 'wind') { if (e.n > [40, 32, 24][level]) { e.st = 'cut'; e.n = 0; Snd.play('swing'); } } else if (e.st === 'cut') { if (e.n < 8) { e.x += e.face * 4; const r = (p.x - e.x) * e.face; if (r > -20 && r < 158 && p.y < 150) ouch(1, e.x); } if (e.n > 34) { e.st = 'walk'; e.n = 0; } }
    }
    if (e.k === 'wolf') {      // it stalks, crouches, then runs straight at you
      hintNear(e, d, 'wolf', 'A wolf of ink. When it crouches, get ready to jump.'); if (e.y > 0 || e.vy > 0) { e.y += e.vy; e.vy -= .8; if (e.y <= 0) { e.y = 0; e.vy = 0; } }
      if (e.st === 'walk') { if (d < 540) { e.face = to; const nx = e.x + to * 1.5; if (d > 250 && !wet(nx + to * 50)) e.x = nx; if (e.n > 50 && d < 480) { e.st = 'wind'; e.n = 0; Snd.play('growl'); } } else { if (Math.abs(e.x - e.x0) > 110) e.face = Math.sign(e.x0 - e.x); const nx = e.x + e.face * 1.2; if (!wet(nx + e.face * 50)) e.x = nx; else e.face *= -1; } }
      else if (e.st === 'wind') { e.face = to; if (e.n > [44, 34, 26][level]) { e.st = 'run'; e.n = 0; } }
      else if (e.st === 'run') { const nx = e.x + e.face * 10.5; if (e.y <= 0 && wet(nx + e.face * 46)) { e.st = 'rest'; e.n = 0; } else e.x = nx; if (e.y <= 0 && d < 190 && !e.hop) { e.vy = 8; e.hop = 1; } if (e.n > 62) { e.st = 'rest'; e.n = 0; e.hop = 0; } }
      else if (e.n > 58) { e.st = 'walk'; e.n = 0; e.hop = 0; }
      if (d < 62 && e.st !== 'rest' && p.y < e.y + 92) ouch(1, e.x);
    }
    if (e.k === 'well') {      // it spits ink at the spot where you stand
      hintNear(e, d, 'well', 'An inkwell. It spits where you stand, so keep moving.'); e.face = to;
      if (e.st === 'walk') { if (d < 640 && e.n > [110, 88, 66][level]) { e.st = 'wind'; e.n = 0; Snd.play('ink'); } } else if (e.n > 26) { e.st = 'walk'; e.n = 0; const t = 46; lv.globs.push({x: e.x, y: 140, vx: clamp((p.x - e.x) / t, -9, 9), vy: (p.y + 60 - 140) / t + .5 * .42 * t, n: 0}); Snd.play('cast'); }
      if (d < 58 && p.y < 120) ouch(1, e.x);
    }
    if (e.k === 'hand') { hintNear(e, d, 'hand', 'Hands of ink. Hit them, or jump past.'); if (e.st === 'wait') { if (d < 240) { e.st = 'up'; e.n = 0; Snd.play('ink'); } } else if (e.st === 'up') { if (e.n > 16 && d < 48 && p.y < 165) ouch(1, e.x); if (e.n > 170) { e.st = 'down'; e.n = 0; } } else if (e.n > 90) { e.st = 'wait'; e.n = 0; } }
  }
  lv.foes = lv.foes.filter(e => !e.dead);
  for (const g of lv.globs) { g.n++; g.x += g.vx; g.y += g.vy; g.vy -= .42; if (Math.abs(g.x - p.x) < 44 && g.y > p.y - 20 && g.y < p.y + 205) { g.gone = 1; ouch(1, g.x - g.vx); } if (g.y < 0 && !wet(g.x) || g.y < -60) { g.gone = 1; fx.push({k: 'ink', n: 0, x: g.x, y: FLOOR - 14, s: .7}); scatter(g.x, FLOOR - 8, 'ink', 8, 1); } } lv.globs = lv.globs.filter(g => !g.gone);
  for (const s of lv.shots) { s.n++; s.x += s.vx; if (s.g) { s.y += s.vy; s.vy -= s.g; if (s.y < 0) s.gone = 1; } for (const e of lv.foes) if (!e.dead && !s.gone && Math.abs(e.x - s.x) < 56 && e.st !== 'wait' && s.y + 60 > e.y - 40 && s.y - 50 < top_(e)) { s.gone = 1; strikeFoe(e, 15, s.d, 'crack'); } } lv.shots = lv.shots.filter(s => !s.gone && s.n < 70);
}
function hintNear(e, d, id, t) { if (d < 420) hint(id, t); }
function things_(p) {
  const near_ = (o, r) => Math.abs(o.x - p.x) < r && o.y > p.y - 40 && o.y < p.y + 225;
  for (const b of lv.bits) if (!b.got && near_(b, 62)) { b.got = lv.n; flash = 8; Snd.play('win'); p.gauge = Math.min(100, p.gauge + 25); shake = Math.max(shake, 8); scatter(b.x, FLOOR - b.y, 'ink', 22, 1.3); if (b.i > 0 && !lv.bits.every(q => q.got)) { const d = p.x < b.x ? 1 : -1, sx = b.x + d * 170; if (!wet(sx)) { lv.foes.push({k: 'blot', x: sx, x0: sx, y: Math.max(0, b.y), vy: 7, vx: 0, hp: 8, n: 1, st: 'walk', face: -d, hurt: 0}); hint('spill', 'The lock was holding ink back. It spills out angry.'); } } scatter(b.x, FLOOR - b.y, 'fire', 10, 1); if (lv.bits.every(q => q.got)) { lv.tip = lv.nd.who === 'curac' ? 'The last lock falls. Scratched inside it: no one asked.' : `Every lock is broken. ${NAME[lv.nd.who]} is waiting at the gate.`; lv.tipN = 260; } }
  for (const l of lv.lamps) if (!l.got && near_(l, 56)) { l.got = 1; if (lv.life < lv.full) lv.life++; p.gauge = Math.min(100, p.gauge + 30); Snd.play('burn'); scatter(l.x, FLOOR - l.y, 'fire', 12, 1); }
  for (const q of lv.pits) if (Math.abs(q[0] - p.x) < 260) hint('pit', touch ? 'Ink burns. Press Jump, or push the stick up.' : 'Ink burns. Space or W jumps.');
  if (Math.abs(p.x - lv.gate) < 90 && p.y <= 0) { const left = lv.bits.filter(b => !b.got).length; if (!left) { lv.end = 1; Snd.play('big'); flash = 14; lv.tip = ''; } else if (lv.tipN < 40) { lv.tip = `${left} ${left > 1 ? 'locks still hold' : 'lock still holds'} the gate. The gold arrow points the way.`; lv.tipN = 160; } }
}
function drawLevel(dpr) {
  const vh = 720, vw = Math.min(1280, vh * VA), vx = lv.cam - vw / 2, s = W / vw * dpr, L = lv.land, p = lv.p, sx = calm ? 0 : shake * .7 * Math.sin(clock * 2.3), sy = calm ? 0 : shake * .5 * Math.cos(clock * 2.9);
  cx.setTransform(s, 0, 0, s, 0, 0); cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high'; const px = -(1280 - vw) * clamp(lv.cam / lv.len, 0, 1); cx.drawImage(IMG[L + '_s'], px, 0, 1280, 720);
  const roll = (im, sp, y, h) => { if (!im) return; let o = -(((vx * sp) % 1280) + 1280) % 1280; for (; o < vw; o += 1280) cx.drawImage(im, o, y, 1281, h); }; roll(IMG[L + '_a'], .2, 150, 570); cx.fillStyle = 'rgba(20,8,30,.16)'; cx.fillRect(0, 0, vw, 720); roll(IMG[L + '_b'], .5, 0, 720); { const g = cx.createLinearGradient(0, 300, 0, 660); g.addColorStop(0, 'rgba(14,6,22,0)'); g.addColorStop(1, 'rgba(14,6,22,.5)'); cx.fillStyle = g; cx.fillRect(0, 300, vw, 360); }
  cx.setTransform(s, 0, 0, s, (-vx + sx) * s, sy * s); const on = (x, r) => x > vx - r && x < vx + vw + r, g0 = Math.floor(vx / 1280) * 1280; for (let o = g0; o < vx + vw; o += 1280) cx.drawImage(IMG[L + '_g'], o, 636, 1281, 84);
  for (const q of lv.pits) if (on((q[0] + q[1]) / 2, q[1] - q[0])) inkPool(q[0], q[1]);
  for (const l of lv.ledges) if (on(l.x0 + 160, 260)) { const im = IMG[L + '_l' + l.k]; cx.save(); cx.shadowColor = '#0008'; cx.shadowBlur = 14; cx.shadowOffsetY = 10; cx.drawImage(im, l.x0 - 20, FLOOR - l.h - 14, (l.k ? 320 : 200) + 40, 84); cx.restore(); }
  if (on(lv.gate, 300)) { const all = lv.bits.every(b => b.got); if (all) glow('gold', lv.gate, FLOOR - 170, 300, .6 + .2 * Math.sin(clock * .1)); cx.save(); cx.translate(lv.gate, FLOOR + 6); cx.scale(.86, .86); part('ink', 'gate', 0, 0, 1.29); cx.restore(); if (lv.end) { const a = clamp(lv.end / 60, 0, 1); cx.globalAlpha = a; cx.save(); cx.translate(lv.gate, FLOOR + 2); const f = lv.nd.who; if (f !== 'curac') pose_('march_' + f, 'walk0', 0, -34, .74, .6, -1, a); cx.restore(); cx.globalAlpha = 1; } }
  for (const l of lv.lamps) if (!l.got && on(l.x, 60)) { glow('fire', l.x, FLOOR - l.y - 14, 90, .7); part('ink', 'flame' + Math.floor(clock / 7) % 3, l.x, FLOOR - l.y + 8 + 5 * Math.sin(clock * .08), 1.2 * 1.15); }
  for (const b of lv.bits) if (!b.got && on(b.x, 90)) { const y = FLOOR - b.y + 7 * Math.sin(clock * .07 + b.x); glow('ink', b.x, y, 190, .85); glow('gold', b.x, y, 90, .45); cx.save(); cx.translate(b.x, y); cx.rotate(.12 * Math.sin(clock * .05 + b.x)); lock(0, 0, 54, 0); cx.restore(); }
  for (const q of lv.zaps) if (q.n < 47) { const u = q.n / 46; glow('blue', q.x, FLOOR, 60 + 70 * u, .35 + .6 * u * (.7 + .3 * Math.sin(q.n * .9))); glow('blue', q.x, FLOOR - 40, 90 + 90 * u, .3 + .5 * u); cx.fillStyle = `rgba(200,225,255,${.4 + .5 * u})`; cx.beginPath(); cx.ellipse(q.x, FLOOR + 5, 50, 8, 0, 0, 7); cx.fill(); cx.lineWidth = 3; cx.strokeStyle = '#eaf4ff'; for (let i = 0; i < 4; i++) { const a = -2.5 + i * .63 + .2 * Math.sin(q.n * .8 + i * 2), l = 26 + 40 * u * Math.abs(Math.sin(q.n * .55 + i)); cx.beginPath(); cx.moveTo(q.x + 20 * Math.cos(a), FLOOR); cx.lineTo(q.x + (20 + l * .5) * Math.cos(a) + 6, FLOOR + l * .5 * Math.sin(a)); cx.lineTo(q.x + (20 + l) * Math.cos(a), FLOOR + l * Math.sin(a)); cx.stroke(); } }
  for (const e of lv.foes) if (on(e.x, 260)) drawFoe(e);
  for (const g of lv.globs) { glow('ink', g.x, FLOOR - g.y, 70, .6); cx.save(); cx.translate(g.x, FLOOR - g.y); cx.rotate(Math.atan2(-g.vy, g.vx)); part('fx', 'blob' + Math.floor(g.n / 5) % 3, 0, 0, FXU * 1.7); cx.restore(); }
  if (lv.pal && lv.trail.length) { const q = lv.trail[0], far = Math.abs(p.x - q[0]) > 30, y = Math.max(0, q[1]), X = far ? q[0] : p.x - p.face * 74; lv.px = lv.px === undefined ? X : lv.px + clamp(X - lv.px, -9, 9); lv.py = (lv.py || 0) + (y - (lv.py || 0)) * .3; const mv = Math.abs(X - lv.px) > 2 || q[3]; if (!wet(lv.px) || lv.py > 20) { cx.fillStyle = '#05020855'; cx.beginPath(); cx.ellipse(lv.px, FLOOR - lv.py + 5, 52, 7, 0, 0, 7); cx.fill(); } pose_('march_' + lv.pal, 'walk' + (mv ? Math.floor(lv.n / 4 + 3) % 8 : 0), lv.px, FLOOR - lv.py + 1, Q_ * .96, .6, q[2]); if (lv.pal === 'harr') glow('gold', lv.px + q[2] * 44, FLOOR - lv.py - 112, 170, .5 + .05 * Math.sin(clock * .2)); }
  { const f = floorAt(p); if (f > -100) { cx.fillStyle = '#05020877'; cx.beginPath(); cx.ellipse(p.x, FLOOR - f + 5, Math.max(20, 62 - (p.y - f) * .1), 8, 0, 0, 7); cx.fill(); } if (p.who === 'harr') glow('gold', p.x + p.face * 46, FLOOR - p.y - 112, 190, .55 + .05 * Math.sin(clock * .2)); if (!(p.inv > 0 && p.st !== 'dash' && clock % 8 < 3)) { cx.save(); cx.translate(p.x, FLOOR - p.y); cx.scale(p.face * Q_, Q_); part(p.sheet, p.an, 0, 0, PXU); cx.restore(); } }
  for (const q of lv.shots) { const w = POW[q.k], g = LIT[q.k]; cx.save(); cx.translate(q.x, FLOOR - q.y); cx.scale(q.d * .8, .8); part(w.s || 'fx', q.k + (w.f > 1 ? Math.floor(q.n / 4) % w.f : ''), 0, 0, w.z); cx.restore(); if (g) glow(g[0], q.x, FLOOR - q.y - g[2] * .7, g[1], .5); }
  for (const q of lv.zaps) if (q.n > 45 && q.n < 60) { glow('blue', q.x, FLOOR - 260, 330, .8 * (1 - (q.n - 45) / 16)); cx.globalAlpha = clamp((60 - q.n) / 8, 0, 1); part('ink', 'zap' + (q.i + Math.floor(q.n / 4)) % 3, q.x, FLOOR + 6, .93); cx.globalAlpha = 1; }
  for (const f of fx) { const i = Math.min(2, Math.floor(f.n / 6)); if (f.n > 17) continue; cx.save(); cx.translate(f.x, f.y); cx.scale((f.d || 1) * (f.s || 1), f.s || 1); part('fx', f.k + i, 0, 0, FXU); cx.restore(); if (f.k === 'burst') glow('fire', f.x, f.y, 170, .7 * (1 - f.n / 18)); }
  for (const b of bits) { cx.save(); cx.translate(b.x, b.y); cx.rotate(b.a); cx.globalAlpha = clamp((60 - b.n) / 20, 0, 1); cx.fillStyle = b.c; cx.fillRect(-b.s * .7, -b.s * .5, b.s * 1.4, b.s); cx.restore(); }
  for (const w of words) { const z = (w.n < 5 ? .5 + w.n * .14 : 1.05) * .7; cx.save(); cx.globalAlpha = clamp((34 - w.n) / 10, 0, 1); cx.translate(w.x, w.y - w.n); cx.rotate(w.r); cx.scale(z, z); part('fx', 'w_' + w.k, 0, 0, FXU); cx.restore(); }
  cx.setTransform(s, 0, 0, s, 0, 0); weather(); roll(IMG[L + '_c'], 1.25, 642, 80); shade(0, 0, vw, 720, .55); if (flash > 0 && !calm) { cx.fillStyle = `rgba(255,226,170,${flash * .025})`; cx.fillRect(0, 0, vw, 720); }
  levelHud(dpr, vx, vw);
}
function lock(x, y, z, open) {      // an ink lock: a violet blot with a brass padlock in it; open once it is smashed
  cx.save(); cx.translate(x, y); const s = z / 40; cx.scale(s, s); cx.shadowColor = '#000c'; cx.shadowBlur = 10; cx.shadowOffsetY = 4;
  cx.fillStyle = open ? '#2a1238' : '#12051c'; cx.beginPath(); for (let a = 0; a <= 14; a++) { const A = a / 14 * Math.PI * 2, r = 30 + 5 * Math.sin(a * 2.3 + 1) + (a % 3 ? 0 : 4); cx[a ? 'lineTo' : 'moveTo'](Math.cos(A) * r, Math.sin(A) * r + 4); } cx.closePath(); cx.fill(); cx.shadowColor = 'transparent';
  cx.strokeStyle = open ? '#b98cf0' : '#7a3ad0'; cx.lineWidth = 3; cx.stroke();
  cx.strokeStyle = open ? '#ffe2a0' : '#c89a48'; cx.lineWidth = 6; cx.beginPath(); if (open) cx.arc(9, -16, 11, Math.PI * 1.05, -.1); else cx.arc(0, -8, 11, Math.PI, 0); cx.stroke();
  cx.fillStyle = open ? '#ffd98a' : '#b8863a'; cx.fillRect(-15, -8, 30, 24); cx.fillStyle = '#ffffff30'; cx.fillRect(-15, -8, 30, 5);
  cx.fillStyle = '#2a1216'; cx.beginPath(); cx.arc(0, 1, 4, 0, 7); cx.fill(); cx.fillRect(-2, 1, 4, 9); cx.restore(); }
function piece(t, x, y, z, bright) { cx.font = z + 'px Title'; const w = Math.max(z * .9, cx.measureText(t).width); cx.save(); cx.shadowColor = '#000b'; cx.shadowBlur = 8; cx.shadowOffsetY = 4; strip(cx, x - w / 2 - z * .4, y - z * .78, w + z * .8, z * 1.56, bright ? '#ecd6a8' : '#c4a878', t.length + z); cx.restore(); write(t, x, y + z * .36, z, 'Title', '#2a1216', 'center'); return w; }
function inkPool(a, b) {
  const w = b - a; cx.save(); cx.beginPath(); cx.moveTo(a - 4, 640); cx.lineTo(a + 8, 662); cx.lineTo(a, 690); cx.lineTo(a + 10, 726); cx.lineTo(b - 10, 726); cx.lineTo(b, 692); cx.lineTo(b - 9, 664); cx.lineTo(b + 4, 640); cx.closePath(); cx.fillStyle = '#0b0412'; cx.fill(); cx.clip();
  for (const [y, c, l] of [[664, '#160620', '#8a4ad8'], [686, '#24103a', '#4a2478']]) { cx.beginPath(); cx.moveTo(a - 10, 740); for (let x = a - 10; x <= b + 10; x += 8) cx.lineTo(x, y + 5 * Math.sin(x * .045 + clock * .05 + y) + 3 * Math.sin(x * .1 - clock * .04)); cx.lineTo(b + 10, 740); cx.closePath(); cx.fillStyle = c; cx.fill(); cx.lineWidth = 4; cx.strokeStyle = l; cx.stroke(); } cx.restore(); glow('ink', a + w / 2, 676, w * .7, .35);
}
function drawFoe(e) {
  const x = e.x, y = FLOOR - e.y, jig = e.hurt > 0 ? 4 * Math.sin(clock * 1.9) : 0;
  if (e.k === 'hand') { const u = e.st === 'up' ? 1 - (1 - clamp(e.n / 18, 0, 1)) ** 3 : e.st === 'down' ? 1 - clamp(e.n / 20, 0, 1) : 0; if (e.st === 'wait') { cx.save(); cx.translate(x, FLOOR + 8); cx.scale(.34, .34); cx.globalAlpha = .85; part('fx', 'pool', 0, 0, FXU); cx.restore(); return; } drawGrab({x: x + jig, st: e.st === 'up' ? 1 : 2, n: e.st === 'up' ? e.n : 14 + e.n, half: 1}); return; }
  cx.fillStyle = '#05020866'; cx.beginPath(); cx.ellipse(x, FLOOR + 5, {scr: 46, wolf: 70, well: 48}[e.k] || 34, 7, 0, 0, 7); cx.fill(); if (e.st === 'wind') glow('ink', x, y - ({scr: 190, wolf: 70, well: 130}[e.k] || 0), 130, .9); cx.save(); cx.translate(x + jig, y);
  if (e.k === 'blot') { const z = 1.02; cx.scale(e.face * z, z); part('ink', 'blot' + Math.floor(e.n / 6) % 4, 0, 8, 1.29); }
  if (e.k === 'nib') { cx.scale(e.face * .72, .72); if (e.st === 'dive') cx.rotate(clamp(-e.dy * .07, -.6, .9) * (e.n < 20 ? 1 : -.6)); part('ink', 'nib' + (e.st === 'wind' ? 0 : Math.floor(e.n / 4) % 4), 0, 0, 1.29); }
  if (e.k === 'scr') { cx.scale(e.face * .68, .68); part('ink', e.hurt > 0 ? 'scrh0' : e.st === 'wind' ? 'scra0' : e.st === 'cut' ? (e.n < 10 ? 'scra1' : 'scra2') : 'scr' + Math.floor(e.n / 8) % 4, 0, 0, 1.2); }
  if (e.k === 'wolf') { cx.scale(e.face * .92, .92); part('ink', e.st === 'wind' || e.st === 'rest' ? 'wolfc0' : e.y > 6 ? 'wolfl0' : 'wolf' + Math.floor(e.n / (e.st === 'run' ? 3 : 7)) % 4, e.st === 'wind' ? 2 * Math.sin(clock * 1.7) : 0, 2, 1.29); }
  if (e.k === 'well') { cx.scale(.96, .96); part('ink', e.st === 'wind' && e.n > 12 ? 'wells0' : 'well' + Math.floor(clock / 9) % 3, 0, 4, 1.29); }
  cx.restore();
}
function levelHud(dpr, vx, vw) {
  const fw = portrait ? 760 : 1000, k = W / fw * dpr, fh = fw / VA, p = lv.p; cx.setTransform(k, 0, 0, k, 0, 0); medal(p.who, 46, 44, 38, 0);
  for (let i = 0; i < lv.full; i++) { const x = 108 + i * 34, on = i < lv.life; cx.globalAlpha = on ? 1 : .28; part('ink', on ? 'flame' + Math.floor(clock / 8 + i) % 3 : 'flame0', x, 44, 1.2 * 1.75); cx.globalAlpha = 1; }
  strip(cx, 92, 62, 190, 20, '#8a6a4a', 9); strip(cx, 95, 65, 184, 14, '#160620', 8); if (p.gauge > 2) { strip(cx, 95, 65, 184 * p.gauge / 100, 14, p.gauge >= 25 ? '#e0761e' : '#6a4a2a', 7); } write('Power', 94, 102, 17, 'Cap', '#f5e9cf');
  const z = portrait ? 30 : 28, W_ = lv.name.map(() => z * 1.9), tot = W_.reduce((a, b) => a + b, 0); let x = portrait ? fw / 2 - tot / 2 : fw - tot - 14; const y = portrait ? 142 : 40;
  lv.name.forEach((t, i) => { const b = lv.bits.find(q => q.i === i), w = W_[i]; if (b && b.got) { const u = clamp((lv.n - b.got) / 26, 0, 1), e = ease(u), sx = (b.x - vx) / vw * fw, sy = (FLOOR - b.y) / 720 * fh; lock(sx + (x + w / 2 - sx) * e, sy + (y - sy) * e, z * 1.1 * (1 + .7 * (1 - e)), 1); } else { cx.globalAlpha = .55; lock(x + w / 2, y, z * 1.1, 0); cx.globalAlpha = 1; } x += w; });
  const miss = lv.bits.filter(b => !b.got).sort((a, b) => Math.abs(a.x - p.x) - Math.abs(b.x - p.x))[0], goal_ = miss ? miss.x : lv.gate; if (!lv.end && (goal_ < vx - 20 || goal_ > vx + vw + 20)) { const r = goal_ > vx + vw, X = r ? fw - 40 : 40, Y = fh * .5, j = 6 * Math.sin(clock * .12); glow('gold', X, Y, 60, .6); cx.fillStyle = '#ffc45a'; cx.beginPath(); cx.moveTo(X + (r ? 22 : -22) + j, Y); cx.lineTo(X + (r ? -12 : 12) + j, Y - 24); cx.lineTo(X + (r ? -4 : 4) + j, Y); cx.lineTo(X + (r ? -12 : 12) + j, Y + 24); cx.closePath(); cx.fill(); }
  if (lv.tipN > 0 && lv.tip) { const a = clamp(lv.tipN / 20, 0, 1); let zt = portrait ? 28 : 24; cx.font = zt + 'px Cap'; const words_ = lv.tip.split(' '), lines = ['']; for (const w of words_) { const n = lines[lines.length - 1]; if (cx.measureText(n + ' ' + w).width > Math.min(fw - 90, 640)) lines.push(w); else lines[lines.length - 1] = n ? n + ' ' + w : w; } const w = Math.max(...lines.map(l => cx.measureText(l).width)) + 50, h = lines.length * zt * 1.24 + 20, Y = portrait ? 186 : 92; cx.globalAlpha = a; strip(cx, fw / 2 - w / 2, Y, w, h, '#1c0c12e6', 5); lines.forEach((l, i) => write(l, fw / 2, Y + 8 + zt * (i * 1.24 + 1), zt, 'Cap', '#ffe2b0', 'center')); cx.globalAlpha = 1; }
  if (paused) { cx.fillStyle = '#0a0410b0'; cx.fillRect(0, 0, fw, fh); write('Paused', fw / 2, fh / 2, 54, 'Title', '#f5e9cf', 'center'); }
}

// ---------- the ride: Alexander's horse, a storm, and ink across the road ----------
const RIDE = ['flames', 'pit', 'thorn', 'arc', 'wolf', 'pit', 'nib', 'arc', 'thorn', 'wolf', 'pit', 'flames', 'nib', 'thorn', 'arc', 'wolf', 'thorn', 'arc', 'pit', 'wolf', 'nib', 'arc'];
async function startRide(after) {
  mode = 'load'; ride = {}; $('#mapui').hidden = true; $('#load').hidden = false; $('#load h1').textContent = 'The ride'; $('#lt').textContent = 'Saddling Bucephalus'; $('#top').style.visibility = 'hidden';
  const L = CH[adv.c].land, land_ = ['s', 'a', 'b', 'g', 'c'].map(q => L + '_' + q); only(['fx', 'ui', 'ink', 'ride', ...land_]);
  try { await need([...sheets('fx'), ...sheets('ui'), ...sheets('ink'), ...sheets('ride'), ...land_.map((q, i) => [q, q + (i ? '.webp' : '.jpg')])]); } catch (e) { $('#lt').textContent = `A drawing did not load (${e.message}). Check your connection, then tap here.`; $('#load').onclick = () => { $('#load').onclick = null; startRide(after); }; return; }
  const r = ride = {after, L, n: 0, x: 0, v: 8.4, y: 0, vy: 0, cool: 0, up: 0, dim: 0, got: 0, total: 0, hits: 0, pits: [], lamps: [], foes: [], zaps: [], zapN: 200, over: 0, seen: {}, tip: '', tipN: 0}; let x = 1300;
  for (const k of RIDE) {
    if (k === 'flames') for (let i = 0; i < 4; i++) r.lamps.push({x: x + i * 90, y: 90}); if (k === 'arc') for (let i = 0; i < 5; i++) r.lamps.push({x: x - 180 + i * 90, y: 150 + 95 * Math.sin((i + .5) * Math.PI / 5)});
    if (k === 'pit') { r.pits.push([x - 105, x + 105]); for (let i = 0; i < 3; i++) r.lamps.push({x: x - 80 + i * 80, y: 205 + (i === 1 ? 25 : 0)}); }
    if (k === 'thorn' || k === 'wolf' || k === 'nib') r.foes.push({k, x, y: k === 'nib' ? 235 : 0, n: Math.floor(rnd(0, 40))}); x += k === 'arc' ? 470 : 620;
  }
  r.total = r.lamps.length; r.len = x + 500; lv = null; fx = []; bits = []; words = []; motes = []; shake = flash = hold = 0; stage = L; for (const q in tap) tap[q] = 0; key.held = false;
  $('#load').hidden = true; $('#top').style.visibility = ''; $('#pause').hidden = false; $('#pad').style.display = touch ? 'block' : 'none'; mode = 'ride'; sized(); Snd.music(true, 'bamboo'); rideTip('go', touch ? 'Jump over ink and thorns. Hold it to jump farther. Light burns wolves.' : 'Space jumps over ink and thorns. Hold it to jump farther. J burns wolves.', 330);
}
function rideTip(id, t, n = 220) { if (ride.seen[id]) return; ride.seen[id] = 1; ride.tip = t; ride.tipN = n; }
function rideTick() {
  const r = ride, held = key.up || key.block || key.held || stick.y < -.5, wants = held && !r.was || tap.hop > 0, light = ['punch', 'kick', 'slash', 'power'].some(k => tap[k] > 0); r.was = held; if (tap.hop > 0) tap.hop--;
  if (hold > 0) { hold--; return; } r.n++; if (r.tipN > 0) r.tipN--; if (shake > 0) shake--; if (flash > 0) flash--; if (r.dim > 0) r.dim--; if (r.cool > 0) r.cool--; if (r.up > 0) r.up--;
  for (const f of fx) f.n++; fx = fx.filter(f => f.n < 21); for (const b of bits) { b.n++; b.x += b.vx; b.y += b.vy; b.vy += .6; b.a += b.va; if (b.y > FLOOR + 10) { b.y = FLOOR + 10; b.vx *= .5; b.vy = 0; b.va = 0; } } bits = bits.filter(b => b.n < 60);
  const go_ = r.over ? Math.max(2.5, 8.4 - r.over * .06) : r.dim > 0 ? 6 : 8.4 + Math.min(1.8, r.n / 900); r.v += (go_ - r.v) * .08; r.x += r.v; r.gait = (r.gait || 0) + r.v * .0165;
  if (wants && r.y <= 0 && !r.sunk) { r.vy = 15.6; r.y = 1; tap.hop = 0; Snd.play('jump'); fx.push({k: 'dust', n: 0, x: r.x - 60, y: FLOOR + 6, s: .9}); }
  if (r.y > 0 || r.vy > 0) { r.y += r.vy; r.vy -= held && r.vy > 0 ? .62 : .98; if (r.y <= 0) { r.y = 0; r.vy = 0; Snd.play('land'); fx.push({k: 'dust', n: 0, x: r.x, y: FLOOR + 6, s: .9}); } } else if (r.n % 11 === 0) Snd.play('hoof');
  if (light && r.cool <= 0) { r.cool = 40; r.up = 26; Snd.play('cast'); for (const k in tap) if (k !== 'hop') tap[k] = 0; }
  const ow = x => { if (r.dim > 40) return; r.dim = 80; r.hits++; r.got = Math.max(0, r.got - 2); shake = 14; hold = 6; Snd.play('kick'); Snd.play('ink'); fx.push({k: 'ink', n: 0, x, y: FLOOR - r.y - 120, s: 1.3}); scatter(x, FLOOR - r.y - 120, 'ink', 20, -1); if (navigator.vibrate) try { navigator.vibrate(60); } catch (e) { /* no vibration here */ } };
  for (const l of r.lamps) if (!l.got && Math.abs(l.x - r.x) < 105 && l.y > r.y - 20 && l.y < r.y + 290) { l.got = 1; r.got++; if (r.got % 3 === 1) Snd.play('burn'); scatter(l.x, FLOOR - l.y, 'fire', 7, 1); }
  for (const q of r.pits) if (r.y <= 0 && r.x > q[0] + 26 && r.x < q[1] - 26 && !q.hit) { q.hit = 1; r.vy = 11; r.y = 2; ow(r.x); }
  for (const e of r.foes) {
    if (e.dead) continue; const d = e.x - r.x; if (d > 1000 || d < -500) continue; e.n++; if (e.k === 'wolf') e.x -= 3.2; if (e.k === 'nib') { e.x -= 1.5; e.y = 250 + 12 * Math.sin(e.n * .07); }
    if (d < 620) rideTip(e.k, {thorn: 'Thorns of ink. Jump.', wolf: touch ? 'A wolf. Press Light when it is close, or jump over it.' : 'A wolf. Press J when it is close, or jump over it.', nib: 'A pen flies at head height. Stay on the ground, or burn it.'}[e.k], 150);
    if (r.up > 6 && d > -20 && d < 330 && e.k !== 'thorn') { e.dead = 1; r.got++; Snd.play('burn'); fx.push({k: 'burst', n: 0, x: e.x, y: FLOOR - e.y - 80, s: 1.2}); scatter(e.x, FLOOR - e.y - 70, 'fire', 18, 1); continue; }
    if (Math.abs(d) < (e.k === 'nib' ? 70 : 86) && (e.k === 'nib' ? r.y > 34 : r.y < (e.k === 'thorn' ? 62 : 84)) && !e.hit) { e.hit = 1; ow(e.x); if (e.k !== 'thorn') e.dead = 1; }
  }
  r.total = r.lamps.length + r.foes.filter(e => e.k !== 'thorn').length;
  if (--r.zapN <= 0) { r.zapN = rnd(130, 280); r.zaps.push({x: rnd(.1, .95), n: 0, i: Math.floor(rnd(0, 3)), z: rnd(.5, .8)}); flash = 5; Snd.play('zap', .3); } for (const q of r.zaps) q.n++; r.zaps = r.zaps.filter(q => q.n < 18);
  if (!r.over && r.x > r.len - 700) { r.over = 1; Snd.play('win'); } if (r.over) { r.over++; if (r.over === 90) rideDone(); }
}
function rideDone() {
  const r = ride, u = clamp(r.got / r.total, 0, 1), b = Math.round(40 * u); $('#pause').hidden = true; $('#pad').style.display = 'none'; const q = pickOne('qalex', SAID.alex.q);
  $('#road').hidden = false; $('#road').classList.remove('done'); $('#lift').hidden = $('#rskip').hidden = true; $('#rgo').hidden = false; $('#rq').innerHTML = `<span>${q[0]}</span><small>${FULL.alex}, ${q[1]}</small>`;
  $('#rt').textContent = `You brought ${r.got} of ${r.total} flames through the storm${r.hits ? '' : ' and the ink never touched you'}.${b ? ' That light goes into the next fight.' : ''}`; $('#rgo').innerHTML = '<button class="torn hot" id="rn">Back to the book</button>'; $('#rn').onclick = () => { Snd.music(false); $('#road').hidden = true; r.after(b); }; $('#rn').focus({preventScroll: true});
}
function drawRide(dpr) {
  const r = ride; if (!r.L) return; const vh = 720, vw = Math.min(1280, vh * VA), s = W / vw * dpr, L = r.L, vx = r.x - vw * .3, sx = calm ? 0 : shake * .7 * Math.sin(clock * 2.3), sy = calm ? 0 : shake * .5 * Math.cos(clock * 2.9); camX = 640;
  cx.setTransform(s, 0, 0, s, 0, 0); cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high'; cx.drawImage(IMG[L + '_s'], -(1280 - vw) * clamp(r.x / r.len, 0, 1), 0, 1280, 720);
  for (const q of r.zaps) { const X = q.x * vw; glow('blue', X, 260, 360, .7 * (1 - q.n / 18)); cx.globalAlpha = clamp((18 - q.n) / 9, 0, 1); cx.save(); cx.translate(X, 560); cx.scale(q.z, q.z); part('ink', 'zap' + (q.i + Math.floor(q.n / 5)) % 3, 0, 0, .93); cx.restore(); cx.globalAlpha = 1; }
  const roll = (im, sp, y, h) => { let o = -(((vx * sp) % 1280) + 1280) % 1280; for (; o < vw; o += 1280) cx.drawImage(im, o, y, 1281, h); }; roll(IMG[L + '_a'], .2, 150, 570); cx.fillStyle = 'rgba(20,8,30,.16)'; cx.fillRect(0, 0, vw, 720); roll(IMG[L + '_b'], .5, 0, 720); { const g = cx.createLinearGradient(0, 300, 0, 660); g.addColorStop(0, 'rgba(14,6,22,0)'); g.addColorStop(1, 'rgba(14,6,22,.5)'); cx.fillStyle = g; cx.fillRect(0, 300, vw, 360); }
  cx.setTransform(s, 0, 0, s, (-vx + sx) * s, sy * s); const on = (x, q) => x > vx - q && x < vx + vw + q; for (let o = Math.floor(vx / 1280) * 1280; o < vx + vw; o += 1280) cx.drawImage(IMG[L + '_g'], o, 636, 1281, 84);
  for (const q of r.pits) if (on(q[0] + 100, 200)) inkPool(q[0], q[1]);
  for (const l of r.lamps) if (!l.got && on(l.x, 60)) { glow('fire', l.x, FLOOR - l.y - 14, 80, .65); part('ink', 'flame' + Math.floor(clock / 7 + l.x) % 3, l.x, FLOOR - l.y + 8, 1.2 * 1.25); }
  for (const e of r.foes) if (!e.dead && on(e.x, 200)) { if (e.k === 'thorn') thorns(e.x); else drawFoe({k: e.k, x: e.x, y: e.y, n: e.n, face: -1, st: e.k === 'wolf' ? 'run' : 'walk', hurt: 0}); }
  // the horse, then Harriet on his back. She rises and falls with him
  const Z = .82, g = r.gait * 8 % 8, i = Math.floor(g), a = i * Math.PI / 4, jump = r.y > 0, up = r.up > 0 || jump && r.vy > 6, bob = jump ? 0 : 14 * Math.abs(Math.sin(a)), lean = jump ? clamp(-r.vy * .018, -.26, .22) : -.05 * Math.sin(a), y = FLOOR - r.y, blink = r.dim > 40 && clock % 8 < 3;
  cx.fillStyle = '#05020877'; cx.beginPath(); cx.ellipse(r.x, FLOOR + 5, Math.max(50, 150 - r.y * .3), 10, 0, 0, 7); cx.fill(); const lx = r.x + (up ? 62 : 74) * Z, ly = y - (up ? 460 : 350) * Z + 40; glow('gold', lx, ly, up ? 330 : 190, (r.dim > 0 ? .25 : up ? .95 : .55) + .05 * Math.sin(clock * .2));
  if (!blink) { cx.save(); cx.translate(r.x, y + 10); cx.scale(Z, Z); if (jump) cx.rotate(lean); part('ride', jump ? (r.vy > 0 ? 'leap0' : 'leap1') : 'steed' + i, 0, 0, 1.2); cx.save(); cx.translate(-6, -bob - 182); cx.rotate(jump ? 0 : lean); part('ride', up ? 'rider1' : 'rider0', 0, 143, 1.2); cx.restore(); cx.restore(); }
  if (r.up > 0) { glow('gold', r.x + 190, FLOOR - 120, 260 * (1 - r.up / 40), .6 * r.up / 26); }
  for (const f of fx) { const q = Math.min(2, Math.floor(f.n / 6)); if (f.n > 17) continue; cx.save(); cx.translate(f.x, f.y); cx.scale(f.s || 1, f.s || 1); part('fx', f.k + q, 0, 0, FXU); cx.restore(); }
  for (const b of bits) { cx.save(); cx.translate(b.x, b.y); cx.rotate(b.a); cx.globalAlpha = clamp((60 - b.n) / 20, 0, 1); cx.fillStyle = b.c; cx.fillRect(-b.s * .7, -b.s * .5, b.s * 1.4, b.s); cx.restore(); }
  cx.setTransform(s, 0, 0, s, 0, 0); if (flash > 0 && !calm) { cx.fillStyle = `rgba(190,215,255,${flash * .03})`; cx.fillRect(0, 0, vw, 720); } weather(); roll(IMG[L + '_c'], 1.35, 632, 100); shade(0, 0, vw, 720, .6);
  const fw = portrait ? 760 : 1000, k = W / fw * dpr, fh = fw / VA; cx.setTransform(k, 0, 0, k, 0, 0); part('ink', 'flame' + Math.floor(clock / 8) % 3, 34, 50, 1.2 * 1.3); write(`${r.got}`, 62, 48, 36, 'Title', '#ffd98a');
  const bw = Math.min(360, fw * .4), bx_ = fw - bw - 24; strip(cx, bx_ - 4, 24, bw + 8, 16, '#8a6a4a', 4); strip(cx, bx_, 27, bw, 10, '#160620', 5); strip(cx, bx_, 27, Math.max(4, bw * clamp(r.x / (r.len - 700), 0, 1)), 10, '#ffb040', 6);
  if (r.tipN > 0 && r.tip) { const a_ = clamp(r.tipN / 20, 0, 1), zt = portrait ? 28 : 24; cx.font = zt + 'px Cap'; const L_ = ['']; for (const w of r.tip.split(' ')) { const n = L_[L_.length - 1]; if (cx.measureText(n + ' ' + w).width > Math.min(fw - 90, 640)) L_.push(w); else L_[L_.length - 1] = n ? n + ' ' + w : w; } const w = Math.max(...L_.map(l => cx.measureText(l).width)) + 50, h = L_.length * zt * 1.24 + 20, Y = portrait ? 96 : 74; cx.globalAlpha = a_; strip(cx, fw / 2 - w / 2, Y, w, h, '#1c0c12e6', 5); L_.forEach((l, q) => write(l, fw / 2, Y + 8 + zt * (q * 1.24 + 1), zt, 'Cap', '#ffe2b0', 'center')); cx.globalAlpha = 1; }
  if (paused) { cx.fillStyle = '#0a0410b0'; cx.fillRect(0, 0, fw, fh); write('Paused', fw / 2, fh / 2, 54, 'Title', '#f5e9cf', 'center'); }
}
function thorns(x) {      // a knot of ink thorns across the road
  glow('ink', x, FLOOR - 40, 120, .45); cx.save(); cx.translate(x, FLOOR + 8); cx.lineJoin = 'round'; for (const [w, c] of [[6, '#8a4ad8'], [0, '#1b0826']]) { cx.fillStyle = cx.strokeStyle = c; cx.lineWidth = w; for (let i = -3; i <= 3; i++) { const h = 92 - Math.abs(i) * 14 + 5 * Math.sin(clock * .09 + i), b = i * 19, t = b + i * 13; cx.beginPath(); cx.moveTo(b - 13, 0); cx.quadraticCurveTo(b - 7 + i * 3, -h * .5, t, -h); cx.quadraticCurveTo(b + 9 + i * 5, -h * .45, b + 13, 0); cx.closePath(); if (w) cx.stroke(); cx.fill(); for (const q of [.35, .62]) { const X = b + (t - b) * q * q, Y = -h * q, d = (i + 4) % 2 ? 1 : -1; cx.beginPath(); cx.moveTo(X, Y + 7); cx.lineTo(X + d * 21, Y - 13); cx.lineTo(X + d * 3, Y - 7); cx.closePath(); if (w) cx.stroke(); cx.fill(); } } } cx.restore();
}
