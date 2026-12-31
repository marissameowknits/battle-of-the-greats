// Battle of the Greats: the paper fight. The adventure around it is in adventure.js
const $ = q => document.querySelector(q), cv = $('#c'), cx = cv.getContext('2d');
const FLOOR = 660, GS = .86, PXU = .888, FXU = 1.2;         // floor height, fighter size, pixels per unit on the sheets
const WHO = {      // everyone in the game: name, short name, she or he, home, small power, full power
  caesar: ['Julius Caesar', 'Caesar', 'He', 'rome', 'spear', 'legion'], cleo: ['Cleopatra', 'Cleopatra', 'She', 'nile', 'asp', 'wave'], joan: ['Joan of Arc', 'Joan', 'She', 'castle', 'fire', 'blaze'],
  tomoe: ['Tomoe Gozen', 'Tomoe', 'She', 'snow', 'arrow', 'rain'], musa: ['Mansa Musa', 'Musa', 'He', 'mali', 'coin', 'dune'], leo: ['Leonardo da Vinci', 'Leonardo', 'He', 'hall', 'glider', 'tank'], curac: ['The Narrator', 'the Narrator', 'He', 'throne', 'blob', 'hand'],
  harr: ['Harriet Tubman', 'Harriet', 'She', 'road', 'star', 'train'], rames: ['Ramesses II', 'Ramesses', 'He', 'temple', 'scarab', 'chariot'], spart: ['Spartacus', 'Spartacus', 'He', 'arena', 'chain', 'rebels'],
  nero: ['Nero', 'Nero', 'He', 'fire', 'note', 'burn'], beard2: ['Blackbeard', 'Blackbeard', 'He', 'deck', 'keg', 'pship'], neil: ['Neil Armstrong', 'Armstrong', 'He', 'moon', 'rock', 'lander'],
  sunt: ['Sun Tzu', 'Sun Tzu', 'He', 'bamboo', 'slip', 'stone'], alex: ['Alexander the Great', 'Alexander', 'He', 'babylon', 'knot', 'cavalry'], boud: ['Boudica', 'Boudica', 'She', 'fort', 'hare', 'warcart'], wuze: ['Wu Zetian', 'Wu Zetian', 'She', 'palace', 'mace', 'phoenix'],
  shak: ['William Shakespeare', 'Shakespeare', 'He', 'globe', 'skull', 'tempest'], curi: ['Marie Curie', 'Curie', 'She', 'lab', 'orb', 'xcar'], frid: ['Frida Kahlo', 'Frida', 'She', 'casa', 'paint', 'bloom'], tesl: ['Nikola Tesla', 'Tesla', 'He', 'coils', 'spark', 'coil']
};
const FULLP = {caesar: 'March of the legion', cleo: 'The Nile stands up', joan: 'The banner burns', tomoe: 'A sky of arrows', musa: 'A river of gold', leo: 'The armored car', curac: 'The last word', harr: 'Never off the track', rames: 'The charge at Kadesh', spart: 'Seventy broke out', nero: 'His song for Rome', beard2: 'The black sail', neil: 'The Eagle lands', sunt: 'A stone down the mountain', alex: 'The Companions charge', boud: 'The queen’s chariot', wuze: 'The phoenix takes wing', shak: 'The Tempest', curi: 'The little Curies', frid: 'Everything blooms', tesl: 'A storm indoors'};
const CAST = ['caesar', 'cleo', 'joan', 'tomoe', 'musa', 'leo', 'harr', 'rames', 'spart', 'nero', 'beard2', 'neil', 'sunt', 'alex', 'boud', 'wuze', 'shak', 'curi', 'frid', 'tesl'], OPEN = CAST.slice(0, 7), FRONT = {rome: 'rome', nile: 'nile', castle: 'castle', snow: 'snow', mali: 'mali', hall: 'hall', throne: 'throne', temple: 'mali', arena: 'rome', fire: 'rome', babylon: 'mali', fort: 'castle', bamboo: 'bamboo', globe: 'curtain', casa: 'casa', lab: 'hall'}, NAME = {}, FULL = {}; for (const k in WHO) { FULL[k] = WHO[k][0]; NAME[k] = WHO[k][1]; }
const V = 8;      // release number, so phones keep the files they already have
const PLAY = {fight: 1, level: 1, ride: 1};
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), ease = u => u * u * (3 - 2 * u), rnd = (a, b) => a + Math.random() * (b - a);
const IMG = {};
let W = 1280, H = 720, VA = 16 / 9, mode = 'load', me = 'caesar', level = 1, clock = 0, portrait = false, short = false;

// ---------- moves: [drawing, ticks], when it hits, where it hits, and what it does ----------
const MV = {
  punch: {f: [['punch0', 3], ['punch1', 5], ['punch2', 4], ['punch3', 4]], on: 3, off: 8, box: [40, 178, 215, 300], dmg: 5, stun: 15, push: 5, hit: 'hit', word: 'crack', snd: 'punch', next: ['punch2', 'kick', 'slash', 'power']},
  punch2: {f: [['punch20', 3], ['punch21', 5], ['punch22', 4], ['punch23', 5]], on: 3, off: 8, box: [30, 165, 210, 345], dmg: 6, stun: 17, push: 6, hit: 'hit', word: 'crack', snd: 'punch', next: ['kick', 'slash', 'power']},
  kick: {f: [['kick0', 5], ['kick1', 6], ['kick2', 5], ['kick3', 6]], on: 5, off: 11, box: [40, 205, 120, 240], dmg: 8, stun: 19, push: 10, hit: 'gut', word: 'thud', snd: 'kick', next: ['slash', 'power']},
  slash: {f: [['slash0', 5], ['slash1', 7], ['slash2', 5], ['slash3', 6], ['slash4', 6], ['slash5', 6]], on: 12, off: 18, box: [30, 262, 130, 320], dmg: 14, stun: 26, push: 13, hit: 'hit', word: 'slash', snd: 'slash', arc: true, down: true, next: ['power']},
  low: {f: [['low0', 5], ['low1', 7], ['low2', 7]], on: 5, off: 11, box: [40, 205, 0, 80], dmg: 7, stun: 20, push: 6, hit: 'gut', word: 'thud', snd: 'kick', trip: true, next: ['power']},
  air: {f: [['air0', 4], ['air1', 30]], on: 4, off: 26, box: [20, 185, 60, 200], dmg: 9, stun: 22, push: 9, hit: 'hit', word: 'thud', snd: 'kick', next: []},
  cast: {f: [['cast0', 10], ['cast1', 8], ['cast2', 16]], shoot: 11, dmg: 11, next: []},
  super: {f: [['super0', 14], ['super1', 22], ['super2', 34]], shoot: 38, dmg: 0, next: []}
};
for (const m of Object.values(MV)) m.len = m.f.reduce((a, q) => a + q[1], 0);

// ---------- their own words. q is what they said and where it comes from. x is the same line after the Narrator edits it: [before, crossed out, written in, after] ----------
const SAID = {
  caesar: {q: [['I came, I saw, I conquered.', 'reported by Suetonius'], ['I would rather be first here than second in Rome.', 'reported by Plutarch'], ['The die is cast!', 'reported by Suetonius']], x: [['I came, I saw, I', 'conquered', 'obeyed', ''], ['The die is', 'cast', 'mine now', '']]},
  cleo: {q: [['I will not be led in triumph!', 'reported by Livy'], ['I am fire and air!', 'Shakespeare’s Cleopatra'], ['Give me my robe, put on my crown.', 'Shakespeare’s Cleopatra']], x: [['I will', 'not', '', 'be led in triumph'], ['I am', 'fire and air', 'ink and paper', '']]},
  joan: {q: [['It was for this that I was born.', 'testimony from her retrial, 1456'], ['Act, and God will act.', 'attributed to Joan'], ['The soldiers will fight, and God will give the victory.', 'testimony from her retrial, 1456']], x: [['It was for this that I was', 'born', 'written', '']]},
  tomoe: {q: [['If only I could find a worthy foe!', 'The Tale of the Heike'], ['Watch my last fight!', 'The Tale of the Heike, shortened']], x: [['If only I could find a worthy', 'foe', 'master', ''], ['Watch my last', 'fight', 'page', '']]},
  musa: {q: [['I came for the Pilgrimage and nothing else.', 'reported by al-Umari']], x: [['I came for', 'the Pilgrimage and', '', 'nothing']]},
  leo: {q: [['Iron rusts from disuse.', 'his notebooks'], ['Experience does not err. Only your judgments err!', 'his notebooks'], ['Necessity is the mistress and guide of nature.', 'his notebooks']], x: [['Iron rusts from', 'disuse', 'freedom', ''], ['', 'Necessity', 'My ink', 'is the guide of nature']]},
  rames: {q: [['I charged all countries, while I was alone!', 'his account of Kadesh, carved on temple walls'], ['King of kings am I!', 'a statue’s inscription, reported by Diodorus'], ['Let him surpass one of my works!', 'a statue’s inscription, reported by Diodorus']], x: [['', 'King of kings', 'Ink on paper', 'am I'], ['I charged all countries, while I was', 'alone', 'told to', '']]},
  spart: {q: [['If I win, I will have plenty of horses. If I lose, I will need none.', 'the idea of what he said, from Plutarch']], x: [['If I', 'win, I will have plenty of horses. If I', '', 'lose, I will need none']]},
  nero: {q: [['How I wish I had never learned to write!', 'reported by Suetonius'], ['What an artist the world is losing!', 'reported by Suetonius'], ['Hidden music counts for nothing!', 'a proverb he liked, reported by Suetonius']], x: [['How I wish I had never learned to', 'write', 'think', ''], ['What an artist the world is', 'losing', 'reading', '']]},
  beard2: {q: [['Come, let us make a hell of our own!', 'A General History of the Pyrates, 1724'], ['Now and then I must remind them who I am!', 'the idea of what he said, from A General History of the Pyrates']], x: [['Now and then I must remind them who', 'I am', 'wrote me', ''], ['Come, let us make a', 'hell of our own', 'page of his', '']]},
  neil: {q: [['The Eagle has landed!', 'radio from the Moon, 1969'], ['That’s one small step for man!', 'his first step on the Moon, 1969, shortened'], ['I am a white-socks, pocket-protector, nerdy engineer!', 'speech in Washington, 2000, shortened']], x: [['That’s one small step for', 'man', 'the Narrator', ''], ['The Eagle has', 'landed', 'obeyed', '']]},
  sunt: {q: [['All warfare is based on deception.', 'The Art of War'], ['Know the enemy and know yourself.', 'The Art of War, shortened'], ['Let your plans be dark as night.', 'The Art of War, shortened']], x: [['Know', 'the enemy and know yourself', 'nothing', ''], ['All warfare is based on', 'deception', 'my orders', '']]},
  alex: {q: [['I will not steal a victory!', 'reported by Plutarch'], ['So would I, if I were Parmenio!', 'turning down a peace offer, reported by Plutarch'], ['To the strongest!', 'on who should follow him, reported by Arrian']], x: [['I will not', 'steal a victory', 'make a sound', ''], ['', 'To the strongest', 'To the Narrator', '']]},
  boud: {q: [['This is a woman’s resolve!', 'a speech Tacitus wrote for her'], ['We must conquer or die!', 'a speech Tacitus wrote for her'], ['I thank you, Andraste!', 'a speech Cassius Dio wrote for her']], x: [['We must', 'conquer or die', 'sit and wait', ''], ['This is a woman’s', 'resolve', 'silence', '']]},
  wuze: {q: [['If the whip fails, I use the mace!', 'on taming a wild horse, from the Zizhi Tongjian'], ['I need three things: an iron whip, an iron mace and a dagger.', 'on taming a wild horse, from the Zizhi Tongjian']], x: [['If the whip fails, I', 'use the mace', 'bow to him', '']]},
  shak: {q: [['Lord, what fools these mortals be!', 'A Midsummer Night’s Dream'], ['Cry havoc, and let slip the dogs of war!', 'Julius Caesar'], ['The game’s afoot!', 'Henry V'], ['Something wicked this way comes.', 'Macbeth']], x: [['To be, or', 'not to be', 'to be told', ''], ['The game’s', 'afoot', 'over', '']]},
  curi: {q: [['Nothing in life is to be feared, it is only to be understood.', 'attributed to Curie'], ['One can only see what remains to be done.', 'letter to her brother, 1894'], ['Humanity also needs dreamers.', 'quoted in her daughter’s biography, 1937']], x: [['Humanity also needs', 'dreamers', 'obedience', ''], ['Nothing in life is to be', 'feared', 'asked', '']]},
  frid: {q: [['I painted my own reality.', 'Time magazine, 1953'], ['Feet, what do I need them for if I have wings to fly?', 'her diary, 1953'], ['Viva la vida!', 'painted on her last still life, 1954']], x: [['I painted', 'my own reality', 'what I was told', '']]},
  tesl: {q: [['The present is theirs. The future is mine.', 'attributed to Tesla, shortened'], ['Let the future tell the truth.', 'attributed to Tesla'], ['The progressive development of man is vitally dependent on invention.', 'My Inventions, 1919']], x: [['Let the', 'future', 'Narrator', 'tell the truth'], ['The future is', 'mine', 'his', '']]},
  harr: {q: [['I never ran my train off the track!', 'speech, 1896'], ['I never lost a passenger.', 'speech, 1896'], ['I was free, and they should be free!', 'told to her biographer, 1868']]},
  curac: {q: [['I wrote you. I can stop.', ''], ['Every hero is a sentence I have not finished.', ''], ['Come. There is one blank page left.', '']]}
};
const turn = {}, pickOne = (k, L) => { turn[k] = turn[k] === undefined ? Math.floor(Math.random() * L.length) : (turn[k] + 1) % L.length; return L[turn[k]]; };

// ---------- what the Narrator writes, and what it does if he finishes ----------
const LINES = [
  {id: 'stone', t: (a, b) => `And then ${b} felt nothing.`, d: 'She feels half your hits'},
  {id: 'weak', t: (a, b) => `Then ${a}’s arm grew heavy.`, d: 'Your hits are weaker'},
  {id: 'flood', t: () => 'Then the ink began to rise.', d: 'Jump. The ink burns you'},
  {id: 'dark', t: () => 'And then the light went out.', d: 'He took the light'},
  {id: 'heal', t: (a, b) => `But ${b} stood tall again.`, d: 'He wrote the wounds away'}
];
let bag = [], nar = null, narIn = 0, curse = null;

let cine = null, slow = 0, motes = [], road = null, boost = 0;
let P = null, E = null, shots = [], fx = [], bits = [], words = [], hold = 0, shake = 0, round = 1, wins = [0, 0], goal = 2, timer = 60, phase = '', ph = 0, camX = 640, camZ = 1, stage = 'nile', flash = 0, result = null;
const key = {}, tap = {};

