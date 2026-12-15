/* Reel 3: julmust vs Coca-Cola. White look, accent red. No brand logos: generic red can marked COLA. */
const ACC = P.red, MUST = '#3A1F14';
function bottleSVG(label, o) {
  o = o || {}; const lc = o.labelColor || P.red, s = o.s || 1;
  return `<svg viewBox="0 0 220 560" width="${220 * s}" height="${560 * s}" overflow="visible">
  <ellipse cx="110" cy="548" rx="90" ry="12" fill="rgba(22,23,27,.12)"/>
  <rect x="84" y="6" width="52" height="34" rx="8" fill="${P.gold}" stroke="${P.ink}" stroke-width="6"/>
  <path d="M88 40 H132 V120 Q132 170 176 210 Q196 230 196 270 V500 Q196 540 156 540 H64 Q24 540 24 500 V270 Q24 230 44 210 Q88 170 88 120 Z" fill="${o.glass || MUST}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <path d="M52 250 Q44 380 52 500" stroke="rgba(255,255,255,.28)" stroke-width="12" fill="none" stroke-linecap="round"/>
  <g class="lbl"><rect x="24" y="300" width="172" height="130" fill="${lc}" stroke="${P.ink}" stroke-width="6"/>
  <text x="110" y="${label.length > 7 ? 378 : 382}" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="${label.length > 7 ? 25 : label.length > 5 ? 30 : 38}" fill="${o.labelText || '#fff'}">${label}</text>
  <path d="M44 398 H176" stroke="${o.labelText || '#fff'}" stroke-width="4" opacity=".7"/><path d="M110 316 l6 12 l13 2 l-9 9 l2 13 l-12 -6 l-12 6 l2 -13 l-9 -9 l13 -2 z" fill="${P.gold}"/></g></svg>`;
}
function canSVG(s, label) {
  s = s || 1;
  return `<svg viewBox="0 0 220 400" width="${220 * s}" height="${400 * s}" overflow="visible">
  <ellipse cx="110" cy="390" rx="88" ry="11" fill="rgba(22,23,27,.12)"/>
  <rect x="24" y="20" width="172" height="360" rx="26" fill="#E0302B" stroke="${P.ink}" stroke-width="7"/>
  <rect x="24" y="20" width="172" height="34" rx="14" fill="#C9CED6" stroke="${P.ink}" stroke-width="6"/><rect x="24" y="346" width="172" height="34" rx="14" fill="#C9CED6" stroke="${P.ink}" stroke-width="6"/>
  <path d="M48 70 Q40 200 48 330" stroke="rgba(255,255,255,.35)" stroke-width="12" fill="none" stroke-linecap="round"/>
  <g class="face"><text x="110" y="216" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="${(label || 'COLA').length > 5 ? 28 : 50}" fill="#fff">${label || 'COLA'}</text></g></svg>`;
}
const GLASS = `<svg viewBox="0 0 200 260" width="200" height="260"><path d="M20 10 H180 L160 250 H40 Z" fill="#fff" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/><path class="liq" d="M30 70 H170 L156 242 H44 Z" fill="${MUST}"/><path d="M30 70 H170" stroke="#E9D6B8" stroke-width="16" stroke-linecap="round"/><circle cx="80" cy="140" r="7" fill="rgba(255,255,255,.4)"/><circle cx="118" cy="190" r="5" fill="rgba(255,255,255,.4)"/><circle cx="100" cy="110" r="5" fill="rgba(255,255,255,.4)"/></svg>`;
const BEER = `<svg viewBox="0 0 240 260" width="240" height="260"><rect x="30" y="60" width="140" height="190" rx="14" fill="#F2B544" stroke="${P.ink}" stroke-width="7"/><path d="M170 100 H200 Q224 100 224 130 V170 Q224 200 200 200 H170" stroke="${P.ink}" stroke-width="7" fill="none"/><path d="M22 70 Q20 30 60 36 Q80 6 116 30 Q160 16 178 60 Q184 84 160 84 H40 Q22 84 22 70 Z" fill="#fff" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/><path class="draw" d="M10 20 L230 250 M230 20 L10 250" stroke="${P.red}" stroke-width="16" stroke-linecap="round" fill="none"/></svg>`;
const EGG = `<svg viewBox="0 0 160 200" width="160" height="200"><path d="M80 10 Q150 60 150 120 Q150 190 80 190 Q10 190 10 120 Q10 60 80 10 Z" fill="#FFE27A" stroke="${P.ink}" stroke-width="7"/><path d="M18 100 l22 -16 l22 16 l22 -16 l22 16 l22 -16 l14 12" stroke="${P.purple}" stroke-width="9" fill="none"/><path d="M22 140 H138" stroke="${P.teal}" stroke-width="10"/></svg>`;
const SWE = `<svg viewBox="0 0 300 190" width="300" height="190"><rect x="5" y="5" width="290" height="180" rx="14" fill="#1B6CB5" stroke="${P.ink}" stroke-width="7"/><rect x="92" y="5" width="38" height="180" fill="#FFCD00"/><rect x="5" y="76" width="290" height="38" fill="#FFCD00"/><rect x="5" y="5" width="290" height="180" rx="14" fill="none" stroke="${P.ink}" stroke-width="7"/></svg>`;
const floor = (y) => ({ svg: `<svg viewBox="0 0 1080 26" width="1080" height="26"><rect width="1080" height="8" rx="4" fill="${P.ink}"/></svg>`, x: 540, y });
const bars = (id) => ({ id, html: `<div style="display:flex;align-items:flex-end;gap:70px;height:420px;font-family:'Inter Display'">
  <div style="text-align:center"><div class="bm" style="width:190px;height:400px;background:${MUST};border:6px solid ${P.ink};border-radius:16px 16px 0 0;transform-origin:50% 100%"></div><div style="font:900 34px 'Inter Display';color:${P.ink};margin-top:10px">JULMUST</div></div>
  <div style="text-align:center"><div class="bc" style="width:190px;height:400px;background:#E0302B;border:6px solid ${P.ink};border-radius:16px 16px 0 0;transform-origin:50% 100%"></div><div style="font:900 34px 'Inter Display';color:${P.ink};margin-top:10px">COLA</div></div></div>` });

