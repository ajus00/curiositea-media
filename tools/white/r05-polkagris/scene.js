/* Reel 5: polkagris (Amalia Eriksson, Gränna). White look, accent pink. */
const ACC = '#D9366F';
let _pk = 0;
function candySVG(w, h) {
  const pid = 'pk' + (_pk++);
  return `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" overflow="visible"><defs><pattern id="${pid}" width="64" height="64" patternUnits="userSpaceOnUse" patternTransform="rotate(-38)"><rect width="64" height="64" fill="#fff"/><rect width="28" height="64" fill="#D7263D"/></pattern></defs>
  <rect x="4" y="4" width="${w - 8}" height="${h - 8}" rx="${Math.min(w, h) / 2 - 4}" fill="url(#${pid})" stroke="${P.ink}" stroke-width="7"/></svg>`;
}
const CRADLE = `<svg viewBox="0 0 220 170" width="220" height="170" overflow="visible"><path d="M20 60 H200 L180 130 H40 Z" fill="#C68B4E" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/><path d="M10 150 Q110 176 210 150" stroke="${P.ink}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M20 60 Q24 6 80 10 L80 60 Z" fill="#E9CF8C" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/><circle cx="122" cy="52" r="22" fill="#F2C9A5" stroke="${P.ink}" stroke-width="6"/><path d="M96 62 H196 V74 H96 Z" fill="#fff" stroke="${P.ink}" stroke-width="5"/></svg>`;
const HALL = `<svg viewBox="0 0 360 420" width="360" height="420" overflow="visible"><rect x="20" y="150" width="320" height="270" fill="#F4F1EA" stroke="${P.ink}" stroke-width="7"/><path d="M0 154 L180 50 L360 154 Z" fill="#B5432E" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/><rect x="156" y="0" width="48" height="70" fill="#F4F1EA" stroke="${P.ink}" stroke-width="6"/><circle cx="180" cy="34" r="16" fill="#fff" stroke="${P.ink}" stroke-width="5"/><path d="M180 34 V24 M180 34 H188" stroke="${P.ink}" stroke-width="4"/>
  ${[56, 124, 236, 304].map(x => `<rect x="${x - 14}" y="190" width="28" height="230" rx="6" fill="#fff" stroke="${P.ink}" stroke-width="5"/>`).join('')}<path d="M150 420 V300 Q180 262 210 300 V420 Z" fill="#7A5230" stroke="${P.ink}" stroke-width="6"/></svg>`;
const LETTER = `<svg viewBox="0 0 130 100" width="130" height="100"><rect x="5" y="5" width="120" height="90" rx="8" fill="#fff" stroke="${P.ink}" stroke-width="6"/><path d="M8 10 L65 56 L122 10" stroke="${P.ink}" stroke-width="5" fill="none"/></svg>`;
const PIG = `<svg viewBox="0 0 300 220" width="300" height="220" overflow="visible"><ellipse cx="150" cy="210" rx="110" ry="10" fill="rgba(22,23,27,.12)"/><rect x="74" y="150" width="34" height="56" rx="12" fill="#F29DB4" stroke="${P.ink}" stroke-width="6"/><rect x="196" y="150" width="34" height="56" rx="12" fill="#F29DB4" stroke="${P.ink}" stroke-width="6"/><ellipse cx="150" cy="110" rx="120" ry="82" fill="#F7B6C8" stroke="${P.ink}" stroke-width="7"/><path d="M262 76 q30 -16 16 16 q-16 20 6 26" stroke="${P.ink}" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M52 46 L40 6 L88 34 Z" fill="#F29DB4" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/><ellipse cx="50" cy="118" rx="34" ry="28" fill="#F29DB4" stroke="${P.ink}" stroke-width="6"/><circle cx="40" cy="118" r="6" fill="${P.ink}"/><circle cx="60" cy="118" r="6" fill="${P.ink}"/><circle cx="96" cy="80" r="8" fill="${P.ink}"/></svg>`;
const SHOP = (c) => `<svg viewBox="0 0 280 360" width="280" height="360" overflow="visible"><rect x="14" y="60" width="252" height="300" fill="${c}" stroke="${P.ink}" stroke-width="7"/><path d="M0 64 L140 0 L280 64 Z" fill="#B5432E" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <path d="M14 150 H266 L282 196 H-2 Z" fill="#fff" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/>${[0, 2, 4].map(i => `<path d="M${14 + i * 50.4} 150 h50.4 l3 46 h-56.8 Z" fill="#D7263D" stroke="${P.ink}" stroke-width="3"/>`).join('')}
  <rect x="40" y="216" width="110" height="100" rx="6" fill="#BFD9F2" stroke="${P.ink}" stroke-width="6"/><rect x="176" y="216" width="64" height="144" rx="6" fill="#7A5230" stroke="${P.ink}" stroke-width="6"/>
  <g transform="translate(70 232) rotate(20)"><rect width="16" height="70" rx="8" fill="#fff" stroke="#D7263D" stroke-width="5" stroke-dasharray="8 8"/></g><g transform="translate(110 232) rotate(-12)"><rect width="16" height="70" rx="8" fill="#fff" stroke="#D7263D" stroke-width="5" stroke-dasharray="8 8"/></g></svg>`;