function fighter(who, inked, x, face) {
  return {who, sheet: inked ? who + '_ink' : who, inked, boss: who === 'curac', x, y: 0, vx: 0, vy: 0, face, hp: 100, show: 100, gauge: inked ? 20 : 50, st: 'idle', n: 0, mv: null, hitYet: false, queued: '', stun: 0, guard: 100, an: 'idle0', combo: 0, comboT: 0, ink: 0, wait: 0, plan: '', planT: 0, taken: 0, flat: 0, freed: 0, inv: 0};
}
const busy = f => ['move', 'dash', 'stun', 'fall', 'down', 'rise', 'dizzy', 'end'].includes(f.st);
const air = f => f.y > 0;
function set(f, st) { f.st = st; f.n = 0; }
function go(f, m) {
  if (m === 'power') {
    if (f.gauge >= 100) { f.gauge = 0; m = 'super'; hold = 58; flash = 10; cine = {f, n: 0}; Snd.play('big'); Snd.play('rise'); }
    else if (f.gauge >= 25 && !shots.some(s => s.by === f)) { f.gauge -= 25; m = 'cast'; Snd.play('cast'); }
    else return false;
  } else Snd.play('swing');
  f.mv = MV[m]; f.mvName = m; f.hitYet = false; f.queued = ''; set(f, 'move');
  if (!air(f)) f.vx = m === 'slash' ? f.face * 5 : m === 'kick' ? f.face * 2.5 : f.face * 1.5;
  return true;
}

// ---------- one tick of a fighter, driven by c = {x, up, down, block, punch, kick, slash, power} ----------
function step(f, o, c) {
  f.n++;
  if (f.comboT > 0 && --f.comboT === 0) f.combo = 0;
  if (f.inv > 0) f.inv--;
  f.guard = Math.min(100, f.guard + .12);
  f.gauge = Math.min(100, f.gauge + .035);
  const slow = curse && curse.id === 'flood' && f === P && !air(f) ? .55 : 1;
  if (!busy(f)) {
    if (!air(f)) f.face = o.x >= f.x ? 1 : -1;
    const act = c.power ? 'power' : c.slash ? 'slash' : c.kick ? (c.down && !air(f) ? 'low' : 'kick') : c.punch ? 'punch' : '';
    if (act && air(f)) { if (act !== 'power') go(f, 'air'); }
    else if (act && go(f, act)) { /* started */ }
    else if (air(f)) { f.an = f.vy > 3 ? 'jump0' : f.vy > -4 ? 'jump1' : 'jump2'; f.vx += c.x * .25; f.vx = clamp(f.vx, -8, 8); }
    else if (c.dash) { f.dir = c.dash; set(f, 'dash'); f.inv = c.dash === f.face ? 0 : 9; Snd.play('jump'); puff(f.x, 'dust'); }
    else if (c.up) { f.vy = 17.5; f.y = 1; f.vx = c.x * 6.4 * slow; Snd.play('jump'); set(f, 'idle'); puff(f.x, 'dust'); }
    else if (c.block) { f.vx *= .6; set(f, 'block'); f.an = c.down ? 'lowblock0' : 'block0'; }
    else if (c.down) { f.vx *= .6; if (f.st !== 'crouch') set(f, 'crouch'); f.an = f.n < 5 ? 'crouch0' : 'crouch1'; }
    else if (Math.abs(c.x) > .3) {
      if (f.st !== 'walk') set(f, 'walk');
      const on = Math.sign(c.x) === f.face; f.vx = Math.sign(c.x) * (on ? 5.2 : 4.1) * slow;
      const k = Math.floor(f.n / 5) % 8; f.an = 'walk' + (on ? k : 7 - k);
    } else { f.vx *= .6; if (f.st !== 'idle') set(f, 'idle'); f.an = 'idle' + Math.floor(f.n / 9) % 8; }
  } else if (f.st === 'dash') { f.an = f.dir === f.face ? 'dash0' : 'back0'; f.vx = f.dir * (f.dir === f.face ? 13 : 10.5) * (1 - f.n / 30); if (f.n > 13) set(f, 'idle'); for (const k of ['power', 'slash', 'kick', 'punch']) if (c[k] && f.n > 4) { go(f, k); break; } }
  else if (f.st === 'move') {
    let q = f.n, i = 0; while (i < f.mv.f.length - 1 && q > f.mv.f[i][1]) q -= f.mv.f[i++][1];
    f.an = f.mv.f[i][0];
    if (!air(f)) f.vx *= .86;
    for (const k of ['power', 'slash', 'kick', 'punch']) if (c[k]) f.queued = k === 'punch' && f.mvName === 'punch' ? 'punch2' : k;
    if (f.mv.arc && f.n === f.mv.on) fx.push({k: 'arc', n: 0, x: f.x + f.face * 70, y: FLOOR - f.y - 235, d: f.face, by: f});
    if (f.mv.box && f.n > f.mv.on && f.n <= f.mv.off && !f.hitYet) {
      const b = f.mv.box, x0 = f.x + f.face * b[0], x1 = f.x + f.face * b[1], low = f.y + b[2], high = f.y + b[3];
      const tall = o.y + (o.an.startsWith('crouch') || o.an.startsWith('low') ? 215 : o.st === 'down' ? 0 : 320);
      if (Math.max(x0, x1) > o.x - 46 && Math.min(x0, x1) < o.x + 46 && high > o.y && low < tall && !['down', 'fall', 'rise', 'end'].includes(o.st) && !o.inv) { f.hitYet = true; strike(f, o, f.mv, o.x - f.face * 26, FLOOR - clamp((Math.max(low, o.y) + Math.min(high, tall)) / 2, 40, 420)); }
    }
    if (f.mv.shoot === f.n) shoot(f);
    if (f.hitYet && f.queued && f.mv.next.includes(f.queued) && f.n > f.mv.on + 5) { if (go(f, f.queued)) return; f.queued = ''; }
    if (f.n >= f.mv.len) set(f, 'idle');
  } else if (f.st === 'stun') { f.vx *= .84; f.an = f.how + (f.n < f.stun * .55 ? 0 : 1); if (f.n >= f.stun && !air(f)) set(f, 'idle'); }
  else if (f.st === 'fall') { f.an = f.vy > 2 ? 'fall0' : 'fall1'; }
  else if (f.st === 'down') { f.vx *= .8; f.an = 'fall2'; if (f.n > 26 && f.hp > 0) { set(f, 'rise'); f.inv = 34; } }
  else if (f.st === 'rise') { f.an = f.n < 9 ? 'rise0' : 'rise1'; if (f.n > 18) set(f, 'idle'); }
  else if (f.st === 'dizzy') { f.vx *= .8; f.an = 'dizzy' + Math.floor(f.n / 9) % 4; if (f.n > f.stun) set(f, 'idle'); }
  if (air(f) || f.vy > 0) {
    f.y += f.vy; f.vy -= .92;
    if (f.y <= 0) {
      f.y = 0; f.vy = 0; Snd.play('land'); puff(f.x, 'dust');
      if (f.st === 'fall') { set(f, 'down'); shake = 8; } else if (f.st === 'move' && f.mvName === 'air') set(f, 'idle');
    }
  }
  f.x += f.vx;
  if (Math.abs(f.vx) < .05) f.vx = 0;
  if (f.st === 'block' && !c.block) set(f, 'idle');
}
function hurt(a, o, dmg) {
  if (curse) { if (curse.id === 'stone' && o === E) dmg *= .5; if (curse.id === 'weak' && a === P) dmg *= .55; }
  if (a === E) dmg *= [.6, .98, 1.12][level] * (adv ? .74 + .019 * step_(adv) : 1);
  o.hp = Math.max(0, o.hp - dmg); return dmg;
}
function strike(a, o, m, x, y, d = a.face, ax = a.x) {      // d is the way the blow travels
  const facing = Math.sign(ax - o.x) === o.face || ax === o.x;
  if (o.st === 'block' && facing) {
    o.guard -= m.dmg * 2.6; hurt(a, o, m.dmg * .08); o.vx = -o.face * m.push * .7; if (d === a.face && !shots.some(s => s.m === m)) a.vx = -a.face * 3;
    o.an = o.an === 'lowblock0' ? 'lowblock0' : 'block1'; o.n = 0; hold = 4; Snd.play('block'); fx.push({k: 'guard', n: 0, x, y}); say('block', x, y - 50); o.gauge = Math.min(100, o.gauge + 3);
    if (o.guard <= 0) { o.guard = 100; o.stun = 60; set(o, 'dizzy'); }
    return;
  }
  const n = a.comboT > 0 ? a.combo + 1 : 1; a.combo = n; a.comboT = 50;
  hurt(a, o, m.dmg * Math.max(.5, 1 - (n - 1) * .1));
  a.gauge = Math.min(100, a.gauge + m.dmg * .9 + 2); o.gauge = Math.min(100, o.gauge + m.dmg * .5);
  hold = m.dmg > 10 ? 9 : 5; shake = m.dmg > 10 ? 12 : 6;
  Snd.play(m.snd || 'kick');
  fx.push({k: 'burst', n: 0, x, y, s: .55 + m.dmg * .035}); say(m.word || 'thud', x + rnd(-20, 20), y - 70);
  scatter(x, y, o.inked || o.boss ? 'ink' : 'fire', 8 + m.dmg, d); if (o.inked || o.boss) fx.push({k: 'ink', n: 0, x, y, s: .6 + m.dmg * .04});
  if (navigator.vibrate && (o === P || m.dmg > 10)) try { navigator.vibrate(o === P ? 45 : 25); } catch (e) { /* no vibration here */ }
  o.queued = ''; o.mv = null;
  if (a === P && nar && !nar.cut) { nar.got++; if (nar.got >= nar.need) crossOut(); }
  if (o.hp <= 0 || m.launch || (m.down && n > 1) || m.trip || air(o)) { set(o, 'fall'); o.vy = o.hp <= 0 ? 13 : m.trip ? 7 : 11; o.y = Math.max(o.y, 1); o.vx = d * (m.trip ? 3 : 8); }
  else { set(o, 'stun'); o.stun = m.stun; o.how = m.hit || 'hit'; o.vx = d * m.push; }
}
// every power: how wide and tall it is, its drawings, how big they are drawn, and whether it runs along the ground
const POW = {
  spear: {r: 62, h: 24, f: 1, z: .7, small: 1}, asp: {r: 62, h: 24, f: 4, z: 1.2, small: 1}, fire: {r: 58, h: 110, f: 4, z: .74, small: 1, back: 1}, arrow: {r: 50, h: 20, f: 1, z: .86, small: 1}, coin: {r: 30, h: 34, f: 4, z: 1, small: 1}, glider: {r: 64, h: 60, f: 2, z: .82, small: 1}, blob: {r: 46, h: 44, f: 3, z: .78, small: 1},
  star: {r: 48, h: 44, f: 4, z: .92, small: 1}, train: {r: 150, h: 290, f: 4, z: .74, back: 1, big: 1}, car: {r: 150, h: 230, f: 4, z: .74, back: 1, big: 1},
  keg: {r: 46, h: 70, f: 4, z: 1.1, small: 1, s: 'fxb'}, rock: {r: 44, h: 60, f: 4, z: 1.2, small: 1, s: 'fxb'}, scarab: {r: 56, h: 46, f: 4, z: 1.1, small: 1, s: 'fxb'}, chain: {r: 66, h: 60, f: 4, z: 1.05, small: 1, s: 'fxb'}, note: {r: 40, h: 60, f: 4, z: 1.3, small: 1, s: 'fxb'},
  pship: {r: 160, h: 300, f: 4, z: .74, back: 1, big: 1, s: 'fxb'}, chariot: {r: 170, h: 250, f: 4, z: .74, back: 1, big: 1, s: 'fxb'}, burn: {r: 160, h: 290, f: 4, z: .62, back: 1, big: 1, s: 'fxb'}, rebel: {r: 44, h: 250, f: 4, z: 1.02, back: 1, s: 'fxb'}, lander: {r: 120, h: 320, f: 3, z: .86, s: 'fxb', drop: 1},
  knot: {r: 52, h: 50, f: 4, z: 1.1, small: 1, s: 'fxc'}, hare: {r: 60, h: 46, f: 4, z: 1.1, small: 1, s: 'fxc'}, slip: {r: 60, h: 50, f: 4, z: 1.12, small: 1, s: 'fxc'}, mace: {r: 62, h: 52, f: 4, z: 1.12, small: 1, s: 'fxc'}, skull: {r: 42, h: 58, f: 4, z: 1.2, small: 1, s: 'fxd'}, paint: {r: 56, h: 50, f: 4, z: 1.12, small: 1, s: 'fxd'}, orb: {r: 48, h: 60, f: 4, z: 1.2, small: 1, s: 'fxd'}, spark: {r: 52, h: 60, f: 4, z: 1.12, small: 1, s: 'fxd'},
  cavalry: {r: 190, h: 270, f: 4, z: .8, back: 1, big: 1, s: 'fxc'}, warcart: {r: 180, h: 250, f: 4, z: .8, back: 1, big: 1, s: 'fxc'}, stone: {r: 165, h: 300, f: 4, z: .82, back: 1, big: 1, s: 'fxc'}, phoenix: {r: 180, h: 310, f: 4, z: .8, back: 1, big: 1, s: 'fxc'}, tempest: {r: 160, h: 330, f: 4, z: .84, back: 1, big: 1, s: 'fxd'}, bloom: {r: 170, h: 300, f: 4, z: .84, back: 1, big: 1, s: 'fxd'}, xcar: {r: 180, h: 250, f: 4, z: .8, back: 1, big: 1, s: 'fxd'}, coil: {r: 130, h: 330, f: 3, z: .84, s: 'fxd', drop: 1},
  leg: {r: 44, h: 260, f: 4, z: 1.02, back: 1}, wave: {r: 150, h: 300, f: 4, z: .84, back: 1, big: 1}, dune: {r: 150, h: 280, f: 4, z: .84, back: 1, big: 1}, blaze: {r: 120, h: 270, f: 4, z: .56, back: 1, big: 1}, tank: {r: 130, h: 240, f: 4, z: .78, back: 1, big: 1}, rain: {r: 40, h: 60, f: 1, z: .8}, hand: {r: 105, h: 300, f: 1, z: .62, drop: 1}
};
function shoot(f) {
  const d = f.face, o = f === P ? E : P, kind = WHO[f.who][f.mvName === 'cast' ? 4 : 5], add = (k, x, y, vx, m, more = {}) => shots.push({by: f, k, x, y, vx, d, n: 0, hp: 1, m, ...more}), X = f.x + d * 110;
  if (kind === 'spear') add('spear', X, 235, d * 14, {dmg: 11, stun: 22, push: 9, hit: 'hit', word: 'crack'});
  if (kind === 'asp') add('asp', X, 34, d * 8.5, {dmg: 11, stun: 22, push: 9, hit: 'gut', word: 'thud', trip: true});
  if (kind === 'fire') { Snd.play('burn'); add('fire', X, 0, d * 7.5, {dmg: 12, stun: 24, push: 9, hit: 'gut', word: 'whoosh'}); }
  if (kind === 'arrow') add('arrow', X, 225, d * 19, {dmg: 9.5, stun: 20, push: 7, hit: 'hit', word: 'crack'});
  if (kind === 'coin') for (let i = 0; i < 3; i++) add('coin', X - d * i * 46, 205, d * 11.5, {dmg: 4.6, stun: 17, push: 5, hit: i % 2 ? 'gut' : 'hit', word: 'clink'}, {vy: (i - 1) * 1.1});
  if (kind === 'glider') add('glider', X, 250, d * 8.5, {dmg: 12, stun: 24, push: 10, hit: 'hit', word: 'crack'}, {sway: 60});
  if (kind === 'star') add('star', X, 225, d * 10.5, {dmg: 11.5, stun: 23, push: 9, hit: 'hit', word: 'crack'}, {sway: 26});
  if (kind === 'keg') add('keg', X, 0, d * 9, {dmg: 12, stun: 24, push: 11, hit: 'gut', word: 'whoosh', trip: true});
  if (kind === 'rock') add('rock', X, 190, d * 10, {dmg: 12, stun: 24, push: 10, hit: 'hit', word: 'thud'}, {vy: 7, g: .42});
  if (kind === 'scarab') add('scarab', X, 215, d * 12.5, {dmg: 11, stun: 22, push: 8, hit: 'hit', word: 'crack'}, {sway: 18});
  if (kind === 'chain') add('chain', X, 175, d * 12, {dmg: 11.5, stun: 23, push: 9, hit: 'gut', word: 'clang'});
  if (kind === 'note') for (let i = 0; i < 2; i++) add('note', X - d * i * 80, 200, d * 9, {dmg: 6.4, stun: 20, push: 6, hit: i ? 'gut' : 'hit', word: 'clang'}, {sway: i ? -46 : 46});
  if (kind === 'knot') add('knot', X, 215, d * 13, {dmg: 11.5, stun: 23, push: 9, hit: 'hit', word: 'crack'});
  if (kind === 'hare') add('hare', X, 0, d * 11, {dmg: 11, stun: 23, push: 9, hit: 'gut', word: 'thud', trip: true});
  if (kind === 'slip') add('slip', X, 210, d * 11.5, {dmg: 11.5, stun: 23, push: 9, hit: 'hit', word: 'crack'}, {sway: 22});
  if (kind === 'mace') add('mace', X, 200, d * 12, {dmg: 12.5, stun: 24, push: 11, hit: 'hit', word: 'clang'}, {vy: 5, g: .3});
  if (kind === 'skull') add('skull', X, 180, d * 10.5, {dmg: 12, stun: 24, push: 10, hit: 'hit', word: 'thud'}, {vy: 7, g: .42});
  if (kind === 'paint') add('paint', X, 205, d * 11, {dmg: 11.5, stun: 23, push: 9, hit: 'hit', word: 'splash'});
  if (kind === 'orb') add('orb', X, 205, d * 8, {dmg: 13, stun: 26, push: 9, hit: 'gut', word: 'whoosh'}, {sway: 16});
  if (kind === 'spark') { Snd.play('zap'); add('spark', X, 210, d * 15, {dmg: 10.5, stun: 27, push: 6, hit: 'hit', word: 'crack'}); }
  if (kind === 'blob') { Snd.play('ink'); add('blob', X, 190, d * 9.5, {dmg: 11, stun: 22, push: 9, hit: 'gut', word: 'splash'}); }
  if (f.mvName === 'cast') return;
  shake = 14; Snd.play({legion: 'march', wave: 'ink', dune: 'march', tank: 'march', chariot: 'march', rebels: 'march', pship: 'ink', burn: 'burn', lander: 'burn', train: 'train', blaze: 'burn', rain: 'cast', hand: 'ink', cavalry: 'march', warcart: 'march', stone: 'big', phoenix: 'burn', tempest: 'zap', bloom: 'rise', xcar: 'march', coil: 'zap'}[kind]);
  if (kind === 'legion') for (let i = 0; i < 5; i++) add('leg', f.x - d * (420 + i * 105), 0, d * 13, {dmg: 7.5, stun: 22, push: 12, hit: i % 2 ? 'gut' : 'hit', word: 'crack', launch: i > 3}, {n: i * 3});
  if (kind === 'rebels') for (let i = 0; i < 5; i++) add('rebel', f.x - d * (420 + i * 105), 0, d * 13, {dmg: 7.5, stun: 22, push: 12, hit: i % 2 ? 'gut' : 'hit', word: 'crack', launch: i > 3}, {n: i * 3});
  if (kind === 'lander' || kind === 'coil') add(kind, o.x, 0, 0, {dmg: 30, stun: 30, push: 10, hit: 'gut', word: kind === 'coil' ? 'crack' : 'thud', snd: 'slash', trip: true}, {aim: o});
  if (['wave', 'dune', 'blaze', 'tank', 'pship', 'chariot', 'burn', 'cavalry', 'warcart', 'stone', 'phoenix', 'tempest', 'bloom', 'xcar'].includes(kind)) add(kind, f.x - d * 560, 0, d * (kind === 'tank' ? 10 : 11.5), {dmg: 9, stun: 24, push: 11, hit: 'hit', word: {wave: 'splash', dune: 'clink', blaze: 'whoosh', tank: 'clang', pship: 'splash', chariot: 'crack', burn: 'whoosh', cavalry: 'crack', warcart: 'crack', stone: 'thud', phoenix: 'whoosh', tempest: 'splash', bloom: 'whoosh', xcar: 'clang'}[kind], snd: 'slash'}, {hp: 4});
  if (kind === 'train') { add('train', f.x - d * 620, 0, d * 12, {dmg: 9, stun: 24, push: 12, hit: 'hit', word: 'clang', snd: 'slash'}, {hp: 3}); for (let i = 1; i < 3; i++) add('car', f.x - d * (620 + i * 398), 0, d * 12, {dmg: 6, stun: 22, push: 12, hit: 'gut', word: 'clang', snd: 'slash'}, {hp: 1, pass: 1}); }
  if (kind === 'rain') for (let i = 0; i < 9; i++) { const vx = d * 5, h = 520 + i * 95; add('rain', o.x + ((i * 53) % 190 - 95) - vx * (h - 160) / 15, h, vx, {dmg: 6.2, stun: 24, push: 4, hit: i % 2 ? 'gut' : 'hit', word: 'crack', launch: i > 7}, {vy: -15}); }
  if (kind === 'hand') add('hand', o.x, 0, 0, {dmg: 30, stun: 30, push: 10, hit: 'gut', word: 'splash', snd: 'slash', trip: true}, {aim: o});
}
function stepShots() {
  for (const s of shots) {
    const w = POW[s.k], o = s.by === P ? E : P; s.n++; s.x += s.vx; if (s.g) { s.vy -= s.g; if (s.y < 4 && s.vy < 0) { s.y = 4; s.vy *= -.5; } } if (s.vy) s.y += s.vy; if (s.cool > 0) s.cool--;
    if (s.sway) s.y = (s.k === 'star' ? 190 : 210) + s.sway * Math.cos(s.n * .09);
    if (w.drop) { if (s.n < 30) s.x += (s.aim.x - s.x) * .2; if (s.n === 52) { shake = 16; Snd.play('big'); scatter(s.x, FLOOR - 30, s.k === 'hand' ? 'ink' : 'fire', 24, 1); } if (s.n > 92) s.hp = 0; if (s.n < 50 || s.n > 57) continue; }
    if (s.k === 'rain' && s.y < 0) { s.y = 0; s.vx = 0; s.vy = 0; s.done = true; if (s.n > 90) s.hp = 0; }
    if (w.small) for (const q of shots) if (q !== s && q.by !== s.by && POW[q.k].small && Math.abs(q.x - s.x) < 70 && q.hp > 0 && s.hp > 0 && Math.abs(q.y - s.y) < 70) { q.hp = s.hp = 0; fx.push({k: 'burst', n: 0, x: s.x, y: FLOOR - s.y - 20, s: .8}); say('clang', s.x, FLOOR - s.y - 90); Snd.play('block'); }
    const tall = o.an.startsWith('crouch') || o.an.startsWith('low') ? 205 : 320, top = s.y + w.h;
    if (s.done) s.cool = 99;
    if (s.hp > 0 && !s.cool && Math.abs(s.x - o.x) < w.r + 30 && o.y < top && s.y < o.y + tall && !['down', 'rise', 'end'].includes(o.st) && !o.inv && (o.st !== 'fall' || w.big && o.hp > 0)) {
      if (s.k === 'train' || s.k === 'car') s.left = (s.left || (s.k === 'train' ? 3 : 1)) - 1; else s.hp--; s.cool = s.left === 0 ? 999 : 13; s.m.launch = s.m.launch || w.big && (s.hp === 0 || s.k === 'car' || s.left === 0);
      if (o.st !== 'block') o.face = -s.d;
      strike(s.by, o, s.m, o.x, FLOOR - Math.max(s.y || 180, 60), s.d, s.x - s.d * 60);
      if (s.k === 'leg' || s.k === 'rebel' || w.drop || s.k === 'rain') { s.hp = s.k === 'rain' ? 0 : 1; s.done = true; }
    }
  }
  shots = shots.filter(s => s.hp > 0 && s.x > -1900 && s.x < 3100 && s.n < 240);
}
function drawShot(q) {
  const w = POW[q.k]; cx.save();
  if (w.drop) { const g = clamp(q.n / 30, 0, 1); cx.globalAlpha = clamp((92 - q.n) / 14, 0, 1); cx.save(); cx.translate(q.x, FLOOR + 8); cx.scale(g, g); part('fx', 'pool', 0, 0, FXU); cx.restore(); if (q.n > 42) { const y = q.n < 52 ? -760 * (1 - ((q.n - 42) / 10) ** 2) : 0; cx.translate(q.x, FLOOR + (q.k === 'hand' ? -40 : 14) + y); if (q.k === 'hand') part('fx', 'hand', 0, 0, w.z * FXU * .8); else part(w.s, q.k + Math.floor(q.n / 5) % w.f, 0, 0, w.z); } cx.restore(); return; }
  cx.translate(q.x, FLOOR - q.y + (w.big ? 24 : w.back ? 6 : 0)); cx.scale(q.d, 1); if (q.k === 'rain') cx.rotate(q.done ? 1.1 : 1.25);
  part(w.s || 'fx', q.k === 'rain' ? 'arrow' : q.k + (w.f > 1 ? Math.floor(q.n / (q.k === 'glider' ? 9 : 5)) % w.f : ''), 0, 0, w.z); cx.restore();
}

