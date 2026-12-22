// Each visual returns SVG markup plus GSAP calls. `$` is the clip's own id selector,
// `t` its start, `d` its duration. All motion is finite and seekable.
const esc = (s) =>
  String(s).replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );

const lines = (text, size, gap, y, fill = "#111") => {
  const rows = String(text).toUpperCase().split("\n");
  const top = y - ((rows.length - 1) * gap) / 2;
  return rows
    .map(
      (row, i) =>
        `<text x="200" y="${top + i * gap}" font-size="${size}" fill="${fill}" text-anchor="middle" dominant-baseline="central" font-family="Oswald" font-weight="700" letter-spacing="1">${esc(row)}</text>`,
    )
    .join("");
};

const svg = (body, viewBox = "0 0 400 620") =>
  `<svg viewBox="${viewBox}" width="100%" height="100%" overflow="visible">${body}</svg>`;
const pole = (y) => `<rect x="191" y="${y}" width="18" height="${900 - y}" fill="#8b9097"/>`;
// Whole pulses that fit in the visual, less 0.3 s for the ones that start late.
const repeats = (d, period) => Math.max(1, Math.floor((d - 0.3) / period) - 1);

// The sign springs up from below, sways to rest, then a light sweeps across it.
const signMotion = ($, t, d) => [
  `tl.from("${$} .art",{yPercent:110,duration:.5,ease:"back.out(1.5)"},${t});`,
  `tl.fromTo("${$} .art",{rotation:-7},{rotation:0,duration:.9,ease:"elastic.out(1,.4)",transformOrigin:"50% 100%"},${t + 0.12});`,
  `tl.fromTo("${$} .glow",{opacity:0},{opacity:.75,duration:.3,yoyo:true,repeat:${repeats(d, 0.3)},ease:"sine.inOut"},${t + 0.3});`,
];

const diamond = (inner) =>
  svg(
    `${pole(360)}<rect class="glow" x="62" y="62" width="276" height="276" rx="24" transform="rotate(45 200 200)" fill="#ffc400" filter="url(#wv-blur)"/>
     <rect x="62" y="62" width="276" height="276" rx="22" transform="rotate(45 200 200)" fill="#ffc91f"/>
     <rect x="74" y="74" width="252" height="252" rx="15" transform="rotate(45 200 200)" fill="none" stroke="#111" stroke-width="6"/>${inner}`,
  );

