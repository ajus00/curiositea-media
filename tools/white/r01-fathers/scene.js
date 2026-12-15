/* Reel 1: Battle of the Fathers (Washington vs Ezhuthachan). White look. */
const ACC = P.kgreen;
const WH = `<svg viewBox="0 0 620 380" width="620" height="380" overflow="visible">
  <rect x="20" y="150" width="580" height="200" fill="#fff" stroke="${P.ink}" stroke-width="7"/>
  <path d="M190 150 L310 60 L430 150 Z" fill="#fff" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <rect x="210" y="150" width="200" height="200" fill="#F4F1EA" stroke="${P.ink}" stroke-width="7"/>
  ${[232, 276, 320, 364].map(x => `<rect x="${x}" y="160" width="22" height="182" rx="6" fill="#fff" stroke="${P.ink}" stroke-width="5"/>`).join('')}
  ${[50, 110, 450, 510].map(x => `<rect x="${x}" y="190" width="40" height="56" rx="6" fill="#BFD9F2" stroke="${P.ink}" stroke-width="5"/><rect x="${x}" y="272" width="40" height="56" rx="6" fill="#BFD9F2" stroke="${P.ink}" stroke-width="5"/>`).join('')}
  <path d="M310 60 V10" stroke="${P.ink}" stroke-width="6"/><path d="M310 12 H366 V44 H310 Z" fill="${P.red}" stroke="${P.ink}" stroke-width="5"/>
  <rect x="0" y="346" width="620" height="22" rx="8" fill="#9BCB8E" stroke="${P.ink}" stroke-width="6"/></svg>`;
const RICE = `<svg viewBox="0 0 560 330" width="560" height="330" overflow="visible">
  <ellipse cx="280" cy="250" rx="270" ry="66" fill="rgba(22,23,27,.12)"/>
  <ellipse cx="280" cy="200" rx="270" ry="110" fill="#D9A441" stroke="${P.ink}" stroke-width="7"/>
  <ellipse cx="280" cy="190" rx="236" ry="90" fill="#FFFDF6" stroke="${P.ink}" stroke-width="5"/>
  ${(() => { const r = REEL.rng(4); let s = ''; for (let i = 0; i < 90; i++) { const a = r() * 6.283, d = Math.sqrt(r()); s += `<ellipse cx="${(280 + Math.cos(a) * d * 220).toFixed(0)}" cy="${(190 + Math.sin(a) * d * 78).toFixed(0)}" rx="7" ry="3" fill="#EDE6D2" transform="rotate(${(r() * 180).toFixed(0)} ${(280 + Math.cos(a) * d * 220).toFixed(0)} ${(190 + Math.sin(a) * d * 78).toFixed(0)})"/>`; } return s; })()}
  <g class="ltr"><text x="280" y="236" text-anchor="middle" font-family="FreeSans" font-weight="700" font-size="150" fill="#C9B98F">അ</text></g>
  <g class="hand"><path d="M0 0 Q14 -70 40 -150 Q60 -176 84 -150 Q80 -70 64 6 Z" fill="#8A5A3B" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/><path d="M40 -150 Q60 -176 84 -150 L80 -118 Q60 -132 44 -118 Z" fill="${P.cream}" stroke="${P.ink}" stroke-width="5"/></g></svg>`;
const HIPPO = `<svg viewBox="0 0 420 300" width="420" height="300" overflow="visible">
  <ellipse cx="210" cy="280" rx="170" ry="16" fill="rgba(22,23,27,.12)"/>
  <rect x="60" y="60" width="300" height="180" rx="90" fill="#9C8FB5" stroke="${P.ink}" stroke-width="7"/>
  <rect x="96" y="210" width="54" height="64" rx="18" fill="#9C8FB5" stroke="${P.ink}" stroke-width="7"/><rect x="270" y="210" width="54" height="64" rx="18" fill="#9C8FB5" stroke="${P.ink}" stroke-width="7"/>
  <rect x="10" y="110" width="190" height="130" rx="60" fill="#B1A5C8" stroke="${P.ink}" stroke-width="7"/>
  <circle cx="60" cy="150" r="8" fill="${P.ink}"/><circle cx="110" cy="150" r="8" fill="${P.ink}"/>
  <circle cx="92" cy="92" r="20" fill="#9C8FB5" stroke="${P.ink}" stroke-width="6"/><circle cx="160" cy="88" r="20" fill="#9C8FB5" stroke="${P.ink}" stroke-width="6"/>
  <circle cx="120" cy="104" r="10" fill="#fff" stroke="${P.ink}" stroke-width="4"/><circle cx="122" cy="104" r="4" fill="${P.ink}"/>
  <path d="M40 204 H170" stroke="${P.ink}" stroke-width="6" stroke-linecap="round"/>
  <rect x="62" y="204" width="20" height="26" rx="5" fill="#fff" stroke="${P.ink}" stroke-width="4"/><rect x="128" y="204" width="20" height="26" rx="5" fill="#fff" stroke="${P.ink}" stroke-width="4"/></svg>`;
