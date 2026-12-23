/* Reel 7: 3 pm on Christmas Eve, Sweden stops (Kalle Anka). White look, accent Christmas red.
   No Disney characters are drawn anywhere: the TV shows a plain star only. */
const ACC = P.red, GRN = P.kgreen;
function tvSVG(s, on) {
  s = s || 1;
  return `<svg viewBox="0 0 560 500" width="${560 * s}" height="${500 * s}" overflow="visible">
  <path d="M230 60 L170 4 M330 60 L400 4" stroke="${P.ink}" stroke-width="8" stroke-linecap="round"/>
  <rect x="20" y="56" width="520" height="370" rx="44" fill="${P.brown}" stroke="${P.ink}" stroke-width="9"/>
  <rect x="56" y="92" width="350" height="298" rx="30" fill="${on ? '#FFF3C4' : '#2E3440'}" stroke="${P.ink}" stroke-width="8"/>
  ${on ? `<path d="M231 150 l26 58 l62 8 l-46 42 l12 62 l-54 -32 l-54 32 l12 -62 l-46 -42 l62 -8 z" fill="${P.gold}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <path d="M110 140 l8 16 l16 8 l-16 8 l-8 16 l-8 -16 l-16 -8 l16 -8 z M350 300 l7 14 l14 7 l-14 7 l-7 14 l-7 -14 l-14 -7 l14 -7 z" fill="#fff" stroke="${P.ink}" stroke-width="4" stroke-linejoin="round"/>` : `<path d="M96 150 L200 122" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".35"/>`}
  <circle cx="474" cy="150" r="26" fill="${P.cream}" stroke="${P.ink}" stroke-width="7"/><circle cx="474" cy="234" r="26" fill="${P.cream}" stroke="${P.ink}" stroke-width="7"/>
  <path d="M440 310 H508 M440 336 H508 M440 362 H508" stroke="${P.ink}" stroke-width="6" stroke-linecap="round"/>
  <path d="M120 426 L90 496 M440 426 L470 496" stroke="${P.ink}" stroke-width="10" stroke-linecap="round"/></svg>`;
}
function clockSVG(h, m, s) {
  s = s || 1;
  const am = (m / 60) * 2 * Math.PI, ah = ((h % 12) / 12) * 2 * Math.PI + am / 12;
  const hx = 200 + Math.sin(ah) * 88, hy = 200 - Math.cos(ah) * 88, mx = 200 + Math.sin(am) * 132, my = 200 - Math.cos(am) * 132;
  let ticks = '';
  for (let i = 0; i < 12; i++) { const a = (i / 12) * 2 * Math.PI; ticks += `<path d="M${200 + Math.sin(a) * 150} ${200 - Math.cos(a) * 150} L${200 + Math.sin(a) * 168} ${200 - Math.cos(a) * 168}" stroke="${P.ink}" stroke-width="${i % 3 === 0 ? 10 : 5}" stroke-linecap="round"/>`; }
  return `<svg viewBox="0 0 400 400" width="${400 * s}" height="${400 * s}"><circle cx="200" cy="200" r="188" fill="#fff" stroke="${P.ink}" stroke-width="10"/>${ticks}
  <path d="M200 200 L${hx} ${hy}" stroke="${P.ink}" stroke-width="16" stroke-linecap="round"/><path d="M200 200 L${mx} ${my}" stroke="${ACC}" stroke-width="11" stroke-linecap="round"/><circle cx="200" cy="200" r="14" fill="${P.ink}"/></svg>`;
}
const PLATE = `<svg viewBox="0 0 220 180" width="220" height="180"><circle cx="110" cy="90" r="76" fill="#fff" stroke="${P.ink}" stroke-width="8"/><circle cx="110" cy="90" r="46" fill="${P.cream}" stroke="${P.ink}" stroke-width="5"/><path d="M14 30 V150 M4 30 V76 Q14 92 24 76 V30" stroke="${P.ink}" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M206 30 V150 M206 30 Q188 56 206 96" stroke="${P.ink}" stroke-width="7" fill="none" stroke-linecap="round"/></svg>`;
const GIFT = `<svg viewBox="0 0 200 200" width="200" height="200"><rect x="16" y="76" width="168" height="112" rx="10" fill="${GRN}" stroke="${P.ink}" stroke-width="8"/><rect x="6" y="48" width="188" height="42" rx="10" fill="${GRN}" stroke="${P.ink}" stroke-width="8"/><rect x="86" y="48" width="28" height="140" fill="${P.gold}" stroke="${P.ink}" stroke-width="6"/><path d="M100 48 Q60 0 46 30 Q40 50 100 48 Q140 0 154 30 Q160 50 100 48" fill="${P.gold}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/></svg>`;
const HAT = `<svg viewBox="0 0 220 200" width="220" height="200" overflow="visible"><path d="M30 150 Q60 20 170 30 Q210 60 196 104 Q150 60 190 150 Z" fill="${ACC}" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/><rect x="14" y="140" width="192" height="44" rx="22" fill="#fff" stroke="${P.ink}" stroke-width="8"/><circle cx="198" cy="110" r="20" fill="#fff" stroke="${P.ink}" stroke-width="7"/></svg>`;
const PEOPLE = (() => {
  let g = `<defs><linearGradient id="halfp" x1="0" x2="1" y1="0" y2="0"><stop offset="50%" stop-color="${ACC}"/><stop offset="50%" stop-color="#D9D4C8"/></linearGradient></defs>`;
  for (let i = 0; i < 10; i++) {
    const x = 44 + i * 84, col = i < 4 ? ACC : i === 4 ? 'url(#halfp)' : '#D9D4C8';
    g += `<circle cx="${x}" cy="34" r="24" fill="${col}" stroke="${P.ink}" stroke-width="6"/><path d="M${x - 30} 150 V100 Q${x - 30} 66 ${x} 66 Q${x + 30} 66 ${x + 30} 100 V150 Z" fill="${col}" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/>`;
  }
  return `<svg viewBox="0 0 844 160" width="844" height="160">${g}</svg>`;
})();
const FLAG = `<svg viewBox="0 0 340 300" width="340" height="300" overflow="visible"><rect x="6" y="0" width="14" height="300" rx="6" fill="${P.ink}"/><g><rect x="20" y="10" width="310" height="194" fill="#006AA7" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/><rect x="104" y="10" width="44" height="194" fill="#FECC02"/><rect x="20" y="85" width="310" height="44" fill="#FECC02"/><rect x="20" y="10" width="310" height="194" fill="none" stroke="${P.ink}" stroke-width="8" stroke-linejoin="round"/></g></svg>`;
function tvDuckSVG(s) {
  s = s || 1;
  return `<svg viewBox="0 0 560 500" width="${560 * s}" height="${500 * s}" overflow="visible">
  <path d="M230 60 L170 4 M330 60 L400 4" stroke="${P.ink}" stroke-width="8" stroke-linecap="round"/>
  <rect x="20" y="56" width="520" height="370" rx="44" fill="${P.brown}" stroke="${P.ink}" stroke-width="9"/>
  <rect x="56" y="92" width="350" height="298" rx="30" fill="#DFF1FA" stroke="${P.ink}" stroke-width="8"/>
  <path d="M120 300 L86 268 L128 262 Z" fill="${P.gold}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <ellipse cx="212" cy="296" rx="104" ry="64" fill="${P.gold}" stroke="${P.ink}" stroke-width="8"/>
  <path d="M170 292 Q214 262 258 292 Q214 326 170 292 Z" fill="#E09A2B" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/>
  <circle cx="292" cy="206" r="52" fill="${P.gold}" stroke="${P.ink}" stroke-width="8"/>
  <path d="M334 198 L392 212 L336 232 Z" fill="${P.orange}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <circle cx="304" cy="192" r="8" fill="${P.ink}"/>
  <path d="M70 372 Q110 356 150 372 Q190 388 230 372 Q270 356 310 372 Q350 388 392 372" fill="none" stroke="#7FB8DA" stroke-width="7" stroke-linecap="round"/>
  <circle cx="474" cy="150" r="26" fill="${P.cream}" stroke="${P.ink}" stroke-width="7"/><circle cx="474" cy="234" r="26" fill="${P.cream}" stroke="${P.ink}" stroke-width="7"/>
  <path d="M440 310 H508 M440 336 H508 M440 362 H508" stroke="${P.ink}" stroke-width="6" stroke-linecap="round"/>
  <path d="M120 426 L90 496 M440 426 L470 496" stroke="${P.ink}" stroke-width="10" stroke-linecap="round"/></svg>`;
}
const floor = (y) => ({ svg: `<svg viewBox="0 0 1080 26" width="1080" height="26"><rect width="1080" height="8" rx="4" fill="${P.ink}"/></svg>`, x: 540, y });
const viewer = (x, hair, top, o) => Object.assign({ type: 'person', x, y: 1240, size: 0.56, hairStyle: hair, top, pose: 'stand', expression: 'smile' }, o || {});

REEL.define({
  theme: { accent: ACC, yellow: P.gold, bg: P.paper, ink: P.ink },
  captions: { style: 'ghost', y: 0.735, size: 72, maxWords: 3, color: P.ink, futureOpacity: 0.42, kwColor: ACC, kwText: '#fff' },
  anchor: { kicker: 'Sweden, explained', title: 'Sweden *stops*', em: ACC, color: '#fff', kickerBg: P.gold, until: '@stops' },
  bannerStyle: { y: 290, size: 44, bg: P.gold },
  fx: { vignette: 0 }, bg: BG, tail: 0.7,
  beats: [
    { id: 'hook',
      camera: [{ at: '@stops', dur: 0.08, zoom: 1.02, y: 962, ease: 'outCubic' }],
      shake: [{ at: '@stops', amp: 6, dur: 0.3 }],
      items: [
        floor(1240),
        { svg: FLAG, x: 230, y: 560, rot: -4, loop: { bob: 4, period: 1.2 } },
        { svg: tvDuckSVG(0.92), anchor: 'bottom', x: 400, y: 1240, loop: { bob: 3, period: 0.9 } },
        { type: 'sticker', text: '*Kalle Anka*', bg: '#fff', textColor: P.ink, em: ACC, size: 66, x: 420, y: 716, rot: -3, in: 'none' },
        { svg: clockSVG(3, 0, 0.6), x: 850, y: 580, loop: { pulse: 0.03, period: 1.0 } },
        tagItem('Christmas Eve', { x: 590, y: 480, rot: 2, in: 'none' }, ACC, '#fff'),
        { type: 'text', text: '15:00', size: 76, weight: 900, textColor: '#fff', bg: P.ink, pad: 16, radius: 18, x: 860, y: 800, rot: 3, in: { at: '@three', fx: 'pop' } },
        { type: 'stamp', text: 'Stop', color: ACC, size: 88, x: 830, y: 1000, rot: -6, at: '@stops' },
      ] },

    { id: 'watch', start: '@Millions', transition: 'whip-left', banner: 'EVERY 24 DECEMBER',
      camera: [{ at: '@1958', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1240),
        { svg: tvSVG(0.95, true), anchor: 'bottom', x: 690, y: 1240 },
        viewer(120, 'long', P.kgreen, { in: { at: 0.05, fx: 'pop' } }),
        viewer(250, 'short', P.navy, { in: { at: '@sit', fx: 'pop' } }),
        viewer(380, 'bun', ACC, { in: { at: '@down', fx: 'pop' }, flip: false }),
        tagItem('Millions watching', { x: 300, y: 520, rot: -3, at: '@watch' }),
        tagItem('The same cartoon special', { x: 400, y: 680, rot: 2, at: '@same' }, P.ink, '#fff'),
        { type: 'calendar', top: 'FROM', big: '1958', x: 850, y: 540, rot: 4, in: { at: '@1958', fx: 'pop' } },
      ] },

    { id: 'name', start: '@Swedes', transition: 'cut', banner: 'THE SHOW',
      items: [
        floor(1240),
        { svg: tvSVG(0.8, true), anchor: 'bottom', x: 300, y: 1240, loop: { bob: 3 } },
        tagItem('In Sweden it is called…', { x: 440, y: 480, rot: -2, at: 0.15 }),
        { type: 'sticker', text: '*Kalle Anka*', bg: '#fff', textColor: P.ink, em: ACC, size: 92, x: 600, y: 640, rot: -3, at: '@Kalle' },
        tagItem('= Donald Duck', { x: 720, y: 800, rot: 3, at: '@Donald' }, ACC, '#fff'),
        credit('Full title: “Kalle Anka och hans vänner önskar God Jul”', { at: '@Anka', y: 1285 }),
      ] },

    { id: 'since', start: '@It first', transition: 'whip-left', banner: 'SINCE 1960',
      camera: [{ at: '@one TV', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1240),
        { svg: tvSVG(0.8, true), anchor: 'bottom', x: 300, y: 1240 },
        tagItem('First aired in Sweden', { x: 330, y: 480, rot: -3, at: 0.15 }),
        { type: 'calendar', top: 'YEAR', big: '1960', x: 760, y: 620, rot: 4, in: { at: '@1960', fx: 'pop' },
          pages: [{ at: '@has', big: '1980' }, { at: '@every Christmas', big: '2000' }, { at: '@since', big: '2026' }] },
        { type: 'text', text: '1', size: 230, weight: 900, textColor: ACC, x: 700, y: 990, in: { at: '@one TV', fx: 'stamp' }, out: { at: '@It has', fx: 'fade', dur: 0.2 } },
        tagItem('TV channel', { x: 820, y: 1090, rot: -2, at: '@TV', out: '@It has' }, P.ink, '#fff'),
        tagItem('Back then', { x: 700, y: 840, rot: 2, at: '@Back', out: '@It has' }),
        tagItem('Every Christmas Eve', { x: 760, y: 850, rot: -2, at: '@every Christmas' }, ACC, '#fff'),
        { type: 'stamp', text: 'Every year', color: GRN, size: 72, x: 700, y: 1080, rot: -5, at: '@since' },
      ] },

    { id: 'plan', start: '@Families', transition: 'cut', banner: 'THE DAY IS BUILT AROUND IT',
      camera: [{ at: '@around', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        { svg: clockSVG(3, 0, 0.8), x: 540, y: 800, loop: { pulse: 0.02, period: 1.0 } },
        { type: 'text', text: '15:00', size: 64, weight: 900, textColor: '#fff', bg: ACC, pad: 14, radius: 16, x: 540, y: 1040, in: { at: 0.1, fx: 'pop' } },
        { svg: PLATE, x: 200, y: 620, rot: -6, in: { at: '@lunch', fx: 'pop' } },
        tagItem('Lunch: before', { x: 210, y: 760, rot: -3, at: '@lunch' }),
        { svg: GIFT, x: 880, y: 620, rot: 6, in: { at: '@presents', fx: 'pop' } },
        tagItem('Presents: after', { x: 850, y: 770, rot: 3, at: '@presents' }),
        { svg: HAT, x: 250, y: 1060, rot: -8, in: { at: "@Santa's", fx: 'pop' } },
        tagItem('Santa: after', { x: 280, y: 1200, rot: -2, at: '@visit' }, ACC, '#fff'),
        credit('A common order of the day; every family has its own', { at: '@around', y: 1285 }),
      ] },

    { id: 'calls', start: '@During', transition: 'whip-left', banner: 'DURING THE SHOW',
      camera: [{ at: '@quarter', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }],
      items: [
        floor(1240),
        { svg: tvSVG(0.62, true), anchor: 'bottom', x: 230, y: 1240 },
        { type: 'tile', icon: 'phone', text: '112', color: P.navy, size: 230, x: 330, y: 600, in: { at: '@emergency', fx: 'pop' } },
        tagItem('Emergency calls', { x: 330, y: 790, rot: -2, at: '@calls' }, P.ink, '#fff'),
        { type: 'tile', icon: 'trenddown', text: 'Drop', color: ACC, size: 220, x: 740, y: 600, in: { at: '@drop', fx: 'pop' } },
        tagItem('One year', { x: 700, y: 860, rot: -3, at: '@One year' }),
        { type: 'stamp', text: '−26%', color: ACC, size: 120, x: 640, y: 1020, rot: -6, at: '@quarter' },
        credit('112 calls, 3–4 pm on Christmas Eve 2013. Source: SOS Alarm via SVT', { at: '@One year', y: 1285 }),
      ] },

    { id: 'record', start: '@In 2020', transition: 'cut', banner: 'THE RECORD',
      camera: [{ at: '@million people', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        { type: 'calendar', top: 'YEAR', big: '2020', x: 240, y: 560, rot: -4, in: { at: 0.1, fx: 'pop' } },
        { type: 'counter', from: 0, to: 4.5, decimals: 1, dur: 1.0, format: '{n} MILLION', x: 680, y: 560, size: 72, color: '#fff', bg: ACC, at: '@more than' },
        tagItem('Viewers', { x: 700, y: 690, rot: 2, at: '@watched' }),
        { svg: PEOPLE, x: 520, y: 930, in: { at: '@In a country', fx: 'rise' } },
        tagItem('A country of about 10 million', { x: 520, y: 1090, rot: -1, at: '@ten' }, P.ink, '#fff'),
        credit('Record year: over 4.5 million viewers. Source: SVT, The Local', { at: '@watched', y: 1285 }),
      ] },

    { id: 'now', start: '@This year', transition: 'whip-left', banner: 'THIS YEAR',
      camera: [{ at: '@past three', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }],
      items: [
        floor(1240),
        { svg: clockSVG(3, 5, 1.0), x: 380, y: 860, loop: { pulse: 0.02, period: 1.0 } },
        { type: 'calendar', top: 'DEC', big: '24', x: 800, y: 560, rot: 4, in: { at: 0.1, fx: 'pop' } },
        { type: 'text', text: '15:05', size: 104, weight: 900, textColor: '#fff', bg: ACC, pad: 18, radius: 20, x: 730, y: 900, rot: -3, in: { at: '@five', fx: 'stamp' } },
        credit('24 December 2026, SVT1', { at: '@starts', y: 1285 }),
      ] },

    { id: 'q', start: '@So,', transition: 'cut', banner: 'YOUR TURN',
      items: [
        floor(1240),
        { svg: tvSVG(0.9, true), anchor: 'bottom', x: 540, y: 1240, loop: { bob: 3 } },
        { type: 'sticker', text: 'Your family *tradition*?', bg: '#fff', textColor: P.ink, em: ACC, size: 62, x: 540, y: 520, rot: -3, in: { at: 0.1, fx: 'pop' } },
        tagItem('Tell me below', { x: 540, y: 660, rot: 2, at: '@watch every' }, ACC, '#fff'),
      ] },

    signoffBeat(),
  ],
});
