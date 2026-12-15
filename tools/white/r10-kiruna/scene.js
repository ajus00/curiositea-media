/* Reel 10: Sweden is moving a town (Kiruna) and its church. White look, accent church red. No logos. */
const ACC = P.red, ORE = '#3A3F48', EARTH = '#C9A27A';
function churchSVG(s) {
  s = s || 1;
  return `<svg viewBox="0 0 420 420" width="${420 * s}" height="${420 * s}" overflow="visible">
  <path d="M210 0 V46 M192 20 H228" stroke="${P.ink}" stroke-width="9" stroke-linecap="round"/>
  <path d="M186 110 L210 40 L234 110 Z" fill="${P.brown}" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/>
  <path d="M20 400 L210 96 L400 400 Z" fill="${ACC}" stroke="${P.ink}" stroke-width="10" stroke-linejoin="round"/>
  <path d="M80 400 L210 190 L340 400 Z" fill="#B31F31" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <rect x="178" y="310" width="64" height="90" rx="30" fill="${P.brown}" stroke="${P.ink}" stroke-width="8"/>
  <circle cx="210" cy="252" r="22" fill="${P.gold}" stroke="${P.ink}" stroke-width="7"/>
  <rect x="112" y="340" width="30" height="44" rx="12" fill="${P.gold}" stroke="${P.ink}" stroke-width="6"/><rect x="278" y="340" width="30" height="44" rx="12" fill="${P.gold}" stroke="${P.ink}" stroke-width="6"/></svg>`;
}
function trailerSVG(s) {
  s = s || 1;
  let w = '';
  for (let i = 0; i < 12; i++) w += `<circle cx="${34 + i * 42}" cy="62" r="18" fill="${P.ink}"/><circle cx="${34 + i * 42}" cy="62" r="6" fill="#9AA3AD"/>`;
  return `<svg viewBox="0 0 530 84" width="${530 * s}" height="${84 * s}" overflow="visible"><rect x="4" y="6" width="522" height="34" rx="8" fill="${P.gold}" stroke="${P.ink}" stroke-width="8"/>${w}</svg>`;
}
function houseSVG(col, s) {
  s = s || 1;
  return `<svg viewBox="0 0 160 160" width="${160 * s}" height="${160 * s}"><path d="M6 76 L80 10 L154 76 Z" fill="${P.ink}" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/><rect x="24" y="72" width="112" height="82" fill="${col}" stroke="${P.ink}" stroke-width="8"/><rect x="66" y="104" width="28" height="50" fill="${P.brown}" stroke="${P.ink}" stroke-width="6"/><rect x="38" y="90" width="20" height="20" fill="#fff" stroke="${P.ink}" stroke-width="5"/><rect x="102" y="90" width="20" height="20" fill="#fff" stroke="${P.ink}" stroke-width="5"/></svg>`;
}
const GROUND = `<svg viewBox="0 0 1080 460" width="1080" height="460"><rect y="0" width="1080" height="460" fill="${EARTH}"/><rect y="0" width="1080" height="12" fill="${P.ink}"/>
  <path d="M1080 60 L680 460 H1080 Z" fill="${ORE}" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/>
  <path d="M760 420 H1040 M850 330 H1040 M930 240 H1040" stroke="${P.gold}" stroke-width="10" stroke-linecap="round" stroke-dasharray="26 16"/></svg>`;