const floor = (y) => ({ svg: `<svg viewBox="0 0 1080 26" width="1080" height="26"><rect width="1080" height="8" rx="4" fill="${P.ink}"/></svg>`, x: 540, y });
const amalia = (o) => Object.assign({ type: 'person', y: 1240, size: 0.78, hairStyle: 'bun', hair: '#5B3A29', top: '#5A5F73', pants: '#3B3F4A' }, o);

REEL.define({
  theme: { accent: ACC, yellow: P.gold, bg: P.paper, ink: P.ink },
  captions: { style: 'ghost', y: 0.735, size: 72, maxWords: 3, color: P.ink, futureOpacity: 0.42, kwColor: ACC, kwText: '#fff' },
  anchor: { kicker: 'Sweden, explained', title: "A widow's *candy*", em: ACC, color: '#fff', kickerBg: P.gold, until: '@almost' },
  bannerStyle: { y: 290, size: 44, bg: P.gold },
  fx: { vignette: 0 }, bg: BG, tail: 0.7,
  beats: [
    { id: 'hook',
      camera: [{ at: '@widow', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }, { at: '@and almost', dur: 0.4, zoom: 1.0, y: 960 }],
      items: [
        floor(1240),
        { svg: candySVG(120, 600), x: 560, y: 880, rot: 16, loop: { sway: 3, period: 2.2 }, move: [{ at: 0, dur: 0.45, scale: 1.1, ease: 'outBack' }, { at: 0.5, dur: 0.3, scale: 1.0 }] },
        amalia({ x: 240, expression: 'worried', in: { at: '@invented', fx: 'pop' } }),
        tagItem('1859', { x: 800, y: 560, rot: 3, at: '@famous' }, P.ink, '#fff'),
        tagItem('A widow', { x: 240, y: 690, rot: -3, at: '@widow' }, ACC, '#fff'),
        { svg: CRADLE, anchor: 'bottom', x: 840, y: 1240, in: { at: '@newborn', fx: 'pop' }, loop: { sway: 4, period: 1.6 } },
        { type: 'tile', icon: 'coin', text: 'Almost 0', color: '#7A7F8A', size: 210, x: 830, y: 820, at: '@almost' },
      ] },

    { id: 'gra', start: '@Gränna', transition: 'whip-left', banner: 'GRÄNNA, 1858',
      camera: [{ at: '@dies', dur: 0.6, zoom: 1.03, y: 955, ease: 'inOutSine' }],
      items: [
        floor(1240),
        amalia({ x: 250, expression: 'neutral' }),
        { type: 'person', x: 520, y: 1240, size: 0.82, hairStyle: 'short', hair: '#3A2A20', beard: true, top: '#3B5BA9', pants: '#2E3440', out: { at: '@dies', fx: 'fade', dur: 0.7 } },
        { svg: CRADLE, anchor: 'bottom', x: 810, y: 1240, in: { at: '@newborn', fx: 'pop' }, loop: { sway: 4, period: 1.6 } },
        { type: 'calendar', top: 'YEAR', big: '1858', x: 800, y: 600, rot: 4, at: '@1858' },
        tagItem('Amalia Eriksson', { x: 270, y: 660, rot: -2, at: '@Amalia' }),
        tagItem('Daughter: Ida', { x: 800, y: 980, rot: 2, at: '@daughter' }),
        tagItem('Now a widow', { x: 520, y: 900, rot: -2, at: '@dies+0.5' }, P.ink, '#fff'),
      ] },

    { id: 'permit', start: '@To open', transition: 'cut', banner: 'THE REQUEST',
      camera: [{ at: '@yes', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }],
      items: [
        floor(1240),
        amalia({ x: 230, pose: 'hold', expression: 'neutral' }),
        { svg: HALL, anchor: 'bottom', x: 760, y: 1240 },
        tagItem('Gränna town council', { x: 740, y: 740, rot: 2, at: "@town's" }),
        { svg: LETTER, x: 330, y: 980, in: { at: '@bakery', fx: 'pop' }, move: [{ at: '@permission', dur: 0.7, x: 640, y: 1060, rot: 12, ease: 'inOutCubic' }] },
        { type: 'calendar', top: 'JAN 10', big: '1859', x: 280, y: 580, rot: -4, at: '@January' },
        { type: 'stamp', text: 'Yes', color: P.green, x: 740, y: 920, rot: -8, size: 120, at: '@yes' },
        credit('Permission granted on 10 January 1859', { at: '@January' }),
      ] },

    { id: 'candy', start: '@She starts', transition: 'whip-left', banner: 'HER CANDY',
      camera: [{ at: '@polkagris', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }],
      items: [
        { svg: candySVG(130, 640), x: 540, y: 800, rot: 20, loop: { sway: 3, period: 2 }, move: [{ at: 0, dur: 0.4, scale: 1.08, ease: 'outBack' }, { at: 0.5, dur: 0.3, scale: 1.0 }] },
        tagItem('Red + white', { x: 250, y: 600, rot: -3, at: '@red-and-white' }, P.red, '#fff'),
        tagItem('Peppermint', { x: 820, y: 760, rot: 3, at: '@peppermint' }, P.green, '#fff'),
        { type: 'sticker', text: 'Polkagris', bg: '#fff', textColor: ACC, size: 76, x: 540, y: 1200, rot: -3, at: '@polkagris' },
      ] },

    { id: 'name', start: '@Polka,', transition: 'cut', banner: 'THE NAME',
      camera: [{ at: '@pig', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        { type: 'tile', icon: 'music', text: 'Polka', color: P.purple, size: 230, x: 280, y: 680, loop: { sway: 4, period: 0.8 } },
        tagItem('A dance craze', { x: 280, y: 880, rot: -2, at: '@dance' }),
        { type: 'text', text: '+', size: 130, weight: 900, textColor: P.ink, x: 540, y: 680, at: '@And gris' },
        { svg: PIG, x: 790, y: 690, in: { at: '@gris', fx: 'drop' }, loop: { bob: 5, period: 1.2 } },
        tagItem('gris = pig', { x: 790, y: 880, rot: 2, at: '@pig' }, '#F7B6C8'),
        tagItem('Old slang for candy', { x: 540, y: 1030, rot: -1, at: '@slang' }, P.ink, '#fff'),
        { svg: candySVG(90, 420), x: 540, y: 1170, rot: 90, in: { at: '@candy', fx: 'pop' } },
      ] },

    { id: 'secret', start: '@She keeps', transition: 'whip-left', banner: 'THE SECRET',
      camera: [{ at: '@sixty', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }],
      items: [
        floor(1240),
        amalia({ x: 250, hair: '#D9D4C8', glasses: true, pose: 'think', expression: 'smile' }),
        { type: 'tile', icon: 'lock', text: 'Recipe', color: P.ink, size: 240, x: 740, y: 620, loop: { pulse: 0.03, period: 1.4 } },
        { type: 'counter', from: 0, to: 64, dur: 1.0, format: '{n} YEARS', x: 740, y: 860, size: 64, color: '#fff', bg: ACC, at: '@sixty' },
        tagItem('1859 → 1923', { x: 740, y: 990, rot: 2, at: '@years' }),
        credit('The recipe came out only after she died, in 1923', { at: '@rest' }),
      ] },

    { id: 'today', start: '@Today', transition: 'zoom-out', banner: 'GRÄNNA TODAY',
      camera: [{ at: '@real', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1240),
        { svg: SHOP('#F7E3B5'), anchor: 'bottom', x: 200, y: 1240 },
        { svg: SHOP('#CFE8D8'), anchor: 'bottom', x: 500, y: 1240, in: { at: '@full', fx: 'pop' } },
        { svg: SHOP('#F7D0DA'), anchor: 'bottom', x: 800, y: 1240, in: { at: '@candy', fx: 'pop' } },
        tagItem('Candy shops', { x: 300, y: 560, rot: -3, at: '@shops' }, ACC, '#fff'),
        { type: 'sticker', text: 'Äkta Gränna *Polkagrisar*', bg: '#fff', textColor: P.ink, em: ACC, size: 48, x: 540, y: 700, rot: -2, at: '@only' },
        tagItem('äkta = real', { x: 760, y: 560, rot: 3, at: '@real' }),
        credit('A protected name in the EU', { at: '@only' }),
      ] },

    { id: 'q', start: '@So,', transition: 'cut', banner: 'YOUR TURN',
      items: [
        { svg: candySVG(120, 560), x: 300, y: 900, rot: 18, loop: { sway: 3, period: 2 } },
        { type: 'tile', icon: 'lock', text: 'Secret', color: P.ink, size: 240, x: 740, y: 860, loop: { pulse: 0.04, period: 1.0 } },
        { type: 'sticker', text: 'Keep it *secret*?', bg: '#fff', textColor: P.ink, em: ACC, size: 62, x: 540, y: 520, rot: -3, at: '@keep' },
        { html: `<div class="pillbtn" style="background:${P.green};font-size:38px">I could</div>`, x: 640, y: 1120, rot: -3, in: { at: '@secret', fx: 'pop' } },
        { html: `<div class="pillbtn" style="background:${P.red};font-size:38px">No way</div>`, x: 840, y: 1210, rot: 3, in: { at: '@long', fx: 'pop' } },
      ] },

    signoffBeat(),
  ],
});
