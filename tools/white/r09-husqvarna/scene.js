/* Reel 9: Husqvarna started out making guns. White look, accent teal. No company logo is drawn anywhere;
   products are generic drawings in neutral colours (no brand colours or marks). */
const ACC = P.teal, RED = P.red, STEEL = '#9AA3AD', WOOD = '#B9814F';
function rifleSVG(s) {
  s = s || 1;
  return `<svg viewBox="0 0 760 200" width="${760 * s}" height="${200 * s}" overflow="visible">
  <path d="M10 150 L40 70 L250 74 L270 96 L250 118 L120 124 L70 176 Z" fill="${WOOD}" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/>
  <rect x="240" y="70" width="500" height="22" rx="8" fill="${STEEL}" stroke="${P.ink}" stroke-width="7"/>
  <rect x="250" y="92" width="250" height="24" rx="8" fill="${WOOD}" stroke="${P.ink}" stroke-width="7"/>
  <path d="M250 118 Q270 160 310 122" fill="none" stroke="${P.ink}" stroke-width="7" stroke-linecap="round"/>
  <path d="M706 70 L716 46 L726 70 Z" fill="${P.ink}"/><rect x="300" y="56" width="26" height="16" rx="3" fill="${P.ink}"/></svg>`;
}
function sawSVG(s) {
  s = s || 1;
  return `<svg viewBox="0 0 700 300" width="${700 * s}" height="${300 * s}" overflow="visible">
  <rect x="290" y="128" width="400" height="74" rx="36" fill="${STEEL}" stroke="${P.ink}" stroke-width="8"/>
  <rect x="312" y="150" width="356" height="30" rx="15" fill="#fff" stroke="${P.ink}" stroke-width="5"/>
  <path d="M300 128 l16 -16 l16 16 M356 128 l16 -16 l16 16 M412 128 l16 -16 l16 16 M468 128 l16 -16 l16 16 M524 128 l16 -16 l16 16 M580 128 l16 -16 l16 16 M636 128 l16 -16 l16 16" fill="${P.ink}" stroke="${P.ink}" stroke-width="4" stroke-linejoin="round"/>
  <rect x="60" y="86" width="270" height="170" rx="30" fill="${RED}" stroke="${P.ink}" stroke-width="9"/>
  <path d="M20 120 Q20 60 90 60 H250" fill="none" stroke="${P.ink}" stroke-width="18" stroke-linecap="round"/>
  <path d="M110 86 V40 Q110 16 140 16 H240 Q270 16 270 40 V86" fill="none" stroke="${P.ink}" stroke-width="16" stroke-linecap="round"/>
  <circle cx="250" cy="176" r="36" fill="${P.cream}" stroke="${P.ink}" stroke-width="7"/><circle cx="250" cy="176" r="10" fill="${P.ink}"/>
  <path d="M96 130 H180 M96 156 H180 M96 182 H180" stroke="${P.ink}" stroke-width="7" stroke-linecap="round"/></svg>`;
}
function sewSVG(s) {
  s = s || 1;
  return `<svg viewBox="0 0 420 340" width="${420 * s}" height="${340 * s}" overflow="visible">
  <rect x="10" y="280" width="400" height="44" rx="12" fill="${WOOD}" stroke="${P.ink}" stroke-width="8"/>
  <path d="M300 280 V90 Q300 40 250 40 H90 Q50 40 50 80 V130 H110 V104 H236 V280 Z" fill="${P.ink}" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/>
  <path d="M80 130 V214" stroke="${STEEL}" stroke-width="9" stroke-linecap="round"/><path d="M68 214 H92" stroke="${P.ink}" stroke-width="8" stroke-linecap="round"/>
  <circle cx="340" cy="120" r="44" fill="${STEEL}" stroke="${P.ink}" stroke-width="8"/><circle cx="340" cy="120" r="10" fill="${P.ink}"/>
  <rect x="150" y="8" width="26" height="36" rx="6" fill="${P.gold}" stroke="${P.ink}" stroke-width="6"/>
  <path d="M120 70 Q170 54 220 70" stroke="${P.gold}" stroke-width="6" fill="none" stroke-linecap="round"/></svg>`;
}
const STOVE = `<svg viewBox="0 0 240 280" width="240" height="280" overflow="visible"><rect x="96" y="0" width="40" height="70" fill="${P.ink}"/><rect x="20" y="60" width="200" height="190" rx="16" fill="#3A3F48" stroke="${P.ink}" stroke-width="8"/><rect x="50" y="98" width="140" height="96" rx="10" fill="${P.orange}" stroke="${P.ink}" stroke-width="7"/><path d="M84 178 Q78 140 104 122 Q104 150 122 150 Q118 128 138 114 Q164 150 152 178 Z" fill="${P.gold}" stroke="${P.ink}" stroke-width="5" stroke-linejoin="round"/><path d="M40 250 V276 M200 250 V276" stroke="${P.ink}" stroke-width="10" stroke-linecap="round"/></svg>`;
const TYPEW = `<svg viewBox="0 0 280 240" width="280" height="240" overflow="visible"><rect x="80" y="0" width="120" height="84" rx="6" fill="#fff" stroke="${P.ink}" stroke-width="7"/><path d="M100 26 H180 M100 46 H166" stroke="${P.ink}" stroke-width="5" stroke-linecap="round"/><rect x="40" y="70" width="200" height="34" rx="14" fill="${P.ink}"/><path d="M26 230 L52 104 H228 L254 230 Z" fill="#3A3F48" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/><g fill="${P.cream}" stroke="${P.ink}" stroke-width="4"><circle cx="84" cy="146" r="11"/><circle cx="120" cy="146" r="11"/><circle cx="156" cy="146" r="11"/><circle cx="192" cy="146" r="11"/><circle cx="72" cy="186" r="11"/><circle cx="108" cy="186" r="11"/><circle cx="144" cy="186" r="11"/><circle cx="180" cy="186" r="11"/><circle cx="214" cy="186" r="11"/></g></svg>`;
function bikeSVG(motor) {
  return `<svg viewBox="0 0 320 220" width="320" height="220" overflow="visible"><circle cx="64" cy="150" r="56" fill="none" stroke="${P.ink}" stroke-width="${motor ? 16 : 9}"/><circle cx="256" cy="150" r="56" fill="none" stroke="${P.ink}" stroke-width="${motor ? 16 : 9}"/>
  <path d="M64 150 L128 70 H220 L256 150 M128 70 L168 150 H64 M220 70 L206 40 H236 M112 56 H150" fill="none" stroke="${motor ? RED : ACC}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
  ${motor ? `<rect x="128" y="98" width="76" height="60" rx="12" fill="${STEEL}" stroke="${P.ink}" stroke-width="7"/><path d="M120 66 H214 L206 92 H132 Z" fill="${RED}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>` : ''}</svg>`;
}
const MOWER = `<svg viewBox="0 0 360 200" width="360" height="200" overflow="visible"><path d="M20 150 Q20 60 130 50 H250 Q340 60 340 150 Z" fill="#3A3F48" stroke="${P.ink}" stroke-width="9" stroke-linejoin="round"/><rect x="120" y="76" width="120" height="40" rx="14" fill="${ACC}" stroke="${P.ink}" stroke-width="6"/><circle cx="280" cy="100" r="12" fill="${P.gold}" stroke="${P.ink}" stroke-width="5"/><circle cx="86" cy="156" r="34" fill="${P.ink}"/><circle cx="86" cy="156" r="12" fill="${STEEL}"/><circle cx="286" cy="160" r="24" fill="${P.ink}"/></svg>`;
const LAWN = `<svg viewBox="0 0 1080 60" width="1080" height="60"><rect y="30" width="1080" height="30" fill="${P.green}"/><path d="${Array.from({ length: 54 }, (_, i) => `M${i * 20 + 4} 32 l6 -${16 + (i * 7) % 12} l6 ${16 + (i * 7) % 12}`).join(' ')}" fill="${P.green}"/></svg>`;
const LENS = `<svg viewBox="0 0 360 360" width="360" height="360" overflow="visible"><circle cx="180" cy="180" r="160" fill="#fff" stroke="${P.ink}" stroke-width="12"/>
  <rect x="20" y="196" width="320" height="56" fill="${STEEL}" stroke="${P.ink}" stroke-width="8"/><path d="M150 196 L180 110 L210 196 Z" fill="${P.ink}"/>
  <circle cx="180" cy="180" r="160" fill="none" stroke="${P.ink}" stroke-width="12"/><path d="M296 296 L372 372" stroke="${P.ink}" stroke-width="26" stroke-linecap="round"/></svg>`;