const CRACKS = `<svg viewBox="0 0 520 360" width="520" height="360" overflow="visible"><path d="M500 350 L420 280 L450 230 L360 170 L390 120 L300 70 L320 20 L260 0" fill="none" stroke="${P.ink}" stroke-width="10" stroke-linejoin="round" stroke-linecap="round"/><path d="M360 170 L280 180 L240 130 L170 120 L140 60 L90 40 L80 0" fill="none" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/><path d="M450 230 L500 180 L480 120" fill="none" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/></svg>`;
const ROAD = `<svg viewBox="0 0 1080 70" width="1080" height="70"><rect width="1080" height="70" fill="#5A5E66"/><path d="M20 35 H1060" stroke="#fff" stroke-width="8" stroke-dasharray="50 40"/></svg>`;
const floor = (y) => ({ svg: `<svg viewBox="0 0 1080 26" width="1080" height="26"><rect width="1080" height="8" rx="4" fill="${P.ink}"/></svg>`, x: 540, y });
const fan = (x, hair, top, pose) => ({ type: 'person', x, y: 1240, size: 0.42, hairStyle: hair, top, pose: pose || 'cheer', expression: 'grin' });

REEL.define({
  theme: { accent: ACC, yellow: P.gold, bg: P.paper, ink: P.ink },
  captions: { style: 'ghost', y: 0.735, size: 72, maxWords: 3, color: P.ink, futureOpacity: 0.42, kwColor: ACC, kwText: '#fff' },
  anchor: { kicker: 'Sweden, explained', title: 'Moving a *town*', em: ACC, color: '#fff', kickerBg: P.gold, until: '@included' },
  bannerStyle: { y: 290, size: 44, bg: P.gold },
  fx: { vignette: 0 }, bg: BG, tail: 0.7,
  beats: [
    { id: 'hook',
      camera: [{ at: '@included', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1240),
        { svg: houseSVG(P.gold, 1.1), anchor: 'bottom', x: 150, y: 1160, move: [{ at: 0.1, dur: 3.4, x: 260, ease: 'linear' }] },
        { svg: trailerSVG(0.36), anchor: 'bottom', x: 150, y: 1236, move: [{ at: 0.1, dur: 3.4, x: 260, ease: 'linear' }], sfx: false },
        { svg: churchSVG(1.15), anchor: 'bottom', x: 560, y: 1160, move: [{ at: 0.1, dur: 3.4, x: 690, ease: 'linear' }] },
        { svg: trailerSVG(1.0), anchor: 'bottom', x: 560, y: 1236, move: [{ at: 0.1, dur: 3.4, x: 690, ease: 'linear' }], sfx: false },
        tagItem('Kiruna, Sweden', { x: 240, y: 500, rot: -3, in: 'none' }),
        tagItem('A whole town centre', { x: 300, y: 640, rot: 2, at: '@entire' }, P.ink, '#fff'),
        { type: 'stamp', text: 'Church too', color: ACC, size: 56, x: 735, y: 530, rot: 5, at: '@included' },
      ] },

    { id: 'mine', start: '@Kiruna', transition: 'whip-left', banner: 'UNDER THE TOWN',
      items: [
        { svg: GROUND, x: 540, y: 1010, sfx: false },
        { svg: houseSVG(P.gold, 0.9), anchor: 'bottom', x: 170, y: 784 },
        { svg: houseSVG(P.teal, 0.9), anchor: 'bottom', x: 330, y: 784 },
        { svg: churchSVG(0.62), anchor: 'bottom', x: 540, y: 784 },
        { svg: houseSVG(P.blue, 0.9), anchor: 'bottom', x: 740, y: 784 },
        tagItem('The town', { x: 280, y: 480, rot: -3, at: 0.1 }),
        tagItem('Iron ore', { x: 800, y: 1110, rot: -2, at: '@iron' }, P.gold, P.ink),
        tagItem('Europe’s biggest underground mine', { x: 400, y: 930, rot: 1, at: '@mine' }, P.ink, '#fff'),
        credit('Source: LKAB, AFP', { at: '@mine', y: 1285 }),
      ] },

    { id: 'cracks', start: '@The deeper', transition: 'cut', banner: 'THE PROBLEM',
      shake: [{ at: '@cracks', amp: 8, dur: 0.5 }],
      items: [
        { svg: GROUND, x: 540, y: 1010, sfx: false },
        { svg: houseSVG(P.gold, 0.9), anchor: 'bottom', x: 170, y: 784 },
        { svg: houseSVG(P.teal, 0.9), anchor: 'bottom', x: 330, y: 784, move: [{ at: '@cracks', dur: 0.4, rot: -7, y: 792, ease: 'outBack' }] },
        { svg: churchSVG(0.62), anchor: 'bottom', x: 540, y: 784 },
        { svg: houseSVG(P.blue, 0.9), anchor: 'bottom', x: 740, y: 784, move: [{ at: '@cracks', dur: 0.4, rot: 6, y: 792, ease: 'outBack' }] },
        { type: 'arrow', from: [930, 880], to: [800, 1150], at: '@deeper', color: P.gold, width: 12, curve: 0.1 },
        tagItem('Deeper and deeper', { x: 380, y: 1140, rot: -2, at: '@goes' }, P.gold, P.ink),
        { svg: CRACKS, x: 520, y: 966, in: { at: '@ground', fx: 'fade', dur: 0.25 } },
        { type: 'stamp', text: 'Cracks', color: ACC, size: 68, x: 800, y: 470, rot: 6, at: '@cracks' },
      ] },

    { id: 'east', start: '@So the whole', transition: 'whip-left', banner: 'THE PLAN',
      camera: [{ at: '@east', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1100),
        { svg: houseSVG('#D9D4C8', 0.9), anchor: 'bottom', x: 140, y: 1096 },
        { svg: houseSVG('#D9D4C8', 0.9), anchor: 'bottom', x: 290, y: 1096 },
        tagItem('Old centre', { x: 220, y: 860, rot: -3, at: 0.1 }),
        { type: 'arrow', from: [380, 760], to: [680, 760], at: '@moving', color: ACC, width: 14, curve: -0.2 },
        { type: 'tile', icon: 'right', text: 'East', color: ACC, size: 200, x: 530, y: 560, in: { at: '@east', fx: 'pop' } },
        { svg: houseSVG(P.gold, 0.9), anchor: 'bottom', x: 680, y: 1096, in: { at: '@moving', fx: 'pop' } },
        { svg: houseSVG(P.teal, 0.9), anchor: 'bottom', x: 830, y: 1096, in: { at: '@east', fx: 'pop' } },
        tagItem('New centre', { x: 760, y: 860, rot: 3, at: '@east' }, ACC, '#fff'),
      ] },

    { id: 'turn', start: '@In August', transition: 'cut', banner: 'AUGUST 2025',
      items: [
        floor(1240),
        { type: 'calendar', top: 'AUG 2025', big: '19', x: 250, y: 580, rot: -4, in: { at: 0.05, fx: 'pop' }, pages: [{ at: '@turn', big: '20' }] },
        { svg: churchSVG(1.2), anchor: 'bottom', x: 660, y: 1240, in: { at: 0.05, fx: 'pop' } },
        tagItem('Kiruna Church, built 1912', { x: 690, y: 510, rot: 2, at: "@church's" }),
        tagItem('Two days: 19–20 August', { x: 330, y: 800, rot: -2, at: '@turn' }, P.ink, '#fff'),
      ] },

    { id: 'load', start: '@672', transition: 'whip-left', banner: 'THE LOAD',
      camera: [{ at: '@wheels', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1240),
        { svg: churchSVG(1.15), anchor: 'bottom', x: 540, y: 1160 },
        { svg: trailerSVG(1.0), anchor: 'bottom', x: 540, y: 1236, in: { at: '@on', fx: 'rise' } },
        { type: 'counter', from: 0, to: 672, dur: 0.6, format: '{n} TONNES', x: 290, y: 520, size: 68, color: '#fff', bg: ACC, at: 0.05 },
        tagItem('Of wood', { x: 280, y: 650, rot: -3, at: '@wood' }),
        { type: 'counter', from: 0, to: 224, dur: 0.6, format: '{n} WHEELS', x: 780, y: 570, size: 60, color: P.ink, bg: P.gold, at: '@224' },
        credit('Source: LKAB (weight), AP (wheels)', { at: '@tonnes', y: 1285 }),
      ] },

    { id: 'roll', start: '@It rolled', transition: 'cut', banner: 'THE MOVE',
      camera: [{ at: '@hour', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        { svg: ROAD, x: 540, y: 1232, sfx: false },
        { svg: churchSVG(0.78), anchor: 'bottom', x: 230, y: 1130, move: [{ at: 0.1, dur: 4.6, x: 700, ease: 'linear' }] },
        { svg: trailerSVG(0.78), anchor: 'bottom', x: 230, y: 1196, move: [{ at: 0.1, dur: 4.6, x: 700, ease: 'linear' }], sfx: false },
        { type: 'text', text: '5 km', size: 110, weight: 900, textColor: '#fff', bg: ACC, pad: 18, radius: 20, x: 300, y: 540, rot: -3, in: { at: '@five', fx: 'pop' } },
        tagItem('2 days', { x: 700, y: 520, rot: 3, at: '@two' }, P.ink, '#fff'),
        { type: 'stamp', text: '0.5 km/h', color: P.navy, size: 80, x: 700, y: 680, rot: -5, at: '@half' },
        tagItem('Slower than walking', { x: 290, y: 820, rot: 2, at: '@hour' }),
      ] },

    { id: 'crowd', start: '@Thousands', transition: 'whip-left', banner: 'THE CROWD',
      items: [
        floor(1240),
        { svg: churchSVG(0.8), anchor: 'bottom', x: 690, y: 1160, move: [{ at: 0.1, dur: 3.2, x: 770, ease: 'linear' }] },
        { svg: trailerSVG(0.72), anchor: 'bottom', x: 690, y: 1236, move: [{ at: 0.1, dur: 3.2, x: 770, ease: 'linear' }], sfx: false },
        fan(90, 'long', P.kgreen), fan(190, 'short', P.navy, 'wave'), fan(290, 'bun', P.gold), fan(390, 'curly', P.teal, 'wave'),
        tagItem('Thousands came to watch', { x: 360, y: 560, rot: -3, at: 0.15 }),
        { type: 'tile', icon: 'crown', text: 'The king', color: P.gold, size: 220, x: 760, y: 600, in: { at: '@king', fx: 'pop' } },
        credit('King Carl XVI Gustaf attended on 20 August 2025', { at: '@king', y: 1285 }),
      ] },

    { id: 'bill', start: '@And the mining', transition: 'cut', banner: 'WHO PAYS?',
      items: [
        { type: 'tile', icon: 'mountain', text: 'The mine', color: ORE, size: 240, x: 290, y: 640 },
        { type: 'arrow', from: [440, 640], to: [620, 640], at: '@pays', color: ACC, width: 14 },
        { type: 'tile', icon: 'money', text: 'The bill', color: P.green, size: 240, x: 770, y: 640, in: { at: '@pays', fx: 'pop' } },
        tagItem('LKAB, the state-owned mining company', { x: 540, y: 900, rot: -1, at: '@company' }, P.ink, '#fff'),
        { type: 'stamp', text: 'Paid', color: P.green, size: 110, x: 540, y: 1090, rot: -7, at: '@bill' },
      ] },

    { id: 'q', start: '@So,', transition: 'whip-left', banner: 'YOUR TURN',
      items: [
        floor(1240),
        { svg: churchSVG(1.0), anchor: 'bottom', x: 540, y: 1160, loop: { bob: 3 } },
        { svg: trailerSVG(0.95), anchor: 'bottom', x: 540, y: 1236, sfx: false },
        { type: 'sticker', text: 'Which building would *you* save?', bg: '#fff', textColor: P.ink, em: ACC, size: 48, x: 540, y: 500, rot: -3, in: { at: 0.1, fx: 'pop' } },
        tagItem('Tell me below', { x: 540, y: 620, rot: 2, at: '@town' }, ACC, '#fff'),
      ] },

    signoffBeat(),
  ],
});