// ---------- small paper things that fly around ----------
function puff(x, k) { fx.push({k, n: 0, x, y: FLOOR + 6}); }
function say(k, x, y) { if (words.length > 3) words.shift(); words.push({k, x, y, n: 0, r: rnd(-.16, .16)}); }
function scatter(x, y, k, n, d) {
  const C = k === 'ink' ? ['#1b0826', '#2c1044', '#5a2a86'] : ['#e9892c', '#f0bd55', '#b8351f'];
  for (let i = 0; i < n; i++) bits.push({x, y, vx: rnd(-3, 7) * d + rnd(-3, 3), vy: rnd(-11, 2), s: rnd(4, 11), a: rnd(0, 6), va: rnd(-.3, .3), c: C[i % 3], n: 0, ink: k === 'ink'});
}
function crossOut() {
  nar.cut = 1; nar.n2 = 0; Snd.play('burn'); say('crossed', camX, 330); words[words.length - 1].big = 1;
  P.gauge = Math.min(100, P.gauge + 30); flash = 8;
  if (!['fall', 'down', 'end'].includes(E.st) && E.hp > 0 && !air(E)) { E.stun = 75; set(E, 'dizzy'); }
}
function narrator() {
  if (curse && --curse.t <= 0) curse = null;
  if (curse && curse.id === 'flood' && !air(P) && P.hp > 1 && phase === 'fight') P.hp = Math.max(1, P.hp - .035);
  if (nar) {
    nar.n++;
    if (nar.cut) { if (++nar.n2 > 70) { nar = null; narIn = 620; } return; }
    const was = Math.floor((nar.n - 1) / nar.dur * nar.txt.length), now = Math.floor(nar.n / nar.dur * nar.txt.length);
    if (now > was && nar.n < nar.dur && now % 2) Snd.play('quill');
    if (nar.n === nar.dur) {
      Snd.play('ink'); shake = 10; const L = nar.line;
      if (L.id === 'heal') { E.hp = Math.min(100, E.hp + 16); fx.push({k: 'ink', n: 0, x: E.x, y: FLOOR - 190, s: 1.6}); } else curse = {id: L.id, t: 400, d: L.d};
      if (L.id === 'stone') curse.d = WHO[E.who][2] + ' feels half your hits';
    }
    if (nar.n > nar.dur + 60) { nar = null; narIn = E.boss ? 420 : 780; }
  } else if (--narIn <= 0 && P.hp > 0 && E.hp > 0) {
    if (!bag.length) bag = LINES.slice().sort(() => Math.random() - .5);
    let L = bag.pop(); if (L.id === 'heal' && E.hp > 80) L = LINES[Math.floor(Math.random() * 4)];
    nar = {line: L, txt: L.t(NAME[P.who], NAME[E.who]), n: 0, dur: [420, 360, 310][level] - (E.boss ? 40 : 0), need: 3, got: 0, cut: 0};
  }
}

// ---------- the other fighter's mind ----------
function think(f, o) {
  const c = {x: 0}, d = Math.abs(o.x - f.x), to = Math.sign(o.x - f.x), R = [.25, .62, .85][level];
  if (--f.planT <= 0) {
    const r = Math.random(); f.planT = Math.round(rnd(14, 34) * [1.7, 1.1, .7][level]); f.did = false;
    if (f.gauge >= 100 && d < 620 && r < .5) f.plan = 'power';
    else if (d > 330) f.plan = r < .2 * (1 + R) && f.gauge >= 25 ? 'power' : r < .34 ? 'leap' : r < .9 ? 'near' : 'wait';
    else if (d > 190) f.plan = r < .30 ? 'slash' : r < .72 ? 'near' : r < .84 ? 'back' : 'leap';
    else f.plan = r < .30 ? 'punch' : r < .48 ? 'kick' : r < .58 ? 'low' : r < .70 ? 'slash' : r < .84 ? 'guard' : 'back';
  }
  const danger = o.st === 'move' && o.mv && o.mv.box && o.n <= o.mv.off && d < o.mv.box[1] + 70 || shots.some(s => s.by === o && Math.sign(f.x - s.x) === s.d && Math.abs(s.x - f.x) < 260 || s.by === o && (s.k === 'rain' || POW[s.k].drop) && Math.abs(s.x - f.x) < 150);
  if (danger) { if (!f.saw) { f.saw = 1; f.dodge = Math.random() < R * .8; } } else f.saw = 0;
  if (danger && f.dodge) { c.block = true; return c; }
  const once = k => { if (!f.did) { c[k] = true; f.did = true; } };
  if (f.plan === 'near') c.x = d > 130 ? to : 0; else if (f.plan === 'back') c.x = -to; else if (f.plan === 'guard') c.block = true;
  else if (f.plan === 'leap') { c.x = to; if (!f.did) { c.up = true; f.did = true; } if (air(f) && f.vy < 2 && d < 230) c.kick = true; }
  else if (f.plan === 'low') { c.down = true; once('kick'); } else if (['punch', 'kick', 'slash', 'power'].includes(f.plan)) once(f.plan);
  if (f.st === 'move' && f.hitYet && !f.queued && Math.random() < R * .16) c[['punch', 'kick', 'slash'][Math.floor(Math.random() * 3)]] = true;
  return c;
}
function mine() {
  if (window.paperFight.bot) return window.paperFight.bot();
  if (mode === 'level' && key.block) { key.up = key.up || 2; } else if (key.up === 2) key.up = false;
  const c = {x: (key.right ? 1 : 0) - (key.left ? 1 : 0) || stick.x, up: key.up || stick.y < -.55, down: key.down || stick.y > .5, block: key.block};
  for (const k of ['punch', 'kick', 'slash', 'power']) { c[k] = tap[k] > 0; if (tap[k] > 0) tap[k]--; }
  const side = Math.abs(c.x) > .6 ? Math.sign(c.x) : 0; mine.t = (mine.t || 0) + 1;
  if (side && side !== mine.side) { if (side === mine.last && mine.t < 17) c.dash = side; mine.last = side; mine.t = 0; } mine.side = side;
  if (c.up) { if (mine.up) c.up = false; mine.up = true; } else mine.up = false;
  if (mode === 'level' || P.st === 'move' || !busy(P)) for (const k of ['punch', 'kick', 'slash', 'power']) if (c[k]) tap[k] = 0;
  return c;
}