const floor = (y) => ({ svg: `<svg viewBox="0 0 1080 26" width="1080" height="26"><rect width="1080" height="8" rx="4" fill="${P.ink}"/></svg>`, x: 540, y });

REEL.define({
  theme: { accent: ACC, yellow: P.gold, bg: P.paper, ink: P.ink },
  captions: { style: 'ghost', y: 0.735, size: 72, maxWords: 3, color: P.ink, futureOpacity: 0.42, kwColor: ACC, kwText: '#fff' },
  anchor: { kicker: 'Sweden, explained', title: 'Guns came *first*', em: ACC, color: '#fff', kickerBg: P.gold, until: '@guns' },
  bannerStyle: { y: 290, size: 44, bg: P.gold },
  fx: { vignette: 0 }, bg: BG, tail: 0.7,
  beats: [
    { id: 'hook',
      camera: [{ at: '@guns', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      shake: [{ at: '@guns', amp: 6, dur: 0.3 }],
      items: [
        { svg: sawSVG(1.1), x: 520, y: 680, rot: -4, loop: { bob: 4 } },
        tagItem('Today: chainsaws', { x: 700, y: 480, rot: 3, in: 'none' }),
        tagItem('Husqvarna', { x: 700, y: 880, rot: 2, at: '@Husqvarna' }, P.ink, '#fff'),
        { svg: rifleSVG(1.0), x: 500, y: 1080, rot: 3, in: { at: '@making', fx: 'drop' } },
        { type: 'stamp', text: 'Guns', color: RED, size: 110, x: 620, y: 1190, rot: -7, at: '@guns' },
      ] },

    { id: 'founded', start: '@In 1689', transition: 'whip-left', banner: 'HUSKVARNA, SWEDEN',
      camera: [{ at: '@crown', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        { type: 'calendar', top: 'YEAR', big: '1689', x: 260, y: 560, rot: -4, in: { at: 0.05, fx: 'pop' } },
        { svg: rifleSVG(0.95), x: 500, y: 940, rot: -3 },
        tagItem('Rifle factory', { x: 380, y: 780, rot: -2, at: '@rifle' }, ACC, '#fff'),
        { type: 'tile', icon: 'crown', text: 'The crown', color: P.gold, size: 230, x: 780, y: 560, in: { at: '@Swedish', fx: 'pop' } },
        credit('Founded by royal decree. Source: Husqvarna', { at: '@factory', y: 1285 }),
      ] },

    { id: 'dried', start: '@Then the rifle', transition: 'cut', banner: 'THE ORDERS STOP',
      camera: [{ at: '@new', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1240),
        { type: 'tile', icon: 'doc', text: 'Orders', color: P.navy, size: 250, x: 300, y: 600 },
        { type: 'stamp', text: 'Ended', color: RED, size: 100, x: 320, y: 620, rot: -10, at: '@dried' },
        { type: 'person', x: 330, y: 1240, size: 0.6, hairStyle: 'cap', capColor: P.navy, top: P.brown, pose: 'shrug', expression: 'worried', in: { at: '@The factory', fx: 'pop' } },
        { type: 'tile', icon: 'question', text: 'What now?', color: ACC, size: 240, x: 760, y: 640, in: { at: '@find', fx: 'pop' }, loop: { pulse: 0.04, period: 0.9 } },
        tagItem('Something new', { x: 720, y: 900, rot: 3, at: '@something' }),
        credit('The crown’s rifle contract ended in 1872. Source: Husqvarna', { at: '@dried', y: 1285 }),
      ] },

    { id: 'sewing', start: '@So in 1872', transition: 'whip-left', banner: 'A NEW PRODUCT',
      camera: [{ at: '@machines', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1240),
        { type: 'calendar', top: 'YEAR', big: '1872', x: 260, y: 560, rot: -4, in: { at: 0.05, fx: 'pop' } },
        { svg: sewSVG(1.15), anchor: 'bottom', x: 600, y: 1240, in: { at: '@made', fx: 'pop' } },
        tagItem('Sewing machines', { x: 700, y: 700, rot: 3, at: '@sewing' }, ACC, '#fff'),
        tagItem('Made on the rifle machinery', { x: 690, y: 500, rot: -2, at: '@machines' }),
      ] },

    { id: 'list', start: '@Then stoves', transition: 'cut', banner: 'AND THEN…',
      items: [
        { svg: STOVE, x: 290, y: 560 },
        tagItem('Stoves', { x: 290, y: 750, rot: -2, in: 'none' }),
        { svg: TYPEW, x: 740, y: 570, in: { at: '@Typewriters', fx: 'pop' } },
        tagItem('Typewriters, 1895', { x: 740, y: 750, rot: 2, at: '@Typewriters' }),
        { svg: bikeSVG(false), x: 290, y: 960, in: { at: '@Bicycles', fx: 'pop' } },
        tagItem('Bicycles, 1896', { x: 290, y: 1130, rot: -2, at: '@Bicycles' }),
        { svg: bikeSVG(true), x: 720, y: 960, in: { at: '@Motorcycles', fx: 'pop' } },
        tagItem('Motorcycles, 1903', { x: 720, y: 1130, rot: 2, at: '@Motorcycles' }, ACC, '#fff'),
      ] },

    { id: 'saw', start: '@The first', transition: 'whip-left', banner: 'THE CHAINSAW',
      camera: [{ at: '@years', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        { svg: sawSVG(1.1), x: 520, y: 900, rot: -4, loop: { bob: 4 } },
        { type: 'calendar', top: 'YEAR', big: '1959', x: 260, y: 540, rot: -4, in: { at: '@arrived', fx: 'pop' } },
        tagItem('The first one', { x: 700, y: 700, rot: 3, at: '@chainsaw' }),
        { type: 'counter', from: 0, to: 270, dur: 0.9, format: '{n} YEARS', x: 720, y: 530, size: 68, color: '#fff', bg: ACC, at: '@After' },
        tagItem('1689 → 1959', { x: 600, y: 1150, rot: -2, at: '@seventy' }, P.ink, '#fff'),
      ] },

    { id: 'robot', start: '@Today,', transition: 'cut', banner: 'TODAY',
      items: [
        { svg: LAWN, x: 540, y: 1210, sfx: false },
        { svg: MOWER, anchor: 'bottom', scale: 1.5, x: 260, y: 1200, move: [{ at: 0.1, dur: 2.6, x: 700, ease: 'inOutSine' }] },
        { type: 'tile', icon: 'gear', text: 'No driver', color: P.navy, size: 210, x: 280, y: 560, in: { at: 0.1, fx: 'pop' } },
        tagItem('Robot lawn mowers', { x: 660, y: 540, rot: -2, at: '@robot' }, ACC, '#fff'),
        tagItem('Since 1995', { x: 680, y: 680, rot: 3, at: '@mowers' }),
      ] },

    { id: 'logo', start: '@And the logo', transition: 'whip-left', banner: 'THE LOGO',
      camera: [{ at: '@sight', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }],
      shake: [{ at: '@sight', amp: 5, dur: 0.3 }],
      items: [
        { svg: rifleSVG(1.05), x: 480, y: 1100, rot: 0 },
        { type: 'tile', icon: 'question', text: 'The logo?', color: P.navy, size: 230, x: 280, y: 600, out: { at: "@It's", fx: 'fade', dur: 0.2 } },
        { svg: LENS, x: 640, y: 760, in: { at: "@It's", fx: 'pop' } },
        { type: 'arrow', from: [780, 930], to: [836, 1030], at: '@still', color: P.ink, curve: -0.2 },
        { type: 'sticker', text: 'A *gun sight*', bg: '#fff', textColor: P.ink, em: ACC, size: 70, x: 330, y: 480, rot: -4, at: '@gun' },
        credit('The logo is based on a rifle’s sight. Source: Husqvarna', { at: '@gun', y: 1285 }),
      ] },

    { id: 'q', start: '@So,', transition: 'cut', banner: 'YOUR TURN',
      items: [
        { svg: rifleSVG(0.5), x: 290, y: 760, rot: -6 },
        { svg: sewSVG(0.6), x: 760, y: 740, in: { at: 0.15, fx: 'pop' } },
        { svg: bikeSVG(true), x: 300, y: 1040, scale: 0.9, in: { at: 0.3, fx: 'pop' } },
        { svg: sawSVG(0.5), x: 720, y: 1050, rot: -4, in: { at: 0.45, fx: 'pop' } },
        { type: 'sticker', text: 'Which one *surprised* you?', bg: '#fff', textColor: P.ink, em: ACC, size: 58, x: 540, y: 500, rot: -3, in: { at: 0.1, fx: 'pop' } },
      ] },

    signoffBeat(),
  ],
});
