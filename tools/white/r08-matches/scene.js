/* Reel 8: the safety match (Pasch 1844, the Lundström brothers in Jönköping). White look, accent flame orange. No brand labels. */
const ACC = P.orange, RED = P.red, WOOD = '#E8C98A';
function matchSVG(s, headCol) {
  s = s || 1;
  return `<svg viewBox="0 0 80 520" width="${80 * s}" height="${520 * s}" overflow="visible"><rect x="26" y="60" width="28" height="450" rx="6" fill="${WOOD}" stroke="${P.ink}" stroke-width="7"/><ellipse cx="40" cy="52" rx="34" ry="46" fill="${headCol || RED}" stroke="${P.ink}" stroke-width="7"/></svg>`;
}
function flameSVG(s) {
  s = s || 1;
  return `<svg viewBox="0 0 200 280" width="${200 * s}" height="${280 * s}" overflow="visible"><path d="M100 6 Q170 90 176 170 Q180 262 100 272 Q20 262 24 170 Q30 120 66 90 Q70 130 96 130 Q84 70 100 6 Z" fill="${ACC}" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/><path d="M100 130 Q140 180 134 220 Q128 258 100 258 Q72 258 68 222 Q66 190 100 130 Z" fill="${P.gold}"/></svg>`;
}
function boxSVG(s) {
  s = s || 1;
  return `<svg viewBox="0 0 460 300" width="${460 * s}" height="${300 * s}"><rect x="8" y="8" width="444" height="284" rx="16" fill="${P.navy}" stroke="${P.ink}" stroke-width="9"/><rect x="8" y="216" width="444" height="76" rx="14" fill="${P.brown}" stroke="${P.ink}" stroke-width="9"/><path d="M30 240 H430 M30 256 H430 M30 272 H430" stroke="#3A2318" stroke-width="5" stroke-dasharray="10 8"/><rect x="60" y="48" width="340" height="130" rx="12" fill="${P.cream}" stroke="${P.ink}" stroke-width="7"/><path d="M190 150 V92 M230 150 V80 M270 150 V92" stroke="${P.ink}" stroke-width="8" stroke-linecap="round"/><circle cx="190" cy="86" r="11" fill="${RED}"/><circle cx="230" cy="74" r="11" fill="${RED}"/><circle cx="270" cy="86" r="11" fill="${RED}"/></svg>`;
}
const POCKET = `<svg viewBox="0 0 320 340" width="320" height="340"><path d="M10 10 H310 V210 Q310 250 276 270 L160 330 L44 270 Q10 250 10 210 Z" fill="${P.blue}" stroke="${P.ink}" stroke-width="9" stroke-linejoin="round"/><path d="M34 34 H286 V206 Q286 236 262 250 L160 304 L58 250 Q34 236 34 206 Z" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="14 10"/></svg>`;
const DOT = `<svg viewBox="0 0 80 80" width="80" height="80"><circle cx="40" cy="40" r="32" fill="${RED}" stroke="${P.ink}" stroke-width="7"/><path d="M26 34 Q36 22 50 28" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round"/></svg>`;
function factorySVG(s) {
  s = s || 1;
  return `<svg viewBox="0 0 620 440" width="${620 * s}" height="${440 * s}" overflow="visible"><rect x="470" y="40" width="70" height="300" fill="${P.brown}" stroke="${P.ink}" stroke-width="8"/><rect x="458" y="26" width="94" height="30" rx="6" fill="${P.brown}" stroke="${P.ink}" stroke-width="8"/>
  <path d="M20 440 V230 L140 160 V230 L260 160 V230 L380 160 V230 H600 V440 Z" fill="#C96A4A" stroke="${P.ink}" stroke-width="9" stroke-linejoin="round"/>
  <g fill="${P.cream}" stroke="${P.ink}" stroke-width="6"><rect x="60" y="270" width="70" height="70" rx="6"/><rect x="180" y="270" width="70" height="70" rx="6"/><rect x="300" y="270" width="70" height="70" rx="6"/><rect x="430" y="270" width="70" height="70" rx="6"/></g>
  <rect x="270" y="360" width="90" height="80" rx="6" fill="${P.navy}" stroke="${P.ink}" stroke-width="7"/></svg>`;
}
const SMOKE = `<svg viewBox="0 0 200 200" width="200" height="200"><circle cx="70" cy="130" r="44" fill="#D9D4C8" stroke="${P.ink}" stroke-width="6"/><circle cx="120" cy="84" r="52" fill="#D9D4C8" stroke="${P.ink}" stroke-width="6"/><circle cx="84" cy="100" r="40" fill="#D9D4C8"/></svg>`;
const MEDAL = `<svg viewBox="0 0 240 320" width="240" height="320"><path d="M70 10 L120 130 L170 10 Z" fill="${P.blue}" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/><circle cx="120" cy="204" r="100" fill="${P.gold}" stroke="${P.ink}" stroke-width="9"/><circle cx="120" cy="204" r="70" fill="none" stroke="${P.ink}" stroke-width="5"/><path d="M120 150 l16 36 l40 4 l-30 26 l9 39 l-35 -20 l-35 20 l9 -39 l-30 -26 l40 -4 z" fill="#fff" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/></svg>`;
const floor = (y) => ({ svg: `<svg viewBox="0 0 1080 26" width="1080" height="26"><rect width="1080" height="8" rx="4" fill="${P.ink}"/></svg>`, x: 540, y });