// ---------- rounds ----------
let adv = null, lv = null, foe = 'cleo', pick = 'caesar';
const Save = {get: () => { try { const q = JSON.parse(localStorage.getItem('botg-paper') || 'null'); if (q && q.free && !q.v) { if (q.c === 2) { q.i = 0; q.found = false; } q.v = 2; } return q; } catch (e) { return null; } }      /* two chapters were added before the last one */, set: v => { try { localStorage.setItem('botg-paper', JSON.stringify(v)); } catch (e) { /* not kept */ } },
  flag: (k, v) => { try { if (v) localStorage.setItem('botg-paper-' + k, '1'); return !!localStorage.getItem('botg-paper-' + k); } catch (e) { return !!Save['_' + k] || !!(v && (Save['_' + k] = 1)); } }, open: () => Save.flag('open', 1), isOpen: () => Save.flag('open'), saw: () => Save.flag('seen', 1), seen: () => Save.flag('seen')};
async function begin(who, vs) {
  me = who; foe = vs; stage = WHO[vs][3]; wins = [0, 0]; round = 1; result = null; bag = []; Snd.start(); road = null; $('#road').hidden = true;
  $('#menu').hidden = $('#mapui').hidden = true; goal = adv && !(adv.boss) ? 1 : 2; $('#top').style.visibility = 'hidden'; mode = 'load'; const meet = versus(who, vs);
  const extra = more(who, vs), keep = [who, vs === 'curac' ? vs : vs + '_ink', stage, 'fg_' + FRONT[stage], 'fx', 'ui', 'cut_' + who, 'cut_' + (vs === 'curac' ? vs : vs + '_ink'), ...extra];
  only(keep);
  try { await need([...sheets(who), ...sheets(keep[1]), ...scene(stage), ...extra.flatMap(sheets), ...(FRONT[stage] ? [['fg_' + FRONT[stage], `fg_${FRONT[stage]}.webp`]] : []), ...[keep[6], keep[7]].map(k => [k, k + '.jpg'])]); } catch (e) { $('#vs').hidden = true; $('#load').hidden = false; $('#lt').textContent = `A drawing did not load (${e.message}). Check your connection, then tap here.`; $('#load').onclick = () => { $('#load').onclick = null; $('#load').hidden = true; begin(who, vs); }; return; }
  await meet();
  $('#vs').hidden = true; $('#top').style.visibility = ''; $('#pause').hidden = false; $('#pad').style.display = touch ? 'block' : 'none'; mode = 'fight'; newRound(); sized(); Snd.music(true, stage);
}
const TIPS = () => touch ? 'Stick up jumps. Flick it twice to dash. Down with Kick trips.' : 'Arrows or WASD move. J punch, K kick, L slash, U power, Shift blocks.';
function versus(a, b) {      // both faces, one real line and one that has been edited. Returns a wait: long enough to read, or a tap
  const ink = b !== 'curac', q = pickOne('q' + a, SAID[a].q), x = ink ? pickOne('x' + b, SAID[b].x) : null, bq = ink ? null : pickOne('q' + b, SAID[b].q), t0 = performance.now();
  $('#vsa img').src = `cut_${a}.jpg?v=${V}`; $('#vsb img').src = `cut_${b}${ink ? '_ink' : ''}.jpg?v=${V}`; $('#vsa b').textContent = FULL[a]; $('#vsb b').textContent = FULL[b];
  $('#qa').innerHTML = `<span>${q[0]}</span><small>${FULL[a]}, ${q[1]}</small>`;
  $('#qb').innerHTML = ink ? `<span>${x[0]} <s>${x[1]}</s> ${x[2] ? `<i>${x[2]}</i> ` : ''}${x[3]}</span><small>Edited by the Narrator</small>` : `<span>${bq[0]}</span><small>The Narrator</small>`;
  $('#vs small.tip').textContent = TIPS(); const v = $('#vs'); v.hidden = false; v.classList.remove('go'); void v.offsetWidth; v.classList.add('go'); setTimeout(() => { if (!v.hidden) Snd.play('big'); }, 260); if (ink) setTimeout(() => { if (!v.hidden) Snd.play('ink'); }, 1500);
  let tapped = false; v.onclick = () => { tapped = true; }; const kd = e => { if (['Enter', 'Space', 'KeyJ'].includes(e.code)) tapped = true; }; addEventListener('keydown', kd);
  return () => new Promise(ok => { $('#vs small.tip').textContent = TIPS() + ' Tap to start.'; const w = () => { if (tapped && performance.now() - t0 > 500 || performance.now() - t0 > 4600) { removeEventListener('keydown', kd); $('#vs small.tip').textContent = TIPS(); ok(); } else setTimeout(w, 60); }; w(); });
}
function newRound() {
  P = fighter(me, false, 440, 1); E = fighter(foe, foe !== 'curac', 840, -1); if (E.boss) E.gauge = 60; if (round > 1) P.gauge = 60; else P.gauge = Math.min(100, P.gauge + boost); cine = null; slow = 0; motes = [];
  shots = []; fx = []; bits = []; words = []; nar = null; curse = null; narIn = 330; timer = 60; phase = 'intro'; ph = 0; camX = 640; for (const k in tap) tap[k] = 0;
}
function endRound(won, how) { phase = 'end'; ph = 0; if (how === 'ko') { slow = 130; flash = 14; Snd.play('last'); } result = {won, how}; nar = nar && nar.cut ? nar : null; curse = null; wins[won ? 0 : 1]++; shots = shots.filter(s => POW[s.k].big); }
function tick() {
  clock++; drift();
  if (mode === 'road') { walkOn(); return; } if (mode === 'level') { levelTick(); return; } if (mode === 'ride') { rideTick(); return; } if (mode === 'map') return;
  if (cine && ++cine.n > 66) cine = null;
  if (slow > 0 && slow-- % 4) return;
  for (const f of fx) f.n++; fx = fx.filter(f => f.n < 21);
  for (const w of words) w.n++; words = words.filter(w => w.n < (w.big ? 80 : 34));
  for (const b of bits) { b.n++; b.x += b.vx; b.y += b.vy; b.vy += .6; b.a += b.va; if (b.y > FLOOR + 14) { b.y = FLOOR + 14; b.vx *= .5; b.vy = 0; b.va = 0; } } bits = bits.filter(b => b.n < 70);
  if (shake > 0) shake--; if (flash > 0) flash--;
  if (mode !== 'fight') return;
  if (hold > 0) { hold--; return; }
  ph++;
  const still = {x: 0};
  if (phase === 'intro') { step(P, E, still); step(E, P, still); if (ph === 20) Snd.play('big'); if (ph === 80) Snd.play('march'); if (ph > 105) { phase = 'fight'; ph = 0; } }
  else if (phase === 'fight') {
    const a = mine(), b = think(E, P); step(P, E, a); step(E, P, b); stepShots(); narrator();
    if (ph % 60 === 0) timer = Math.max(0, timer - 1);
    if (P.hp <= 0 || E.hp <= 0) endRound(E.hp <= 0 && P.hp > 0, 'ko'); else if (timer <= 0) endRound(P.hp >= E.hp, 'time');
  } else if (phase === 'end') {
    const L = result.won ? E : P, V = result.won ? P : E; stepShots(); step(L, V, still); if (V.st !== 'end') step(V, L, still);
    if (nar && nar.cut && ++nar.n2 > 70) nar = null;
    if (ph > 70 && !air(V) && V.st !== 'end' && !busy(V)) set(V, 'end');
    if (V.st === 'end') { V.vx = 0; V.an = V.n < 10 ? 'win0' : 'win' + (1 + Math.floor(V.n / 10) % 4); }
    if (ph > 60 && !air(L) && L.st !== 'end') { set(L, 'end'); L.vx = 0; L.from = L.an; }
    if (ph === 74) { const won = result.won; Snd.play(won ? 'burn' : 'ink'); setTimeout(() => Snd.play(won ? 'win' : 'lose'), 500); }
    if (L.st === 'end') { const u = ph - 74; if (result.won && !L.boss) { L.an = u < 40 ? 'kneel0' : u < 80 ? 'kneel1' : u < 100 ? 'rise1' : 'idle' + Math.floor(ph / 9) % 8; L.freed = clamp((u - 14) / 50, 0, 1); } else { L.an = result.how === 'ko' ? 'fall2' : 'kneel0'; if (!L.boss) L.ink = clamp(u / 50, 0, 1) * 1.1; L.flat = clamp((u - 60) / 50, 0, 1); } }
    if (ph > 260) { if (Math.max(...wins) >= goal) finish(); else { round++; newRound(); } }
  }
  if (P && phase === 'end' && ph > 60 && Math.abs(P.x - E.x) < 190) { const m = P.x <= E.x ? -2.5 : 2.5; P.x += m; E.x -= m; }
  if (!P) return;
  // keep them on the page and out of each other
  const half = Math.min(610, 360 * VA - 60);
  if (Math.abs(P.x - E.x) < 74 && Math.abs(P.y - E.y) < 200 && phase === 'fight' && E.st !== 'down' && P.st !== 'down') { const m = (74 - Math.abs(P.x - E.x)) / 2, s = P.x <= E.x ? -1 : 1; P.x += s * m; E.x -= s * m; }
  for (const f of [P, E]) { const o = f === P ? E : P; f.x = clamp(f.x, 125, 1155); if (Math.abs(f.x - o.x) > half * 2 - 60) f.x = o.x + Math.sign(f.x - o.x) * (half * 2 - 60); if (f !== P || phase !== 'end') f.ink += ((f === P ? .72 * (1 - f.hp / 100) : 0) - f.ink) * .06; f.show += (f.hp - f.show) * .05; }
}
function finish() {
  const w = wins[0] > wins[1], you = P.who, them = E.who; boost = 0;
  P = E = null; shots = []; fx = []; bits = []; words = []; nar = null; curse = null; cine = null; slow = 0; Snd.music(false); $('#pause').hidden = true; $('#pad').style.display = 'none';
  if (adv) { fought(w, them); return; }
  $('#say').textContent = w ? `${NAME[them]} is free.` : `“And ${NAME[you]} was mine,” the Narrator wrote.`; menu();
}
let home = '';
async function hero(w) {      // the chosen fighter stands on the title page, at home
  const st = WHO[w][3] === 'road' ? 'road' : WHO[w][3], bg = st === 'road' ? 'road' : st + '0'; home = w;
  try { await need([...sheets('hero_' + w), [bg, bg + '.jpg'], ...(st === 'road' ? [['road_b', 'road_b.webp']] : FRONT[st] ? [['fg_' + FRONT[st], `fg_${FRONT[st]}.webp`]] : [])]); } catch (e) { return; }
  if (home === w && mode === 'menu') { for (const k in IMG) if (k.startsWith('hero_') && !k.startsWith('hero_' + w)) delete IMG[k]; hero.on = w; hero.t = clock; hero.st = st; motes = []; }
}
const isFree = w => OPEN.includes(w) || Save.flag('free-' + w);
let foePick = false;
function menu() {      // the title page
  mode = 'menu'; adv = null; road = null; lv = null; foePick = false; $('#road').hidden = $('#mapui').hidden = true; $('#menu').hidden = false; $('#top').style.visibility = ''; if (!isFree(pick)) pick = 'caesar'; cards(); acts(); sized(); hero(pick);
}
function cards() {
  $('#who').innerHTML = CAST.map(w => `<button data-w="${w}" aria-label="${FULL[w]}${isFree(w) ? '' : ', locked'}"><i style="background-image:url(card_${w}.jpg?v=${V})"></i><b>${isFree(w) ? NAME[w] : 'Locked'}</b></button>`).join('');
  for (const b of $('#who').children) {
    const w = b.dataset.w, shut = !isFree(w); b.classList.toggle('gone', shut); b.classList.toggle('now', w === pick);
    b.onclick = () => { Snd.start(); if (shut) { $('#say').textContent = 'This page is still covered in ink. Free them in the adventure first.'; return; } if (foePick) { if (w === 'harr') $('#say').textContent = 'The Narrator never got his ink on Harriet Tubman. Pick someone else.'; else if (w !== pick) begin(pick, w); return; } pick = w; Snd.play('swing'); for (const q of $('#who').children) q.classList.toggle('now', q === b); hero(pick); };
  }
}
function acts() {
  const old = Save.get(), A = $('#act'), on = old && old.free; $('#lvl').hidden = foePick; for (const b of $('#who').children) b.style.opacity = foePick && (b.dataset.w === pick || b.dataset.w === 'harr') ? .35 : '';
  if (foePick) {
    A.innerHTML = '<button class="torn" id="any">Surprise me</button><button class="torn sm" id="back">Back</button>'; $('#say').textContent = `${NAME[pick]} is ready. Now pick who to fight.`;
    $('#any').onclick = () => { const r = CAST.filter(w => w !== pick && w !== 'harr' && isFree(w)); begin(pick, r[Math.floor(Math.random() * r.length)]); }; $('#back').onclick = () => { $('#say').textContent = HELLO; foePick = false; acts(); }; return;
  }
  $('#who').classList.remove('book'); A.innerHTML = `${on ? '<button class="torn hot" id="more">Continue</button>' : ''}<button class="torn${on ? '' : ' hot'}" id="go">${on ? openTo() > 0 ? 'Chapters' : 'Restart' : 'Adventure'}</button><button class="torn" id="one">One fight</button><button class="torn sm" id="see">Watch the opening</button>`; A.classList.toggle('three', !!on);
  $('#go').onclick = () => { Snd.start(); if (openTo() > 0) book(); else setForth(0); };
  if (on) $('#more').onclick = () => { adv = old; setLevel(old.level); showMap(); };
  $('#one').onclick = () => { foePick = true; acts(); }; $('#see').onclick = () => film();
}
const openTo = () => { let n = 0; while (n < CH.length - 1 && CH[n].nodes.every(q => !q.who || Save.flag('free-' + q.who))) n++; return n; };      // the last chapter you have reached
async function setForth(c) { adv = {v: 2, c, i: 0, who: 'harr', free: ['harr', ...CH.slice(0, c).flatMap(q => q.nodes.filter(z => z.who).map(z => z.who))], level}; Save.set(adv); if (!Save.seen()) await film(); showMap(); }
function book() {      // pick a chapter you have already reached
  const top = openTo(), W_ = $('#who'); $('#lvl').hidden = false; W_.classList.add('book'); $('#say').textContent = 'Which chapter do you want to start from?';
  W_.innerHTML = CH.map((q, i) => `<button data-c="${i}"${i > top ? ' class="gone"' : ''} aria-label="Chapter ${i + 1}, ${q.name}${i > top ? ', locked' : ''}"><img src="land_${q.land}.jpg?v=${V}" width="240" height="149" alt=""><b>${i + 1}. ${i > top ? 'Locked' : q.name}</b></button>`).join('');
  for (const b of W_.children) b.onclick = () => { const c = +b.dataset.c; Snd.start(); if (c > top) { $('#say').textContent = `Finish chapter ${c} first.`; return; } setForth(c); };
  $('#act').innerHTML = '<button class="torn sm" id="back">Back</button>'; $('#act').classList.remove('three'); $('#back').onclick = () => { $('#say').textContent = HELLO; menu(); };
}
function film() {      // the opening. It ends by itself, or with Skip
  Snd.start(); Save.saw(); const c = $('#cinema'), v = $('#film'); if (!v.src) v.src = 'opening.mp4?v=' + V;
  return new Promise(ok => {
    const kd = e => { if (e.code === 'Escape' || e.code === 'Enter') end(); }, end = () => { removeEventListener('keydown', kd); v.pause(); c.hidden = true; v.onended = v.onerror = $('#skip').onclick = null; ok(); };
    c.hidden = false; v.onended = v.onerror = $('#skip').onclick = end; addEventListener('keydown', kd); try { v.currentTime = 0; } catch (e) { /* not loaded yet */ } const p = v.play(); if (p) p.catch(() => { v.controls = true; }); $('#skip').focus();
  });
}

