/* Curiositea white-look library (Dec 2026). Concatenated in front of each reel's scene. */
const P = { paper: '#FAF8F3', paper2: '#F1ECE2', ink: '#16171B', grey: '#8A8F98', soft: '#E9E3D7',
  navy: '#1F3A68', red: '#D7263D', green: '#1E9E5A', kgreen: '#0F7B4F', gold: '#F2B544', teal: '#1FA6A0',
  blue: '#2F6FDE', orange: '#FF7A1A', brown: '#5B3A29', cream: '#F7EBD8', pink: '#F48FB1', purple: '#7B4FC9' };

(function injectStyle() {
  const css = `
  #capbox.stroke .w { -webkit-text-stroke: var(--capstroke) ${P.paper}; paint-order: stroke fill; text-shadow: 0 4px 0 rgba(22,23,27,.10); }
  #capbox .w.kwbox { -webkit-text-stroke: 0 transparent !important; text-shadow: none !important; border-radius: .18em; box-shadow: 0 5px 0 rgba(22,23,27,.9); }
  #anchor .title { word-spacing: .14em; -webkit-text-stroke: 10px ${P.ink}; text-shadow: 0 8px 0 rgba(22,23,27,.85); }
  #banner { box-shadow: 0 7px 0 ${P.ink}; border-width: 5px; border-color: ${P.ink}; }
  .c-card { box-shadow: 0 10px 0 ${P.ink}; border: 5px solid ${P.ink}; }
  .c-label { box-shadow: 0 6px 0 rgba(22,23,27,.25); }
  .c-cal { box-shadow: 0 10px 0 ${P.ink}; }
  .cmt { display:flex; align-items:center; gap:18px; background:#fff; border:4px solid ${P.ink}; border-radius:30px;
         padding:14px 26px 14px 14px; box-shadow:0 7px 0 ${P.ink}; font-family:'Inter'; white-space:nowrap; }
  .cmt .av { width:64px; height:64px; border-radius:50%; display:grid; place-items:center; color:#fff; font-weight:900; font-size:30px; flex:none; }
  .cmt .u { font-size:26px; font-weight:700; color:${P.grey}; line-height:1.1; }
  .cmt .t { font-size:40px; font-weight:900; color:${P.ink}; line-height:1.1; }
  .cmt .hrt { margin-left:10px; color:${P.red}; font-size:34px; }
  .sb { display:flex; align-items:stretch; border:5px solid ${P.ink}; border-radius:24px; overflow:hidden; box-shadow:0 8px 0 ${P.ink}; font-family:'Inter Display'; }
  .sb > div { display:flex; align-items:center; gap:16px; padding:10px 22px; color:#fff; font-weight:900; }
  .sb .nm { font-size:28px; letter-spacing:.04em; text-transform:uppercase; }
  .sb .sc { font-size:64px; line-height:1; min-width:40px; text-align:center; }
  .pillbtn { display:inline-block; padding:16px 34px; border-radius:999px; border:5px solid ${P.ink}; box-shadow:0 8px 0 ${P.ink};
             font-family:'Inter Display'; font-weight:900; font-size:46px; color:#fff; text-transform:uppercase; white-space:nowrap; }
  .tag { display:inline-block; padding:10px 22px; border-radius:16px; border:4px solid ${P.ink}; background:#fff; box-shadow:0 6px 0 ${P.ink};
         font-family:'Inter Display'; font-weight:900; font-size:38px; color:${P.ink}; white-space:nowrap; }
  .c-stamp { background: rgba(250,248,243,.9) !important; }
  .credit { font-family:'Inter'; font-weight:700; font-size:26px; color:#5A5E66; white-space:nowrap; letter-spacing:.01em; background:#FAF8F3; padding:3px 12px; border-radius:8px; }
  `;
  const s = document.createElement('style'); s.textContent = css; document.head.appendChild(s);
})();

