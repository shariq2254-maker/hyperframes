#!/usr/bin/env node
// Builds a HyperFrames project that shows animated visuals BEHIND a speaker, timed to their words.
//
//   node build.mjs --video talk.mp4 --cues cues.json --out my-project [--cutout cutout.webm]
//
// Without --cutout it makes one with `hyperframes remove-background` (slow on a CPU).
import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, extname, join, resolve } from "node:path";
import { parseArgs } from "node:util";
import { visuals } from "./visuals.mjs";

const { values: args } = parseArgs({
  options: {
    video: { type: "string" },
    cues: { type: "string" },
    out: { type: "string" },
    cutout: { type: "string" },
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

// The matte model punches holes in the speaker where a microphone crosses the face. Fill the
// gaps that are both enclosed by the speaker and small, from the source picture.
const fillHoles = (from, to) => {
  const times = (name) => `${name},`.repeat(8);
  run("ffmpeg", [
    ...["-v", "error", "-y", "-i", source, "-c:v", "libvpx-vp9", "-i", from, "-filter_complex"],
    `[1:v]alphaextract,format=gray,split=3[keep][a][b];
     [a]scale=296:180,${times("dilation")}${times("erosion")}scale=${width}:${height},format=gray[closed];
     [b]pad=iw+4:ih+4:2:2:black,lut=y='if(gt(val,235),255,0)',floodfill=x=0:y=0:s0=0:d0=255,negate,crop=iw-4:ih-4:2:2,dilation,dilation,format=gray[holes];
     [closed][holes]blend=all_mode=darken[fill];[keep][fill]blend=all_mode=lighten[alpha];
     [0:v][alpha]alphamerge,format=yuva420p[out]`,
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
  fillHoles(raw, cutout);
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

const cues = JSON.parse(readFileSync(args.cues, "utf8"));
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
  const length = Math.round((cue.end - cue.start) * 100) / 100;
  const { html, js, full = false } = make(cue, `#${id}`, cue.start, length);
  // x, y: centre of the visual as a share of the frame; size: its height as a share of the frame.
  const { x = 0.16, y = 0.55, size = 0.8 } = cue;
  const h = size * height;
  const w =
    cue.visual === "image"
      ? h
      : h * (/viewBox="0 0 (\d+) (\d+)"/.exec(html) ?? [0, 1, 1]).slice(1).reduce((a, b) => a / b);
  const box = full
    ? `left:0;top:0;width:${width}px;height:${height}px;z-index:2`
    : `left:${(x * width - w / 2).toFixed(1)}px;top:${(y * height - h / 2).toFixed(1)}px;width:${w.toFixed(1)}px;height:${h.toFixed(1)}px;z-index:3`;
  js.push(
    `tl.to("#${id} .fade",{opacity:0,duration:.25,ease:"power1.in"},${(cue.end - 0.27).toFixed(2)});`,
  );
  return {
    html: `<div id="${id}" class="clip visual" data-start="${cue.start}" data-duration="${length}" data-track-index="${full ? 1 : 2}" data-track-kind="graphics" data-layout-allow-overflow data-layout-allow-overlap style="${box}"><div class="fade"><div class="art">${html}</div></div></div>`,
    js: js.join("\n"),
  };
});

const timing = `data-start="0" data-media-start="0" data-duration="${duration}"`;
writeFileSync(
  join(out, "index.html"),
  `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=${width}, height=${height}">
<title>Word visuals</title>
<script src="assets/gsap.min.js"></script>
<style>
html, body { margin: 0; background: #000; }
#root { position: relative; width: ${width}px; height: ${height}px; overflow: hidden; background: #000; }
#root video { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
#source { z-index: 1; }
#cutout { z-index: 5; }
.visual { position: absolute; }
.fade, .art { width: 100%; height: 100%; }
.visual text { font-family: Oswald; font-weight: 700; letter-spacing: 1px; }
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="${duration}" data-width="${width}" data-height="${height}" data-fps="30">
<svg width="0" height="0" style="position:absolute"><defs><filter id="wv-blur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="22"/></filter></defs></svg>
<video id="source" class="clip" src="assets/source.mp4" ${timing} data-track-index="0" ${hasAudio ? 'data-has-audio="true"' : "muted"} playsinline></video>
${built.map((b) => b.html).join("\n")}
<video id="cutout" class="clip" src="assets/cutout.webm" ${timing} data-track-index="3" data-layout-allow-occlusion muted playsinline></video>
</div>
<script>
const tl = gsap.timeline({ paused: true });
${built.map((b) => b.js).join("\n")}
window.__timelines = window.__timelines || {};
window.__timelines["main"] = tl;
</script>
</body>
</html>
`,
);
console.log(`Built ${out}: ${built.length} visuals, ${width}x${height}, ${duration}s`);
