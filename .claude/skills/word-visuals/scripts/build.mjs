#!/usr/bin/env node
// Builds a HyperFrames project that shows animated visuals BEHIND a speaker, timed to their words.
//
//   node build.mjs --video talk.mp4 --cues cues.json --out my-project [--tall] [--cutout cutout.webm]
//
// Without --cutout it makes one with `hyperframes remove-background` (slow on a CPU).
import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, extname, join, resolve } from "node:path";
import { parseArgs } from "node:util";
import { writeSound } from "./sound.mjs";
import { defs, visuals } from "./visuals.mjs";

const { values: args } = parseArgs({
  options: {
    video: { type: "string" },
    cues: { type: "string" },
    out: { type: "string" },
    cutout: { type: "string" },
    tall: { type: "boolean", default: false },
  },
});
const fail = (message) => {
  console.error(message);
  process.exit(1);
};
if (!args.video || !args.cues || !args.out)
  fail("Usage: build.mjs --video <file> --cues <cues.json> --out <dir> [--cutout <file.webm>]");

const run = (cmd, argv, options) => execFileSync(cmd, argv, { encoding: "utf8", ...options });
const out = resolve(args.out);
const assets = join(out, "assets");
mkdirSync(assets, { recursive: true });

const probe = JSON.parse(
  run("ffprobe", ["-v", "error", "-show_streams", "-show_format", "-of", "json", args.video]),
);
const stream = probe.streams.find((s) => s.codec_type === "video");
if (!stream) fail(`No video stream in ${args.video}`);
const duration = Math.floor(Number(stream.duration ?? probe.format.duration) * 100) / 100;
const hasAudio = probe.streams.some((s) => s.codec_type === "audio");

const source = join(assets, "source.mp4");
// A keyframe every second, or the footage freezes when the renderer seeks.
if (!existsSync(source))
  run("ffmpeg", [
    "-v",
    "error",
    "-i",
    args.video,
    "-c:v",
    "libx264",
    "-crf",
    "16",
    "-r",
    "30",
    "-g",
    "30",
    "-pix_fmt",
    "yuv420p",
    "-c:a",
    "aac",
    "-b:a",
    "192k",
    source,
  ]);
const [width, height] = run("ffprobe", [
  "-v",
  "error",
  "-select_streams",
  "v:0",
  "-show_entries",
  "stream=width,height",
  "-of",
  "csv=p=0",
  source,
])
  .trim()
  .split(",")
  .map(Number);

const plan = JSON.parse(readFileSync(args.cues, "utf8"));

// The matte model punches holes in the speaker where a microphone crosses the face. Fill the
// gaps that are both enclosed by the speaker and small, from the source picture.
const fillHoles = (from, to, mono) => {
  // WebM rounds times to 1 ms, so pair frames by number or the outline trails the picture.
  const byFrame = "settb=1/30,setpts=N";
  const times = (name) => `${name},`.repeat(8);
  run("ffmpeg", [
    ...["-v", "error", "-y", "-i", source, "-c:v", "libvpx-vp9", "-i", from, "-filter_complex"],
    `[1:v]${byFrame},alphaextract,format=gray,split=3[keep][a][b];
     [a]scale=296:180,${times("dilation")}${times("erosion")}scale=${width}:${height},format=gray[closed];
     [b]pad=iw+4:ih+4:2:2:black,lut=y='if(gt(val,235),255,0)',floodfill=x=0:y=0:s0=0:d0=255,negate,crop=iw-4:ih-4:2:2,dilation,dilation,format=gray[holes];
     [closed][holes]blend=all_mode=darken[fill];[keep][fill]blend=all_mode=lighten[alpha];
     [0:v]${byFrame},hue=s=0:enable='${mono.map(([a, z]) => `between(t,${a},${z})`).join("+") || 0}'[grey];[grey][alpha]alphamerge,format=yuva420p[out]`,
    ...["-map", "[out]", "-an", "-c:v", "libvpx-vp9", "-crf", "20", "-b:v", "0", "-row-mt", "1"],
    ...["-deadline", "realtime", "-cpu-used", "6", "-g", "30", "-auto-alt-ref", "0", to],
  ]);
};

