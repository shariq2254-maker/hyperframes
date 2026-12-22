// Each visual returns SVG markup plus GSAP calls. `$` is the clip's own id selector,
// `t` its start, `d` its duration. All motion is finite and seekable.
const esc = (s) =>
  String(s).replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );

const lines = (text, size, gap, y, fill = "#15120a") => {
  const rows = String(text).toUpperCase().split("\n");
  const top = y - ((rows.length - 1) * gap) / 2;
  return rows
    .map(
      (row, i) =>
        `<text x="200" y="${top + i * gap}" font-size="${size}" fill="${fill}" text-anchor="middle" dominant-baseline="central">${esc(row)}</text>`,
    )
    .join("");
};

const svg = (body, viewBox = "0 0 400 620") =>
  `<svg viewBox="${viewBox}" width="100%" height="100%" overflow="visible">${body}</svg>`;
const pole = (y) =>
  `<rect x="190" y="${y}" width="20" height="${1500 - y}" fill="url(#wv-steel)"/>`;
const bolt = (x, y) =>
  `<circle cx="${x}" cy="${y}" r="7" fill="url(#wv-bolt)" stroke="#0006" stroke-width="1.5"/>`;
// Whole pulses that fit in the visual, less 0.3 s for the ones that start late.
const repeats = (d, period) => Math.max(1, Math.floor((d - 0.3) / period) - 1);

// Shared paint, placed once in the page.
export const defs = `
<filter id="wv-blur" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="26"/></filter>
<filter id="wv-soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="7"/></filter>
<pattern id="wv-worn" width="400" height="600" patternUnits="userSpaceOnUse"><image href="assets/worn.png" width="400" height="600" preserveAspectRatio="none"/></pattern>
<linearGradient id="wv-sign" x1="0" y1="0" x2=".7" y2="1"><stop offset="0" stop-color="#ffe169"/><stop offset=".45" stop-color="#fbbf16"/><stop offset="1" stop-color="#c47f00"/></linearGradient>
<linearGradient id="wv-red" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="#f0412f"/><stop offset="1" stop-color="#97110c"/></linearGradient>
<linearGradient id="wv-white" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#b9bcc2"/></linearGradient>
<linearGradient id="wv-steel"><stop offset="0" stop-color="#2e3238"/><stop offset=".35" stop-color="#c9ced6"/><stop offset=".6" stop-color="#7d848e"/><stop offset="1" stop-color="#1d2025"/></linearGradient>
<linearGradient id="wv-case"><stop offset="0" stop-color="#0c0e11"/><stop offset=".3" stop-color="#363c45"/><stop offset="1" stop-color="#0a0b0e"/></linearGradient>
<radialGradient id="wv-bolt" cx=".35" cy=".3"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#666c75"/></radialGradient>
<linearGradient id="wv-sheen"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<pattern id="wv-reflect" width="9" height="15.6" patternUnits="userSpaceOnUse"><path d="M4.5 0 L9 2.6 V7.8 L4.5 10.4 L0 7.8 V2.6 Z M4.5 10.4 V15.6" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width=".8"/></pattern>
<pattern id="wv-lens" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="4.5" cy="4.5" r="2.6" fill="#fff" fill-opacity=".35"/></pattern>`;

// A metal plate: glow, thickness, paint, reflective weave, wear and a sheen that sweeps over it.
const plate = ($, shape, paint = "wv-sign", glow = "#ffb400") => {
  const clip = `${$.slice(1)}-${paint}`;
  return `<g class="glow" fill="${glow}" filter="url(#wv-blur)">${shape}</g><g transform="translate(5 8)" fill="#0b0a07">${shape}</g>
    <g fill="url(#${paint})">${shape}</g><g fill="url(#wv-reflect)">${shape}</g><g fill="url(#wv-worn)" opacity=".55">${shape}</g>
    <clipPath id="${clip}">${shape}</clipPath><g clip-path="url(#${clip})"><rect class="sheen" x="-170" y="-60" width="130" height="620" fill="url(#wv-sheen)" transform="skewX(-18)"/></g>`;
};