REEL.define({
  theme: { accent: ACC, yellow: P.gold, bg: P.paper, ink: P.ink },
  captions: { style: 'ghost', y: 0.735, size: 72, maxWords: 3, color: P.ink, futureOpacity: 0.42, kwColor: ACC, kwText: '#fff' },
  anchor: { kicker: 'Sweden, explained', title: 'Coke *loses*', em: P.red, color: '#fff', kickerBg: P.gold, until: '@heard' },
  bannerStyle: { y: 290, size: 44, bg: P.gold },
  fx: { vignette: 0 }, bg: BG, tail: 0.7,
  beats: [
    { id: 'hook',
      camera: [{ at: '@loses', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }, { at: '@drink', dur: 0.4, zoom: 1.0, y: 960 }],
      shake: [{ at: '@loses', amp: 10, dur: 0.35 }],
      items: [
        floor(1238),
        { svg: SWE, x: 290, y: 580, scale: 0.8, loop: { bob: 5 }, move: [{ at: 0, dur: 0.45, scale: 1.0, ease: 'outBack' }] },
        { svg: canSVG(1.25), anchor: 'bottom', x: 330, y: 1240, sfx: false, move: [{ at: 0.05, dur: 0.4, y: 1210, ease: 'outBack' }, { at: 0.5, dur: 0.2, y: 1240 }, { at: '@loses', dur: 0.45, rot: -50, x: -340, y: 1200, ease: 'outCubic' }] },
        { svg: bottleSVG('JULMUST', { s: 1.15 }), anchor: 'bottom', x: 780, y: 1240, move: [{ at: '@Coca-Cola', dur: 0.35, x: 640, ease: 'inCubic' }, { at: '@loses', dur: 0.12, x: 520, ease: 'outCubic' }, { at: '@Sweden', dur: 0.4, x: 640, scale: 1.08, ease: 'outBack' }] },
        tagItem('Every December', { x: 800, y: 520, rot: 3, at: '@December' }),
        { type: 'stamp', text: 'K.O.', color: P.red, x: 280, y: 900, rot: -8, size: 100, at: '@loses+0.15', sfx: 'thud' },
        { type: 'sticker', text: '???', bg: P.gold, textColor: P.ink, size: 70, x: 300, y: 1090, rot: 6, at: '@never' },
      ] },

    { id: 'what', start: "@It's called", transition: 'whip-left', banner: 'JULMUST',
      camera: [{ at: '@root', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }],
      items: [
        floor(1238),
        { svg: bottleSVG('JULMUST', { s: 1.3 }), anchor: 'bottom', x: 360, y: 1240, loop: { bob: 4 }, move: [{ at: '@julmust', dur: 0.3, scale: 1.08, ease: 'outBack' }, { at: '@Dark', dur: 0.3, scale: 1.0 }] },
        { id: 'glass', svg: GLASS, anchor: 'bottom', x: 760, y: 1240, scale: 1.15, at: '@Dark', in: 'pop' },
        tagItem('jul = Christmas', { x: 700, y: 560, rot: 2, at: '@julmust' }),
        tagItem('Dark', { x: 720, y: 690, rot: -3, at: '@Dark' }, MUST, '#fff'),
        tagItem('Sweet', { x: 820, y: 785, rot: 3, at: '@sweet' }, P.pink),
        tagItem('≈ root beer + cola', { x: 730, y: 880, rot: -2, at: '@root' }),
      ] },

    { id: 'origin', start: '@A Swedish chemist', transition: 'whip-left', banner: 'AROUND 1910',
      camera: [{ at: '@alcohol-free', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }],
      items: [
        floor(1238),
        { type: 'person', x: 280, y: 1240, size: 1.05, top: '#fff', pants: '#3B3F4A', hairStyle: 'side', hair: '#6B4A2B', glasses: true, pose: 'hold', expression: 'smile' },
        { svg: bottleSVG('MUST', { s: 0.42 }), anchor: 'bottom', x: 420, y: 960, at: '@created', in: 'pop' },
        tagItem('Harry Roberts', { x: 300, y: 600, rot: -2, at: '@chemist' }),
        { type: 'calendar', top: 'YEAR', big: '1910', x: 780, y: 600, rot: 4, at: '@1910' },
        { svg: BEER, x: 780, y: 950, scale: 1.1, at: '@alcohol-free', in: { at: '@alcohol-free', fx: 'pop' } },
        tagItem('Alcohol-free', { x: 760, y: 1170, rot: -2, at: '@alternative' }, P.green, '#fff'),
        credit('Created in Örebro by Harry Roberts and his father', { x: 540, y: 1280, at: '@1910' }),
      ] },

    { id: 'secret', start: '@Today', transition: 'cut', banner: 'THE SECRET RECIPE',
      camera: [{ at: '@secret', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }, { at: '@They', dur: 0.4, zoom: 1.0, y: 960 }],
      items: [
        floor(1238),
        { type: 'tile', icon: 'lock', text: 'Secret', color: P.ink, size: 280, x: 480, y: 760, loop: { pulse: 0.03, period: 1.4 }, move: [{ at: '@They', dur: 0.4, x: 260, y: 620, scale: 0.85 }] },
        { type: 'tile', icon: 'scroll', text: 'Recipe', color: P.gold, size: 200, x: 800, y: 620, at: '@recipe', out: { at: '@They', fx: 'fade', dur: 0.2 } },
        tagItem('One family company', { x: 540, y: 1050, rot: -2, at: '@one family', out: '@They' }),
        { svg: `<svg viewBox="0 0 200 240" width="200" height="240"><path d="M40 20 H160 V80 Q190 110 190 150 V200 Q190 230 160 230 H40 Q10 230 10 200 V150 Q10 110 40 80 Z" fill="#fff" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/><path d="M18 150 H182 V200 Q182 222 160 222 H40 Q18 222 18 200 Z" fill="${MUST}"/><rect x="34" y="6" width="132" height="24" rx="8" fill="${P.gold}" stroke="${P.ink}" stroke-width="6"/></svg>`, x: 260, y: 930, at: '@syrup', in: 'pop' },
        tagItem('Syrup', { x: 260, y: 1100, rot: -3, at: '@syrup' }, MUST, '#fff'),
        { type: 'arrow', from: [390, 930], to: [560, 930], at: '@breweries', color: P.ink, curve: 0 },
        { svg: bottleSVG('JULMUST', { s: 0.62, labelColor: P.red }), anchor: 'bottom', x: 640, y: 1150, at: '@breweries', in: 'pop' },
        { svg: bottleSVG('JULMUST', { s: 0.62, labelColor: P.green }), anchor: 'bottom', x: 750, y: 1150, at: '@bottle', in: 'pop' },
        { svg: bottleSVG('JULMUST', { s: 0.62, labelColor: P.blue }), anchor: 'bottom', x: 860, y: 1150, at: '@bottle+0.15', in: 'pop' },
        credit('Roberts AB, Örebro: sells the concentrate to breweries', { x: 540, y: 1280, at: '@syrup' }),
      ] },

    { id: 'numbers', start: '@Swedes drink', transition: 'whip-left', banner: 'EVERY DECEMBER',
      camera: [{ at: '@litres', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }, { at: "@And Coke's", dur: 0.4, zoom: 1.0, y: 960 }, { at: '@half', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }],
      items: [
        { type: 'counter', from: 0, to: 40, dur: 1.2, format: '≈{n} MILLION LITRES', x: 540, y: 490, size: 58, color: '#fff', bg: P.ink, at: '@forty' },
        Object.assign(bars('bars'), { x: 540, y: 960, at: 0.2, in: 'rise' }),
        { svg: canSVG(0.36), x: 672, y: 640, in: { at: "@Coke's", fx: 'drop' }, out: { at: '@half', fx: 'fade', dur: 0.15 } },
        { type: 'stamp', text: 'Up to −50%', color: P.red, x: 790, y: 800, rot: 5, size: 50, at: '@half' },
        credit('Illustration. Source: Visit Sweden, Aftonbladet', { x: 540, y: 1280, at: 0.4 }),
      ],
      draw: (t, api) => {
        const el = api.el('bars'); if (!el) return;
        const p = api.p(t, '@drop', 1.0, 'inOutCubic');
        el.querySelector('.bc').style.transform = `scaleY(${(1 - 0.5 * p).toFixed(3)})`;
        el.querySelector('.bm').style.transform = `scaleY(${(0.6 + 0.4 * api.p(t, '@forty', 1.0, 'outCubic')).toFixed(3)})`;
      } },

    { id: 'buy', start: '@Coca-Cola even', transition: 'cut', banner: 'THE OFFER',
      camera: [{ at: '@no', dur: 0.08, zoom: 1.05, y: 950, ease: 'outCubic' }],
      shake: [{ at: '@no', amp: 12, dur: 0.4 }],
      items: [
        floor(1238),
        { svg: canSVG(1.1), anchor: 'bottom', x: 250, y: 1240, loop: { bob: 4 } },
        { type: 'tile', icon: 'money', text: 'Offer', color: P.green, size: 200, x: 250, y: 660, at: '@buy', move: [{ at: '@buy+0.2', dur: 0.6, x: 480, ease: 'inOutCubic' }, { at: '@no', dur: 0.4, x: 250, rot: -20, ease: 'outBack' }] },
        { type: 'tile', icon: 'lock', text: 'Recipe', color: P.ink, size: 230, x: 800, y: 700, loop: { pulse: 0.03 } },
        tagItem('Rumour has it…', { x: 540, y: 425, rot: -2, at: 0.15 }, P.gold),
        { type: 'stamp', text: 'No.', color: P.red, x: 720, y: 1000, rot: -8, size: 100, at: '@no' },
        credit('So the story goes: Visit Sweden, Affärsvärlden', { x: 540, y: 1268, at: '@tried' }),
      ] },

    { id: 'own', start: '@So Coke', transition: 'whip-left', banner: "IF YOU CAN'T BEAT THEM…",
      items: [
        floor(1238),
        { svg: canSVG(1.3), anchor: 'bottom', x: 330, y: 1240, move: [{ at: '@selling', dur: 0.3, rot: -6 }, { at: '@julmust', dur: 0.3, rot: 0 }] },
        { type: 'arrow', from: [470, 900], to: [620, 900], at: '@selling', color: P.ink, curve: 0 },
        { svg: canSVG(1.3, 'JULMUST'), anchor: 'bottom', x: 770, y: 1240, in: { at: '@its own', fx: 'pop' }, loop: { bob: 4 } },
        tagItem('Its own julmust', { x: 720, y: 620, rot: 2, at: '@julmust' }, P.red, '#fff'),
        tagItem("Made with the family's syrup", { x: 540, y: 470, rot: -2, at: '@its own' }),
      ] },

    { id: 'easter', start: '@And at Easter', transition: 'zoom-in', banner: 'AT EASTER',
      camera: [{ at: '@påskmust', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }, { at: '@So,', dur: 0.4, zoom: 1.0, y: 960 }],
      items: [
        floor(1238),
        { svg: bottleSVG('JULMUST', { s: 1.25 }), anchor: 'bottom', x: 400, y: 1240, out: { at: '@new', fx: 'flip', dur: 0.25 } },
        { svg: bottleSVG('PÅSKMUST', { s: 1.25, labelColor: '#F6C445', labelText: P.ink }), anchor: 'bottom', x: 400, y: 1240, in: { at: '@new', fx: 'flip', dur: 0.3 }, loop: { bob: 4 } },
        { svg: EGG, x: 760, y: 720, in: { at: '@Easter', fx: 'drop' }, loop: { sway: 5, period: 1.6 } },
        tagItem('Same drink', { x: 760, y: 900, rot: -3, at: '@Same' }),
        tagItem('påsk = Easter', { x: 760, y: 1000, rot: 2, at: '@påskmust' }, '#F6C445'),
        { type: 'sticker', text: 'Swap your *Coke*?', bg: '#fff', textColor: P.ink, em: P.red, size: 60, x: 540, y: 530, rot: -3, at: '@would' },
      ] },

    signoffBeat(),
  ],
});