const BG = { type: 'dots', color: P.paper, dot: 'rgba(22,23,27,.055)', size: 44 };
const BG2 = (c) => ({ type: 'dots', color: c, dot: 'rgba(22,23,27,.06)', size: 44 });

/* ---------- reusable art ---------- */
function blob(cx, cy, rx, ry, col) { return `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${col}"/>`; }
function shadowEl(w) { return `<svg viewBox="0 0 ${w} 40" width="${w}" height="40"><ellipse cx="${w / 2}" cy="20" rx="${w / 2 - 4}" ry="16" fill="rgba(22,23,27,.12)"/></svg>`; }

function washingtonSVG(o) {
  o = o || {}; const mouth = o.mouth || 'smile';
  const M = {
    smile: `<path d="M172 262 Q200 286 228 262" stroke="${P.ink}" stroke-width="7" fill="none" stroke-linecap="round"/>`,
    tooth: `<path d="M160 254 Q200 310 240 254 Z" fill="#5A1F1F" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/><rect x="204" y="256" width="16" height="18" rx="3" fill="#fff" stroke="${P.ink}" stroke-width="3"/>`,
    grin: `<path d="M160 254 Q200 306 240 254 Z" fill="#fff" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/><path d="M168 262 H232" stroke="#ddd" stroke-width="3"/>`,
    o: `<ellipse cx="200" cy="270" rx="14" ry="18" fill="#5A1F1F" stroke="${P.ink}" stroke-width="5"/>`,
  }[mouth];
  return `<svg viewBox="0 0 400 470" width="${400 * (o.s || 1)}" height="${470 * (o.s || 1)}" overflow="visible">
  <path d="M40 470 Q44 360 130 336 L270 336 Q356 360 360 470 Z" fill="${P.navy}" stroke="${P.ink}" stroke-width="7"/>
  <path d="M150 336 L200 420 L250 336 Z" fill="#fff" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/>
  <path d="M176 340 Q200 372 224 340 Q214 396 200 404 Q186 396 176 340 Z" fill="#F4F1EA" stroke="${P.ink}" stroke-width="5"/>
  <circle cx="120" cy="410" r="9" fill="${P.gold}" stroke="${P.ink}" stroke-width="3"/><circle cx="280" cy="410" r="9" fill="${P.gold}" stroke="${P.ink}" stroke-width="3"/>
  <circle cx="126" cy="448" r="9" fill="${P.gold}" stroke="${P.ink}" stroke-width="3"/><circle cx="274" cy="448" r="9" fill="${P.gold}" stroke="${P.ink}" stroke-width="3"/>
  <rect x="170" y="290" width="60" height="56" fill="#F2C9A5" stroke="${P.ink}" stroke-width="6"/>
  <path d="M110 120 Q100 40 200 34 Q300 40 290 120 L290 190 Q300 260 250 284 Q200 304 150 284 Q100 260 110 190 Z" fill="#F2C9A5" stroke="${P.ink}" stroke-width="7"/>
  <path d="M100 150 Q86 40 200 30 Q314 40 300 150 Q290 96 200 88 Q110 96 100 150 Z" fill="#F4F4F2" stroke="${P.ink}" stroke-width="7"/>
  <g fill="#F4F4F2" stroke="${P.ink}" stroke-width="6"><ellipse cx="96" cy="176" rx="30" ry="22"/><ellipse cx="96" cy="216" rx="28" ry="20"/>
  <ellipse cx="304" cy="176" rx="30" ry="22"/><ellipse cx="304" cy="216" rx="28" ry="20"/></g>
  <path d="M300 120 Q350 150 330 230" stroke="${P.ink}" stroke-width="7" fill="none"/><path d="M322 214 l26 18 l-30 8 z" fill="${P.ink}"/>
  <path d="M150 168 Q166 158 182 168" stroke="${P.ink}" stroke-width="6" fill="none" stroke-linecap="round"/>
  <path d="M218 168 Q234 158 250 168" stroke="${P.ink}" stroke-width="6" fill="none" stroke-linecap="round"/>
  <circle cx="166" cy="190" r="9" fill="${P.ink}"/><circle cx="234" cy="190" r="9" fill="${P.ink}"/>
  <path d="M200 196 Q190 226 206 232" stroke="${P.ink}" stroke-width="5" fill="none" stroke-linecap="round"/>
  <circle cx="142" cy="232" r="14" fill="#F2A08C" opacity=".6"/><circle cx="258" cy="232" r="14" fill="#F2A08C" opacity=".6"/>
  ${M}</svg>`;
}