const signMotion = ($, t, d) => [
  `tl.fromTo("${$} .glow",{opacity:.25},{opacity:.6,duration:.45,yoyo:true,repeat:${repeats(d, 0.45)},ease:"sine.inOut"},${t});`,
  `tl.fromTo("${$} .sheen",{x:0},{x:900,duration:.8,ease:"power1.inOut"},${t + 0.55});`,
];

const DIAMOND = `<rect x="62" y="62" width="276" height="276" rx="22" transform="rotate(45 200 200)"/>`;
const diamond = ($, inner) =>
  svg(
    `${pole(360)}${plate($, DIAMOND)}<rect x="75" y="75" width="250" height="250" rx="14" transform="rotate(45 200 200)" fill="none" stroke="#15120a" stroke-width="7"/>${bolt(200, 52)}${bolt(200, 348)}${inner}`,
  );

const neon = (body, color) =>
  `<g class="tube"><g fill="none" stroke="${color}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round" filter="url(#wv-blur)">${body}</g><g fill="none" stroke="${color}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" filter="url(#wv-soft)">${body}</g><g fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">${body}</g></g>`;

// A neon tube stutters on.
const flicker = (target, t) =>
  [0, 1, 0.15, 1, 0.4, 1]
    .map(
      (o, i) =>
        `tl.set("${target}",{opacity:${o}},${(t + [0, 0.06, 0.12, 0.2, 0.26, 0.31][i]).toFixed(2)});`,
    )
    .join("");