REEL.define({
  theme: { accent: ACC, yellow: P.gold, bg: P.paper, ink: P.ink },
  captions: { style: 'ghost', y: 0.735, size: 72, maxWords: 3, color: P.ink, futureOpacity: 0.42, kwColor: ACC, kwText: '#fff' },
  anchor: { kicker: 'Sweden, explained', title: 'Risky *matches*', em: ACC, color: '#fff', kickerBg: P.gold, until: '@pocket' },
  bannerStyle: { y: 290, size: 44, bg: P.gold },
  fx: { vignette: 0 }, bg: BG, tail: 0.7,
  beats: [
    { id: 'hook',
      camera: [{ at: '@pocket', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        { svg: matchSVG(1.2), x: 330, y: 960, rot: 14, loop: { bob: 5, period: 0.8 }, out: { at: '@Even', fx: 'fade', dur: 0.2 } },
        { svg: flameSVG(0.9), x: 408, y: 560, rot: 8, in: { at: '@light', fx: 'pop' }, out: { at: '@Even', fx: 'fade', dur: 0.2 }, loop: { pulse: 0.07, period: 0.5 } },
        tagItem('Old matches', { x: 700, y: 520, rot: 3, in: 'none', out: '@Even' }),
        tagItem('On a wall', { x: 720, y: 680, rot: -3, at: '@on', out: '@Even' }, P.ink, '#fff'),
        tagItem('On a shoe', { x: 760, y: 800, rot: 2, at: '@anything', out: '@Even' }, P.ink, '#fff'),
        tagItem('On almost anything', { x: 700, y: 930, rot: -2, at: '@anything', out: '@Even' }, ACC, '#fff'),
        { svg: POCKET, x: 440, y: 950, scale: 1.45, in: { at: '@Even', fx: 'pop' } },
        { svg: matchSVG(0.7), x: 440, y: 780, rot: -8, in: { at: '@Even', fx: 'pop' } },
        { svg: flameSVG(0.85), x: 466, y: 540, in: { at: '@pocket', fx: 'pop' }, loop: { pulse: 0.07, period: 0.5 } },
        { type: 'stamp', text: 'Ouch', color: RED, size: 100, x: 770, y: 660, rot: 7, at: '@pocket' },
      ] },

    { id: 'poison', start: '@And the', transition: 'whip-left', banner: 'THE PROBLEM',
      items: [
        { svg: matchSVG(1.3, '#F4F1E6'), x: 320, y: 860, rot: 0 },
        tagItem('White phosphorus', { x: 700, y: 540, rot: 2, at: '@white' }),
        { type: 'arrow', from: [505, 566], to: [372, 592], at: '@white', color: P.ink, curve: 0.2 },
        { type: 'tile', icon: 'warning', text: 'Poisonous', color: RED, size: 290, x: 720, y: 860, in: { at: '@poisonous', fx: 'pop' }, loop: { pulse: 0.04, period: 0.9 } },
      ] },

    { id: 'idea', start: '@In 1844', transition: 'cut', banner: 'STOCKHOLM, 1844',
      camera: [{ at: '@idea', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1240),
        { type: 'calendar', top: 'YEAR', big: '1844', x: 250, y: 560, rot: -4, in: { at: 0.1, fx: 'pop' } },
        { type: 'person', x: 560, y: 1240, size: 0.72, hairStyle: 'side', hair: '#B8B2A6', top: '#FFFFFF', glasses: true, pose: 'think', expression: 'neutral', in: { at: 0.05, fx: 'pop' } },
        tagItem('Chemist', { x: 800, y: 760, rot: 3, at: '@chemist' }, P.ink, '#fff'),
        tagItem('Gustaf Erik Pasch', { x: 760, y: 640, rot: -2, at: '@Gustaf' }),
        { type: 'tile', icon: 'bulb', text: 'Idea', color: P.gold, size: 180, x: 810, y: 470, in: { at: '@idea', fx: 'pop' } },
        credit('Safety match patent: 30 October 1844', { at: '@Pasch', y: 1285 }),
      ] },

    { id: 'trick', start: '@Take', transition: 'whip-left', banner: 'THE TRICK',
      camera: [{ at: '@only', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        { svg: boxSVG(1.15), x: 640, y: 980 },
        { id: 'm1', svg: matchSVG(1.1, '#6B4A3A'), x: 250, y: 840, rot: 0,
          move: [{ at: '@Now', dur: 0.5, x: 350, y: 1078, rot: 100, ease: 'inOutCubic' }], out: { at: '@But', fx: 'fade', dur: 0.2 } },
        { svg: DOT, x: 250, y: 560, move: [{ at: '@off', dur: 0.7, x: 640, y: 1102, ease: 'inOutCubic' }], out: { at: '@Now', fx: 'fade', dur: 0.2 } },
        tagItem('Phosphorus', { x: 430, y: 470, rot: -3, at: 0.15, out: '@Put' }),
        tagItem('A safer kind: red phosphorus', { x: 640, y: 500, rot: 2, at: '@safer', out: '@But' }, RED, '#fff'),
        tagItem('On the box', { x: 700, y: 1220, rot: -2, at: '@on the box', out: '@But' }, P.ink, '#fff'),
        { svg: flameSVG(0.5), x: 590, y: 1056, in: { at: '@only', fx: 'pop' }, out: { at: '@But', fx: 'fade', dur: 0.2 }, loop: { pulse: 0.07, period: 0.5 } },
        { type: 'stamp', text: 'Only here', color: P.green, size: 70, x: 330, y: 720, rot: -6, at: '@only', out: { at: '@But', fx: 'fade', dur: 0.2 } },
        { type: 'tile', icon: 'money', text: 'Too costly', color: RED, size: 280, x: 290, y: 640, in: { at: '@cost', fx: 'pop' } },
        { type: 'stamp', text: 'Flop', color: RED, size: 110, x: 330, y: 1100, rot: -8, at: '@much' },
      ] },

    { id: 'brothers', start: '@Then two', transition: 'cut', banner: 'JÖNKÖPING',
      camera: [{ at: '@work', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1240),
        { type: 'person', x: 200, y: 1240, size: 0.66, hairStyle: 'short', hair: P.brown, top: P.navy, beard: true, pose: 'point', expression: 'smile', in: { at: 0.05, fx: 'pop' } },
        { type: 'person', x: 380, y: 1240, size: 0.62, hairStyle: 'side', hair: '#3A2A20', top: P.kgreen, pose: 'cheer', expression: 'grin', in: { at: '@brothers', fx: 'pop' } },
        tagItem('Two brothers', { x: 290, y: 760, rot: -3, at: '@brothers' }),
        tagItem('Johan Edvard & Carl Frans Lundström', { x: 540, y: 450, rot: 1, at: '@Lundströms' }, P.ink, '#fff'),
        { svg: boxSVG(0.8), x: 740, y: 900, in: { at: '@made', fx: 'pop' } },
        { svg: matchSVG(0.5), x: 760, y: 700, rot: 20, in: { at: '@made', fx: 'pop' } },
        { svg: flameSVG(0.4), x: 804, y: 554, in: { at: '@work', fx: 'pop' }, loop: { pulse: 0.07, period: 0.5 } },
        { type: 'stamp', text: 'It works', color: P.green, size: 72, x: 650, y: 1120, rot: -5, at: '@work' },
      ] },

    { id: 'award', start: '@In 1855', transition: 'whip-left', banner: 'PARIS, 1855',
      camera: [{ at: '@award', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        { type: 'calendar', top: 'YEAR', big: '1855', x: 250, y: 560, rot: -4, in: { at: 0.1, fx: 'pop' } },
        { svg: boxSVG(0.95), x: 380, y: 960, in: { at: 0.3, fx: 'pop' } },
        tagItem('Safety match', { x: 380, y: 1170, rot: -2, at: '@safety' }, ACC, '#fff'),
        { svg: MEDAL, x: 770, y: 760, scale: 1.2, in: { at: '@won', fx: 'drop' }, loop: { bob: 4 } },
        tagItem('World exhibition', { x: 740, y: 1040, rot: 3, at: '@Paris' }),
      ] },

    { id: 'world', start: '@Their factory', transition: 'cut', banner: 'THE MATCH TOWN',
      items: [
        floor(1240),
        { svg: factorySVG(1.2), anchor: 'bottom', x: 420, y: 1240 },
        { svg: SMOKE, x: 700, y: 640, loop: { bob: 10, period: 1.6 }, sfx: false },
        tagItem('Jönköping', { x: 300, y: 620, rot: -3, at: 0.15 }),
        { type: 'tile', icon: 'globe', text: 'Global', color: P.blue, size: 230, x: 800, y: 500, in: { at: '@biggest', fx: 'pop' } },
        tagItem('One of the biggest', { x: 300, y: 790, rot: 2, at: '@world' }, ACC, '#fff'),
      ] },

    { id: 'museum', start: '@Today,', transition: 'whip-left', banner: 'TODAY',
      items: [
        floor(1240),
        { svg: factorySVG(1.2), anchor: 'bottom', x: 420, y: 1240 },
        tagItem('The old factory', { x: 300, y: 620, rot: -3, at: 0.15 }),
        { type: 'tile', icon: 'landmark', text: 'Museum', color: P.kgreen, size: 220, x: 800, y: 500, in: { at: '@match museum', fx: 'pop' } },
        tagItem('Tändsticksmuseet', { x: 300, y: 790, rot: 2, at: '@museum' }, P.ink, '#fff'),
        credit('Tändsticksmuseet: the Match Museum in Jönköping', { at: '@museum', y: 1285 }),
      ] },

    { id: 'q', start: '@So,', transition: 'cut', banner: 'YOUR TURN',
      items: [
        { svg: boxSVG(1.25), x: 540, y: 960, loop: { bob: 4 } },
        { type: 'sticker', text: 'Check your *matchbox*', bg: '#fff', textColor: P.ink, em: ACC, size: 62, x: 540, y: 520, rot: -3, in: { at: 0.1, fx: 'pop' } },
        tagItem('Made in…?', { x: 540, y: 660, rot: 2, at: '@kitchen' }, ACC, '#fff'),
      ] },

    signoffBeat(),
  ],
});