const cutout = join(assets, "cutout.webm");
if (args.cutout || !existsSync(cutout)) {
  const raw = join(out, "cutout-raw.webm");
  if (args.cutout) copyFileSync(args.cutout, raw);
  else if (!existsSync(raw))
    run("npx", ["-y", "hyperframes", "remove-background", source, "-o", raw], { stdio: "inherit" });
  fillHoles(raw, cutout, plan.greyscale ?? []);
}

const gsap = join(assets, "gsap.min.js");
if (!existsSync(gsap)) {
  run("npm", ["pack", "gsap@3.14.2", "--silent", "--pack-destination", assets]);
  run("tar", [
    "-xzf",
    join(assets, "gsap-3.14.2.tgz"),
    "-C",
    assets,
    "--strip-components=2",
    "package/dist/gsap.min.js",
  ]);
}

// Output frame: 1080x1920 for --tall, else the source's own shape at 1080 lines.
const tall = args.tall;
const H = tall ? 1920 : 1080;
const W = tall ? 1080 : Math.round((1080 * width) / height / 2) * 2;
// The footage is laid out at full frame height, then scaled and panned per shot.
const footageW = (H * width) / height;

const cues = Array.isArray(plan) ? plan : plan.cues;
const shots = (Array.isArray(plan) ? null : plan.shots) ?? [{ at: 0 }];
const horizon = tall ? 0.43 : 0.5;
const fixed = (n) => Number(n.toFixed(2));
const roads = cues.filter((c) => c.visual === "road");
const sounds = [];

