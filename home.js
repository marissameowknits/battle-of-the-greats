// the walk home at the top of the page, drawn from the same paper as the game
{
const cv = document.querySelector('#walk'), cx = cv.getContext('2d'), V = 7, IMG = {}, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const LINE = ['caesar', 'joan', 'rames', 'cleo', 'beard2', 'tomoe', 'neil', 'musa'], FLOOR = 652, motes = Array.from({length: 26}, () => ({x: Math.random() * 1700, y: Math.random() * 700, s: 1.6 + Math.random() * 2.6, a: Math.random() * 6}));
let Z = .7, W = 0, H = 0, x = 0, n = 0, seen = true, last = 0;
const load = (k, u) => new Promise(ok => { const i = new Image(); i.onload = () => { IMG[k] = i; ok(); }; i.onerror = ok; i.src = u + '?v=' + V; });
function size() { const r = cv.getBoundingClientRect(), d = Math.min(1.6, devicePixelRatio || 1); W = r.width; H = r.height; cv.width = Math.round(W * d); cv.height = Math.round(H * d); draw(); }
function body(k, px, y) { const q = ATLAS.march[k], im = q && IMG['march_' + q[6]]; if (!im) return; cx.drawImage(im, q[0], q[1], q[2], q[3], px - q[4] / .6 * Z, y - q[5] / .6 * Z, q[2] / .6 * Z, q[3] / .6 * Z); }
function glow(px, py, r, a, c) { const g = cx.createRadialGradient(px, py, 4, px, py, r); g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(.4, `rgba(${c},${a * .34})`); g.addColorStop(1, `rgba(${c},0)`); cx.globalCompositeOperation = 'lighter'; cx.fillStyle = g; cx.fillRect(px - r, py - r, r * 2, r * 2); cx.globalCompositeOperation = 'source-over'; }
function draw() {
  if (!IMG.road || !W) return; const s = cv.height / 720, vw = cv.width / s, lead = vw < 760 ? vw * .70 : vw / 2 + 330; Z = vw < 760 ? .66 : .72; cx.setTransform(s, 0, 0, s, 0, 0); cx.imageSmoothingQuality = 'high';
  const sky = Math.max(1280, vw); cx.drawImage(IMG.road, (vw - sky) / 2, 720 - sky * .5625 < 0 ? (720 - sky * .5625) * .2 : 0, sky, sky * .5625);
  const roll = (im, sp, y, h) => { if (im) for (let o = -((x * sp) % 1280); o < vw; o += 1280) cx.drawImage(im, o, y, 1281, h); };
  roll(IMG.road_a, .22, 150, 570); roll(IMG.road_b, .6, 20, 700); const lx = lead + 70 * Z, ly = FLOOR - 176 * Z;
  const g = cx.createRadialGradient(lx, ly, 40, lx, ly, Math.max(560, vw * .5)); g.addColorStop(0, 'rgba(8,3,20,0)'); g.addColorStop(1, 'rgba(8,3,20,.66)'); cx.fillStyle = g; cx.fillRect(0, 0, vw, 720);
  for (let i = LINE.length - 1; i >= -1; i--) { const px = i < 0 ? lead : lead - (160 + i * (vw < 760 ? 132 : 164)) * Z, y = FLOOR + (i % 2 ? -14 : 2); if (px < -170) continue; cx.fillStyle = '#05020877'; cx.beginPath(); cx.ellipse(px, y + 4, 92 * Z, 9, 0, 0, 7); cx.fill(); body((i < 0 ? 'harr' : LINE[i]) + '_walk' + Math.floor(n / 6 + i * 3 + 9) % 8, px, y); }
  const f = .05 * Math.sin(n * .23); glow(lx, ly, 250, .62 + f, '255,205,110'); glow(lx - 50, ly + 110, 420, .22 + f, '255,150,50');
  cx.fillStyle = '#ffd9a0'; for (const m of motes) { cx.globalAlpha = .4; cx.fillRect((m.x + 1700 - x * .8 % 1700) % 1700, m.y + 14 * Math.sin(n * .02 + m.a), m.s, m.s); } cx.globalAlpha = 1; roll(IMG.road_c, 1.25, 606, 120);
  const t = cx.createLinearGradient(0, 0, 0, 380); t.addColorStop(0, 'rgba(10,4,22,.72)'); t.addColorStop(1, 'rgba(10,4,22,0)'); cx.fillStyle = t; cx.fillRect(0, 0, vw, 380);
}
function loop(t) { requestAnimationFrame(loop); if (!seen || document.hidden || t - last < 15) return; const d = Math.min(3, (t - last) / 16.7); last = t; x += 3 * d; n += d; draw(); }
new IntersectionObserver(e => { seen = e[0].isIntersecting; }).observe(cv); addEventListener('resize', size);
Promise.all([load('road', 'play/road.jpg'), load('road_a', 'play/road_a.webp'), load('road_b', 'play/road_b.webp'), load('road_c', 'play/road_c.webp'), load('march_0', 'play/march_0.webp'), load('march_1', 'play/march_1.webp')]).then(() => { size(); if (!still) requestAnimationFrame(loop); });
document.querySelector('a[href="#film"]').addEventListener('click', () => { const p = document.querySelector('#v').play(); if (p) p.catch(() => 0); });
if ('serviceWorker' in navigator && location.hostname.endsWith('github.io')) navigator.serviceWorker.register('sw.js').catch(() => 0);
}