function ezhuSVG(o) {
  o = o || {}; const leaf = o.leaf !== false;
  return `<svg viewBox="0 0 400 470" width="${400 * (o.s || 1)}" height="${470 * (o.s || 1)}" overflow="visible">
  <path d="M40 470 Q44 360 130 336 L270 336 Q356 360 360 470 Z" fill="#8A5A3B" stroke="${P.ink}" stroke-width="7"/>
  <path d="M70 470 Q90 380 160 340 L300 470 Z" fill="${P.cream}" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/>
  <path d="M120 404 L250 470" stroke="${P.gold}" stroke-width="10"/>
  <rect x="170" y="284" width="60" height="60" fill="#8A5A3B" stroke="${P.ink}" stroke-width="6"/>
  <path d="M112 130 Q104 40 200 36 Q296 40 288 130 L288 196 Q294 262 246 286 Q200 304 154 286 Q106 262 112 196 Z" fill="#8A5A3B" stroke="${P.ink}" stroke-width="7"/>
  <path d="M120 200 Q126 330 200 336 Q274 330 280 200 Q262 262 200 264 Q138 262 120 200 Z" fill="#F4F4F2" stroke="${P.ink}" stroke-width="6"/>
  <path d="M168 250 Q200 236 232 250" stroke="#F4F4F2" stroke-width="16" fill="none" stroke-linecap="round"/>
  <path d="M168 250 Q200 236 232 250" stroke="${P.ink}" stroke-width="4" fill="none" opacity=".5"/>
  <path d="M112 150 Q104 96 140 70" stroke="#E8E6E1" stroke-width="14" fill="none" stroke-linecap="round"/>
  <path d="M288 150 Q296 96 260 70" stroke="#E8E6E1" stroke-width="14" fill="none" stroke-linecap="round"/>
  <path d="M150 168 Q166 160 182 168" stroke="${P.ink}" stroke-width="6" fill="none" stroke-linecap="round"/>
  <path d="M218 168 Q234 160 250 168" stroke="${P.ink}" stroke-width="6" fill="none" stroke-linecap="round"/>
  <path d="M154 192 Q166 200 178 192" stroke="${P.ink}" stroke-width="7" fill="none" stroke-linecap="round"/>
  <path d="M222 192 Q234 200 246 192" stroke="${P.ink}" stroke-width="7" fill="none" stroke-linecap="round"/>
  <path d="M200 198 Q190 222 206 228" stroke="${P.ink}" stroke-width="5" fill="none" stroke-linecap="round"/>
  ${leaf ? `<g transform="translate(250 360) rotate(-18)"><rect x="0" y="0" width="150" height="40" rx="10" fill="#E9CF8C" stroke="${P.ink}" stroke-width="5"/>
  <path d="M14 14 H136 M14 26 H120" stroke="#8C6A2E" stroke-width="4"/><circle cx="75" cy="20" r="5" fill="${P.ink}"/></g>` : ''}
  </svg>`;
}