export const visuals = {
  "danger-sign": (c, $, t, d) => ({
    html: diamond(lines(c.text ?? "Danger\nahead", 56, 62, 200)),
    js: signMotion($, t, d),
  }),

  "curve-sign": (c, $, t, d) => ({
    html: diamond(
      `<path class="draw" pathLength="1" stroke-dasharray="1" d="M170 292 V232 Q170 200 200 190 Q232 180 232 148 V126" fill="none" stroke="#111" stroke-width="24"/><path class="tip" d="M196 132 L232 78 L268 132 Z" fill="#111"/>`,
    ),
    js: [
      ...signMotion($, t, d),
      `tl.fromTo("${$} .draw",{strokeDashoffset:1},{strokeDashoffset:0,duration:.5,ease:"power2.inOut"},${t + 0.35});`,
      `tl.from("${$} .tip",{opacity:0,duration:.12},${t + 0.78});`,
    ],
  }),

  "school-sign": (c, $, t, d) => ({
    html: svg(
      `${pole(330)}<path class="glow" d="M200 20 L360 150 V340 H40 V150 Z" fill="#ffc400" filter="url(#wv-blur)"/>
       <path d="M200 20 L360 150 V340 H40 V150 Z" fill="#ffc91f" stroke="#111" stroke-width="7" stroke-linejoin="round"/>
       <g class="kids" stroke="#111" stroke-width="17" stroke-linecap="round" stroke-linejoin="round" fill="none">
         <circle cx="168" cy="118" r="17" fill="#111" stroke="none"/><path d="M168 150 V222 M168 222 L142 292 M168 222 L196 290 M168 164 L138 200 M168 164 L206 198"/>
         <circle cx="252" cy="168" r="14" fill="#111" stroke="none"/><path d="M252 194 V244 M252 244 L234 294 M252 244 L274 294 M252 204 L210 200 M252 204 L280 230" stroke-width="13"/>
       </g>
       <rect x="40" y="356" width="320" height="76" rx="8" fill="#ffc91f" stroke="#111" stroke-width="6"/>${lines(c.text ?? "School zone", 44, 50, 395)}`,
    ),
    js: [
      ...signMotion($, t, d),
      `tl.fromTo("${$} .kids",{x:-9},{x:9,duration:.4,yoyo:true,repeat:${repeats(d, 0.4)},ease:"sine.inOut"},${t});`,
    ],
  }),

  "crash-sign": (c, $, t, d) => ({
    html: svg(
      `${pole(330)}<rect class="glow" x="10" y="70" width="380" height="290" rx="18" fill="#ffc400" filter="url(#wv-blur)"/>
       <rect x="10" y="70" width="380" height="290" rx="16" fill="#ffc91f" stroke="#111" stroke-width="7"/>
       <g class="car" fill="#111"><path d="M34 176 L58 140 H112 L136 176 H160 V210 H34 Z"/><circle cx="66" cy="212" r="17"/><circle cx="130" cy="212" r="17"/></g>
       <g class="truck" fill="#111"><rect x="262" y="108" width="106" height="94"/><path d="M206 202 V152 L222 130 H256 V202 Z"/><circle cx="234" cy="212" r="17"/><circle cx="332" cy="212" r="17"/></g>
       <path class="bang" d="M183 88 L192 122 L222 104 L204 134 L183 126 L160 140 L166 114 L146 98 L174 108 Z" fill="#e02020"/>${lines(c.text ?? "Accident\nprone area", 42, 48, 292)}`,
    ),
    js: [
      ...signMotion($, t, d),
      `tl.from("${$} .car",{x:-70,duration:.3,ease:"power3.in"},${t + 0.45});`,
      `tl.from("${$} .truck",{x:70,duration:.3,ease:"power3.in"},${t + 0.45});`,
      `tl.from("${$} .bang",{scale:0,transformOrigin:"50% 50%",duration:.3,ease:"back.out(3)"},${t + 0.75});`,
    ],
  }),

  "road-closed": (c, $, t, d) => ({
    html: svg(
      `<rect x="60" y="150" width="16" height="420" fill="#9aa0a8"/><rect x="324" y="150" width="16" height="420" fill="#9aa0a8"/>
       <rect x="0" y="200" width="400" height="120" rx="8" fill="#fff"/><rect x="8" y="208" width="384" height="104" rx="5" fill="#d01c1c"/>${lines(c.text ?? "Road closed", 58, 60, 262, "#fff")}
       <g><rect x="0" y="360" width="400" height="60" fill="#fff"/>${[0, 1, 2, 3, 4].map((i) => `<path d="M${i * 80 + 10} 420 L${i * 80 + 40} 360 H${i * 80 + 78} L${i * 80 + 48} 420 Z" fill="#d01c1c"/>`).join("")}</g>
       <circle cx="68" cy="140" r="26" fill="#5a2a00"/><circle cx="332" cy="140" r="26" fill="#5a2a00"/>
       <g class="la"><circle cx="68" cy="140" r="54" fill="#ff9d00" filter="url(#wv-blur)"/><circle cx="68" cy="140" r="24" fill="#ffc34d"/></g>
       <g class="lb"><circle cx="332" cy="140" r="54" fill="#ff9d00" filter="url(#wv-blur)"/><circle cx="332" cy="140" r="24" fill="#ffc34d"/></g>`,
    ),
    js: [
      `tl.from("${$} .art",{yPercent:-120,duration:.55,ease:"bounce.out"},${t});`,
      `tl.fromTo("${$} .la",{opacity:1},{opacity:0,duration:.35,yoyo:true,repeat:${repeats(d, 0.35)},ease:"power2.inOut"},${t});`,
      `tl.fromTo("${$} .lb",{opacity:0},{opacity:1,duration:.35,yoyo:true,repeat:${repeats(d, 0.35)},ease:"power2.inOut"},${t});`,
    ],
  }),

  "traffic-light": (c, $, t, d) => {
    const lamps = [
      ["r", 110, "#ff2a2a"],
      ["y", 220, "#ffc21a"],
      ["g", 330, "#22e06a"],
    ];
    return {
      html: svg(
        `${pole(400)}<rect x="110" y="30" width="180" height="380" rx="34" fill="#15181d" stroke="#5b626c" stroke-width="7"/>${lamps
          .map(
            ([k, y, f]) =>
              `<circle cx="200" cy="${y}" r="46" fill="${f}" opacity=".13"/><g class="${k}"><circle cx="200" cy="${y}" r="84" fill="${f}" opacity=".6" filter="url(#wv-blur)"/><circle cx="200" cy="${y}" r="46" fill="${f}"/></g>`,
          )
          .join("")}`,
      ),
      js: [
        `tl.from("${$} .art",{yPercent:110,duration:.55,ease:"back.out(1.3)"},${t});`,
        `tl.set("${$} .y, ${$} .g",{opacity:0},${t});`,
        `tl.set("${$} .r",{opacity:0},${t + d * 0.42}); tl.set("${$} .y",{opacity:1},${t + d * 0.42});`,
        `tl.set("${$} .y",{opacity:0},${t + d * 0.62}); tl.set("${$} .g",{opacity:1},${t + d * 0.62});`,
      ],
    };
  },

  "blind-eye": (c, $, t) => ({
    html: svg(
      `<g fill="none" stroke="#fff" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"><path d="M20 200 Q200 40 380 200 Q200 360 20 200 Z"/><circle class="iris" cx="200" cy="200" r="58" fill="#fff"/></g>
       <path class="slash" pathLength="1" stroke-dasharray="1" d="M60 350 L340 50" stroke="#ff2f2f" stroke-width="26" stroke-linecap="round"/>`,
      "0 0 400 400",
    ),
    js: [
      `tl.from("${$} .art",{scale:.4,opacity:0,duration:.4,ease:"back.out(1.8)"},${t});`,
      `tl.fromTo("${$} .iris",{x:-50},{x:30,duration:.5,ease:"power2.inOut"},${t + 0.2});`,
      `tl.fromTo("${$} .slash",{strokeDashoffset:1.1},{strokeDashoffset:0,duration:.3,ease:"power3.in"},${t + 0.65});`,
    ],
  }),

  idea: (c, $, t, d) => ({
    html: svg(
      `<circle class="glow" cx="200" cy="165" r="150" fill="#ffc400" filter="url(#wv-blur)"/>
       <path d="M200 50 A115 115 0 0 0 135 260 Q150 275 150 300 H250 Q250 275 265 260 A115 115 0 0 0 200 50 Z" fill="#ffe27a" stroke="#fff" stroke-width="9"/>
       <path d="M170 292 V205 L200 228 L230 205 V292" fill="none" stroke="#b36b00" stroke-width="8"/>
       <path d="M156 320 H244 M162 344 H238 M178 368 H222" stroke="#cfd4da" stroke-width="15" stroke-linecap="round"/>`,
      "0 0 400 400",
    ),
    js: [
      `tl.from("${$} .art",{scale:.4,opacity:0,duration:.4,ease:"back.out(1.8)"},${t});`,
      `tl.fromTo("${$} .glow",{opacity:.15},{opacity:.85,duration:.35,yoyo:true,repeat:${repeats(d, 0.35)},ease:"sine.inOut"},${t + 0.2});`,
    ],
  }),

  hourglass: (c, $, t, d) => ({
    html: svg(
      `<defs><clipPath id="${$.slice(1)}-top"><path d="M95 70 H305 Q305 210 212 280 H188 Q95 210 95 70 Z"/></clipPath><clipPath id="${$.slice(1)}-bot"><path d="M188 300 H212 Q305 370 305 510 H95 Q95 370 188 300 Z"/></clipPath></defs>
       <g fill="rgba(255,255,255,.1)" stroke="#fff" stroke-width="8"><path d="M95 70 H305 Q305 210 212 290 Q305 370 305 510 H95 Q95 370 188 290 Q95 210 95 70 Z"/></g>
       <g clip-path="url(#${$.slice(1)}-top)"><rect class="sandT" x="90" y="110" width="220" height="180" fill="#ffb81f"/></g>
       <g clip-path="url(#${$.slice(1)}-bot)"><path class="sandB" d="M90 400 Q200 350 310 400 V560 H90 Z" fill="#ffb81f"/></g>
       <rect class="stream" x="196" y="280" width="8" height="226" fill="#ffb81f"/>
       <rect x="70" y="42" width="260" height="30" rx="8" fill="#c98a2b"/><rect x="70" y="508" width="260" height="30" rx="8" fill="#c98a2b"/>`,
      "0 0 400 580",
    ),
    js: [
      `tl.from("${$} .art",{rotation:-180,scale:.5,opacity:0,duration:.6,ease:"back.out(1.2)"},${t});`,
      `tl.fromTo("${$} .sandT",{y:0},{y:180,duration:${d - 0.3},ease:"none"},${t + 0.3});`,
      `tl.fromTo("${$} .sandB",{y:165},{y:0,duration:${d - 0.3},ease:"none"},${t + 0.3});`,
    ],
  }),

  clock: (c, $, t, d) => ({
    html: svg(
      `<circle class="glow" cx="200" cy="200" r="190" fill="#ff3b2f" filter="url(#wv-blur)"/>
       <circle cx="200" cy="200" r="180" fill="#f5f2ea" stroke="#1b1e23" stroke-width="16"/>${Array.from({ length: 12 }, (_, i) => `<rect x="194" y="36" width="12" height="${i % 3 ? 20 : 36}" fill="#1b1e23" transform="rotate(${i * 30} 200 200)"/>`).join("")}
       <path d="M200 200 V32 A168 168 0 0 0 116 54.5 Z" fill="#e02020" opacity=".45"/>
       <rect x="191" y="100" width="18" height="112" rx="8" fill="#1b1e23" transform="rotate(-3 200 200)"/>
       <g class="min"><rect x="194" y="58" width="12" height="156" rx="6" fill="#1b1e23"/></g>
       <g class="sec"><rect x="197" y="44" width="6" height="190" fill="#e02020"/></g><circle cx="200" cy="200" r="14" fill="#e02020"/>`,
      "0 0 400 400",
    ),
    js: [
      `tl.from("${$} .art",{scale:.4,opacity:0,duration:.45,ease:"back.out(1.6)"},${t});`,
      `tl.fromTo("${$} .min",{rotation:-30,svgOrigin:"200 200"},{rotation:0,duration:${d - 0.3},ease:"none"},${t});`,
      `tl.fromTo("${$} .sec",{rotation:0,svgOrigin:"200 200"},{rotation:${Math.ceil(d * 2) * 30},duration:${d},ease:"steps(${Math.ceil(d * 2)})"},${t});`,
      `tl.fromTo("${$} .glow",{opacity:0},{opacity:.8,duration:.5,yoyo:true,repeat:${repeats(d, 0.5)},ease:"sine.inOut"},${t});`,
    ],
  }),

  // Full-frame night road; lane marks rush toward the viewer.
  road: (c, $, t, d) => ({
    full: true,
    html: `<svg viewBox="0 0 1600 900" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
      <defs><linearGradient id="${$.slice(1)}-sky" x2="0" y2="1"><stop offset="0" stop-color="#070b1c"/><stop offset=".55" stop-color="#1c2a52"/><stop offset="1" stop-color="#c8743a"/></linearGradient></defs>
      <rect width="1600" height="470" fill="url(#${$.slice(1)}-sky)"/><path d="M0 470 L180 380 L360 440 L560 350 L760 450 L980 370 L1200 445 L1400 360 L1600 440 V480 H0 Z" fill="#0c1226"/>
      <rect y="465" width="1600" height="435" fill="#131a17"/><path d="M770 465 H830 L1700 900 H-100 Z" fill="#2a2d33"/>
      <path d="M770 465 L-100 900 H-40 L774 465 Z M830 465 L1700 900 H1640 L826 465 Z" fill="#e9e4d2"/>
      ${Array.from({ length: 8 }, (_, i) => `<path class="dash" data-i="${i}" d="M-14 -26 H14 L22 26 H-22 Z" fill="#ffd34d"/>`).join("")}</svg>`,
    js: [
      `tl.from("${$} .art",{opacity:0,duration:.35,ease:"power1.out"},${t});`,
      `document.querySelectorAll("${$} .dash").forEach((el,i)=>{const o={p:0};const put=()=>{const z=(i/8+o.p)%1,k=z*z*z;el.setAttribute("transform","translate(800 "+(465+k*520)+") scale("+(.06+k*2.2)+")");};put();tl.to(o,{p:${(d * 0.55).toFixed(3)},duration:${d},ease:"none",onUpdate:put},${t});});`,
    ],
  }),

  // Your own picture: { "visual": "image", "src": "/path/photo.jpg", "full": true }
  image: (c, $, t, d) => ({
    full: Boolean(c.full),
    html: `<img src="${esc(c.asset)}" alt="" style="width:100%;height:100%;object-fit:${c.full ? "cover" : "contain"}">`,
    js: [
      `tl.from("${$} .art",{opacity:0,duration:.35,ease:"power1.out"},${t});`,
      `tl.fromTo("${$} .art img",{scale:1},{scale:1.1,duration:${d},ease:"none"},${t});`,
    ],
  }),
};