const WOOD = `<svg viewBox="0 0 240 150" width="240" height="150"><rect x="8" y="30" width="224" height="90" rx="14" fill="#C68B4E" stroke="${P.ink}" stroke-width="7"/><path d="M30 60 Q110 40 210 62 M30 92 Q120 74 210 96" stroke="#8C5A2B" stroke-width="5" fill="none"/><path class="draw" d="M20 20 L220 132 M220 20 L20 132" stroke="${P.red}" stroke-width="16" stroke-linecap="round" fill="none"/></svg>`;
const VS = `<div style="width:130px;height:130px;border-radius:50%;background:${P.ink};color:#fff;display:grid;place-items:center;font:900 58px 'Inter Display';box-shadow:0 8px 0 rgba(22,23,27,.25)">VS</div>`;
const BELT = `<svg viewBox="0 0 360 150" width="360" height="150"><rect x="6" y="46" width="348" height="58" rx="14" fill="${P.red}" stroke="${P.ink}" stroke-width="7"/><circle cx="180" cy="75" r="64" fill="${P.gold}" stroke="${P.ink}" stroke-width="7"/><text x="180" y="96" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="60" fill="${P.ink}">#1</text></svg>`;
const sb = (a, b) => `<div class="sb"><div style="background:${P.navy}"><span class="nm">Washington</span><span class="sc">${a}</span></div><div style="background:${P.kgreen}"><span class="sc">${b}</span><span class="nm">Ezhuthachan</span></div></div>`;
const SBY = 410;
const wItem = (o) => Object.assign({ svg: washingtonSVG({ mouth: (o && o.mouth) || 'smile' }), anchor: 'bottom' }, o);
const eItem = (o) => Object.assign({ svg: ezhuSVG(o && o.opt), anchor: 'bottom' }, o);
const floor = (y, col) => ({ svg: `<svg viewBox="0 0 1080 26" width="1080" height="26"><rect width="1080" height="8" rx="4" fill="${col || P.ink}"/></svg>`, x: 540, y: y });