function parrotSVG(o) {
  o = o || {};
  return `<svg viewBox="0 0 300 380" width="${300 * (o.s || 1)}" height="${380 * (o.s || 1)}" overflow="visible">
  <g class="tail"><path d="M130 280 L96 376 L140 360 L164 300 Z" fill="#14804A" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/></g>
  <path d="M90 170 Q70 300 150 316 Q230 300 210 170 Q200 90 150 86 Q100 90 90 170 Z" fill="#2DBE5B" stroke="${P.ink}" stroke-width="7"/>
  <g class="wing"><path d="M178 170 Q236 210 206 290 Q170 280 160 220 Z" fill="#1FA34B" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/></g>
  <circle cx="150" cy="96" r="70" fill="#38CC66" stroke="${P.ink}" stroke-width="7"/>
  <path d="M96 126 Q150 160 206 126" stroke="#E0457B" stroke-width="7" fill="none" opacity=".9"/>
  <path d="M168 86 Q230 70 224 130 Q210 112 186 116 Z" fill="${P.red}" stroke="${P.ink}" stroke-width="6" stroke-linejoin="round"/>
  <circle cx="140" cy="80" r="17" fill="#fff" stroke="${P.ink}" stroke-width="5"/><circle cx="144" cy="80" r="8" fill="${P.ink}"/>
  <path d="M130 316 L126 344 M170 316 L174 344" stroke="#E2A05A" stroke-width="9" stroke-linecap="round"/>
  </svg>`;
}

function teacupSVG(s) {
  s = s || 1;
  return `<svg viewBox="0 0 260 240" width="${260 * s}" height="${240 * s}" overflow="visible">
  <ellipse cx="120" cy="214" rx="112" ry="20" fill="${P.gold}" stroke="${P.ink}" stroke-width="6"/>
  <path d="M30 100 H210 Q206 190 120 204 Q34 190 30 100 Z" fill="${P.gold}" stroke="${P.ink}" stroke-width="7" stroke-linejoin="round"/>
  <path d="M206 120 Q250 120 246 150 Q242 178 196 172" stroke="${P.ink}" stroke-width="7" fill="none"/>
  <ellipse cx="120" cy="100" rx="90" ry="16" fill="#8B5A2B" stroke="${P.ink}" stroke-width="6"/>
  <text x="120" y="70" text-anchor="middle" font-family="Inter Display" font-weight="900" font-size="90" fill="${P.ink}">?</text></svg>`;
}

/* ---------- reusable items ---------- */
const AV = ['#7B4FC9', '#1FA6A0', '#FF7A1A', '#2F6FDE', '#D7263D', '#0F7B4F', '#C2185B', '#5B3A29'];
function comment(user, text, k, opts) {
  const c = AV[k % AV.length];
  return Object.assign({ html: `<div class="cmt"><div class="av" style="background:${c}">${user[0].toUpperCase()}</div><div><div class="u">${user}</div><div class="t">${text}<span class="hrt">♥</span></div></div></div>`, in: 'pop', sfx: 'bubble' }, opts || {});
}
function tagItem(text, opts, bg, fg) {
  return Object.assign({ html: `<div class="tag" style="${bg ? 'background:' + bg + ';' : ''}${fg ? 'color:' + fg : ''}">${text}</div>`, in: 'pop' }, opts || {});
}
function credit(text, opts) { return Object.assign({ html: `<div class="credit">${text}</div>`, x: 540, y: 1292, in: 'fade', sfx: false }, opts || {}); }
function pillBtn(text, col, opts) { return Object.assign({ html: `<div class="pillbtn" style="background:${col}">${text}</div>`, in: 'pop' }, opts || {}); }

/* sign-off beat (put last) */
function signoffBeat(start) {
  return { id: 'signoff', start: start || "@And that's", transition: 'fade', bg: BG, banner: null, drift: 0.02,
    items: [
      { svg: teacupSVG(1.6), x: 540, y: 860, loop: { bob: 8, period: 2.4 } },
      { type: 'text', text: '@curiositea.tea', size: 58, weight: 900, textColor: P.ink, x: 540, y: 1150, at: 0.2, loop: { pulse: 0.04, period: 0.8 } },
      { type: 'text', text: 'One story a day', size: 40, weight: 700, textColor: '#5A5E66', x: 540, y: 1225, at: 0.35 },
    ] };
}