const built = cues.map((cue, i) => {
  const make = visuals[cue.visual];
  if (!make)
    fail(
      `Cue ${i + 1}: no visual "${cue.visual}". Choose from: ${Object.keys(visuals).join(", ")}`,
    );
  if (!(cue.start >= 0 && cue.end > cue.start && cue.end <= duration + 0.01))
    fail(`Cue ${i + 1} (${cue.visual}): needs 0 <= start < end <= ${duration}`);
  if (cue.visual === "image") {
    if (!cue.src) fail(`Cue ${i + 1}: an image needs "src"`);
    const name = `image-${i + 1}${extname(cue.src)}`;
    copyFileSync(resolve(dirname(args.cues), cue.src), join(assets, name));
    cue.asset = `assets/${name}`;
  }
  const id = `cue-${i + 1}`;
  const { start, end } = cue;
  const length = fixed(end - start);
  const made = make(cue, `#${id}`, start, length);
  const { html, js, full = false, light } = made;
  if (made.sound) sounds.push({ name: made.sound, start, duration: length });
  // x, y: centre of the visual as a share of the frame; size: its height as a share of the frame.
  const place = tall
    ? { x: 0.47, y: 0.27, size: 0.3, ...cue.tall }
    : { x: 0.16, y: 0.55, size: 0.8, ...cue };
  const [cx, cy] = [place.x * W, place.y * H];
  const h = place.size * H;
  const ratio = (/viewBox="0 0 (\d+) (\d+)"/.exec(html) ?? [0, 1, 1]).slice(1);
  const w = (h * ratio[0]) / ratio[1];
  const box = full
    ? `left:0;top:0;width:${W}px;height:${H}px;z-index:2`
    : `left:${fixed(cx - w / 2)}px;top:${fixed(cy - h / 2)}px;width:${fixed(w)}px;height:${fixed(h)}px;z-index:3`;

  const fade = () =>
    js.push(
      `tl.to("#${id} .fade",{opacity:0,duration:.25,ease:"power1.in"},${fixed(end - 0.27)});`,
    );
  if (full || made.still) fade();
  else if (roads.some((r) => r.start <= start && r.end >= end)) {
    // On the road: come in from the vanishing point, creep closer, then pass the camera.
    const [dx, dy] = [cx - W / 2, cy - horizon * H];
    js.push(
      `tl.fromTo("#${id} .fade",{x:${fixed(-dx)},y:${fixed(-dy)},scale:.02},{x:0,y:0,scale:1,duration:.7,ease:"power4.out"},${start});`,
      `tl.to("#${id} .fade",{scale:1.07,duration:${fixed(Math.max(0.1, length - 1.05))},ease:"none"},${fixed(start + 0.7)});`,
      `tl.to("#${id} .fade",{x:${fixed(dx * 1.6)},y:${fixed(dy * 1.6)},scale:2.4,duration:.33,ease:"power3.in"},${fixed(end - 0.34)});`,
      `tl.to("#${id} .fade",{opacity:0,duration:.12},${fixed(end - 0.13)});`,
    );
  } else {
    js.push(
      `tl.fromTo("#${id} .fade",{y:${fixed(H - cy + h * 0.6)},rotationY:-70},{y:0,rotationY:0,duration:.75,ease:"back.out(1.2)"},${start});`,
      `tl.to("#${id} .fade",{rotationY:9,scale:1.04,duration:${fixed(Math.max(0.1, length - 1.05))},ease:"sine.inOut"},${fixed(start + 0.75)});`,
    );
    js.push(
      `tl.to("#${id} .fade",{y:${fixed(H - cy + h * 0.6)},duration:.28,ease:"power3.in"},${fixed(end - 0.3)});`,
    );
  }

  // The visual lights the speaker from its side, blended so black stays black.
  let spill = "";
  if (light) {
    const tone = (color) =>
      `radial-gradient(circle at ${fixed(cx)}px ${fixed(cy)}px, ${color}, ${color}55 ${fixed(H * 0.42)}px, transparent ${fixed(H * 0.72)}px)`;
    const tones = [[start, light], ...(made.lights ?? [])];
    spill = tones
      .map(
        ([, color], n) =>
          `<div id="${id}-spill-${n}" class="spill" data-layout-allow-occlusion style="background:${tone(color)}"></div>`,
      )
      .join("");
    tones.forEach(([at], n) => {
      const until = tones[n + 1]?.[0] ?? end - 0.27;
      js.push(
        `tl.fromTo("#${id}-spill-${n}",{opacity:0},{opacity:.42,duration:${n ? 0.06 : 0.35},ease:"none",immediateRender:true},${fixed(at + (n ? 0 : 0.2))});`,
        `tl.to("#${id}-spill-${n}",{opacity:0,duration:${tones[n + 1] ? 0.06 : 0.25},ease:"none"},${fixed(until)});`,
      );
    });
  }
  return {
    html: `<div id="${id}" class="clip visual" data-start="${start}" data-duration="${length}" data-track-index="${full ? 1 : 2}" data-track-kind="graphics" data-layout-allow-overflow data-layout-allow-overlap style="${box}"><div class="fade"><div class="art">${html}</div></div></div>`,
    spill,
    js: js.join("\n"),
  };
});

// Shots: where the speaker is (focus, a share of the source width) and how large the footage
// sits in a tall frame (scale, 1 = full height). Every shot also pushes in slowly.
const camera = shots.map((shot, i) => {
  const until = shots[i + 1]?.at ?? duration;
  const { focus = 0.5 } = shot;
  const scale = tall ? (shot.scale ?? 0.56) : 1;
  const [w, h] = [footageW * scale, H * scale];
  // Side shots may pan past the edge of the footage: a dark stage runs on into black.
  const x = tall ? W / 2 - focus * w : 0;
  const push = shot.push ?? 1.05;
  return [
    `tl.set(".pan",{x:${fixed(x)},y:${fixed(H - h)},scale:${scale}},${shot.at});`,
    `tl.fromTo("#camera",{scale:${push > 1 ? 1 : 2 - push}},{scale:${Math.max(1, push)},duration:${fixed(until - shot.at)},ease:"none",immediateRender:${i === 0}},${shot.at});`,
  ].join("\n");
});