REEL.define({
  theme: { accent: ACC, yellow: P.gold, bg: P.paper, ink: P.ink },
  captions: { style: 'ghost', y: 0.735, size: 72, maxWords: 3, color: P.ink, futureOpacity: 0.3, kwColor: ACC, kwText: '#fff' },
  anchor: { kicker: 'Washington vs Ezhuthachan', title: 'Two *fathers*', em: P.red, color: '#fff', kickerBg: P.gold, until: '@Round one' },
  bannerStyle: { y: 290, size: 44, bg: P.gold },
  fx: { vignette: 0 },
  bg: BG, tail: 0.7,
  overlay: [
    { html: sb(0, 0), x: 540, y: SBY, at: '@Round one', out: '@One all', in: 'drop' },
    { html: sb(1, 1), x: 540, y: SBY, at: '@One all', out: '@Point, Kerala', in: 'pop', sfx: 'ding' },
    { html: sb(1, 2), x: 540, y: SBY, at: '@Point, Kerala', out: '@Point, Washington', in: 'pop', sfx: 'ding' },
    { html: sb(2, 2), x: 540, y: SBY, at: '@Point, Washington', out: '@Final score', in: 'pop', sfx: 'ding' },
  ],
  beats: [
    { id: 'hook',
      camera: [{ at: '@fighting', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }, { at: '@First', dur: 0.4, zoom: 1.0, y: 960 }, { at: '@Ezhuthachan', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }],
      items: [
        floor(1238),
        wItem({ x: 290, y: 1240, scale: 0.8, loop: { bob: 5, period: 2.2 }, move: [{ at: 0, dur: 0.5, scale: 0.86, ease: 'outBack' }, { at: '@fighting', dur: 0.25, x: 330, rot: 4, ease: 'outBack' }, { at: '@First', dur: 0.3, x: 290, rot: 0 }] }),
        eItem({ x: 790, y: 1240, scale: 0.8, loop: { bob: 5, period: 2.6 }, move: [{ at: 0.1, dur: 0.5, scale: 0.86, ease: 'outBack' }, { at: '@fighting', dur: 0.25, x: 750, rot: -4, ease: 'outBack' }, { at: '@First', dur: 0.3, x: 790, rot: 0 }] }),
        { html: VS, x: 540, y: 1040, in: { at: 0.12, fx: 'stamp', dur: 0.3 }, loop: { pulse: 0.05, period: 1.0 } },
        comment('mia.r', 'Washington', 0, { x: 215, y: 596, scale: 0.85, rot: -1 }),
        comment('anu.k', 'Ezhuthachan', 5, { x: 850, y: 500, scale: 0.85, rot: 1 }),
        comment('sam', 'Washington', 2, { x: 215, y: 788, scale: 0.85, rot: 1, at: '@fighting' }),
        comment('devi', 'Ezhuthachan', 6, { x: 850, y: 692, scale: 0.85, rot: -1, at: '@comment' }),
        comment('jake_07', 'Absolute Washington', 3, { x: 300, y: 500, scale: 0.85, rot: 1, at: '@typed' }),
        comment('lena', 'Washington!!', 7, { x: 230, y: 692, scale: 0.85, rot: -1, at: '@Washington' }),
        comment('rahul', 'Absolute Ezhuthachan', 1, { x: 765, y: 596, scale: 0.85, rot: -1, at: '@replied' }),
        comment('vishnu', 'Ezhuthachan!!', 4, { x: 840, y: 788, scale: 0.85, rot: 1, at: '@Ezhuthachan' }),
      ] },

    { id: 'r1', start: '@Round one', transition: 'whip-left', banner: 'ROUND 1 · THE NAME',
      camera: [{ at: '@writing', dur: 0.08, zoom: 1.03, x: 540, y: 955, ease: 'outCubic' }, { at: '@One all', dur: 0.3, zoom: 1.0, x: 540, y: 960 }],
      items: [
        floor(1238),
        wItem({ x: 290, y: 1240, scale: 0.9, move: [{ at: '@Washington', dur: 0.3, scale: 1.0, ease: 'outBack' }, { at: '@Ezhuthachan', dur: 0.3, scale: 0.9 }] }),
        eItem({ x: 790, y: 1240, scale: 0.9, move: [{ at: '@Ezhuthachan', dur: 0.3, scale: 1.0, ease: 'outBack' }, { at: '@One all', dur: 0.3, scale: 0.9 }] }),
        { html: VS, x: 540, y: 1010, scale: 0.8, loop: { pulse: 0.05, period: 1.0 } },
        tagItem('Father of his country', { x: 300, y: 600, rot: -2, at: '@country' }, P.navy, '#fff'),
        tagItem('Father of Malayalam', { x: 750, y: 560, rot: 2, at: '@Malayalam' }, P.kgreen, '#fff'),
        tagItem('ezhuthu = writing', { x: 750, y: 660, rot: -2, at: '@means' }),
        tagItem('achan = father', { x: 770, y: 750, rot: 2, at: '@writing' }),
        { type: 'stamp', text: 'Dad ✓', color: P.navy, x: 290, y: 770, rot: -6, size: 60, at: '@One all' },
        { type: 'stamp', text: 'Dad ✓', color: P.kgreen, x: 790, y: 860, rot: 5, size: 60, at: '@One all+0.25' },
      ] },

    { id: 'r2a', start: '@Round two', transition: 'whip-left', banner: 'ROUND 2 · HOME',
      camera: [{ at: '@never', dur: 0.08, zoom: 1.03, y: 950, ease: 'outCubic' }],
      items: [
        { svg: WH, x: 540, y: 880, scale: 1.25, in: { at: 0.15, fx: 'rise' } },
        tagItem('Washington, D.C.', { x: 540, y: 560, rot: -2, at: 0.5 }, P.navy, '#fff'),
        wItem({ x: 190, y: 1260, scale: 0.62, at: '@Washington', loop: { bob: 4 } }),
        { type: 'stamp', text: 'Never lived here', color: P.red, x: 560, y: 900, rot: -8, size: 54, at: '@never' },
        credit('First resident: John Adams, 1800', { x: 620, y: 1200, at: '@never' }),
      ] },

    { id: 'r2b', start: "@Ezhuthachan's birthplace", transition: 'cut', banner: 'ROUND 2 · HOME',
      camera: [{ at: '@first letter', dur: 0.08, zoom: 1.04, y: 950, ease: 'outCubic' }, { at: '@Point, Kerala', dur: 0.3, zoom: 1.0, y: 960 }],
      items: [
        { id: 'rice', svg: RICE, x: 540, y: 900, scale: 1.3 },
        tagItem('Tirur, Kerala', { x: 540, y: 560, rot: 2, at: 0.25 }, P.kgreen, '#fff'),
        eItem({ x: 170, y: 1262, scale: 0.55, loop: { bob: 4 } }),
        tagItem('Their first letter', { x: 680, y: 1170, rot: -3, at: '@first letter' }),
        credit('Vidyarambham ceremony, Vijayadashami', { x: 640, y: 1250, at: '@year' }),
      ],
      draw: (t, api) => {
        const el = api.el('rice'); if (!el) return;
        const p = api.p(t, '@write', 1.9, 'inOutSine');
        const hand = el.querySelector('.hand'), ltr = el.querySelector('.ltr');
        const a = p * Math.PI * 2.2;
        hand.setAttribute('transform', `translate(${(280 + Math.cos(a) * 60 * (1 - p * 0.3)).toFixed(1)} ${(196 + Math.sin(a) * 34).toFixed(1)})`);
        ltr.setAttribute('opacity', p.toFixed(2));
        ltr.querySelector('text').setAttribute('fill', p > 0.5 ? '#8A6A2E' : '#C9B98F');
      } },

    { id: 'r3', start: '@Round three', transition: 'whip-left', banner: 'ROUND 3 · THE SMILE',
      camera: [{ at: '@one real', dur: 0.08, zoom: 1.04, x: 540, y: 950, ease: 'outCubic' }, { at: '@His false', dur: 0.4, zoom: 1.0, x: 540, y: 960 }, { at: '@Hippo', dur: 0.08, zoom: 1.03, x: 540, y: 960, ease: 'outCubic' }, { at: '@Point, Washington', dur: 0.3, zoom: 1.0, x: 540, y: 960 }],
      items: [
        floor(1238),
        wItem({ mouth: 'tooth', x: 330, y: 1240, scale: 1.25, loop: { bob: 4 }, move: [{ at: '@smile', dur: 0.3, scale: 1.35, ease: 'outBack' }, { at: '@Washington', dur: 0.3, scale: 1.25 }] }),
        tagItem('The oath, 1789', { x: 760, y: 570, rot: -2, at: '@oath' }, P.navy, '#fff'),
        { type: 'card', kicker: 'Real teeth left', value: '*1* tooth', size: 84, x: 740, y: 730, rot: 3, at: '@one real' },
        { svg: WOOD, x: 780, y: 920, rot: -4, in: { at: '@Not wood', fx: 'pop' } },
        { svg: HIPPO, x: 760, y: 1090, scale: 0.8, in: { at: '@Hippo', fx: 'drop' }, loop: { bob: 5, period: 1.8 } },
        tagItem('Hippo ivory', { x: 560, y: 1200, rot: -2, at: '@ivory' }, P.gold),
      ] },

    { id: 'r4', start: '@Round four', transition: 'whip-left', banner: 'ROUND 4 · STORYTELLER',
      camera: [{ at: '@A parrot', dur: 0.08, zoom: 1.04, x: 540, y: 950, ease: 'outCubic' }],
      items: [
        floor(1238),
        eItem({ x: 250, y: 1240, scale: 0.8, move: [{ at: '@Ezhuthachan', dur: 0.3, scale: 0.88, ease: 'outBack' }] }),
        { type: 'tile', icon: 'scroll', text: 'Epics', color: P.kgreen, size: 200, x: 720, y: 880, out: { at: '@A parrot', fx: 'fade', dur: 0.15 }, loop: { bob: 6 } },
        tagItem('Kilippattu = “parrot song”', { x: 540, y: 570, rot: -1, at: '@narrate' }),
        { svg: `<svg viewBox="0 0 300 30" width="300" height="30"><rect x="0" y="6" width="300" height="16" rx="8" fill="#8A5A3B" stroke="${P.ink}" stroke-width="5"/></svg>`, x: 740, y: 1196, at: '@A parrot', in: 'fade', sfx: false },
        { id: 'parrot', svg: parrotSVG({ s: 1.3 }), anchor: 'bottom', x: 740, y: 1200, in: { at: '@A parrot', fx: 'drop' }, loop: { sway: 3, period: 1.4 } },
        credit('A parrot narrates his Ramayana', { x: 540, y: 660, at: '@own' }),
      ] },

    { id: 'later', start: '@And nearly', transition: 'zoom-in', banner: '≈500 YEARS LATER',
      camera: [{ at: "@You're", dur: 0.08, zoom: 1.03, x: 540, y: 965, ease: 'outCubic' }],
      items: [
        { type: 'calendar', top: 'CENTURY', big: '16th', x: 400, y: 800, rot: -4, pages: [{ at: '@later', top: 'YEAR', big: '2026' }], out: { at: '@everyone', fx: 'fade', dur: 0.2 } },
        comment('anu.k', 'Ezhuthachan', 5, { x: 250, y: 580, scale: 0.85, rot: -1, at: '@everyone' }),
        comment('rahul', 'Absolute Ezhuthachan', 1, { x: 520, y: 676, scale: 0.85, rot: 1, at: '@repeating' }),
        comment('sara', 'Ezhuthachan', 0, { x: 250, y: 772, scale: 0.85, rot: 1, at: '@his name' }),
        comment('tom', "That's so Ezhuthachan", 3, { x: 500, y: 868, scale: 0.85, rot: -1, at: '@name+0.3' }),
        comment('meera', 'Ezhuthachan!!', 6, { x: 260, y: 964, scale: 0.85, rot: 1, at: '@comments' }),
        { svg: `<svg viewBox="0 0 260 30" width="260" height="30"><rect x="0" y="6" width="260" height="16" rx="8" fill="#8A5A3B" stroke="${P.ink}" stroke-width="5"/></svg>`, x: 790, y: 1236 },
        { svg: parrotSVG({ s: 1.0 }), anchor: 'bottom', x: 790, y: 1240, loop: { sway: 4, period: 1.2 } },
        { type: 'sticker', text: 'You = *parrot*', bg: P.gold, textColor: P.ink, em: P.kgreen, size: 72, x: 370, y: 1130, rot: -4, at: "@You're" },
      ] },

    { id: 'final', start: '@Final score', transition: 'flash', banner: 'FINAL SCORE',
      camera: [{ at: '@Winner', dur: 0.08, zoom: 1.03, y: 955, ease: 'outCubic' }, { at: '@the parrot', dur: 0.3, zoom: 1.0, y: 960 }],
      items: [
        { html: `<div style="transform:scale(1.25)">${sb(2, 2)}</div>`, x: 540, y: 460, in: { at: 0.05, fx: 'fade' }, sfx: 'ding' },
        floor(1118),
        wItem({ x: 190, y: 1120, scale: 0.5, loop: { bob: 4 } }),
        eItem({ x: 800, y: 1120, scale: 0.5, loop: { bob: 4, period: 2.5 } }),
        { type: 'text', text: '2 – 2', size: 150, weight: 900, textColor: P.ink, x: 500, y: 800, in: { at: '@two all', fx: 'stamp' }, out: { at: '@Winner', fx: 'fade', dur: 0.15 } },
        { svg: parrotSVG({ s: 1.35 }), anchor: 'bottom', x: 500, y: 1100, in: { at: '@Winner', fx: 'pop' }, loop: { bob: 8, period: 1.2 } },
        { svg: BELT, x: 500, y: 960, scale: 0.9, in: { at: '@the parrot', fx: 'stamp' } },
        { html: `<div class="pillbtn" style="background:${P.navy};font-size:32px;padding:12px 26px">Team Washington</div>`, x: 230, y: 1210, rot: -2, in: { at: '@Pick+0.1', fx: 'pop' }, loop: { pulse: 0.04, period: 0.9 } },
        { html: `<div class="pillbtn" style="background:${P.kgreen};font-size:32px;padding:12px 26px">Team Ezhuthachan</div>`, x: 650, y: 1210, rot: 2, in: { at: '@father', fx: 'pop' }, loop: { pulse: 0.04, period: 0.9 } },
      ] },

    signoffBeat(),
  ],
});
