/* Reel 4: the electric Advent candlestick (window triangle). White look, accent warm orange. */
const ACC = '#E8730C', NIGHT = '#1E2A4A', GLOW = '#FFD866';
/* seven-light candlestick; lit = how many bulbs glow (class b0..b6) */
function stakeSVG(s, lit) {
  s = s || 1; lit = lit === undefined ? 7 : lit;
  const xs = [-180, -120, -60, 0, 60, 120, 180], hs = [60, 110, 160, 210, 160, 110, 60];
  let c = '';
  xs.forEach((x, i) => {
    const top = -hs[i];
    c += `<rect x="${x - 9}" y="${top}" width="18" height="${hs[i] - 20}" rx="4" fill="#fff" stroke="${P.ink}" stroke-width="5"/>
    <g class="b b${i}" opacity="${i < lit ? 1 : 0}"><circle cx="${x}" cy="${top - 22}" r="34" fill="${GLOW}" opacity=".45"/></g>
    <path d="M${x} ${top - 44} Q${x + 16} ${top - 20} ${x} ${top - 2} Q${x - 16} ${top - 20} ${x} ${top - 44} Z" class="f f${i}" fill="${i < lit ? '#FFB800' : '#D9D4C8'}" stroke="${P.ink}" stroke-width="4"/>`;
  });
  return `<svg viewBox="-230 -280 460 300" width="${460 * s}" height="${300 * s}" overflow="visible">
  <path d="M-205 -20 L0 -150 L205 -20 Z" fill="#C68B4E" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <path d="M-150 -20 L0 -112 L150 -20 Z" fill="${P.paper}" stroke="${P.ink}" stroke-width="5" stroke-linejoin="round"/>
  <rect x="-215" y="-22" width="430" height="24" rx="8" fill="#A8703A" stroke="${P.ink}" stroke-width="6"/>${c}</svg>`;
}
function litStake(api, t, id, times) {
  const el = api.el(id); if (!el) return;
  times.forEach((at, i) => {
    const p = api.p(t, at, 0.18, 'outBack');
    const g = el.querySelector('.b' + i), f = el.querySelector('.f' + i);
    if (g) g.setAttribute('opacity', (p * (0.85 + 0.15 * Math.sin(t * 9 + i))).toFixed(2));
    if (f) f.setAttribute('fill', p > 0.5 ? '#FFB800' : '#D9D4C8');
  });
}
/* window with a small glowing triangle */
function winSVG(w, h, on) {
  return `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" overflow="visible"><rect x="4" y="4" width="${w - 8}" height="${h - 8}" rx="8" fill="${NIGHT}" stroke="${P.ink}" stroke-width="7"/>
  <path d="M${w / 2} 4 V${h - 4} M4 ${h * 0.45} H${w - 4}" stroke="${P.ink}" stroke-width="5"/>
  <g class="tri" opacity="${on ? 1 : 0}"><ellipse cx="${w / 2}" cy="${h - 46}" rx="${w * 0.36}" ry="34" fill="${GLOW}" opacity=".35"/>
  <path d="M${w * 0.2} ${h - 18} L${w / 2} ${h - 70} L${w * 0.8} ${h - 18} Z" fill="none" stroke="${GLOW}" stroke-width="7" stroke-linejoin="round"/>
  ${[0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8].map((k, i) => `<circle cx="${w * k}" cy="${h - 18 - (i < 4 ? i : 6 - i) * 17 - 8}" r="6" fill="#FFF3B0"/>`).join('')}</g></svg>`;
}
function facade(id, cols, rows, o) {
  o = o || {}; const W = 150, H = 170, gx = 40, gy = 44;
  const fw = cols * W + (cols + 1) * gx, fh = rows * H + (rows + 1) * gy + 30;
  let s = `<svg viewBox="0 0 ${fw} ${fh + 60}" width="${fw}" height="${fh + 60}" overflow="visible"><path d="M-14 62 L${fw / 2} 0 L${fw + 14} 62 Z" fill="#B5432E" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <rect x="0" y="60" width="${fw}" height="${fh}" fill="${o.wall || '#F2D9A0'}" stroke="${P.ink}" stroke-width="7"/>`;
  let k = 0;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const x = gx + c * (W + gx), y = 60 + gy + r * (H + gy);
    s += `<g class="w w${k}" transform="translate(${x} ${y})">${winSVG(W, H, true).replace(/<svg[^>]*>|<\/svg>/g, '')}</g>`; k++;
  }
  return { id, svg: s + '</svg>', anchor: 'bottom' };
}
function lightFacade(api, t, id, n, at0, step) {
  const el = api.el(id); if (!el) return;
  for (let k = 0; k < n; k++) {
    const g = el.querySelector('.w' + k + ' .tri'); if (!g) continue;
    const p = at0 === null ? 1 : api.p(t, at0 + ((k * 5) % n) * step, 0.15);
    g.setAttribute('opacity', (p * (0.88 + 0.12 * Math.sin(t * 5 + k))).toFixed(2));
  }
}
const BOX = (label) => `<svg viewBox="0 0 300 220" width="300" height="220" overflow="visible"><path d="M10 70 L150 30 L290 70 L290 200 L10 200 Z" fill="#D9A866" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/><path d="M10 70 H290" stroke="${P.ink}" stroke-width="6"/>
  ${[60, 110, 160, 210].map((x, i) => `<path d="M${x} 74 q${i % 2 ? 14 : -14} -46 4 -74" stroke="#3B7D4F" stroke-width="5" fill="none"/><path d="M${x + 4} -18 q12 14 0 30 q-12 -16 0 -30 Z" fill="${i % 2 ? '#D9D4C8' : '#FFB800'}" stroke="${P.ink}" stroke-width="4"/>`).join('')}
  <rect x="36" y="100" width="228" height="68" rx="8" fill="#fff" stroke="${P.ink}" stroke-width="5"/><text x="150" y="150" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="46" fill="${P.red}">${label}</text></svg>`;
