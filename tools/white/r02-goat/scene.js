/* Reel 2: the Gävle goat. White look, accent red. */
const ACC = P.red, STRAW = '#E8C25A', STRAW2 = '#C99A2E';
function goatSVG(o) {
  o = o || {};
  const straw = (() => { const r = REEL.rng(7); let s = ''; for (let i = 0; i < 70; i++) { const x = 70 + r() * 330, y = 150 + r() * 150; s += `<path d="M${x.toFixed(0)} ${y.toFixed(0)} l${(r() * 30 - 15).toFixed(0)} ${(16 + r() * 16).toFixed(0)}" stroke="${STRAW2}" stroke-width="4" stroke-linecap="round" opacity=".7"/>`; } return s; })();
  return `<svg viewBox="0 0 520 600" width="${520 * (o.s || 1)}" height="${600 * (o.s || 1)}" overflow="visible">
  <ellipse cx="250" cy="588" rx="210" ry="16" fill="rgba(22,23,27,.12)"/>
  <g class="goat">
  <rect x="96" y="300" width="46" height="280" rx="16" fill="${STRAW}" stroke="${P.ink}" stroke-width="7"/><rect x="170" y="300" width="46" height="280" rx="16" fill="${STRAW}" stroke="${P.ink}" stroke-width="7"/>
  <rect x="300" y="300" width="46" height="280" rx="16" fill="${STRAW}" stroke="${P.ink}" stroke-width="7"/><rect x="368" y="300" width="46" height="280" rx="16" fill="${STRAW}" stroke="${P.ink}" stroke-width="7"/>
  ${[96, 170, 300, 368].map(x => `<rect x="${x - 3}" y="420" width="52" height="16" rx="5" fill="${P.red}" stroke="${P.ink}" stroke-width="4"/><rect x="${x - 3}" y="520" width="52" height="16" rx="5" fill="${P.red}" stroke="${P.ink}" stroke-width="4"/>`).join('')}
  <rect x="60" y="150" width="380" height="180" rx="70" fill="${STRAW}" stroke="${P.ink}" stroke-width="7"/>${straw}
  <rect x="150" y="146" width="22" height="188" fill="${P.red}" stroke="${P.ink}" stroke-width="4"/><rect x="330" y="146" width="22" height="188" fill="${P.red}" stroke="${P.ink}" stroke-width="4"/>
  <path d="M60 200 Q20 180 30 140" stroke="${STRAW}" stroke-width="26" stroke-linecap="round" fill="none"/><path d="M60 200 Q20 180 30 140" stroke="${P.ink}" stroke-width="5" fill="none" opacity=".35"/>
  <path d="M380 170 L420 60 L500 60 L470 190 Z" fill="${STRAW}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <rect x="404" y="100" width="88" height="18" rx="6" fill="${P.red}" stroke="${P.ink}" stroke-width="4" transform="rotate(-8 448 109)"/>
  <path d="M410 20 Q470 0 540 40 Q560 110 500 130 L420 90 Z" fill="${STRAW}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <path d="M430 24 Q380 -60 300 -40" stroke="${STRAW2}" stroke-width="20" stroke-linecap="round" fill="none"/><path d="M430 24 Q380 -60 300 -40" stroke="${P.ink}" stroke-width="5" fill="none" opacity=".4"/>
  <path d="M452 20 Q420 -70 350 -80" stroke="${STRAW2}" stroke-width="20" stroke-linecap="round" fill="none"/>
  <circle cx="490" cy="62" r="9" fill="${P.ink}"/><path d="M520 108 Q526 140 510 160" stroke="${STRAW2}" stroke-width="14" stroke-linecap="round" fill="none"/>
  </g>
  <g class="flames" opacity="0">${[[110, 580, 1.0], [200, 580, 1.3], [320, 580, 1.2], [400, 580, 0.9], [250, 330, 1.5], [120, 300, 1.0], [390, 290, 1.1]].map(([x, y, k], i) => `<g class="fl" data-i="${i}" transform="translate(${x} ${y}) scale(${k})"><path d="M0 0 Q-44 -50 -10 -110 Q-4 -70 16 -86 Q50 -40 0 0 Z" fill="#FF7A1A" stroke="${P.ink}" stroke-width="5" stroke-linejoin="round"/><path d="M2 -6 Q-18 -34 2 -66 Q22 -34 2 -6 Z" fill="#FFD23F"/></g>`).join('')}</g>
  </svg>`;
}
function driveGoat(api, t, id, cfg) {
  const el = api.el(id); if (!el) return;
  const f = typeof cfg.fire === 'function' ? cfg.fire(t) : (cfg.fire || 0);
  const fl = el.querySelector('.flames'); fl.setAttribute('opacity', f.toFixed(2));
  el.querySelectorAll('.fl').forEach((g, i) => {
    const base = g.getAttribute('transform').split(' scale')[0];
    const k = [1.0, 1.3, 1.2, 0.9, 1.5, 1.0, 1.1][i] * (0.85 + 0.25 * Math.sin(t * 14 + i * 1.7)) * f;
    g.setAttribute('transform', `${base} scale(${Math.max(0.01, k).toFixed(3)})`);
  });
  const g = el.querySelector('.goat');
  const dark = typeof cfg.char === 'function' ? cfg.char(t) : (cfg.char || 0);
  g.style.filter = dark > 0.01 ? `brightness(${(1 - 0.55 * dark).toFixed(2)}) saturate(${(1 - 0.6 * dark).toFixed(2)})` : '';
}
const goatItem = (id, o) => Object.assign({ id, svg: goatSVG(), anchor: 'bottom', x: 520, y: 1260 }, o);
const CAR = `<svg viewBox="0 0 360 170" width="360" height="170"><path d="M20 120 Q24 80 70 76 L110 30 Q120 20 140 20 L240 20 Q262 20 276 40 L300 76 Q340 82 344 120 Z" fill="${P.blue}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/><path d="M124 40 H180 V76 H96 Z M196 40 H240 L270 76 H196 Z" fill="#CFE6FA" stroke="${P.ink}" stroke-width="5" stroke-linejoin="round"/><circle cx="96" cy="124" r="30" fill="${P.ink}"/><circle cx="96" cy="124" r="12" fill="#ddd"/><circle cx="270" cy="124" r="30" fill="${P.ink}"/><circle cx="270" cy="124" r="12" fill="#ddd"/></svg>`;
const ARROW = `<svg viewBox="0 0 300 80" width="300" height="80"><path d="M10 40 H240" stroke="#7A5230" stroke-width="9" stroke-linecap="round"/><path d="M236 20 L286 40 L236 60 Z" fill="#888" stroke="${P.ink}" stroke-width="5" stroke-linejoin="round"/><path d="M10 40 l-6 -18 M26 40 l-6 -18 M10 40 l-6 18 M26 40 l-6 18" stroke="${P.red}" stroke-width="6" stroke-linecap="round"/><path d="M250 40 Q230 -6 268 -16 Q262 8 282 4 Q296 30 250 40 Z" fill="#FF7A1A" stroke="${P.ink}" stroke-width="4"/></svg>`;
const GINGER = `<svg viewBox="0 0 200 300" width="200" height="300"><ellipse cx="100" cy="290" rx="70" ry="9" fill="rgba(22,23,27,.12)"/><g fill="#B5713A" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"><rect x="30" y="110" width="140" height="36" rx="18"/><rect x="64" y="96" width="72" height="120" rx="26"/><rect x="60" y="190" width="34" height="96" rx="16"/><rect x="106" y="190" width="34" height="96" rx="16"/><circle cx="100" cy="60" r="50"/></g><circle cx="82" cy="54" r="7" fill="#fff"/><circle cx="118" cy="54" r="7" fill="#fff"/><path d="M78 76 Q100 96 122 76" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round"/><circle cx="100" cy="130" r="7" fill="${P.red}"/><circle cx="100" cy="160" r="7" fill="${P.red}"/><path d="M36 128 h20 M144 128 h20 M66 268 h22 M112 268 h22" stroke="#fff" stroke-width="5" stroke-linecap="round"/></svg>`;
const FENCE = `<svg viewBox="0 0 760 240" width="760" height="240">${Array.from({ length: 13 }, (_, i) => `<path class="draw" d="M${20 + i * 60} 240 V40 l20 -30 l20 30 V240" stroke="${P.ink}" stroke-width="7" fill="none" stroke-linejoin="round"/>`).join('')}<path class="draw" d="M0 100 H760 M0 190 H760" stroke="${P.ink}" stroke-width="7"/></svg>`;
const BIRD = (c) => `<svg viewBox="0 0 120 90" width="120" height="90"><path d="M10 50 Q40 10 80 30 L112 26 L92 44 Q90 76 50 78 Q20 76 10 50 Z" fill="${c || '#3A3F4A'}" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/><circle cx="82" cy="38" r="5" fill="#fff"/><path d="M40 50 Q60 40 74 56" stroke="${P.ink}" stroke-width="5" fill="none"/></svg>`;
const WIND = `<svg viewBox="0 0 500 260" width="500" height="260"><path class="draw" d="M10 60 H330 Q380 60 380 30 Q380 6 352 10" stroke="#7FB2E5" stroke-width="12" fill="none" stroke-linecap="round"/><path class="draw" d="M40 130 H420 Q480 130 474 170 Q468 200 436 190" stroke="#7FB2E5" stroke-width="12" fill="none" stroke-linecap="round"/><path class="draw" d="M10 210 H260" stroke="#7FB2E5" stroke-width="12" fill="none" stroke-linecap="round"/></svg>`;
const CAKE = `<svg viewBox="0 0 260 240" width="260" height="240"><rect x="20" y="120" width="220" height="100" rx="18" fill="#F7C6D4" stroke="${P.ink}" stroke-width="7"/><path d="M20 150 q28 30 55 0 q28 30 55 0 q28 30 55 0 q28 30 55 0" stroke="#fff" stroke-width="10" fill="none"/><text x="130" y="112" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="110" fill="${P.red}" stroke="${P.ink}" stroke-width="5" paint-order="stroke fill">60</text></svg>`;
const HAT = `<svg viewBox="0 0 120 150" width="120" height="150"><path d="M60 6 L112 140 H8 Z" fill="${P.purple}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/><circle cx="60" cy="10" r="14" fill="${P.gold}" stroke="${P.ink}" stroke-width="5"/><path d="M36 80 l48 -14 M26 112 l68 -18" stroke="${P.gold}" stroke-width="9"/></svg>`;
const floor = (y) => ({ svg: `<svg viewBox="0 0 1080 26" width="1080" height="26"><rect width="1080" height="8" rx="4" fill="${P.ink}"/></svg>`, x: 540, y });

