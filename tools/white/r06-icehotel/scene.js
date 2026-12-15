/* Reel 6: the Icehotel (Jukkasjärvi). White look, accent ice blue. No logo: plain drawings only. */
const ACC = '#1E7FCB', ICE = '#CFEBFA', ICE2 = '#9BD0EF', WATER = '#5FA8DC';
function hotelSVG(s) {
  s = s || 1;
  return `<svg viewBox="0 0 700 420" width="${700 * s}" height="${420 * s}" overflow="visible"><path d="M20 420 V210 Q350 -70 680 210 V420 Z" fill="${ICE}" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/>
  <path d="M60 300 H640 M40 360 H660 M110 240 H590 M190 180 H510 M150 300 V360 M260 240 V300 M350 180 V240 M440 240 V300 M550 300 V360 M200 360 V420 M500 360 V420" stroke="${ICE2}" stroke-width="6" fill="none"/>
  <path d="M280 420 V300 Q350 222 420 300 V420 Z" fill="${WATER}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/><path d="M350 250 V420" stroke="${P.ink}" stroke-width="5"/>
  <path d="M120 130 l10 22 l22 10 l-22 10 l-10 22 l-10 -22 l-22 -10 l22 -10 z M590 110 l8 16 l16 8 l-16 8 l-8 16 l-8 -16 l-16 -8 l16 -8 z" fill="#fff" stroke="${P.ink}" stroke-width="4" stroke-linejoin="round"/></svg>`;
}
const BLOCK = (w, h) => `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><rect x="4" y="4" width="${w - 8}" height="${h - 8}" rx="10" fill="${ICE}" stroke="${P.ink}" stroke-width="7"/><path d="M${w * 0.18} ${h * 0.7} L${w * 0.42} ${h * 0.24} M${w * 0.5} ${h * 0.78} L${w * 0.66} ${h * 0.5}" stroke="#fff" stroke-width="8" stroke-linecap="round"/></svg>`;
const MAP = `<svg viewBox="0 0 300 700" width="300" height="700" overflow="visible"><path d="M170 10 L232 40 L250 112 L216 192 L202 282 L172 362 L176 452 L150 542 L112 642 L62 690 L40 622 L60 522 L50 422 L80 322 L96 222 L120 122 L140 52 Z" fill="#D5ECCB" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <path d="M-40 132 H340" stroke="${ACC}" stroke-width="7" stroke-dasharray="18 12"/><circle cx="196" cy="64" r="15" fill="${P.red}" stroke="${P.ink}" stroke-width="5"/></svg>`;
const IGLOO = `<svg viewBox="0 0 420 260" width="420" height="260" overflow="visible"><path d="M10 260 Q10 20 210 20 Q410 20 410 260 Z" fill="${ICE}" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/><path d="M40 190 H380 M70 120 H350 M130 60 H290 M120 190 V260 M300 190 V260 M210 120 V190 M160 60 V120 M270 60 V120" stroke="${ICE2}" stroke-width="6" fill="none"/><path d="M160 260 V190 Q210 130 260 190 V260 Z" fill="${WATER}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/></svg>`;
const RIVER = `<svg viewBox="0 0 1080 170" width="1080" height="170"><rect x="0" y="20" width="1080" height="150" fill="${WATER}"/><rect x="0" y="6" width="1080" height="44" rx="10" fill="#EAF6FD" stroke="${P.ink}" stroke-width="6"/><path d="M60 110 q40 -18 80 0 t80 0 M420 130 q40 -18 80 0 t80 0 M800 108 q40 -18 80 0 t80 0" stroke="#fff" stroke-width="6" fill="none" opacity=".7"/></svg>`;
const WALL = `<svg viewBox="0 0 480 300" width="480" height="300"><rect x="4" y="4" width="472" height="292" rx="10" fill="${ICE}" stroke="${P.ink}" stroke-width="7"/><path d="M4 100 H476 M4 200 H476 M160 4 V100 M320 4 V100 M80 100 V200 M240 100 V200 M400 100 V200 M160 200 V296 M320 200 V296" stroke="${ICE2}" stroke-width="7"/></svg>`;
const BED = `<svg viewBox="0 0 420 240" width="420" height="240" overflow="visible"><rect x="10" y="120" width="400" height="110" rx="14" fill="${ICE}" stroke="${P.ink}" stroke-width="7"/><rect x="10" y="30" width="60" height="200" rx="12" fill="${ICE2}" stroke="${P.ink}" stroke-width="7"/><rect x="84" y="84" width="100" height="44" rx="18" fill="#fff" stroke="${P.ink}" stroke-width="6"/><path d="M190 120 Q300 84 410 120" fill="#B98A5A" stroke="${P.ink}" stroke-width="6"/></svg>`;
const CHAIR = `<svg viewBox="0 0 180 260" width="180" height="260"><rect x="20" y="10" width="40" height="240" rx="10" fill="${ICE2}" stroke="${P.ink}" stroke-width="7"/><rect x="20" y="130" width="140" height="50" rx="10" fill="${ICE}" stroke="${P.ink}" stroke-width="7"/><rect x="122" y="170" width="38" height="80" rx="8" fill="${ICE}" stroke="${P.ink}" stroke-width="7"/></svg>`;
const GLASS = `<svg viewBox="0 0 110 150" width="110" height="150"><path d="M10 8 H100 L88 142 H22 Z" fill="${ICE}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/><path d="M22 46 H88" stroke="${ACC}" stroke-width="6"/></svg>`;
const PUDDLE = `<svg viewBox="0 0 700 70" width="700" height="70"><ellipse cx="350" cy="35" rx="340" ry="28" fill="${WATER}" stroke="${P.ink}" stroke-width="6"/></svg>`;
const floor = (y) => ({ svg: `<svg viewBox="0 0 1080 26" width="1080" height="26"><rect width="1080" height="8" rx="4" fill="${P.ink}"/></svg>`, x: 540, y });
function melt(api, id, k, pud) {
  const el = api.el(id); if (!el) return; const sv = el.querySelector('svg');
  sv.style.transformOrigin = '50% 100%'; sv.style.transform = `scaleY(${Math.max(0.04, k).toFixed(3)})`;
  const p = pud && api.el(pud); if (p) { p.style.opacity = (1 - k).toFixed(2); }
}