const SHELF = `<svg viewBox="0 0 420 520" width="420" height="520"><path d="M20 10 V510 M400 10 V510 M20 170 H400 M20 340 H400 M20 505 H400" stroke="${P.ink}" stroke-width="8" fill="none"/>
  ${[[50, 90], [170, 90], [290, 90], [90, 260], [230, 260], [50, 426], [170, 426], [290, 426]].map(([x, y]) => `<rect x="${x}" y="${y}" width="96" height="76" rx="6" fill="#D9A866" stroke="${P.ink}" stroke-width="5"/>`).join('')}</svg>`;
const HEART = `<svg viewBox="0 0 100 90" width="100" height="90"><path d="M50 84 Q-6 44 14 16 Q34 -6 50 22 Q66 -6 86 16 Q106 44 50 84 Z" fill="${P.red}" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/></svg>`;
const floor = (y) => ({ svg: `<svg viewBox="0 0 1080 26" width="1080" height="26"><rect width="1080" height="8" rx="4" fill="${P.ink}"/></svg>`, x: 540, y });

REEL.define({
  theme: { accent: ACC, yellow: P.gold, bg: P.paper, ink: P.ink },
  captions: { style: 'ghost', y: 0.735, size: 72, maxWords: 3, color: P.ink, futureOpacity: 0.42, kwColor: ACC, kwText: '#fff' },
  anchor: { kicker: 'Sweden, explained', title: 'The *triangle*', em: ACC, color: '#fff', kickerBg: P.gold, until: '@Christmas' },
  bannerStyle: { y: 290, size: 44, bg: P.gold },
  fx: { vignette: 0 }, bg: BG, tail: 0.7,
  beats: [
    { id: 'hook',
      camera: [{ at: '@triangle', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }, { at: '@And it', dur: 0.4, zoom: 1.0, y: 960 }],
      items: [
        floor(1258),
        Object.assign(facade('fac', 3, 3), { x: 320, y: 1258, scale: 0.9 }),
        { svg: stakeSVG(0.78), anchor: 'bottom', x: 830, y: 800, loop: { bob: 4 }, move: [{ at: 0, dur: 0.45, scale: 1.12, ease: 'outBack' }, { at: 0.5, dur: 0.3, scale: 1.0 }] },
        tagItem('Every December', { x: 830, y: 500, rot: 3, in: 'none' }),
        tagItem('In every window', { x: 300, y: 560, rot: -3, at: '@window' }, P.ink, '#fff'),
        tagItem('7 lights', { x: 830, y: 880, rot: -3, at: '@triangle' }, ACC, '#fff'),
        { svg: BOX('BROKEN'), x: 830, y: 1110, in: { at: '@box', fx: 'pop' } },
      ],
      draw: (t, api) => lightFacade(api, t, 'fac', 9, -3, 0.1) },

    { id: 'warehouse', start: '@Gothenburg', transition: 'whip-left', banner: 'GOTHENBURG, 1934',
      camera: [{ at: '@faulty', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }, { at: '@and his', dur: 0.4, zoom: 1.0, y: 960 }],
      items: [
        floor(1258),
        { svg: SHELF, anchor: 'bottom', x: 770, y: 1258, scale: 1.0 },
        { type: 'person', x: 300, y: 1258, size: 0.95, top: '#3B6EA8', pants: '#3B3F4A', hairStyle: 'side', hair: '#7A5230', pose: 'hold', expression: 'smile', in: { at: '@Oskar', fx: 'pop' } },
        { type: 'calendar', top: 'YEAR', big: '1934', x: 300, y: 820, rot: -4, in: { at: 0.2, fx: 'pop' }, out: { at: '@Oskar', fx: 'fade', dur: 0.15 } },
        tagItem('Oskar Andersson', { x: 300, y: 600, rot: -2, at: '@Oskar', out: '@and his' }),
        tagItem('Philips warehouse', { x: 760, y: 560, rot: 2, at: '@Philips' }, P.ink, '#fff'),
        { svg: BOX('RETURN'), x: 1300, y: 1000, scale: 0.8, at: '@Electric', in: 'none', sfx: 'swish', move: [{ at: '@Electric', dur: 0.5, x: 560, ease: 'outCubic' }] },
        { svg: BOX('RETURN'), x: 1300, y: 1150, scale: 0.8, at: '@coming', in: 'none', sfx: 'swish', move: [{ at: '@coming', dur: 0.5, x: 600, ease: 'outCubic' }] },
        { type: 'stamp', text: 'Faulty', color: P.red, x: 600, y: 860, rot: -8, size: 60, at: '@faulty' },
        { type: 'tile', icon: 'check', text: 'Works', color: P.green, size: 200, x: 300, y: 550, at: '@save' },
      ] },

    { id: 'idea', start: '@So he tries', transition: 'cut', banner: 'THE IDEA',
      camera: [{ at: '@seven', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }, { at: '@and puts', dur: 0.4, zoom: 1.0, y: 960 }],
      items: [
        { type: 'tile', icon: 'bulb', text: 'Idea', color: P.gold, size: 190, x: 250, y: 540, at: '@tries', loop: { bob: 5 }, out: { at: '@and puts', fx: 'fade', dur: 0.2 } },
        { svg: `<svg viewBox="0 0 640 560" width="640" height="560"><rect x="6" y="6" width="628" height="548" rx="12" fill="${NIGHT}" stroke="${P.ink}" stroke-width="9"/><path d="M320 6 V554 M6 250 H634" stroke="${P.ink}" stroke-width="7"/><rect x="-20" y="540" width="680" height="30" rx="8" fill="#fff" stroke="${P.ink}" stroke-width="7"/></svg>`, x: 540, y: 880, in: { at: '@and puts', fx: 'fade', dur: 0.4 }, sfx: false },
        { id: 'stake', svg: stakeSVG(1.25, 0), anchor: 'bottom', x: 540, y: 1140 },
        { type: 'counter', from: 0, to: 7, dur: 1.2, format: '{n} LIGHTS', x: 790, y: 500, size: 60, color: '#fff', bg: P.ink, at: '@seven' },
        tagItem('Wooden candlestick', { x: 540, y: 1225, rot: -2, at: '@wooden', out: '@parents' }, '#C68B4E', '#fff'),
        tagItem("His parents' window", { x: 540, y: 1225, rot: 2, at: '@parents' }),
      ],
      draw: (t, api) => { const c = api.cue('@seven') - api.start; litStake(api, t, 'stake', [0, 1, 2, 3, 4, 5, 6].map(i => c + i * 0.17)); } },

    { id: 'react', start: '@The neighbours', transition: 'whip-left', banner: 'THE REACTION',
      camera: [{ at: '@sells out', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1258),
        { svg: winSVG(260, 300, true), x: 540, y: 700, out: { at: '@But', fx: 'fade', dur: 0.2 } },
        { type: 'person', x: 200, y: 1258, size: 0.6, top: P.teal, hairStyle: 'long', hair: '#3A2A20', pose: 'cheer', expression: 'grin', out: { at: '@But', fx: 'fade', dur: 0.2 } },
        { type: 'person', x: 380, y: 1258, size: 0.6, top: P.purple, hairStyle: 'short', pose: 'point', expression: 'smile', out: { at: '@But', fx: 'fade', dur: 0.2 } },
        { svg: HEART, x: 290, y: 780, in: { at: '@love', fx: 'pop' }, loop: { bob: 8, pulse: 0.08, period: 0.9 }, out: { at: '@But', fx: 'fade', dur: 0.2 } },
        { type: 'person', x: 800, y: 1258, size: 0.62, top: '#2E3440', hairStyle: 'bald', glasses: true, pose: 'think', expression: 'neutral', in: { at: '@bosses', fx: 'pop' }, out: { at: '@But', fx: 'fade', dur: 0.2 } },
        { type: 'tile', icon: 'question', text: 'Hmm', color: P.blue, size: 200, x: 800, y: 760, at: '@Not', out: { at: '@But', fx: 'fade', dur: 0.2 } },
        { type: 'text', text: 'A few years later…', size: 54, weight: 900, textColor: P.ink, x: 540, y: 500, at: '@a few' },
        { type: 'calendar', top: 'YEAR', big: '1934', x: 540, y: 800, rot: -3, in: { at: '@But', fx: 'pop' }, pages: [{ at: '@later', big: '1937' }], out: { at: '@Philips', fx: 'fade', dur: 0.2 } },
        ...[[330, 1160], [540, 1160], [750, 1160], [435, 1000], [645, 1000], [540, 840]].map(([x, y], i) => ({ svg: BOX('NEW'), x, y, scale: 0.62, in: { at: '@Philips+' + (0.15 + i * 0.12).toFixed(2), fx: 'pop' }, sfx: i ? false : 'pop' })),
        { type: 'stamp', text: 'Sold out', color: P.red, x: 540, y: 1000, rot: -8, size: 100, at: '@sells out' },
      ] },

    { id: 'nine', start: '@By the nineties', transition: 'zoom-out', banner: 'BY THE 1990s',
      camera: [{ at: '@nine', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1232),
        Object.assign(facade('fac2', 5, 2, { wall: '#EFC9B0' }), { x: 520, y: 1232, scale: 0.84 }),
        { type: 'card', kicker: 'Swedish homes', value: '*9* in 10', size: 84, x: 540, y: 640, rot: -2, at: '@nine' },
        tagItem('Advent', { x: 800, y: 560, rot: 3, at: '@Advent' }, ACC, '#fff'),
        credit('Survey from the 1990s, cited by Nordiska museet', { y: 1272, at: '@Swedish' }),
      ],
      draw: (t, api) => {
        const el = api.el('fac2'); if (!el) return;
        for (let k = 0; k < 10; k++) { const g = el.querySelector('.w' + k + ' .tri'); if (g) g.setAttribute('opacity', (k === 7 ? 0 : api.p(t, api.cue('@about') - api.start + ((k * 3) % 10) * 0.12, 0.15)).toFixed(2)); }
      } },

    { id: 'count', start: '@So tonight', transition: 'cut', banner: 'YOUR TURN',
      camera: [{ at: '@count', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }, { at: '@How', dur: 0.4, zoom: 1.0, y: 960 }],
      items: [
        floor(1258),
        Object.assign(facade('fac3', 3, 3), { x: 540, y: 1258, scale: 0.9 }),
        { type: 'sticker', text: '*Count* them', bg: '#fff', textColor: P.ink, em: ACC, size: 60, x: 540, y: 450, rot: -3, at: '@count' },
        ...[[262, 664], [540, 664], [818, 664], [262, 864], [540, 864]].map(([x, y], i) => ({ type: 'text', text: String(i + 1), size: 70, weight: 900, textColor: '#fff', bg: ACC, pad: '0px 22px', radius: 40, x, y, in: { at: '@triangles+' + (i * 0.22).toFixed(2), fx: 'pop' } })),
      ],
      draw: (t, api) => lightFacade(api, t, 'fac3', 9, null, 0) },

    signoffBeat(),
  ],
});