REEL.define({
  theme: { accent: ACC, yellow: P.gold, bg: P.paper, ink: P.ink },
  captions: { style: 'ghost', y: 0.735, size: 72, maxWords: 3, color: P.ink, futureOpacity: 0.42, kwColor: ACC, kwText: '#fff' },
  anchor: { kicker: 'Sweden, explained', title: 'The doomed *goat*', em: P.red, color: '#fff', kickerBg: P.gold, until: '@It stands' },
  bannerStyle: { y: 290, size: 44, bg: P.gold },
  fx: { vignette: 0 }, bg: BG, tail: 0.7,
  beats: [
    { id: 'hook',
      camera: [{ at: '@destroys', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }, { at: '@giant', dur: 0.5, zoom: 1.0, y: 960 }],
      shake: [{ at: '@destroys', amp: 10, dur: 0.4 }],
      items: [
        floor(1258),
        goatItem('goat', { scale: 1.08, move: [{ at: 0, dur: 0.45, scale: 1.16, ease: 'outBack' }, { at: 0.5, dur: 0.4, scale: 1.08 }] }),
        { type: 'stamp', text: 'Destroyed', color: P.red, x: 380, y: 560, rot: -6, size: 76, at: '@destroys' },
        tagItem('Most years', { x: 840, y: 555, rot: 3, at: '@years' }, P.ink, '#fff'),
        { svg: `<svg viewBox="0 0 120 120" width="120" height="120"><path d="M60 6 L72 44 L112 44 L80 68 L92 108 L60 84 L28 108 L40 68 L8 44 L48 44 Z" fill="${P.gold}" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/></svg>`, x: 860, y: 700, in: { at: '@Christmas', fx: 'pop' }, loop: { spin: 8, pulse: 0.06 } },
        tagItem('Every Christmas', { x: 240, y: 730, rot: -3, at: '@giant' }),
      ],
      draw: (t, api) => driveGoat(api, t, 'goat', { fire: tt => api.p(tt, '@someone', 0.4) }) },

    { id: 'where', start: '@It stands', transition: 'whip-left', banner: 'GÄVLE, SWEDEN',
      camera: [{ at: '@thirteen', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }, { at: '@It burned', dur: 0.4, zoom: 1.0, y: 960 }],
      items: [
        floor(1258),
        goatItem('goat', { x: 650, scale: 1.04, loop: { bob: 4, period: 1.8 } }),
        { type: 'tile', icon: 'pin', text: 'Gävle', color: P.blue, size: 200, x: 230, y: 620, in: { at: '@stands', fx: 'drop' }, out: { at: '@1966', fx: 'fade', dur: 0.15 } },
        { type: 'calendar', top: 'BUILT', big: '1966', x: 190, y: 560, scale: 0.8, rot: -4, at: '@1966', pages: [{ at: '@New', top: 'DEC 31', big: '1966' }] },
        { type: 'person', x: 270, y: 1262, size: 0.2, top: P.blue, hairStyle: 'short', at: '@thirteen' },
        { svg: `<svg viewBox="0 0 60 660" width="60" height="660"><path class="draw" d="M30 650 V10 M10 30 L30 8 L50 30 M10 630 L30 652 L50 630" stroke="${P.ink}" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>`, x: 350, y: 930, in: { at: '@thirteen', fx: 'draw', dur: 0.5 } },
        tagItem('13 m', { x: 190, y: 900, rot: -3, at: '@thirteen' }, P.ink, '#fff'),
        tagItem('Straw', { x: 830, y: 560, rot: 3, at: '@straw', out: '@It burned' }, STRAW),
        { type: 'stamp', text: 'Burned down', color: P.red, x: 700, y: 540, rot: 5, size: 62, at: '@Eve' },
        credit('The first goat, 1966: up on 1 Dec, burned on 31 Dec', { at: '@It burned' }),
      ],
      draw: (t, api) => driveGoat(api, t, 'goat', { fire: tt => api.p(tt, '@burned', 0.5), char: tt => api.p(tt, '@down', 1.2) }) },

    { id: 'attacks', start: '@Since then', transition: 'cut', banner: '60 YEARS OF ATTACKS',
      camera: [{ at: '@car', dur: 0.08, zoom: 1.03, y: 965, ease: 'outCubic' }, { at: '@And once', dur: 0.4, zoom: 1.0, y: 960 }],
      shake: [{ at: '@car', amp: 12, dur: 0.4 }],
      items: [
        floor(1258),
        goatItem('goat', { x: 600, scale: 0.92, move: [{ at: '@car', dur: 0.15, rot: 7, ease: 'outCubic' }, { at: '@car+0.2', dur: 0.5, rot: 0, ease: 'outBounce' }] }),
        { type: 'counter', from: 0, to: 30, dur: 1.0, format: 'BURNED ≈{n}×', x: 300, y: 560, size: 60, color: '#fff', bg: P.red, at: '@burned' },
        { svg: CAR, x: -220, y: 1180, at: '@hit', in: 'none', move: [{ at: '@hit', dur: 0.4, x: 330, ease: 'inCubic' }, { at: '@car+0.1', dur: 0.5, x: 250, ease: 'outCubic' }], out: { at: '@And once', fx: 'fade', dur: 0.25 } },
        tagItem('1976', { x: 250, y: 1030, rot: -3, at: '@car', out: '@And once' }, P.ink, '#fff'),
        { svg: ARROW, x: -200, y: 660, rot: 12, at: '@shot', in: 'none', sfx: 'swish', move: [{ at: '@flaming', dur: 0.45, x: 430, y: 820, ease: 'inQuad' }] },
        { type: 'person', x: 150, y: 1262, size: 0.42, top: P.red, pants: P.red, hairStyle: 'cap', capColor: P.red, beard: true, hair: '#fff', pose: 'point', at: '@Santa' },
        { svg: GINGER, anchor: 'bottom', x: 330, y: 1262, scale: 0.95, in: { at: '@gingerbread', fx: 'pop' }, loop: { sway: 4, period: 1.0 } },
        tagItem('2005', { x: 240, y: 900, rot: -3, at: '@by vandals' }, P.ink, '#fff'),
      ],
      draw: (t, api) => driveGoat(api, t, 'goat', { fire: tt => Math.max(api.p(tt, '@burned', 0.4) * (1 - api.p(tt, '@But', 0.4)), api.p(tt, '@arrow', 0.4)) }) },

    { id: 'defend', start: '@So the town', transition: 'whip-left', banner: 'THE TOWN FIGHTS BACK',
      camera: [{ at: "@doesn't", dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1258),
        goatItem('goat', { x: 500, scale: 0.9 }),
        { svg: FENCE, anchor: 'bottom', x: 500, y: 1262, in: { at: '@fences', fx: 'draw', dur: 0.6 } },
        { type: 'person', x: 100, y: 1262, size: 0.42, top: '#2E3440', hairStyle: 'cap', capColor: '#2E3440', pose: 'stand', expression: 'neutral', at: '@guards' },
        { type: 'person', x: 880, y: 1262, size: 0.42, top: '#2E3440', hairStyle: 'cap', capColor: '#2E3440', pose: 'stand', expression: 'neutral', flip: true, at: '@guards+0.15' },
        { type: 'tile', icon: 'camera', text: '24/7', color: P.blue, size: 190, x: 810, y: 520, at: '@cameras', loop: { bob: 5 } },
        { type: 'tile', icon: 'shield', text: 'Guards', color: P.navy, size: 190, x: 230, y: 520, at: '@guards' },
        { type: 'sticker', text: 'Not *always*…', bg: P.gold, textColor: P.ink, em: P.red, size: 56, x: 360, y: 700, rot: -4, at: "@doesn't" },
      ] },

    { id: 'nature', start: '@In 2023', transition: 'cut', banner: 'NATURE JOINS IN',
      camera: [{ at: '@storm', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1258),
        goatItem('goat', { x: 600, scale: 1.0, move: [{ at: '@blew', dur: 0.9, rot: 74, x: 250, y: 1085, ease: 'inCubic' }] }),
        { type: 'calendar', top: 'YEAR', big: '2023', x: 240, y: 620, rot: -4, pages: [{ at: '@Last year', big: '2025' }] },
        ...[[460, 800, 0], [560, 770, 0.12], [680, 800, 0.22], [760, 700, 0.3], [520, 920, 0.38]].map(([x, y, d], i) => ({ svg: BIRD(i % 2 ? '#4A4F5C' : '#2F333D'), x: x, y: y, at: '@birds+' + d, in: 'drop', sfx: i ? false : 'pop', loop: { bob: 7, period: 0.5 + i * 0.07 }, out: { at: '@Last year', fx: 'fade', dur: 0.2 } })),
        tagItem('Jackdaws pecked it apart', { x: 710, y: 520, rot: 2, at: '@picked', out: '@Last year' }),
        { svg: WIND, x: 280, y: 820, in: { at: '@storm', fx: 'draw', dur: 0.5 } },
        tagItem('Storm Johannes', { x: 720, y: 620, rot: 3, at: '@blew' }, '#7FB2E5'),
      ] },

    { id: 'crime', start: '@And burning', transition: 'flash', banner: { text: "IT'S A CRIME", bg: P.red, color: '#fff' },
      camera: [{ at: '@six', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1258),
        goatItem('goat', { x: 250, scale: 0.66 }),
        { type: 'tile', icon: 'lock', text: 'Prison', color: P.ink, size: 230, x: 760, y: 640, at: '@crime' },
        { type: 'card', kicker: 'Sentence, 2021', value: '*6* months', size: 76, x: 700, y: 1010, rot: 3, at: '@six' },
        { type: 'stamp', text: "Don't.", color: P.red, x: 280, y: 640, rot: -8, size: 84, at: '@prison' },
      ] },

    { id: 'q', start: '@This year', transition: 'whip-left', banner: '2026 · THE GOAT TURNS 60',
      camera: [{ at: '@survive', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1258),
        goatItem('goat', { x: 480, scale: 1.0, loop: { bob: 4, period: 2 } }),
        { svg: HAT, x: 760, y: 610, rot: 14, in: { at: '@goat', fx: 'drop' } },
        { svg: CAKE, x: 200, y: 1130, in: { at: '@sixty', fx: 'pop' }, loop: { bob: 5 } },
        { type: 'sticker', text: 'Will it *survive*?', bg: '#fff', textColor: P.ink, em: P.red, size: 64, x: 540, y: 520, rot: -3, at: '@will' },
        pillBtn('', P.green, { x: 780, y: 1010, rot: 3, at: '@survive', html: `<div class="pillbtn" style="background:${P.green};font-size:40px">Stands</div>` }),
        pillBtn('', P.red, { x: 780, y: 1130, rot: -3, at: '@Christmas', html: `<div class="pillbtn" style="background:${P.red};font-size:40px">Burns</div>` }),
      ] },

    signoffBeat(),
  ],
});