// Wear for the metal: three sizes of smooth noise, baked once because live SVG noise is too slow.
run("ffmpeg", [
  ...["-v", "error", "-y"],
  ...[7, 19, 53].flatMap((n, i) => [
    "-f",
    "lavfi",
    "-i",
    `color=gray:s=${n}x${Math.round(n * 1.5)},format=gray,geq=lum='255*random(${i + 1})'`,
  ]),
  "-filter_complex",
  `[0]scale=400:600:flags=bicubic[a];[1]scale=400:600:flags=bicubic[b];[2]scale=400:600:flags=bicubic[c];[a][b]blend=all_expr='A*.55+B*.45'[d];[d][c]blend=all_expr='A*.75+B*.25',lut=y='clip((val-105)*1.9,0,200)'[m];color=0x1c1204:s=400x600[k];[k][m]alphamerge,format=rgba`,
  ...["-frames:v", "1", join(assets, "worn.png")],
]);

writeSound(join(assets, "sfx.wav"), duration, sounds);
copyFileSync(join(import.meta.dirname, "road.js"), join(assets, "road.js"));

const timing = `data-start="0" data-media-start="0" data-duration="${duration}"`;
writeFileSync(
  join(out, "index.html"),
  `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=${W}, height=${H}">
<title>Word visuals</title>
<script src="assets/gsap.min.js"></script>
<script>window.WV = { width: ${W}, height: ${H}, horizon: ${horizon} };</script>
<script src="assets/road.js"></script>
<style>
html, body { margin: 0; background: #000; }
#root { position: relative; width: ${W}px; height: ${H}px; overflow: hidden; background: #000; }
#camera { position: absolute; inset: 0; background: #000; transform-origin: 50% ${tall ? 62 : 45}%; isolation: isolate; }
.pan { position: absolute; left: 0; top: 0; width: ${fixed(footageW)}px; height: ${H}px; transform-origin: 0 0; }
.pan.back { z-index: 1;${tall ? " -webkit-mask-image: linear-gradient(transparent, #000 9%), linear-gradient(90deg, transparent, #000 4%, #000 96%, transparent); mask-image: linear-gradient(transparent, #000 9%), linear-gradient(90deg, transparent, #000 4%, #000 96%, transparent); -webkit-mask-composite: source-in; mask-composite: intersect;" : ""} }
.pan.front { z-index: 5; }
.pan video { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.visual { position: absolute; perspective: 1400px; }
.fade, .art { width: 100%; height: 100%; }
.visual text { font-family: Oswald; font-weight: 700; letter-spacing: 1px; }
.spill { position: absolute; inset: 0; z-index: 6; opacity: 0; mix-blend-mode: overlay; }
#vignette { position: absolute; inset: 0; z-index: 7; background: radial-gradient(ellipse at 50% 45%, transparent 55%, #000a 110%); }
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="${duration}" data-width="${W}" data-height="${H}" data-fps="30">
<svg width="0" height="0" style="position:absolute"><defs>${defs}</defs></svg>
<div id="camera" data-layout-allow-overflow>
<div class="pan back" data-layout-allow-overflow><video id="source" class="clip" src="assets/source.mp4" ${timing} data-track-index="0" ${hasAudio ? 'data-has-audio="true"' : "muted"} playsinline></video></div>
${built.map((b) => b.html).join("\n")}
<div class="pan front" data-layout-allow-overflow><video id="cutout" class="clip" src="assets/cutout.webm" ${timing} data-track-index="3" data-layout-allow-occlusion muted playsinline></video></div>
${built.map((b) => b.spill).join("\n")}
</div>
<div id="vignette" data-layout-allow-occlusion></div>
<audio id="sfx" src="assets/sfx.wav" data-start="0" data-duration="${duration}" data-track-index="4" data-volume="${plan.effects ?? 0.7}"></audio>
</div>
<script>
const tl = gsap.timeline({ paused: true });
${camera.join("\n")}
${built.map((b) => b.js).join("\n")}
window.__timelines = window.__timelines || {};
window.__timelines["main"] = tl;
</script>
</body>
</html>
`,
);
console.log(`Built ${out}: ${built.length} visuals, ${W}x${H}, ${duration}s`);