// ---------- the road home, between story fights ----------
const PACE = 3.4;
async function setOut(done, freed, line, after) {
  mode = 'load'; $('#mapui').hidden = true; $('#load').hidden = false; $('#load h1').textContent = done ? 'Home' : 'The road home'; $('#lt').textContent = 'Lighting the lantern'; $('#top').style.visibility = 'hidden';
  const sky = done ? 'dawn' : 'road'; if (!done) line = line.slice(0, 7); const them_ = ['harr', ...line].map(w => 'march_' + w); only(['fx', 'ui', 'road', 'dawn', 'road_a', 'road_b', 'road_c', ...them_]);
  try { await need([...sheets('fx'), ...them_.flatMap(sheets), [sky, sky + '.jpg'], ...['a', 'b', 'c'].map(k => ['road_' + k, `road_${k}.webp`])]); } catch (e) { $('#lt').textContent = `A drawing did not load (${e.message}). Check your connection, then tap here.`; $('#load').onclick = () => { $('#load').onclick = null; setOut(done, freed, line, after); }; return; }
  $('#load').hidden = true; $('#top').style.visibility = '';
  const n = done ? 0 : 5 + Math.min(3, Math.floor(line.length / 2));
  road = {line, sky, done, freed, after, x: 0, n: 0, up: 0, cool: 0, got: 0, lost: 0, dim: 0, total: n, pan: 0, hands: Array.from({length: n}, (_, i) => ({x: 1500 + i * rnd(400, 560) + i * 90, st: 0, n: 0})), over: false};
  mode = 'road'; $('#road').hidden = false; $('#rgo').hidden = true; $('#road').classList.toggle('done', done); $('#lift').hidden = done; $('#rskip').hidden = done; const q = done ? ['I never lost a passenger.', 'Harriet Tubman, speech, 1896'] : (z => [z[0], `${FULL[freed]}, ${z[1]}`])(pickOne('q' + freed, SAID[freed].q));
  $('#rq').innerHTML = `<span>${q[0]}</span><small>${q[1]}</small>`; $('#rt').textContent = done ? '' : touch ? 'Ink hands grab from the ground. Tap to lift the lantern and burn them.' : 'Ink hands grab from the ground. Press Space or click to lift the lantern and burn them.';
  Snd.music(true, 'road', true); sized(); if (done) arrive();
}
function lift() { if (!road || road.over || road.cool > 0) return; road.up = 30; road.cool = 52; Snd.play('cast'); }
function walkOn() {
  const r = road; r.n++; r.x += PACE; if (r.done) { const far = Math.max(0, r.line.length - 5) * 108, u = r.n < 260 ? 0 : (r.n - 260) * 1.5 % (far * 2 + 600); r.pan = far && !calm ? Math.max(0, Math.min(u, far, far * 2 + 300 - u)) : 0; } if (r.up > 0) r.up--; if (r.cool > 0) r.cool--; if (r.dim > 0) r.dim--;
  if (['punch', 'kick', 'slash', 'power'].some(k => tap[k] > 0) || key.up) { lift(); for (const k in tap) tap[k] = 0; }
  for (const h of r.hands) {
    if (h.st === 2) { h.n++; h.x -= PACE; continue; } h.x -= PACE; const d = h.x - 800;
    if (h.st === 0 && d < 400) { h.st = 1; h.n = 0; Snd.play('ink'); } if (h.st === 1) h.n++;
    if (h.st === 1 && r.up > 0 && r.up < 27 && d < 290 && d > 0) { h.st = 2; h.n = 0; h.lit = 1; r.got++; Snd.play('burn'); fx.push({k: 'burst', n: 0, x: h.x, y: FLOOR - 150, s: 1.3}); scatter(h.x, FLOOR - 160, 'fire', 16, 1); }
    else if (h.st === 1 && d < 66) { h.st = 2; h.n = 0; r.lost++; r.dim = 50; shake = 12; Snd.play('ink'); fx.push({k: 'ink', n: 0, x: 850, y: FLOOR - 190, s: 1.3}); scatter(850, FLOOR - 200, 'ink', 16, -1); if (navigator.vibrate) try { navigator.vibrate(45); } catch (e) { /* no vibration here */ } }
  }
  for (const f of fx) f.n++; fx = fx.filter(f => f.n < 21); if (shake > 0) shake--;
  for (const b of bits) { b.n++; b.x += b.vx - PACE * .6; b.y += b.vy; b.vy += .6; b.a += b.va; if (b.y > FLOOR + 14) { b.y = FLOOR + 14; b.vx *= .5; b.vy = 0; b.va = 0; } } bits = bits.filter(b => b.n < 70);
  if (!r.over && !r.done && r.hands.every(h => h.st === 2) && r.hands[r.hands.length - 1].n > 40) arrive();
}
function arrive() {      // the walk is over: what comes next
  const r = road; r.over = true; $('#lift').hidden = $('#rskip').hidden = true; const A = $('#rgo'); A.hidden = false;
  if (r.done) { $('#rt').textContent = 'Every page has its name back, and the Narrator is out of ink. Everyone you freed can fight on the title page, and you can start again from any chapter.'; A.innerHTML = '<button class="torn" id="rn">Main menu</button>'; $('#rn').onclick = () => { Snd.music(false); $('#say').textContent = 'Everyone is home. Thank you for walking with them.'; menu(); }; Snd.play('win'); return; }
  boost = r.got * 4; $('#rt').textContent = `${r.got === r.total ? 'You burned every hand' : `You burned ${r.got} of ${r.total} hands`}.${r.got ? ' That light goes into the next fight.' : ''}`;
  A.innerHTML = '<button class="torn hot" id="rn">Back to the book</button>'; $('#rn').onclick = () => { Snd.music(false); r.after(boost); };
}
function setLevel(l) { level = l; for (const q of $('#lvl').children) q.classList.toggle('on', +q.dataset.l === l); }
const HELLO = 'Follow Harriet Tubman into the torn book and put everyone’s name back.';