export const visuals = {
  "danger-sign": (c, $, t, d) => ({
    light: "#ffb400",
    sound: "sign",
    html: diamond($, lines(c.text ?? "Danger\nahead", 58, 64, 200)),
    js: signMotion($, t, d),
  }),

  "curve-sign": (c, $, t, d) => ({
    light: "#ffb400",
    sound: "sign",
    html: diamond(
      $,
      `<path class="draw" pathLength="1" stroke-dasharray="1" d="M170 292 V232 Q170 200 200 190 Q232 180 232 148 V126" fill="none" stroke="#15120a" stroke-width="26"/><path class="tip" d="M194 134 L232 76 L270 134 Z" fill="#15120a"/>`,
    ),
    js: [
      ...signMotion($, t, d),
      `tl.fromTo("${$} .draw",{strokeDashoffset:1},{strokeDashoffset:0,duration:.45,ease:"power2.inOut"},${t + 0.3});`,
      `tl.from("${$} .tip",{opacity:0,duration:.1},${t + 0.68});`,
    ],
  }),

  "school-sign": (c, $, t, d) => ({
    light: "#ffb400",
    sound: "sign",
    html: svg(
      `${pole(330)}${plate($, `<path d="M200 18 L362 150 V344 H38 V150 Z"/><rect x="38" y="358" width="324" height="78" rx="8"/>`)}
       <path d="M200 38 L349 158 V331 H51 V158 Z" fill="none" stroke="#15120a" stroke-width="7" stroke-linejoin="round"/><rect x="47" y="367" width="306" height="60" rx="4" fill="none" stroke="#15120a" stroke-width="5"/>
       <g class="kids" stroke="#15120a" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" fill="none">
         <circle cx="168" cy="118" r="18" fill="#15120a" stroke="none"/><path d="M168 152 V222 M168 222 L142 292 M168 222 L196 290 M168 166 L138 202 M168 166 L206 200"/>
         <circle cx="252" cy="168" r="15" fill="#15120a" stroke="none"/><path d="M252 196 V244 M252 244 L234 294 M252 244 L274 294 M252 206 L210 202 M252 206 L280 232" stroke-width="14"/>
       </g>${bolt(200, 60)}${lines(c.text ?? "School zone", 44, 50, 398)}`,
    ),
    js: [
      ...signMotion($, t, d),
      `tl.fromTo("${$} .kids",{x:-9},{x:9,duration:.4,yoyo:true,repeat:${repeats(d, 0.4)},ease:"sine.inOut"},${t});`,
    ],
  }),

  "crash-sign": (c, $, t, d) => ({
    light: "#ffb400",
    sound: "crash",
    html: svg(
      `${pole(330)}${plate($, `<rect x="6" y="66" width="388" height="298" rx="18"/>`)}<rect x="19" y="79" width="362" height="272" rx="10" fill="none" stroke="#15120a" stroke-width="7"/>${bolt(200, 92)}
       <g class="car" fill="#15120a"><path d="M40 184 L62 148 H114 L136 184 H164 V214 H40 Z"/><circle cx="70" cy="216" r="17"/><circle cx="134" cy="216" r="17"/></g>
       <g class="truck" fill="#15120a"><rect x="262" y="118" width="100" height="90"/><path d="M206 208 V160 L222 138 H256 V208 Z"/><circle cx="234" cy="216" r="17"/><circle cx="328" cy="216" r="17"/></g>
       <path class="bang" d="M183 94 L192 128 L222 110 L204 140 L183 132 L160 146 L166 120 L146 104 L174 114 Z" fill="#d3160f"/>${lines(c.text ?? "Accident\nprone area", 42, 48, 292)}`,
    ),
    js: [
      ...signMotion($, t, d),
      `tl.from("${$} .car",{x:-24,duration:.25,ease:"power3.in"},${t + 0.45});`,
      `tl.from("${$} .truck",{x:24,duration:.25,ease:"power3.in"},${t + 0.45});`,
      `tl.from("${$} .bang",{scale:0,transformOrigin:"50% 50%",duration:.3,ease:"back.out(3)"},${t + 0.68});`,
      `tl.fromTo("${$} .art",{rotation:0},{rotation:2.5,duration:.05,yoyo:true,repeat:5},${t + 0.7});`,
    ],
  }),

  "road-closed": (c, $, t, d) => {
    const lamp = (cls, x) =>
      `<circle cx="${x}" cy="150" r="27" fill="#3d1c00" stroke="#15120a" stroke-width="6"/><g class="${cls}"><circle cx="${x}" cy="150" r="80" fill="#ff8a00" filter="url(#wv-blur)"/><circle cx="${x}" cy="150" r="24" fill="#ffc861"/><circle cx="${x}" cy="150" r="24" fill="url(#wv-lens)"/></g>`;
    return {
      light: "#ff7a1a",
      sound: "barrier",
      html: svg(
        `<rect x="58" y="160" width="20" height="450" fill="url(#wv-steel)"/><rect x="322" y="160" width="20" height="450" fill="url(#wv-steel)"/><ellipse cx="200" cy="612" rx="230" ry="16" fill="#000" opacity=".55" filter="url(#wv-soft)"/>
         ${plate($, `<rect x="-6" y="196" width="412" height="128" rx="9"/>`, "wv-red", "#ff3b1f")}<rect x="3" y="205" width="394" height="110" rx="5" fill="none" stroke="#fff" stroke-width="6"/>${lines(c.text ?? "Road closed", 60, 60, 262, "#fff")}
         ${[350, 440].map((y) => `<g><rect x="-6" y="${y}" width="412" height="62" fill="url(#wv-white)"/>${[0, 1, 2, 3, 4].map((i) => `<path d="M${i * 82 - 2} ${y + 62} L${i * 82 + 30} ${y} H${i * 82 + 70} L${i * 82 + 38} ${y + 62} Z" fill="url(#wv-red)"/>`).join("")}<rect x="-6" y="${y}" width="412" height="62" fill="url(#wv-reflect)"/></g>`).join("")}${lamp("la", 68)}${lamp("lb", 332)}`,
        "0 0 400 640",
      ),
      js: [
        ...signMotion($, t, d),
        `tl.fromTo("${$} .la",{opacity:1},{opacity:0,duration:.35,yoyo:true,repeat:${repeats(d, 0.35)},ease:"power4.inOut"},${t});`,
        `tl.fromTo("${$} .lb",{opacity:0},{opacity:1,duration:.35,yoyo:true,repeat:${repeats(d, 0.35)},ease:"power4.inOut"},${t});`,
      ],
    };
  },

  "traffic-light": (c, $, t, d) => {
    const lamps = [
      ["r", 112, "#ff2417"],
      ["y", 232, "#ffb514"],
      ["g", 352, "#17e477"],
    ];
    const [a, b] = [t + d * 0.42, t + d * 0.62];
    return {
      light: "#ff2417",
      lights: [
        [a, "#ffb514"],
        [b, "#17e477"],
      ],
      sound: "light",
      html: svg(
        `${pole(440)}<rect x="104" y="34" width="200" height="412" rx="30" fill="#050607"/><rect x="98" y="26" width="200" height="412" rx="30" fill="url(#wv-case)" stroke="#59616c" stroke-width="3"/>${lamps
          .map(
            ([k, y, f]) =>
              `<circle cx="198" cy="${y}" r="52" fill="#060708"/><circle cx="198" cy="${y}" r="46" fill="${f}" opacity=".12"/><circle cx="198" cy="${y}" r="46" fill="url(#wv-lens)" opacity=".25"/><g class="${k}"><circle cx="198" cy="${y}" r="120" fill="${f}" opacity=".6" filter="url(#wv-blur)"/><circle cx="198" cy="${y}" r="46" fill="${f}"/><circle cx="198" cy="${y}" r="30" fill="#fff" opacity=".4" filter="url(#wv-soft)"/><circle cx="198" cy="${y}" r="46" fill="url(#wv-lens)"/></g><path d="M138 ${y + 8} A60 60 0 0 1 258 ${y + 8} L250 ${y - 8} A54 50 0 0 0 146 ${y - 8} Z" fill="#15181c" stroke="#4a515b" stroke-width="2"/>`,
          )
          .join("")}`,
      ),
      js: [
        `tl.set("${$} .y, ${$} .g",{opacity:0},${t});`,
        `tl.set("${$} .r",{opacity:0},${a}); tl.set("${$} .y",{opacity:1},${a});`,
        `tl.set("${$} .y",{opacity:0},${b}); tl.set("${$} .g",{opacity:1},${b});`,
      ],
    };
  },

  "blind-eye": (c, $, t) => ({
    light: "#5ab8ff",
    sound: "neon",
    still: true,
    html: svg(
      `<g class="eye">${neon(`<path d="M20 200 Q200 40 380 200 Q200 360 20 200 Z"/><circle cx="200" cy="200" r="58"/>`, "#3aa8ff")}</g><g class="slash">${neon(`<path d="M70 345 L330 55"/>`, "#ff2a2a")}</g>`,
      "0 0 400 400",
    ),
    js: [
      flicker(`${$} .eye`, t),
      `tl.set("${$} .slash",{opacity:0},${t});`,
      flicker(`${$} .slash`, t + 0.6),
    ],
  }),

  idea: (c, $, t) => ({
    light: "#ffc53a",
    sound: "neon",
    still: true,
    html: svg(
      `<g class="bulb">${neon(`<path d="M200 50 A115 115 0 0 0 135 260 Q150 275 150 300 H250 Q250 275 265 260 A115 115 0 0 0 200 50 Z"/><path d="M172 292 V205 L200 230 L228 205 V292"/><path d="M158 332 H242 M176 362 H224"/>`, "#ffae1a")}</g>`,
      "0 0 400 400",
    ),
    js: [flicker(`${$} .bulb`, t)],
  }),

  hourglass: (c, $, t, d) => ({
    light: "#ffb81f",
    sound: "sign",
    html: svg(
      `<defs><clipPath id="${$.slice(1)}-top"><path d="M95 70 H305 Q305 210 212 280 H188 Q95 210 95 70 Z"/></clipPath><clipPath id="${$.slice(1)}-bot"><path d="M188 300 H212 Q305 370 305 510 H95 Q95 370 188 300 Z"/></clipPath></defs>
       <path d="M95 70 H305 Q305 210 212 290 Q305 370 305 510 H95 Q95 370 188 290 Q95 210 95 70 Z" fill="#ffffff18" stroke="#fff" stroke-width="7"/>
       <g clip-path="url(#${$.slice(1)}-top)"><rect class="sandT" x="90" y="110" width="220" height="180" fill="url(#wv-sign)"/></g>
       <g clip-path="url(#${$.slice(1)}-bot)"><path class="sandB" d="M90 400 Q200 350 310 400 V560 H90 Z" fill="url(#wv-sign)"/></g>
       <rect x="197" y="280" width="6" height="226" fill="#ffc531"/><rect x="70" y="42" width="260" height="30" rx="8" fill="url(#wv-steel)"/><rect x="70" y="508" width="260" height="30" rx="8" fill="url(#wv-steel)"/>`,
      "0 0 400 580",
    ),
    js: [
      `tl.fromTo("${$} .sandT",{y:0},{y:180,duration:${d - 0.3},ease:"none"},${t + 0.3});`,
      `tl.fromTo("${$} .sandB",{y:165},{y:0,duration:${d - 0.3},ease:"none"},${t + 0.3});`,
    ],
  }),

  // A pale moon that is also a clock: its minute hand reaches twelve as the visual ends.
  clock: (c, $, t, d) => ({
    light: "#cfdcff",
    sound: "clock",
    still: true,
    html: svg(
      `<defs><radialGradient id="${$.slice(1)}-moon" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#fffdf2"/><stop offset=".6" stop-color="#d9d9d2"/><stop offset="1" stop-color="#7f8797"/></radialGradient></defs>
       <circle class="glow" cx="200" cy="200" r="200" fill="#9db4ff" filter="url(#wv-blur)"/><circle cx="200" cy="200" r="184" fill="url(#${$.slice(1)}-moon)"/><circle cx="200" cy="200" r="184" fill="url(#wv-worn)" opacity=".5"/>
       ${Array.from({ length: 60 }, (_, i) => `<rect x="${i % 5 ? 198.5 : 195}" y="26" width="${i % 5 ? 3 : 10}" height="${i % 15 ? (i % 5 ? 9 : 22) : 38}" fill="#12151d" transform="rotate(${i * 6} 200 200)"/>`).join("")}
       <path class="wedge" d="M200 200 V28 A172 172 0 0 0 114 51 Z" fill="#d3160f"/>
       <path d="M192 214 L195 100 L200 88 L205 100 L208 214 Z" fill="#12151d" transform="rotate(-2 200 200)"/>
       <g class="min"><path d="M194 224 L197 52 L200 40 L203 52 L206 224 Z" fill="#12151d"/></g><g class="sec"><rect x="198" y="36" width="4" height="204" fill="#d3160f"/></g><circle cx="200" cy="200" r="11" fill="#d3160f"/>`,
      "0 0 400 400",
    ),
    js: [
      `tl.from("${$} .art",{y:120,opacity:0,duration:1.2,ease:"power2.out"},${t});`,
      `tl.fromTo("${$} .min",{rotation:-30,svgOrigin:"200 200"},{rotation:0,duration:${d - 0.3},ease:"none"},${t});`,
      `tl.fromTo("${$} .sec",{rotation:0,svgOrigin:"200 200"},{rotation:${Math.round(d) * 30},duration:${Math.round(d)},ease:"steps(${Math.round(d)})"},${t});`,
      `tl.fromTo("${$} .wedge",{opacity:.1},{opacity:.75,duration:${d - 0.3},ease:"power1.in"},${t});`,
      `tl.fromTo("${$} .glow",{opacity:.35},{opacity:.75,duration:1,yoyo:true,repeat:${repeats(d, 1)},ease:"sine.inOut"},${t});`,
    ],
  }),

  // Full-frame night drive, drawn from the timeline position (see road.js).
  road: (c, $, t, d) => ({
    full: true,
    sound: "drive",
    html: `<canvas style="width:100%;height:100%"></canvas>`,
    js: [
      `tl.from("${$} .art",{opacity:0,duration:.3,ease:"power1.out"},${t});`,
      `{const draw=nightRoad(document.querySelector("${$} canvas"),${JSON.stringify({ speed: c.speed ?? 15 })}),o={s:0};draw(0);tl.to(o,{s:${d},duration:${d},ease:"none",onUpdate:()=>draw(o.s)},${t});}`,
    ],
  }),

  // Your own picture: { "visual": "image", "src": "/path/photo.jpg", "full": true }
  image: (c, $, t, d) => ({
    full: Boolean(c.full),
    sound: "sign",
    html: `<img src="${esc(c.asset)}" alt="" style="width:100%;height:100%;object-fit:${c.full ? "cover" : "contain"}">`,
    js: [
      `tl.from("${$} .art",{opacity:0,duration:.35,ease:"power1.out"},${t});`,
      `tl.fromTo("${$} .art img",{scale:1},{scale:1.1,duration:${d},ease:"none"},${t});`,
    ],
  }),
};