REEL.define({
  theme: { accent: ACC, yellow: P.gold, bg: P.paper, ink: P.ink },
  captions: { style: 'ghost', y: 0.735, size: 72, maxWords: 3, color: P.ink, futureOpacity: 0.42, kwColor: ACC, kwText: '#fff' },
  anchor: { kicker: 'Sweden, explained', title: 'It *melts*', em: ACC, color: '#fff', kickerBg: P.gold, until: '@build' },
  bannerStyle: { y: 290, size: 44, bg: P.gold },
  fx: { vignette: 0 }, bg: BG, tail: 0.7,
  beats: [
    { id: 'hook',
      camera: [{ at: '@melts', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }, { at: '@And', dur: 0.4, zoom: 1.0, y: 960 }],
      items: [
        floor(1240),
        { id: 'pud', svg: PUDDLE, x: 540, y: 1232, sfx: false },
        { id: 'hotel', svg: hotelSVG(1.08), anchor: 'bottom', x: 540, y: 1240 },
        tagItem('A hotel made of ice', { x: 600, y: 520, rot: 2, at: 0.25 }, ACC, '#fff'),
        { type: 'tile', icon: 'sun', text: 'Spring', color: P.gold, size: 210, x: 820, y: 700, at: '@every spring', out: { at: '@And', fx: 'fade', dur: 0.2 } },
        tagItem('Rebuilt every winter', { x: 300, y: 680, rot: -3, at: '@winter' }),
      ],
      draw: (t, api) => melt(api, 'hotel', 1 - 0.8 * api.p(t, '@melts', 1.0, 'inOutSine') * (1 - api.p(t, '@build', 0.5, 'outBack')), 'pud') },

    { id: 'where', start: "@It's the", transition: 'whip-left', banner: 'JUKKASJÄRVI, SWEDEN',
      camera: [{ at: '@Arctic', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        { svg: MAP, x: 300, y: 860 },
        { type: 'tile', icon: 'pin', text: 'Icehotel', color: ACC, size: 210, x: 760, y: 500, at: '@Icehotel' },
        { type: 'arrow', from: [650, 540], to: [372, 574], at: '@Icehotel', color: P.ink, curve: 0.15 },
        tagItem('A tiny village', { x: 760, y: 700, rot: 2, at: '@tiny' }),
        tagItem('200 km north', { x: 760, y: 820, rot: -2, at: '@two' }, P.ink, '#fff'),
        tagItem('Arctic Circle', { x: 700, y: 950, rot: 0, at: '@Arctic' }, ACC, '#fff'),
        { type: 'arrow', from: [560, 940], to: [470, 660], at: '@Arctic', color: ACC, curve: -0.2 },
        { svg: hotelSVG(0.42), anchor: 'bottom', x: 760, y: 1240, loop: { bob: 3 } },
      ] },

    { id: 'begin', start: '@It began', transition: 'cut', banner: 'HOW IT BEGAN',
      camera: [{ at: '@igloo', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1240),
        { type: 'calendar', top: 'YEAR', big: '1989', x: 260, y: 600, rot: -4, in: { at: 0.15, fx: 'pop' }, pages: [{ at: '@A year', big: '1990' }] },
        { type: 'person', x: 480, y: 1240, size: 0.62, hairStyle: 'cap', capColor: ACC, top: '#2E3440', pose: 'hold', expression: 'smile', out: { at: '@A year', fx: 'fade', dur: 0.2 } },
        { svg: BLOCK(220, 280), anchor: 'bottom', x: 740, y: 1240, in: { at: '@began', fx: 'drop' }, out: { at: '@A year', fx: 'fade', dur: 0.2 } },
        tagItem('Ice-sculpting workshop', { x: 680, y: 860, rot: 2, at: '@workshop', out: '@A year' }),
        tagItem('Artists from Japan', { x: 700, y: 560, rot: 3, at: '@with', out: '@A year' }),
        { svg: IGLOO, anchor: 'bottom', x: 660, y: 1240, scale: 1.15, in: { at: '@came', fx: 'pop' } },
        tagItem('First building', { x: 700, y: 600, rot: 3, at: '@first' }),
        tagItem('Art gallery', { x: 660, y: 870, rot: -2, at: '@art' }, ACC, '#fff'),
        credit('1990: a 60 m² igloo called “ARTic Hall”', { at: '@first' }),
      ] },

    { id: 'ice', start: '@Now,', transition: 'whip-left', banner: 'BUILDING SEASON',
      camera: [{ at: '@snice', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      shake: [{ at: '@mix', amp: 5, dur: 0.3 }],
      items: [
        { svg: RIVER, x: 540, y: 1175, sfx: false },
        { type: 'person', x: 140, y: 1112, size: 0.55, hairStyle: 'cap', capColor: P.red, top: '#2E3440', pose: 'point', expression: 'smile' },
        tagItem('Every year', { x: 300, y: 470, rot: -3, at: '@every', out: '@snice' }, ACC, '#fff'),
        tagItem('Torne River', { x: 800, y: 1215, rot: 0, at: '@Torne' }),
        { svg: BLOCK(210, 150), x: 360, y: 1120, move: [{ at: '@cut', dur: 0.5, y: 940, ease: 'outBack' }, { at: '@The walls', dur: 0.5, x: 440, y: 800, ease: 'inOutCubic' }] },
        { svg: BLOCK(210, 150), x: 590, y: 1120, at: '@huge', in: 'none', move: [{ at: '@blocks', dur: 0.5, y: 940, ease: 'outBack' }, { at: '@walls', dur: 0.5, x: 660, y: 800, ease: 'inOutCubic' }] },
        { svg: BLOCK(210, 150), x: 820, y: 1120, at: '@blocks', in: 'none', move: [{ at: '@ice', dur: 0.5, y: 940, ease: 'outBack' }, { at: '@made', dur: 0.5, x: 550, y: 646, ease: 'inOutCubic' }] },
        tagItem('Ice blocks', { x: 600, y: 700, rot: 2, at: '@blocks', out: '@The walls' }),
        { type: 'sticker', text: '*snice* = snow + ice', bg: '#fff', textColor: P.ink, em: ACC, size: 52, x: 560, y: 480, rot: -2, at: '@snice' },
        tagItem('Walls', { x: 250, y: 720, rot: -3, at: '@mix' }, P.ink, '#fff'),
      ] },

    { id: 'rooms', start: '@Then artists', transition: 'cut', banner: 'INSIDE',
      camera: [{ at: '@minus', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }],
      items: [
        floor(1240),
        { type: 'tile', icon: 'hammer', text: 'Artists', color: ACC, size: 210, x: 240, y: 560 },
        { type: 'person', x: 880, y: 1240, size: 0.55, hairStyle: 'cap', capColor: ACC, top: '#2E3440', pose: 'point', flip: true, expression: 'smile', out: { at: '@chairs', fx: 'fade', dur: 0.2 } },
        { svg: BLOCK(230, 250), anchor: 'bottom', x: 640, y: 1240, out: { at: '@chairs', fx: 'fade', dur: 0.15 } },
        tagItem('Carved by hand', { x: 660, y: 820, rot: -2, at: '@carve', out: '@Inside,' }),
        { svg: BED, anchor: 'bottom', x: 300, y: 1240, in: { at: '@Beds', fx: 'pop' } },
        { svg: CHAIR, anchor: 'bottom', x: 640, y: 1240, in: { at: '@chairs', fx: 'pop' } },
        { svg: GLASS, anchor: 'bottom', x: 850, y: 1240, in: { at: '@glasses', fx: 'pop' } },
        { type: 'sticker', text: 'All *ice*', bg: '#fff', textColor: P.ink, em: ACC, size: 70, x: 720, y: 560, rot: 3, at: '@all' },
        { type: 'text', text: '−5 °C', size: 140, weight: 900, textColor: ACC, x: 540, y: 820, in: { at: '@minus', fx: 'stamp' } },
      ] },

    { id: 'melt', start: '@Then spring', transition: 'whip-left', banner: 'SPRING',
      camera: [{ at: '@melts', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1240),
        { id: 'pud2', svg: PUDDLE, x: 540, y: 1232, sfx: false },
        { id: 'hotel2', svg: hotelSVG(1.08), anchor: 'bottom', x: 540, y: 1240 },
        { type: 'tile', icon: 'sun', text: 'Spring', color: P.gold, size: 210, x: 800, y: 540, in: { at: 0.15, fx: 'pop' }, loop: { pulse: 0.04, period: 1.2 } },
        tagItem('Back into the river', { x: 340, y: 620, rot: -3, at: '@flows' }, ACC, '#fff'),
        { type: 'sticker', text: 'See you next *winter*', bg: '#fff', textColor: P.ink, em: ACC, size: 54, x: 540, y: 900, rot: -2, at: '@river' },
      ],
      draw: (t, api) => melt(api, 'hotel2', 1 - 0.92 * api.p(t, '@whole', 2.4, 'inOutSine'), 'pud2') },

    { id: 'q', start: '@So,', transition: 'cut', banner: 'YOUR TURN',
      items: [
        floor(1240),
        { svg: BED, anchor: 'bottom', x: 540, y: 1240, scale: 1.5 },
        { type: 'sticker', text: 'Sleep on *ice*?', bg: '#fff', textColor: P.ink, em: ACC, size: 66, x: 540, y: 520, rot: -3, in: { at: 0.1, fx: 'pop' } },
        { html: `<div class="pillbtn" style="background:${P.green};font-size:40px">Yes!</div>`, x: 340, y: 740, rot: -3, in: { at: '@sleep', fx: 'pop' } },
        { html: `<div class="pillbtn" style="background:${P.red};font-size:40px">No thanks</div>`, x: 720, y: 740, rot: 3, in: { at: '@bed', fx: 'pop' } },
      ] },

    signoffBeat(),
  ],
});