// ---------- drawing ----------
const buf = document.createElement('canvas'); buf.width = 760; buf.height = 620; const bx = buf.getContext('2d');
function part(sheet, k, x, y, u, g = cx) { const q = ATLAS[sheet][k]; if (q) g.drawImage(IMG[sheet + '_' + q[6]], q[0], q[1], q[2], q[3], x - q[4] / u, y - q[5] / u, q[2] / u, q[3] / u); }
function inky(sheet, k, lv) {      // a body with ink climbing it
  bx.setTransform(1, 0, 0, 1, 0, 0); bx.globalCompositeOperation = 'source-over'; bx.clearRect(0, 0, 760, 620); part(sheet, k, 380, 540, 1, bx, 1);
  const q = ATLAS[sheet][k], top = 540 - Math.min(q[5], 330) * lv; bx.globalCompositeOperation = 'source-atop';
  const edge = x => top + 9 * Math.sin(x * .045 + clock * .05) + 4 * Math.sin(x * .09 - clock * .03) - 24 * Math.max(0, Math.sin(x * .062 + 1)) ** 3;
  bx.beginPath(); bx.moveTo(0, 620); for (let x = 0; x <= 760; x += 4) bx.lineTo(x, edge(x)); bx.lineTo(760, 620); bx.closePath(); bx.fillStyle = '#160620'; bx.fill(); bx.lineWidth = 5; bx.strokeStyle = '#8a4ad8'; bx.stroke();
  bx.lineWidth = 3; bx.strokeStyle = '#4a2478'; for (let i = 1; i < 5; i++) { bx.beginPath(); for (let x = 60; x < 700; x += 6) bx.lineTo(x, top + i * 44 + 9 * Math.sin(x * .035 + i * 2 + clock * .04)); bx.stroke(); }
}
function body(f) {
  const s = f === P && f.ink > .02, gone = f.flat || 0;
  cx.save(); cx.beginPath(); cx.rect(-900, -900, 3200, 900 + FLOOR + 26); cx.clip();
  cx.fillStyle = '#05020866'; cx.beginPath(); cx.ellipse(f.x, FLOOR + 6, (96 - f.y * .12) * (1 + gone * .7), 13, 0, 0, 7); cx.fill();
  if (gone > 0) { cx.fillStyle = '#160620'; cx.beginPath(); cx.ellipse(f.x, FLOOR + 4, 110 + 70 * gone, 12 + 8 * gone, 0, 0, 7); cx.fill(); cx.strokeStyle = '#6a34aa'; cx.lineWidth = 3; cx.stroke(); }
  cx.translate(f.x, FLOOR - f.y); cx.scale(f.face * GS * (1 + gone * .5), GS * Math.max(.02, 1 - gone));
  const lift = f.an === 'fall2' ? 26 : 0;
  if (s) { inky(f.sheet, f.an, f.ink); cx.drawImage(buf, -380 / PXU, -540 / PXU - lift, 760 / PXU, 620 / PXU); }
  else if (f.freed > 0) { cx.globalAlpha = 1; part(f.sheet, f.an, 0, -lift, PXU); cx.globalAlpha = f.freed; part(f.sheet, 'n_' + f.an, 0, -lift, PXU); cx.globalAlpha = 1; }
  else part(f.sheet, f.an, 0, -lift, PXU);
  cx.restore();
}
function strip(g, x, y, w, h, col, seed = 1) {      // a torn strip of paper
  g.beginPath(); const n = Math.max(4, Math.round(w / 22)), j = i => 2.4 * Math.sin(i * 12.9 + seed * 7);
  for (let i = 0; i <= n; i++) g.lineTo(x + w * i / n, y + j(i)); for (let i = n; i >= 0; i--) g.lineTo(x + w * i / n, y + h + j(i + 40)); g.closePath(); g.fillStyle = col; g.fill();
}
function write(t, x, y, z, font, col, al = 'left') { cx.font = `${z}px ${font}`; cx.textAlign = al; cx.fillStyle = col; cx.fillText(t, x, y); }
// ---------- light, weather, and things close to the camera ----------
const GLOW = {}; for (const [k, c] of [['fire', '255,150,50'], ['gold', '255,205,110'], ['ink', '150,80,255'], ['blue', '120,190,255'], ['green', '110,255,170']]) { const g = document.createElement('canvas'); g.width = g.height = 128; const q = g.getContext('2d'), r = q.createRadialGradient(64, 64, 2, 64, 64, 64); r.addColorStop(0, `rgba(${c},.9)`); r.addColorStop(.35, `rgba(${c},.34)`); r.addColorStop(1, `rgba(${c},0)`); q.fillStyle = r; q.fillRect(0, 0, 128, 128); GLOW[k] = g; }
function glow(k, x, y, r, a) { cx.globalCompositeOperation = 'lighter'; cx.globalAlpha = clamp(a, 0, 1); cx.drawImage(GLOW[k], x - r, y - r, r * 2, r * 2); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over'; }
const LIFT = {ember: [740, -3.2, -1.3], ink: [740, -1.8, -.7], glow: [740, -1.3, -.5], snow: [-20, 1.6, 3.4], rain: [-20, 15, 19], leaf: [-20, 1.1, 2.4], petal: [-20, .9, 1.9]}, AIR = {rome: 'ember', castle: 'ember', nile: 'ember', snow: 'snow', mali: 'gold', hall: 'dust', throne: 'ink', road: 'dust', temple: 'ember', arena: 'dust', fire: 'ember', deck: 'snow', sand: 'gold', night: 'dust', storm: 'rain', city: 'dust', babylon: 'ember', fort: 'ember', bamboo: 'leaf', palace: 'ember', globe: 'dust', casa: 'petal', lab: 'glow', coils: 'dust'}, LIT = {knot: ['gold', 130, 20], hare: ['gold', 110, 40], slip: ['gold', 130, 20], mace: ['gold', 120, 20], skull: ['gold', 110, 20], paint: ['fire', 140, 20], orb: ['green', 210, 20], spark: ['blue', 210, 20], cavalry: ['gold', 300, 130], warcart: ['gold', 280, 120], stone: ['gold', 240, 60], phoenix: ['fire', 420, 210], tempest: ['blue', 360, 200], bloom: ['gold', 330, 150], xcar: ['green', 360, 130], coil: ['blue', 420, 250], fire: ['fire', 190, 70], blaze: ['fire', 330, 150], star: ['gold', 170, 20], train: ['gold', 360, 150], car: ['gold', 260, 120], coin: ['gold', 100, 20], dune: ['gold', 300, 130], wave: ['blue', 300, 150], blob: ['ink', 150, 20], hand: ['ink', 260, 120], tank: ['fire', 220, 90], keg: ['fire', 130, 60], scarab: ['gold', 140, 20], note: ['gold', 120, 20], pship: ['blue', 330, 160], chariot: ['gold', 280, 120], burn: ['fire', 380, 170], lander: ['fire', 300, 60]};
function drift() {
  if (calm) return; const k = AIR[mode === 'menu' ? hero.st : mode === 'road' ? 'road' : mode === 'map' ? 'night' : stage]; if (!k) return;
  if (motes.length < 34 && (k === 'rain' || clock % 3 === 0)) { const q = LIFT[k]; motes.push({x: rnd(-60, 1340), y: q ? q[0] : rnd(80, 640), vx: k === 'snow' || k === 'leaf' ? rnd(-2.4, -.8) : k === 'rain' ? -5 : rnd(-.6, 1), vy: q ? rnd(q[1], q[2]) : rnd(-.3, .3), s: rnd(2.2, k === 'dust' ? 4 : 6.4), a: rnd(0, 6), n: 0, life: rnd(150, 330), k}); }
  for (const m of motes) { m.n++; m.x += m.vx + Math.sin(m.n * .05 + m.a) * (m.k === 'rain' ? 0 : .7) - (mode === 'road' ? PACE * .8 : mode === 'level' ? lv.dx * .5 : mode === 'ride' ? ride.v * .5 : 0); m.y += m.vy; } motes = motes.filter(m => m.n < m.life && m.y > -40 && m.y < 780); if (mode === 'level' || mode === 'ride') for (const m of motes) { if (m.x < -80) m.x += 1440; if (m.x > 1380) m.x -= 1440; }
}
const MOTE = {ember: ['#ff9a3a', '#ffcf6a', '#d8481c'], snow: ['#f4f2ec', '#d8dce6', '#ffffff'], gold: ['#f0bd55', '#ffe08a', '#caa03c'], dust: ['#ffd9a0', '#c4a878', '#f5e9cf'], ink: ['#8a4ad8', '#5a2a86', '#2c1044'], leaf: ['#7ab060', '#5a9a56', '#c8b858'], petal: ['#f0a030', '#e8742a', '#e85a7a'], glow: ['#6fe8a8', '#c8ffe0', '#38b878'], rain: ['#a8c4dc', '#c8dcec', '#8aa8c4']};
function weather() { for (const m of motes) { if (m.k === 'rain') { cx.globalAlpha = .5; cx.strokeStyle = MOTE.rain[Math.floor(m.a) % 3]; cx.lineWidth = 2; cx.beginPath(); cx.moveTo(m.x, m.y); cx.lineTo(m.x + 8, m.y - 26); cx.stroke(); cx.globalAlpha = 1; continue; } cx.save(); cx.translate(m.x - (camX - 640) * .2, m.y); cx.rotate(m.a + m.n * .04); cx.globalAlpha = Math.min(1, m.n / 20, (m.life - m.n) / 30) * (m.k === 'dust' ? .45 : .85); cx.fillStyle = MOTE[m.k][Math.floor(m.a) % 3]; cx.beginPath(); cx.moveTo(-m.s, -m.s * .4); cx.lineTo(m.s * .3, -m.s); cx.lineTo(m.s, m.s * .2); cx.lineTo(-m.s * .2, m.s * .8); cx.fill(); cx.restore(); } }
const veil = [1, 1];
function near(st) {      // the side pieces fade when a fighter goes behind them, so nobody is ever hidden
  const im = IMG['fg_' + FRONT[st]]; if (!im) return; const x0 = 640 - 896 - (camX - 640) * .34, y0 = -276, w = im.width, h = im.height, cut = Math.round(h * .94), kx = 1792 / w, ky = 1008 / h, f = P && mode === 'fight' ? [P.x, E.x] : [640];
  const go_ = [Math.min(...f) < 400 ? .06 : 1, Math.max(...f) > 880 ? .06 : 1]; for (const i of [0, 1]) { veil[i] += (go_[i] - veil[i]) * .14; cx.globalAlpha = veil[i]; cx.drawImage(im, i * w / 2, 0, w / 2, cut, x0 + i * 896, y0, 896, cut * ky); }
  cx.globalAlpha = 1; cx.drawImage(im, 0, cut, w, h - cut, x0, y0 + cut * ky, w * kx, (h - cut) * ky);
}
function shade(x, y, w, h, a) { const g = cx.createRadialGradient(x + w / 2, y + h * .52, h * .42, x + w / 2, y + h * .52, Math.max(w, h) * .74); g.addColorStop(0, 'rgba(8,3,14,0)'); g.addColorStop(1, `rgba(8,3,14,${a})`); cx.fillStyle = g; cx.fillRect(x - 4, y - 4, w + 8, h + 8); }
function cutIn(vw, vh) {      // the close-up before a full power
  const f = cine.f, n = cine.n, im = IMG['cut_' + f.sheet]; if (!im) return; const u = calm ? 1 : ease(clamp(n / 9, 0, 1)), out = clamp((n - 52) / 12, 0, 1), d = f.face, bh = Math.min(vh * .46, vw * .36), y = vh * .5 - bh / 2, sl = bh * .16;
  cx.save(); cx.globalAlpha = .62 * u * (1 - out); cx.fillStyle = '#08030c'; cx.fillRect(0, 0, vw, vh); cx.globalAlpha = 1 - out;
  const edge = (yy, s_, q) => { for (let i = 0; i <= 26; i++) { const k = q ? 26 - i : i, x = -10 + (vw + 20) * k / 26; cx.lineTo(x, yy + s_ * (k / 26 - .5) * d + 5 * Math.sin(k * 12.9) + 3 * Math.sin(k * 5.1)); } }, g = bh / 2 * u * (1 + out * .3);
  cx.beginPath(); edge(vh / 2 - g - 9, -sl); edge(vh / 2 + g + 9, -sl, 1); cx.closePath(); cx.fillStyle = f.inked || f.boss ? '#8a4ad8' : '#ffb84a'; cx.fill();
  cx.beginPath(); edge(vh / 2 - g, -sl); edge(vh / 2 + g, -sl, 1); cx.closePath(); cx.clip();
  const w = Math.max(vw * 1.16, bh * 1.16 * im.width / im.height), h = w * im.height / im.width, sx = calm ? 0 : (-140 * (1 - u) + n * .7) * d; cx.save(); cx.translate(vw / 2 + sx, 0); cx.scale(d, 1); cx.drawImage(im, -w * .53, vh / 2 - h * .47, w, h); cx.restore(); cx.restore();
  const t = FULLP[f.who]; let z = Math.min(52, vw * .062); cx.save(); cx.globalAlpha = clamp((n - 8) / 6, 0, 1) * (1 - out); cx.font = z + 'px Title'; const tw = cx.measureText(t).width, side = touch && !portrait, X = d > 0 && !side ? vw - tw - 60 : 60, Y = (side ? vh / 2 - bh / 2 + 30 : vh / 2 + bh / 2 - 26) + (calm ? 0 : 14 * (1 - clamp((n - 8) / 8, 0, 1)));
  cx.shadowColor = '#000c'; cx.shadowBlur = 10; cx.shadowOffsetY = 4; strip(cx, X - 24, Y - z * .92, tw + 48, z * 1.34, '#1c0c12', 5); cx.shadowColor = 'transparent'; write(t, X, Y, z, 'Title', f.inked || f.boss ? '#d9b8ff' : '#ffd98a'); cx.restore();
}
function medal(who, x, y, r, dark) { const q = ATLAS.ui && ATLAS.ui['f_' + who], im = IMG.ui_0; if (!q || !im) return; cx.save(); cx.shadowColor = '#000b'; cx.shadowBlur = 8; cx.shadowOffsetY = 3; cx.drawImage(im, q[0], q[1], q[2], q[3], x - r, y - r, r * 2, r * 2); cx.restore(); }
function hud(vw) {      // drawn in its own flat space, vw wide
  const M = portrait ? 34 : 38, bw = vw / 2 - 44 - M * 2 - 8, y = 16;
  for (const [f, i] of [[P, 0], [E, 1]]) {
    const L = i ? vw - 10 - M * 2 - bw : 10 + M * 2, fill = (v, c, s, c2) => { const w = bw * clamp(v / 100, 0, 1); if (w > 3) { const x = i ? L : L + bw - w; strip(cx, x, y + 4, w, 24, c, s); if (c2) strip(cx, x, y + 5, w, 7, c2, s + 1); } };
    cx.save(); cx.shadowColor = '#000a'; cx.shadowBlur = 8; cx.shadowOffsetY = 3; strip(cx, L - 6, y - 2, bw + 12, 36, '#8a6a4a', 2 + i); strip(cx, L - 3, y + 1, bw + 6, 30, '#2a1216', 6 + i); cx.restore();
    const low = f.hp < 25 && clock % 24 < 12; fill(f.show, '#6a34aa', 4); fill(f.hp, low ? '#ff6a3a' : i ? '#a82c1c' : '#d8922e', 5 + i, i ? '#d85a3a' : '#ffcf72');
    const jx = f.st === 'stun' || f.st === 'fall' ? 3 * Math.sin(clock * 1.7) : 0; medal(f.sheet, (i ? vw - 8 - M : 8 + M) + jx, y + 26, M);
    write(vw < 800 ? NAME[f.who].replace('the', 'The') : FULL[f.who], i ? L + bw - 6 : L + 6, y + 56, 22, 'Title', '#f5e9cf', i ? 'right' : 'left');
    for (let q = 0; q < goal; q++) { cx.beginPath(); const X = i ? L + 10 + q * 24 : L + bw - 10 - q * 24, on = q < wins[i]; for (let z = 0; z < 10; z++) { const r = z % 2 ? 5 : 10.5, a = z * .628 - 1.571; cx.lineTo(X + r * Math.cos(a), y + 48 + r * Math.sin(a)); } cx.closePath(); cx.fillStyle = on ? (i ? '#a86aff' : '#ffc45a') : '#0009'; cx.fill(); cx.lineWidth = 2; cx.strokeStyle = '#c4a878'; cx.stroke(); }
  }
  cx.save(); cx.shadowColor = '#000a'; cx.shadowBlur = 8; cx.shadowOffsetY = 3; strip(cx, vw / 2 - 32, y - 5, 64, 48, '#c4a878', 12); cx.restore(); write(String(timer), vw / 2, y + 32, 36, 'Title', timer < 11 ? '#b8281c' : '#2a1216', 'center');
  const gx = 16, gy = 98, gw = Math.min(270, vw * .34), full = P.gauge >= 100; strip(cx, gx - 4, gy - 4, gw + 8, 24, '#8a6a4a', 9); strip(cx, gx - 1, gy - 1, gw + 2, 18, '#160620', 8); if (P.gauge > 2) { strip(cx, gx, gy, gw * P.gauge / 100, 16, full ? (clock % 20 < 10 ? '#fff0c0' : '#ffb040') : '#e0761e', 7); strip(cx, gx, gy + 1, gw * P.gauge / 100, 5, '#ffcf72', 3); } if (full && !calm) glow('gold', gx + gw / 2, gy + 8, gw * .62, .28 + .16 * Math.sin(clock * .15));
  write(full ? 'Full light. Press Power' : P.gauge >= 25 ? 'Light' : 'Light is low', gx + 2, gy + 40, 18, 'Cap', '#f5e9cf');
  if (P.combo > 1 && P.comboT > 0) { const z = P.comboT > 44 ? 46 : 38; write(P.combo + ' hits', 20, portrait ? 246 : 184, z, 'Title', '#ffc45a'); }
}
function drawNar(vw) {
  if (!nar) { if (curse) { const a = Math.min(1, curse.t / 40); cx.globalAlpha = a; cx.font = '24px Cap'; const w = cx.measureText(curse.d).width + 44; const cy = portrait ? 158 : 90; strip(cx, vw / 2 - w / 2, cy, w, 40, '#2c1044', 4); write(curse.d, vw / 2, cy + 28, 24, 'Cap', '#e2c8ff', 'center'); cx.globalAlpha = 1; } return; }
  const t = nar.txt; let z = 34; cx.font = z + 'px Ink'; let w = cx.measureText(t).width; if (w > vw - 90) { z *= (vw - 90) / w; w = vw - 90; }
  const inn = ease(clamp(nar.n / 18, 0, 1)), out = nar.cut ? clamp(1.5 - nar.n2 / 46, 0, 1) : clamp((nar.dur + 60 - nar.n) / 16, 0, 1), x = vw / 2 - w / 2, y = (portrait ? 156 : 92) - 90 * (1 - inn);
  cx.save(); cx.globalAlpha = Math.min(1, out); cx.save(); cx.shadowColor = '#000b'; cx.shadowBlur = 12; cx.shadowOffsetY = 5; strip(cx, x - 30, y, w + 60, 54, '#c4a878', 6); cx.restore();
  const n = Math.min(t.length, Math.floor(nar.n / nar.dur * t.length)); cx.font = z + 'px Ink'; cx.textAlign = 'left'; cx.fillStyle = '#1a0620'; const s = t.slice(0, n); cx.fillText(s, x, y + 38);
  const e = x + cx.measureText(s).width;
  if (!nar.cut && nar.n < nar.dur) { cx.save(); cx.translate(e + 4, y + 38 + 3 * Math.sin(nar.n * .9)); cx.shadowColor = '#000a'; cx.shadowBlur = 6; cx.shadowOffsetY = 4; cx.beginPath(); cx.moveTo(0, 0); cx.quadraticCurveTo(0, -44, 50, -104); cx.lineTo(44, -78); cx.lineTo(52, -74); cx.lineTo(38, -52); cx.lineTo(44, -46); cx.lineTo(14, -14); cx.closePath(); cx.fillStyle = '#5a2a86'; cx.fill(); cx.shadowColor = 'transparent'; cx.beginPath(); cx.moveTo(0, 0); cx.quadraticCurveTo(6, -46, 50, -104); cx.quadraticCurveTo(26, -58, 8, -14); cx.closePath(); cx.fillStyle = '#f0e6d8'; cx.fill(); cx.lineWidth = 2.4; cx.strokeStyle = '#d8a03a'; cx.beginPath(); cx.moveTo(0, 0); cx.quadraticCurveTo(12, -48, 50, -104); cx.stroke(); cx.restore(); }
  if (nar.cut) { const u = clamp(nar.n2 / 12, 0, 1); cx.lineCap = 'round'; for (const [lw, c] of [[24, '#ff7a1a44'], [12, '#ff9a3a99'], [5, '#fff0c0']]) { cx.lineWidth = lw; cx.strokeStyle = c; cx.beginPath(); for (let i = 0; i <= 20; i++) cx.lineTo(x - 16 + (w + 32) * u * i / 20, y + 28 + 3 * Math.sin(i)); cx.stroke(); } }
  else { const m = nar.n < nar.dur ? 'Land hits to cross it out' : 'He finished it'; cx.font = '20px Cap'; const mw = cx.measureText(m).width, tw = mw + (nar.n < nar.dur ? 112 : 0), X = vw / 2 - tw / 2; strip(cx, X - 14, y + 62, tw + 28, 34, '#1c0c12dd', 3); write(m, X, y + 86, 20, 'Cap', '#ffd9a0'); if (nar.n < nar.dur) for (let i = 0; i < nar.need; i++) { cx.beginPath(); cx.arc(X + mw + 26 + i * 32, y + 79, 10, 0, 7); cx.fillStyle = i < nar.got ? '#ffc45a' : '#000'; cx.fill(); cx.lineWidth = 2.5; cx.strokeStyle = '#c4a878'; cx.stroke(); } }
  cx.restore();
}
function draw() {
  const dpr = cv.width / W;
  if (mode === 'menu') { drawMenu(dpr); return; } if (mode === 'road') { drawRoad(dpr); return; } if (mode === 'level') { drawLevel(dpr); return; } if (mode === 'ride') { drawRide(dpr); return; } if (mode === 'map') { drawMap(dpr); return; }
  let vw = 1280, vh = vw / VA, vx = 0, vy = 0;
  const wide = Math.min(1280, 720 * VA), inFight = mode === 'fight' && P; if (!inFight) return;
  const d = Math.abs(P.x - E.x), last = slow > 0 && !calm, L = result && (result.won ? E : P), zt = last ? .74 : cine && !calm ? .8 : clamp((d + 520) / wide, portrait ? .8 : Math.max(.74, nar ? .9 : 0, E.boss ? .84 : 0), 1) * (phase === 'end' && ph > 70 ? .84 : phase === 'intro' && ph < 70 ? .84 : 1);
  camZ += (zt - camZ) * (last ? .09 : .05); camX += ((last ? (L.x * 1.4 + (L === P ? E : P).x * .6) / 2 : cine && !calm ? (cine.f.x * 1.5 + (cine.f === P ? E : P).x * .5) / 2 : (P.x + E.x) / 2) - camX) * .12;
  vw = wide * camZ; vh = vw / VA; vx = clamp(camX - vw / 2, 0, 1280 - vw); const up = Math.max(P.y, E.y); vy = Math.max(0, Math.min(720 - vh, 720 - vh - Math.max(0, up + (last ? 450 : 380) - (FLOOR - (720 - vh)))));
  const s = W / vw * dpr, sx = calm ? 0 : shake * .7 * Math.sin(clock * 2.3), sy = calm ? 0 : shake * .5 * Math.cos(clock * 2.9);
  cx.setTransform(s, 0, 0, s, (-vx + sx) * s, (-vy + sy) * s); cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high';
  if (IMG[stage + '5']) { const px = (camX - 640) * .06; cx.drawImage(IMG[stage + Math.floor(clock / 8) % 6], -48 + px, -30, 1376, 774); }
  if (cine) { cx.fillStyle = `rgba(8,3,14,${.45 * clamp(cine.n / 8, 0, 1) * clamp((66 - cine.n) / 12, 0, 1)})`; cx.fillRect(-60, -40, 1400, 800); }
  for (const q of shots) if (POW[q.k].back) drawShot(q);
  const first = P.st === 'move' ? E : P; for (const f of [first, first === P ? E : P]) { if (f.who === 'harr') glow('gold', f.x + f.face * 62, FLOOR - f.y - 150, 170, .34 + .05 * Math.sin(clock * .21)); body(f); if (f.st === 'move' && f.mvName === 'super') glow(f.inked || f.boss ? 'ink' : 'fire', f.x, FLOOR - f.y - 200, 290, .5); }
  for (const q of shots) if (!POW[q.k].back) drawShot(q);
  for (const q of shots) { const g = LIT[q.k]; if (g) glow(g[0], q.x, FLOOR - q.y - g[2], g[1], .42 + .06 * Math.sin(clock * .3 + q.x * .01)); }
  for (const f of fx) if (f.k === 'burst' && f.n < 12) glow('fire', f.x, f.y, 210 * (f.s || 1), .7 * (1 - f.n / 12));
  for (const f of fx) { const i = Math.min(2, Math.floor(f.n / 6)); if (f.n > 17) continue; cx.save(); cx.translate(f.by ? f.by.x + f.d * 70 : f.x, f.y); cx.scale((f.d || 1) * (f.s || 1), f.s || 1); part('fx', f.k + i, 0, 0, FXU); cx.restore(); }
  for (const b of bits) { cx.save(); cx.translate(b.x, b.y); cx.rotate(b.a); cx.globalAlpha = clamp((70 - b.n) / 20, 0, 1); cx.fillStyle = b.c; cx.beginPath(); if (b.ink) cx.ellipse(0, 0, b.s * .8, b.s * .55, 0, 0, 7); else { cx.moveTo(-b.s, -b.s * .5); cx.lineTo(b.s * .4, -b.s); cx.lineTo(b.s, b.s * .3); cx.lineTo(-b.s * .3, b.s * .8); } cx.fill(); cx.restore(); }
  if (curse && curse.id === 'flood') { const a = Math.min(1, curse.t / 50, (400 - curse.t) / 50), y = FLOOR + 30 - 78 * a; cx.beginPath(); cx.moveTo(-20, 760); for (let x = -20; x <= 1300; x += 16) cx.lineTo(x, y + 8 * Math.sin(x * .02 + clock * .06) + 5 * Math.sin(x * .05 - clock * .04)); cx.lineTo(1300, 760); cx.closePath(); cx.fillStyle = '#160620e8'; cx.fill(); cx.lineWidth = 4; cx.strokeStyle = '#8a4ad8'; cx.stroke(); }
  if (curse && curse.id === 'dark') { const a = Math.min(1, curse.t / 50, (400 - curse.t) / 50) * .95, r = 215 + 12 * Math.sin(clock * .1), g = cx.createRadialGradient(P.x, FLOOR - P.y - 180, 60, P.x, FLOOR - P.y - 180, r); g.addColorStop(0, 'rgba(8,3,12,0)'); g.addColorStop(1, `rgba(8,3,12,${a})`); cx.fillStyle = g; cx.fillRect(-20, -20, 1320, 760); cx.fillStyle = `rgba(190,120,255,${a})`; if (E.hp > 0) for (const q of [0, 14]) { cx.beginPath(); cx.ellipse(E.x + E.face * (18 + q), FLOOR - E.y - (E.an.startsWith('crouch') ? 230 : 285), 5, 3, 0, 0, 7); cx.fill(); } }
  for (const w of words) { if (w.big) continue; const z = w.n < 5 ? .5 + w.n * .14 : 1.05, a = clamp((34 - w.n) / 10, 0, 1); cx.save(); cx.globalAlpha = a; cx.translate(clamp(w.x, vx + 110, vx + vw - 110), Math.max(vy + 190, w.y - w.n)); cx.rotate(w.r); cx.scale(z, z); part('fx', 'w_' + w.k, 0, 0, FXU); cx.restore(); }
  if (flash > 0 && !calm) { cx.fillStyle = `rgba(255,226,170,${flash * .025})`; cx.fillRect(-20, -20, 1320, 760); }
  weather(); near(stage); shade(vx, vy, vw, vh, .62);
  // flat things over the top
  const fw = portrait ? 760 : 1000, k = W / fw * dpr, fh = fw / VA; cx.setTransform(k, 0, 0, k, 0, 0);
  const big = (n, x, y, z = 1, a = 1) => { const q = ATLAS.fx[n], m = Math.min(z, (fw - 30) / (q[2] / FXU)); cx.save(); cx.globalAlpha = a; cx.translate(x, y); cx.scale(m, m); part('fx', n, 0, 0, FXU); cx.restore(); };
  if (last || cine) { const a = last ? clamp((130 - slow) / 14, 0, 1) * clamp(slow / 24, 0, 1) : clamp(cine.n / 10, 0, 1) * clamp((66 - cine.n) / 12, 0, 1), b = fh * .085 * a; cx.fillStyle = '#08030c'; cx.fillRect(0, 0, fw, b); cx.fillRect(0, fh - b, fw, b + 2); }
  if (cine) cutIn(fw, fh); else if (!last) hud(fw); if (!cine && !last) drawNar(fw);
  {
    for (const w of words) if (w.big) big('w_crossed', fw / 2, fh * .47, w.n < 6 ? .5 + w.n * .1 : 1.05, clamp((80 - w.n) / 16, 0, 1));
    const pop = u => u < 7 ? 2 - u / 7 : 1;
    if (phase === 'intro') { if (ph < 72) goal > 1 && big(E.boss && round === 1 ? 'w_final' : 'w_round' + Math.min(3, round), fw / 2, fh * .36, pop(ph)); else big('w_fight', fw / 2, fh * .36, pop(ph - 72)); }
    if (phase === 'end') { if (result.how === 'time' && ph < 70) big('w_time', fw / 2, fh * .36, pop(ph)); if (ph > 74) { big(result.won ? (E.boss ? 'w_crossed' : 'w_free') : 'w_inked', fw / 2, fh * .40, pop(ph - 74)); const t = result.won ? (E.boss ? 'His own ink takes him.' : P.hp > 99 ? 'Not one drop of ink on you.' : `The ink lets go of ${NAME[E.who]}.`) : `The ink takes ${NAME[P.who]}.`; if (ph > 100) { cx.font = '26px Cap'; const w = cx.measureText(t).width + 50; strip(cx, fw / 2 - w / 2, fh * .52, w, 44, '#1c0c12e6', 5); write(t, fw / 2, fh * .52 + 31, 26, 'Cap', '#ffe2b0', 'center'); } } }
    if (mode === 'fight' && paused) { cx.fillStyle = '#0a0410b0'; cx.fillRect(0, 0, fw, fh); write('Paused', fw / 2, fh / 2, 54, 'Title', '#f5e9cf', 'center'); }
  }
}

function pose_(sheet, k, x, y, z, u, face = 1, a = 1) { const q = ATLAS[sheet][k], im = q && IMG[sheet + '_' + q[6]]; if (!im) return; cx.save(); cx.globalAlpha = a; cx.translate(x, y); cx.scale(face * z, z); cx.drawImage(im, q[0], q[1], q[2], q[3], -q[4] / u, -q[5] / u, q[2] / u, q[3] / u); cx.restore(); }
function drawMenu(dpr) {
  const vh = 720, vw = vh * VA, hx = portrait ? 640 : clamp(vw * .225, 215, 300), vx = portrait ? 640 - vw / 2 : 0, s = W / vw * dpr, w = hero.on, st = hero.st, bg = st === 'road' ? 'road' : st + '0';
  cx.setTransform(s, 0, 0, s, -vx * s, 0); cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high'; cx.fillStyle = '#0f0815'; cx.fillRect(vx, 0, vw, vh); camX = 640 + (calm ? 0 : 40 * Math.sin(clock * .006));
  if (w && IMG[bg]) {
    const z = 1.06, a = clamp((clock - hero.t) / 24, 0, 1), n = Math.floor(clock / 9) % 8, wide = Math.max(1280, vw) * z; cx.globalAlpha = a; cx.drawImage(IMG[bg], (Math.max(1280, vw) - wide) / 2 + (640 - camX) * .1, -20, wide, wide * .5625); if (st === 'road' && IMG.road_b) for (const q of [0, 1280]) cx.drawImage(IMG.road_b, q + (640 - camX) * .3 - 40, 20, 1280, 700);
    cx.fillStyle = '#0803148c'; cx.fillRect(vx, 0, vw, vh); cx.globalAlpha = 1; glow('fire', hx - 30, 420, 430, .5 * a); const e = calm ? 1 : 1 - (1 - a) ** 3; cx.fillStyle = '#05020877'; cx.beginPath(); cx.ellipse(hx, 672, 190, 20, 0, 0, 7); cx.fill();
    pose_('hero_' + w, 'h' + n, hx - 60 * (1 - e) - 14, 668, portrait ? 1.16 : 1.46, 1.898, 1, a); if (w === 'harr') glow('gold', hx + 100, 410, 250, .4 + .05 * Math.sin(clock * .2));
  }
  weather(); if (w && st !== 'road') near(st); shade(vx, 0, vw, vh, .7);
  if (!portrait) { const g = cx.createLinearGradient(vw * .3, 0, vw * .62, 0); g.addColorStop(0, 'rgba(10,4,16,0)'); g.addColorStop(1, 'rgba(10,4,16,.82)'); cx.fillStyle = g; cx.fillRect(vw * .3, 0, vw, vh); }
  const fw = portrait ? 760 : 1000, k = W / fw * dpr, fh = fw / VA; cx.setTransform(k, 0, 0, k, 0, 0); const big = (n, x, y, z) => { cx.save(); cx.translate(x, y); cx.scale(z, z); part('fx', n, 0, 0, FXU); cx.restore(); };
  if (portrait) { big('w_t1', fw * .44, fh * .06, .48); big('w_t2', fw / 2, fh * .212, .68); if (w) nameplate(FULL[w], fw / 2, fh - 34, 34); }
  else { const X = fw * .69, q = short ? .62 : .74; big('w_t1', X, fh * (short ? .065 : .072), .56 * q * (short ? .8 : 1)); big('w_t2', X, fh * (short ? .185 : .185), .82 * q * (short ? .8 : 1)); if (w) nameplate(FULL[w], fw * hx / vw, fh - (short ? 26 : 30), short ? 30 : 30); }
}
function nameplate(t, x, y, z) { cx.font = z + 'px Title'; const w = cx.measureText(t).width; cx.save(); cx.shadowColor = '#000b'; cx.shadowBlur = 10; cx.shadowOffsetY = 4; strip(cx, x - w / 2 - 24, y - z * .98, w + 48, z * 1.42, '#c4a878', 4); cx.restore(); write(t, x, y, z, 'Title', '#2a1216', 'center'); }
function drawRoad(dpr) {
  const r = road, vh = 720, vw = Math.min(1280, vh * VA), hx = 800, vx = clamp(hx - vw * .64, 0, 1280 - vw), s = W / vw * dpr, lead = hx + r.pan, dawn = r.done, sx = calm ? 0 : shake * .7 * Math.sin(clock * 2.3); camX = 640;
  cx.setTransform(s, 0, 0, s, (-vx + sx) * s, 0); cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high'; cx.drawImage(IMG[r.sky], 0, 0, 1280, 720); if (dawn) glow('fire', 900, 380, 560, .4 + .1 * Math.sin(clock * .03));
  const roll = (im, sp, y, h, a = 1) => { let o = -((r.x * sp) % 1280); cx.globalAlpha = a; for (; o < 1280; o += 1280) cx.drawImage(im, o, y, 1281, h); cx.globalAlpha = 1; };
  roll(IMG.road_a, .22, 150, 570); if (dawn) { cx.fillStyle = 'rgba(255,120,40,.10)'; cx.fillRect(0, 0, 1280, 720); } roll(IMG.road_b, .6, 20, 700);
  const up = r.up > 0 && r.up < 28, lamp = up ? [lead + 72, FLOOR - 262] : [lead + 66, FLOOR - 150], li = (dawn ? .5 : up ? 1 : .62) * (r.dim > 0 ? .35 : 1) + .05 * Math.sin(clock * .23), U = .6, Z = GS;
  if (!dawn) { const R1 = up ? 560 : 400, g = cx.createRadialGradient(lamp[0], lamp[1], 40, lamp[0], lamp[1], R1); g.addColorStop(0, 'rgba(8,3,20,0)'); g.addColorStop(1, `rgba(8,3,20,${r.dim > 0 ? .78 : .6})`); cx.fillStyle = g; cx.fillRect(0, 0, 1280, 720); }
  for (const h of r.hands) if (h.st > 0) drawGrab(h);
  for (let i = r.line.length - 1; i >= 0; i--) { const q = r.line[i], x = hx - 150 - i * 108 + r.pan, y = FLOOR + (i % 2 ? -14 : 2), k = Math.floor(r.n / 6 + i * 3) % 8; if (x < vx - 160 || x > vx + vw + 160) continue; cx.fillStyle = '#05020877'; cx.beginPath(); cx.ellipse(x, y + 4, 84, 11, 0, 0, 7); cx.fill(); pose_('march_' + q, 'walk' + k, x, y, Z, U); }
  cx.fillStyle = '#05020877'; cx.beginPath(); cx.ellipse(lead, FLOOR + 6, 84, 11, 0, 0, 7); cx.fill(); pose_('march_harr', (up || dawn ? 'up' : 'walk') + Math.floor(r.n / 6) % 8, lead, FLOOR + 2, Z, U);
  glow('gold', lamp[0], lamp[1], up ? 340 : 230, li * .8); glow('fire', lamp[0] - 60, lamp[1] + 110, up ? 520 : 360, li * .34);
  for (const f of fx) { const i = Math.min(2, Math.floor(f.n / 6)); if (f.n > 17) continue; cx.save(); cx.translate(f.x, f.y); cx.scale(f.s || 1, f.s || 1); part('fx', f.k + i, 0, 0, FXU); cx.restore(); if (f.k === 'burst') glow('fire', f.x, f.y, 240, .8 * (1 - f.n / 18)); }
  for (const b of bits) { cx.save(); cx.translate(b.x, b.y); cx.rotate(b.a); cx.globalAlpha = clamp((70 - b.n) / 20, 0, 1); cx.fillStyle = b.c; cx.fillRect(-b.s * .7, -b.s * .5, b.s * 1.4, b.s); cx.restore(); }
  if (dawn) { cx.fillStyle = 'rgba(255,150,70,.09)'; cx.fillRect(0, 0, 1280, 720); } weather(); roll(IMG.road_c, 1.25, 606, 120); shade(vx, 0, vw, vh, .6);
  const fw = portrait ? 760 : 1000, k = W / fw * dpr, fh = fw / VA; cx.setTransform(k, 0, 0, k, 0, 0);
  if (dawn) { const n = 'w_home', z = Math.min(1, (r.n + 10) / 40) * (portrait ? .9 : short ? .5 : .6); cx.save(); cx.translate(fw / 2, fh * (portrait ? .2 : .12)); cx.scale(z, z); part('fx', n, 0, 0, FXU); cx.restore(); }
  else if (r.total) for (let i = 0; i < r.total; i++) { const X = fw / 2 + (i - (r.total - 1) / 2) * 34, h = r.hands[i]; cx.beginPath(); cx.arc(X, 28, 11, 0, 7); cx.fillStyle = h.lit ? '#ffc45a' : h.st === 2 ? '#5a2a86' : '#0009'; cx.fill(); cx.lineWidth = 2.5; cx.strokeStyle = '#c4a878'; cx.stroke(); if (h.lit) glow('gold', X, 28, 26, .5); }
}
function drawGrab(h) {      // a hand of ink pushing up through the road
  const u = h.st === 1 ? 1 - (1 - clamp(h.n / 22, 0, 1)) ** 3 : h.lit ? 1 - clamp(h.n / 16, 0, 1) : 1 - clamp((h.n - 14) / 20, 0, 1); if (u <= 0) return; const sway = .1 * Math.sin(clock * .12 + h.x * .01), x = h.x, H_ = 250 * u;
  cx.save(); cx.translate(x, FLOOR + 10); cx.scale(.8 * Math.min(1, u * 1.4), .8 * Math.min(1, u * 1.4)); part('fx', 'pool', 0, 0, FXU); cx.restore(); glow('ink', x, FLOOR - 110 * u, 190, .5 * u);
  cx.save(); cx.beginPath(); cx.rect(x - 400, FLOOR - 700, 800, 712); cx.clip(); cx.translate(x, FLOOR + 10); cx.rotate(sway); cx.fillStyle = '#1b0826'; cx.strokeStyle = '#8a4ad8'; cx.lineWidth = 3; cx.lineJoin = 'round';
  const F = [[-40, -.80, 92], [-26, -.30, 122], [0, -.02, 134], [25, .27, 120], [38, .82, 88]], limb = (w, col, k) => { cx.lineCap = 'round'; cx.strokeStyle = col; for (const [bx_, a, l] of F) { const L = l * u, g = .15 * Math.sin(clock * .2 + a * 6), y0 = -H_ * .60, m = a + g, e = m + (a < 0 ? -.35 : .35) * -1; cx.lineWidth = w; cx.beginPath(); cx.moveTo(bx_ * .5, y0 + 34); cx.lineTo(bx_, y0); cx.lineTo(bx_ + Math.sin(m) * L * .55, y0 - Math.cos(m) * L * .55); cx.stroke(); cx.lineWidth = w * .72; cx.beginPath(); cx.moveTo(bx_ + Math.sin(m) * L * .55, y0 - Math.cos(m) * L * .55); cx.lineTo(bx_ + Math.sin(m) * L * .55 + Math.sin(e) * L * .42, y0 - Math.cos(m) * L * .55 - Math.cos(e) * L * .42); cx.stroke(); } cx.lineWidth = w; cx.beginPath(); cx.moveTo(-40 - k, 30); cx.quadraticCurveTo(-20 - k, -H_ * .25, -40 - k * .6, -H_ * .60); cx.lineTo(40 + k * .6, -H_ * .60); cx.quadraticCurveTo(20 + k, -H_ * .25, 42 + k, 30); cx.closePath(); cx.fillStyle = col; cx.fill(); };
  limb(30, '#7a40c0', 5); limb(24, '#1b0826', 0); cx.strokeStyle = '#3a1a5c'; cx.lineWidth = 4; for (let i = 0; i < 3; i++) { cx.beginPath(); cx.moveTo(-16 + i * 15, 10); cx.quadraticCurveTo(-10 + i * 9, -H_ * .28, -20 + i * 19, -H_ * .56); cx.stroke(); } cx.restore();
}

// ---------- buttons, stick, keys, gamepad ----------
let touch = matchMedia('(pointer: coarse)').matches, paused = false; const stick = {x: 0, y: 0, id: null};
let fine = 1;
function sized() {
  const play = PLAY[mode] || mode === 'load' && (lv || ride);
  const r = $('#app').getBoundingClientRect(), aw = r.width, ah = r.height; portrait = ah > aw * 1.05; short = !portrait && ah < 480;
  VA = portrait ? .98 : clamp(aw / ah, 1.2, 16 / 9); W = Math.round(Math.min(aw, ah * VA)); if (portrait) { if (mode === 'menu') VA = clamp(aw / (ah * .44), .8, 1.7); else if (mode === 'map') VA = clamp(aw / (ah * .54), .7, 1.7); else if (mode === 'road') VA = clamp(aw / (ah * .56), .72, 1.7); W = Math.round(play ? Math.min(aw, ah * .58 * VA) : aw); } else if (!play) { VA = clamp(aw / ah, 1.2, 2.3); W = Math.round(Math.min(aw, ah * VA)); } H = Math.round(W / VA);
  const top = portrait ? (play ? 48 : 0) : (ah - H) / 2, left = (aw - W) / 2, d = Math.min(2, devicePixelRatio || 1, 1800 / W) * fine; cv.width = Math.round(W * d); cv.height = Math.round(H * d); cv.style.cssText = `left:${left}px;top:${top}px;width:${W}px;height:${H}px`; $('#vig').style.cssText = cv.style.cssText;
  $('#top').style.cssText = play ? (portrait ? 'right:6px;top:2px' : 'left:50%;transform:translateX(-50%);bottom:4px;top:auto;right:auto') : `right:4px;top:${portrait && mode === 'menu' ? Math.round(H * .3) : 2}px;flex-direction:column;align-items:flex-end;gap:0`; const mt = portrait ? top + H : 0; $('#menu').style.top = $('#road').style.top = $('#mapui').style.top = mt + 'px'; document.body.classList.toggle('jumping', mode === 'level' || mode === 'ride'); document.body.classList.toggle('riding', mode === 'ride'); document.body.classList.toggle('tall', portrait); document.body.classList.toggle('low', short);
  const pad = $('#pad'), py = portrait ? top + H + 6 : 0, ph_ = portrait ? ah - py : ah, u = portrait ? Math.min(aw / 7.2, ph_ / 5.1) : clamp(ah / 6.2, 50, 82); pad.style.cssText += `;left:0;top:${py}px;width:${aw}px;height:${ph_}px;pointer-events:none`;
  const st = $('#stick'), z = u * 2.7, cy = portrait ? ph_ / 2 : ph_ - z / 2 - 12; st.style.cssText = `left:${10}px;top:${cy - z / 2}px;width:${z}px;height:${z}px;pointer-events:auto`;
  const A = {punch: [-3.42, -.55, 1.32], kick: [-2.0, -.10, 1.32], slash: [-.72, -.72, 1.32], power: [-2.12, -1.52, 1.32], block: [-3.0, .92, 1.5]}, oy = portrait ? ph_ / 2 + u * .2 : ph_ - u * 1.85;
  if (mode === 'ride') { A.power = [-1.9, 0, 2.6]; A.block = [1.9 - aw / u + .5, 0, 2.6]; }
  for (const b of document.querySelectorAll('.b')) { const q = A[b.dataset.k], w = q[2] * u; b.style.cssText = `width:${w}px;height:${w * .84}px;left:${aw + q[0] * u - w / 2 - 8}px;top:${oy + q[1] * u - w * .42}px;pointer-events:auto;font-size:${Math.max(13, u * .25)}px;opacity:${portrait ? 1 : .84}`; }
  $('#keys').textContent = touch ? 'Stick up jumps. Flick it twice to dash. Down with Kick trips. Hold Block to guard.' : 'Move with the arrows or WASD, and tap twice to dash. J punch, K kick, L slash, U power, Shift or I block. A gamepad works too.';
}
const nub = $('#nub');
function stickAt(e) { const r = $('#stick').getBoundingClientRect(); let x = (e.clientX - r.left) / r.width * 2 - 1, y = (e.clientY - r.top) / r.height * 2 - 1; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } stick.x = Math.abs(x) > .28 ? x : 0; stick.y = y; nub.style.transform = `translate(${x * 60}%,${y * 60}%)`; }
$('#stick').addEventListener('pointerdown', e => { e.preventDefault(); stick.id = e.pointerId; try { $('#stick').setPointerCapture(e.pointerId); } catch (x) { /* fine */ } stickAt(e); });
$('#stick').addEventListener('pointermove', e => { if (e.pointerId === stick.id) stickAt(e); });
for (const n of ['pointerup', 'pointercancel']) $('#stick').addEventListener(n, () => { stick.x = stick.y = 0; stick.id = null; nub.style.transform = ''; });
for (const b of document.querySelectorAll('.b')) {
  const k = b.dataset.k, off = () => { b.classList.remove('on'); if (k === 'block') key.block = false; };
  b.addEventListener('pointerdown', e => { e.preventDefault(); b.classList.add('on'); if (k === 'block') key.block = true; else tap[k] = 9; });
  for (const n of ['pointerup', 'pointercancel', 'pointerleave']) b.addEventListener(n, off);
}
const KEYS = {ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'up', KeyW: 'up', Space: 'up', ArrowDown: 'down', KeyS: 'down', KeyJ: 'punch', KeyK: 'kick', KeyL: 'slash', KeyU: 'power', KeyI: 'block', ShiftLeft: 'block', ShiftRight: 'block'};
addEventListener('keydown', e => { if (mode === 'road' && ['Space', 'KeyJ', 'KeyU', 'ArrowUp', 'KeyW'].includes(e.code) && e.target.tagName !== 'BUTTON') { e.preventDefault(); if (!e.repeat) lift(); return; } if (mode === 'map' && e.code === 'Enter' && e.target.tagName !== 'BUTTON') { $('#mgo').click(); return; } if (!PLAY[mode]) return; if (e.code === 'Escape' || e.code === 'KeyP') { pause(!paused); return; } const k = KEYS[e.code]; if (!k) return; e.preventDefault(); if (e.repeat) return; if (['punch', 'kick', 'slash', 'power'].includes(k)) tap[k] = 9; else key[k] = true; });
addEventListener('keyup', e => { const k = KEYS[e.code]; if (k) key[k] = false; });
let gp = {};
function pads() { const g = navigator.getGamepads && [...navigator.getGamepads()].find(Boolean); if (!g) return; const b = i => g.buttons[i] && g.buttons[i].pressed, ax = g.axes[0] || 0, ay = g.axes[1] || 0, now = {punch: b(0), kick: b(1), slash: b(2), power: b(3)}; for (const k in now) { if (now[k] && !gp[k]) tap[k] = 9; } gp = now; key.block = b(5) || b(4); key.left = ax < -.4 || b(14); key.right = ax > .4 || b(15); key.up = ay < -.6 || b(12); key.down = ay > .5 || b(13); }
$('#road').addEventListener('pointerdown', e => { if (!e.target.closest('button')) lift(); }); cv.addEventListener('pointerdown', () => { if (mode === 'ride') { tap.hop = 9; key.held = true; } else lift(); }); addEventListener('pointerup', () => { key.held = false; }); $('#lift').addEventListener('pointerdown', e => { e.preventDefault(); lift(); }); $('#rskip').onclick = () => { if (road && !road.over) { for (const h of road.hands) if (h.st !== 2) { h.st = 2; h.n = 99; } arrive(); } };
function pause(v) { paused = v; $('#pause').textContent = v ? 'Resume' : 'Pause'; Snd.music(!v && (PLAY[mode]), stage); $('#leave').hidden = !(v && adv); }
$('#pause').onclick = () => pause(!paused);
$('#snd').onclick = () => { Snd.start(); $('#snd').textContent = Snd.toggle() ? 'Sound on' : 'Sound off'; };
for (const b of $('#lvl').children) b.onclick = () => setLevel(+b.dataset.l);
addEventListener('pointerdown', e => { if (e.pointerType === 'touch' && !touch) { touch = true; if (PLAY[mode]) $('#pad').style.display = 'block'; sized(); } }, true);
addEventListener('resize', sized); addEventListener('contextmenu', e => e.preventDefault());
document.addEventListener('visibilitychange', () => { if (document.hidden && (PLAY[mode])) pause(true); });
addEventListener('blur', () => { for (const k in key) key[k] = false; });

// ---------- load, then run ----------
let last = 0, acc = 0, frames = 0, spent = 0;
function loop(t) {
  requestAnimationFrame(loop); if (!$('#cinema').hidden) { last = t; return; } const d = Math.min(100, t - last); last = t; acc += d;
  if (mode !== 'load' && !paused && d < 100) { frames++; spent += d; if (frames === 100) { if (spent / frames > 25 && fine > .5) { fine *= .8; sized(); } frames = spent = 0; } }      // a slow phone gets a slightly softer picture instead of a slow game
  let n = 0; pads();
  while (acc >= 1000 / 60 && n < 5) { acc -= 1000 / 60; n++; if (!paused) tick(); } if (n === 5) acc = 0;
  if (!n) return; Snd.tick(P && phase === 'fight' && (P.hp < 40 || E.hp < 40));
  const b = document.querySelector('.b[data-k=power]'); if (P) b.classList.toggle('full', P.gauge >= 100 && mode === 'fight'); draw();
}
const more = (...w) => [...new Set(w.map(k => (POW[WHO[k][4]] || {}).s).filter(Boolean))];      // the extra sheets their powers are on
const only = L => { for (const k in IMG) if (!L.some(n => k === n || k.replace(/_?\d$/, '') === n)) delete IMG[k]; };      // let go of every drawing that is not needed now
const sheets = n => { const m = Math.max(...Object.values(ATLAS[n]).map(q => q[6])), a = []; for (let i = 0; i <= m; i++) a.push([n + '_' + i, `${n}_${i}.webp`]); return a; };
const scene = n => [0, 1, 2, 3, 4, 5].map(i => [n + i, `${n}${i}.jpg`]);
async function need(files) {
  const f = files.filter(q => !IMG[q[0]]); let got = 0; $('#bar i').style.width = '0';
  await Promise.all(f.map(([k, u]) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { IMG[k] = i; $('#bar i').style.width = $('#vsbar').style.width = ++got / f.length * 100 + '%'; ok(); }; i.onerror = () => no(new Error(u)); i.src = u + '?v=' + V; })));
}
Promise.all([need([...sheets('fx'), ...sheets('ui')]), ...['Ink', 'Title', 'Cap'].map(f => document.fonts.load('20px ' + f).catch(() => 0))]).then(() => {
  mode = 'menu'; $('#load').hidden = true; $('#say').textContent = HELLO; if (!location.hostname.endsWith('github.io')) $('#home').hidden = true; menu(); requestAnimationFrame(t => { last = t; loop(t); });
}).catch(e => { $('#lt').textContent = 'A drawing did not load (' + e.message + '). Reload the page to try again.'; });
$('#leave').onclick = () => { paused = false; $('#pause').textContent = 'Pause'; $('#leave').hidden = $('#pause').hidden = true; $('#pad').style.display = 'none'; P = E = null; Snd.music(false); shots = []; fx = []; bits = []; words = []; nar = curse = cine = null; slow = 0; showMap(); };
window.paperFight = {mind: () => think(P, E), lift, setLevel, setOut, showMap, startLevel, menu, get s() { return {mode, phase, ph, round, wins, goal, timer, P, E, nar, curse, shots, level, adv, lv, stage, road, cine, slow, paused, hero: hero.on}; }, adv: v => { adv = v; }, tick, draw, key, tap, think, begin, narrate: id => { bag = [LINES.find(l => l.id === id)]; narIn = 1; nar = null; }};
