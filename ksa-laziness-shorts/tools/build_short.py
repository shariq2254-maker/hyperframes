"""Build one HyperFrames vertical short from a spec JSON.

usage: python3 build_short.py <spec.json> <out_dir> <source_video> <faces.json> <assets_dir>

spec = {
  "id": "short-01",
  "start": 312.0, "end": 360.5,           # seconds in the source
  "title_kn": "...", "title_en": "...",
  "captions": [ {"s": 312.2, "e": 316.0, "kn": "line one|line **two**", "en": "..."}, ... ]
}
Caption times are in source seconds; "|" splits Kannada strips, **x** highlights a keyword.
"""
import html, json, os, random, re, shutil, statistics, subprocess, sys

spec_path, out_dir, src, faces_path, assets_src = sys.argv[1:6]
spec = json.load(open(spec_path))
faces = json.load(open(faces_path))
gaze = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else []
GAZE_THR = float(os.environ.get("GAZE_THR", "1.5"))

W, H = 1080, 1920
SRC_W, SRC_H = 2560, 1440
BANNER_TOP = 1110          # burned-in lower-third starts here in the source
CROP = 1100                # square source crop -> 1080 panel (wider, less zoom)
PANEL_TOP = 300
EYE_TARGET = 940           # where the eye line lands on the 1920 canvas

start, end = float(spec["start"]), float(spec["end"])
dur = round(end - start, 3)

# ---- face-centred crop for this clip ---------------------------------------
pts = [f for f in faces if f[1] is not None and start <= f[0] <= end]
if pts:
    fx = statistics.median(p[1] for p in pts) * SRC_W
    ey = statistics.median(p[2] for p in pts) * SRC_H
else:
    fx, ey = 0.53 * SRC_W, 0.38 * SRC_H
scale = 1080 / CROP
x0 = int(min(max(fx - CROP * 0.30, 0), SRC_W - CROP))   # face left of centre: looking room on the side he faces
y0 = int(ey - (EYE_TARGET - PANEL_TOP) / scale)
y0 = min(max(y0, 0), BANNER_TOP - CROP)

os.makedirs(f"{out_dir}/assets/fonts", exist_ok=True)
os.makedirs(f"{out_dir}/compositions", exist_ok=True)
# ---- face-following crop: smoothed per-second face x -> sendcmd keyframes -------
FACE_POS = float(os.environ.get("FACE_POS", "0.36"))   # where the face sits across the crop
per = {int(f[0]): f[1] * SRC_W for f in faces if f[1] is not None}
xs, last = [], fx
for sec in range(int(start) - 3, int(end) + 4):
    last = per.get(sec, last); xs.append((sec, last))
def smooth(i, k=3):
    w = [v for _, v in xs[max(0, i - k):i + k + 1]]
    return sum(w) / len(w)
keys = [(sec, min(max(smooth(i) - CROP * FACE_POS, 0), SRC_W - CROP)) for i, (sec, _) in enumerate(xs)]
os.makedirs(f"{out_dir}/assets", exist_ok=True)
cmd_lines = []
t = 0.0
while t <= dur + 0.01:
    src_t = start + t
    a = max(k for k in keys if k[0] <= src_t) if any(k[0] <= src_t for k in keys) else keys[0]
    b = min((k for k in keys if k[0] > src_t), default=a)
    xv = a[1] if b[0] == a[0] else a[1] + (b[1] - a[1]) * (src_t - a[0]) / (b[0] - a[0])
    cmd_lines.append(f"{t:.3f} crop x {int(xv)};")
    t += 1 / 24
cmd_path = f"{out_dir}/../.crop-{spec['id']}.cmd"
open(cmd_path, "w").write("\n".join(cmd_lines))
x0 = int(cmd_lines[0].split()[-1].rstrip(";"))
clip = f"{out_dir}/assets/speaker.mp4"
if not os.path.exists(clip) or spec.get("recut"):
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-ss", f"{start}", "-t", f"{dur}", "-i", src,
        "-vf", f"fps=24,sendcmd=f='{cmd_path}',crop={CROP}:{CROP}:{x0}:{y0},scale=1080:1080:flags=lanczos",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-g", "24", "-pix_fmt", "yuv420p",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        clip], check=True)
for f in os.listdir(assets_src):
    shutil.copy(f"{assets_src}/{f}", f"{out_dir}/assets/" + ("fonts/" if f.endswith(".woff2") else "") + f)

# ---- helpers -----------------------------------------------------------------
rng = random.Random(spec["id"])

def torn(jag=7, steps=18):
    """Deterministic torn-paper clip-path (top and bottom edges jagged)."""
    top = [(i * 100 / steps, rng.uniform(0, jag)) for i in range(steps + 1)]
    bot = [(100 - i * 100 / steps, 100 - rng.uniform(0, jag)) for i in range(steps + 1)]
    return "polygon(" + ",".join(f"{x:.1f}% {y:.1f}%" for x, y in top + bot) + ")"

def kn_markup(line):
    out, last = [], 0
    for m in re.finditer(r"\*\*(.+?)\*\*", line):
        out.append(html.escape(line[last:m.start()]))
        out.append(f'<mark>{html.escape(m.group(1))}</mark>')
        last = m.end()
    out.append(html.escape(line[last:]))
    return "".join(out)

E = html.escape

# ---- captions sub-composition ------------------------------------------------
cap_html, cap_js = [], []
for i, c in enumerate(spec["captions"]):
    s = round(max(float(c["s"]) - start, 0.15), 3)
    e = round(min(float(c["e"]) - start, dur - 0.05), 3)
    if e - s < 0.4:
        continue
    strips = "".join(
        f'<div class="strip" id="cap-{i}-s{j}" style="clip-path:{torn(5)};--tilt:{rng.uniform(-1.6,1.6):.2f}deg">'
        f'<span class="kn">{kn_markup(line)}</span></div>'
        for j, line in enumerate(c["kn"].split("|")))
    cap_html.append(
        f'<div class="cap clip" data-layout-allow-safe-zone id="cap-{i}" data-start="{s}" data-duration="{round(e-s,3)}" data-track-index="0">'
        f'<div class="cap-in" id="cap-{i}-in">{strips}<div class="en" id="cap-{i}-en">{E(c["en"])}</div></div></div>')
    has_mark = "**" in c["kn"]
    cap_js.append(f"""
      tl.fromTo("#cap-{i} .strip", {{ y: 26, opacity: 0, rotation: -3 }}, {{ y: 0, opacity: 1, rotation: 0, duration: 0.32, ease: "back.out(1.6)", stagger: 0.07 }}, {s});
      tl.fromTo("#cap-{i}-en", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.25, ease: "power2.out" }}, {s + 0.12});
      {f'tl.fromTo("#cap-{i} mark", {{ backgroundSize: "0% 100%" }}, {{ backgroundSize: "100% 100%", duration: 0.28, ease: "power2.out" }}, {s + 0.22});' if has_mark else ''}
      tl.to("#cap-{i}-in", {{ opacity: 0, duration: 0.12, ease: "power2.in" }}, {round(e - 0.12, 3)});""")

captions = f"""<template>
  <style>
    @font-face {{ font-family: "Anek Kannada"; font-weight: 800; src: url("assets/fonts/anek-kannada-kn.woff2") format("woff2"); unicode-range: U+0C80-0CFF, U+200C-200D, U+25CC; }}
    @font-face {{ font-family: "Anek Kannada"; font-weight: 800; src: url("assets/fonts/anek-kannada-latin.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2000-206F; }}
    @font-face {{ font-family: "Archivo"; font-weight: 100 900; src: url("assets/fonts/archivo-latin.woff2") format("woff2"); }}
    #root {{ position: absolute; inset: 0; }}
    .cap {{ position: absolute; left: 0; top: 1262px; width: 1080px; overflow: visible; }}
    .cap-in {{ display: flex; flex-direction: column; align-items: center; gap: 10px; }}
    .strip {{ background: #f4efe2; padding: 14px 30px 10px; transform: rotate(var(--tilt)); box-shadow: 0 6px 0 rgba(0,0,0,.25); max-width: 960px; }}
    .kn {{ font-family: "Anek Kannada", sans-serif; font-weight: 800; font-size: 58px; line-height: 1.12; color: #16130f; white-space: nowrap; }}
    mark {{ color: #16130f; background: linear-gradient(#f5d21b, #f5d21b) no-repeat left center / 100% 100%; padding: 0 6px; }}
    .en {{ font-family: "Archivo", sans-serif; font-weight: 700; font-size: 30px; color: #fff; text-align: center; max-width: 900px; margin-top: 6px; text-shadow: 0 2px 6px rgba(0,0,0,.85); }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
    {"".join(cap_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});{"".join(cap_js)}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""

# ---- title sub-composition ---------------------------------------------------
title = f"""<template>
  <style>
    @font-face {{ font-family: "Anek Kannada"; font-weight: 800; src: url("assets/fonts/anek-kannada-kn.woff2") format("woff2"); unicode-range: U+0C80-0CFF, U+200C-200D, U+25CC; }}
    @font-face {{ font-family: "Anek Kannada"; font-weight: 800; src: url("assets/fonts/anek-kannada-latin.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2000-206F; }}
    @font-face {{ font-family: "Archivo"; font-weight: 100 900; src: url("assets/fonts/archivo-latin.woff2") format("woff2"); }}
    #root {{ position: absolute; inset: 0; }}
    #title-card {{ position: absolute; left: 0; top: 276px; width: 1080px; display: flex; flex-direction: column; align-items: center; overflow: visible; }}
    #title-paper {{ background: #f5d21b; padding: 20px 44px 16px; clip-path: {torn(6)}; transform: rotate(-1.5deg); box-shadow: 0 8px 0 rgba(0,0,0,.3); text-align: center; max-width: 980px; }}
    #title-kn {{ font-family: "Anek Kannada", sans-serif; font-weight: 800; font-size: 64px; line-height: 1.1; color: #141210; white-space: nowrap; }}
    #title-en {{ font-family: "Archivo", sans-serif; font-weight: 900; font-size: 30px; letter-spacing: .06em; text-transform: uppercase; color: #141210; margin-top: 4px; }}
    #title-tag {{ margin-top: 14px; background: #141210; color: #f4efe2; font-family: "Archivo", sans-serif; font-weight: 800; font-size: 22px; letter-spacing: .08em; text-transform: uppercase; padding: 8px 18px; transform: rotate(1.2deg); clip-path: {torn(8, 10)}; }}
  </style>
  <div id="root" data-composition-id="title" data-width="{W}" data-height="{H}">
    <div id="title-card" class="clip" data-layout-allow-safe-zone data-start="0" data-duration="{dur}" data-track-index="0">
      <div id="title-paper">
        <div id="title-kn">{"".join(f'<div class="tl">{E(t)}</div>' for t in spec["title_kn"].split("|"))}</div>
        <div id="title-en" data-var-text="titleEn">{E(spec["title_en"])}</div>
      </div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#title-paper", {{ scale: 1.08, rotation: -4 }}, {{ scale: 1, rotation: -1.5, duration: 0.45, ease: "back.out(2)" }}, 0);
    window.__timelines["title"] = tl;
  </script>
</template>
"""


OUTRO = 6.0
outro = f"""<template>
  <style>
    @font-face {{ font-family: "Anek Kannada"; font-weight: 800; src: url("assets/fonts/anek-kannada-kn.woff2") format("woff2"); unicode-range: U+0C80-0CFF, U+200C-200D, U+25CC; }}
    @font-face {{ font-family: "Anek Kannada"; font-weight: 800; src: url("assets/fonts/anek-kannada-latin.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2000-206F; }}
    @font-face {{ font-family: "Archivo"; font-weight: 100 900; src: url("assets/fonts/archivo-latin.woff2") format("woff2"); }}
    #root {{ position: absolute; inset: 0; }}
    #outro-bg {{ position: absolute; inset: 0; background: radial-gradient(120% 60% at 50% 42%, #2a2a2e 0%, #1b1b1e 55%, #121214 100%); }}
    #outro-logo {{ position: absolute; left: 222px; top: 190px; width: 636px; height: 240px; }}
    #outro-share {{ position: absolute; left: 0; top: 460px; width: 1080px; display: flex; justify-content: center; }}
    #outro-share-p {{ background: #f5d21b; padding: 18px 44px 14px; clip-path: {torn(6)}; transform: rotate(-1.5deg); text-align: center; }}
    #outro-share-kn {{ font-family: "Anek Kannada", sans-serif; font-weight: 800; font-size: 60px; line-height: 1.1; color: #141210; white-space: nowrap; }}
    #outro-share-en {{ font-family: "Archivo", sans-serif; font-weight: 900; font-size: 28px; letter-spacing: .06em; color: #141210; }}
    #outro-ig {{ position: absolute; left: 130px; top: 670px; width: 380px; background: #f4efe2; padding: 18px; transform: rotate(-2deg); box-shadow: 0 10px 0 rgba(0,0,0,.35); text-align: center; }}
    #outro-ig img {{ width: 344px; height: 344px; display: block; }}
    #outro-apps {{ position: absolute; left: 570px; top: 670px; width: 380px; background: #f4efe2; padding: 18px; transform: rotate(2deg); box-shadow: 0 10px 0 rgba(0,0,0,.35); text-align: center; }}
    #outro-apps .qr {{ width: 220px; height: 220px; display: block; margin: 0 auto 10px; }}
    #outro-apps .tile {{ width: 168px; height: auto; display: inline-block; margin: 0 2px; vertical-align: middle; }}
    #outro-socials {{ position: absolute; left: 40px; top: 1150px; width: 1000px; height: 86px; mix-blend-mode: screen; }}
    .o-cap {{ font-family: "Archivo", sans-serif; font-weight: 900; font-size: 24px; letter-spacing: .05em; color: #141210; margin-top: 12px; }}
    .o-kn {{ font-family: "Anek Kannada", sans-serif; font-weight: 800; font-size: 30px; color: #141210; margin-top: 6px; }}
  </style>
  <div id="root" data-composition-id="outro" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
    <div id="outro-bg"></div>
    <img id="outro-logo" class="clip" data-start="0" data-duration="{OUTRO}" data-track-index="0" src="assets/ksa-logo-combined.png" alt="Karnataka Salafi Association Riyadh Unit and KSA Youth logo" />
    <div id="outro-share" class="clip" data-start="0" data-duration="{OUTRO}" data-track-index="1"><div id="outro-share-p"><div id="outro-share-kn">ಈ ಸಂದೇಶವನ್ನು ಹಂಚಿಕೊಳ್ಳಿ</div><div id="outro-share-en">SHARE THIS REMINDER</div></div></div>
    <div id="outro-ig" class="clip" data-start="0" data-duration="{OUTRO}" data-track-index="2"><img src="assets/ig-qr.png" alt="Instagram QR code: @ALNOORMEDIAKSA" /><div class="o-cap">FOLLOW ON INSTAGRAM</div><div class="o-kn">ಸ್ಕ್ಯಾನ್ ಮಾಡಿ</div></div>
    <div id="outro-apps" class="clip" data-start="0" data-duration="{OUTRO}" data-track-index="3"><img class="qr" src="assets/app-qr.png" alt="QR code to download the Quran in Kannada and Hisnul Muslim apps" /><img class="tile" src="assets/app-quran.png" alt="Quran in Kannada app" /><img class="tile" src="assets/app-hisnul.png" alt="Hisnul Muslim app" /><div class="o-cap">FREE QUR'AN &amp; DUA APPS</div><div class="o-kn">ಉಚಿತ ಡೌನ್‌ಲೋಡ್</div></div>
    <img id="outro-socials" class="clip" data-start="0" data-duration="{OUTRO}" data-track-index="4" src="assets/socials.png" alt="YouTube and Instagram: ALNOORMEDIAKSA. Facebook: KSA Riyadh Unit" />
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#outro-socials", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4, ease: "power2.out" }}, 1.5);
    tl.fromTo("#outro-bg", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.35, ease: "power2.out" }}, 0);
    tl.fromTo("#outro-logo", {{ opacity: 0, y: -30 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }}, 0.2);
    tl.fromTo("#outro-share-p", {{ scale: 1.15, rotation: -5, opacity: 0 }}, {{ scale: 1, rotation: -1.5, opacity: 1, duration: 0.45, ease: "back.out(2)" }}, 0.5);
    tl.fromTo("#outro-ig", {{ y: 80, opacity: 0, rotation: -6 }}, {{ y: 0, opacity: 1, rotation: -2, duration: 0.5, ease: "back.out(1.6)" }}, 0.9);
    tl.fromTo("#outro-apps", {{ y: 80, opacity: 0, rotation: 6 }}, {{ y: 0, opacity: 1, rotation: 2, duration: 0.5, ease: "back.out(1.6)" }}, 1.1);
    tl.fromTo("#outro-share-p", {{ scale: 1 }}, {{ scale: 1.04, duration: 0.3, ease: "power2.inOut", yoyo: true, repeat: 1, immediateRender: false }}, 3.2);
    window.__timelines["outro"] = tl;
  </script>
</template>
"""

# ---- eye-contact push-ins ---------------------------------------------------
part = spec.get("part", 1)
SERIES = os.environ.get("SERIES", "1") != "0"
seq = [g for g in gaze if start <= g[0] <= end]
def looking(i):
    win = [g[1] for g in seq[max(0, i - 2):i + 3] if g[1] is not None]
    return bool(win) and statistics.median(win) <= GAZE_THR
states = [(round(g[0] - start, 2), looking(i)) for i, g in enumerate(seq)]
runs = []
for t, st in states:
    if runs and runs[-1][1] == st: runs[-1][2] = t + 0.5
    else: runs.append([t, st, t + 0.5])
# drop eye-contact runs under 2.5 s, then merge neighbours
runs = [r for r in runs if r[1] and r[2] - r[0] >= 2.5]
eye_share = sum(r[2] - r[0] for r in runs) / dur if dur else 0
push = ['      tl.set("#frame", {{ scale: 1, transformOrigin: "50% 59%" }}, 0);'.replace("{{", "{").replace("}}", "}")]
for a, _, b in runs:
    a = max(a, 0.0); b = min(b, dur)
    push.append(f'      tl.to("#frame", {{ scale: 1.04, duration: 0.7, ease: "power2.inOut" }}, {round(a, 2)});')
    push.append(f'      tl.to("#frame", {{ scale: 1, duration: 0.7, ease: "power2.inOut" }}, {round(max(b - 0.7, a + 0.7), 2)});')
push_js = "\n".join(push)

# ---- root ----------------------------------------------------------------------
grain = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'>"
         "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' seed='7'/>"
         "<feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .09 0'/></filter>"
         "<rect width='300' height='300' filter='url(%23n)'/></svg>")
index = f"""<!doctype html>
<html lang="kn">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="assets/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #1b1b1e; }}
      #root {{ width: 100%; height: 100%; position: relative; }}
      #ground {{ position: absolute; inset: 0; background:
          radial-gradient(120% 60% at 50% 42%, #2a2a2e 0%, #1b1b1e 55%, #121214 100%); }}
      #grain {{ position: absolute; inset: 0; background-image: url("{grain}"); background-size: 300px 300px; }}
      #frame {{ position: absolute; left: 0; top: {PANEL_TOP}px; width: 1080px; height: 1080px; overflow: hidden;
          -webkit-mask-image: linear-gradient(to bottom, transparent 0, #000 110px, #000 760px, transparent 1080px);
                  mask-image: linear-gradient(to bottom, transparent 0, #000 110px, #000 760px, transparent 1080px); }}
      #brand-logo {{ position: absolute; left: {44 if SERIES else 323}px; top: {98 if SERIES else 92}px; width: {397 if SERIES else 434}px; height: {150 if SERIES else 164}px; }}
      #series {{ position: absolute; left: 470px; top: 104px; width: 570px; display: flex; flex-direction: column; align-items: flex-start; gap: 8px; }}
      #series-shorts {{ background: #c8281d; color: #fff; font-family: "Archivo", sans-serif; font-weight: 900; font-size: 30px; letter-spacing: .1em; padding: 4px 16px 6px; transform: rotate(-1.5deg); }}
      #series-kn {{ background: #f4efe2; color: #141210; font-family: "Anek Kannada", sans-serif; font-weight: 800; font-size: 34px; line-height: 1.15; padding: 6px 16px 2px; transform: rotate(1deg); white-space: nowrap; }}
      #series-kn b {{ background: #f5d21b; padding: 0 8px; font-weight: 800; }}
      #series-en {{ color: #f4efe2; font-family: "Archivo", sans-serif; font-weight: 800; font-size: 22px; letter-spacing: .12em; padding-left: 4px; }}
      @font-face {{ font-family: "Anek Kannada"; font-weight: 800; src: url("assets/fonts/anek-kannada-kn.woff2") format("woff2"); unicode-range: U+0C80-0CFF, U+200C-200D, U+25CC; }}
      @font-face {{ font-family: "Anek Kannada"; font-weight: 800; src: url("assets/fonts/anek-kannada-latin.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2000-206F; }}
      #speaker-tag {{ position: absolute; left: 0; top: 1652px; width: 1080px; text-align: center; }}
      #speaker-tag span {{ display: inline-block; background: #141210; color: #f4efe2; font-family: "Archivo", sans-serif; font-weight: 800; font-size: 26px; letter-spacing: .08em; text-transform: uppercase; padding: 10px 22px; transform: rotate(-1deg); }}
      #socials {{ position: absolute; left: 40px; top: 1758px; width: 1000px; height: 86px; mix-blend-mode: screen; }}
      @font-face {{ font-family: "Archivo"; font-weight: 100 900; src: url("assets/fonts/archivo-latin.woff2") format("woff2"); }}
      #speaker {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1080px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{round(dur + OUTRO, 3)}" data-width="{W}" data-height="{H}">
      <div id="ground"></div>
      <div id="frame">
        <video id="speaker" class="clip" src="assets/speaker.mp4" data-start="0" data-duration="{dur}" data-track-index="0" data-has-audio="true" playsinline></video>
      </div>
      <div id="grain"></div>
      <img id="brand-logo" src="assets/ksa-logo-combined.png" alt="Karnataka Salafi Association Riyadh Unit and KSA Youth logo" />
      {"" if SERIES else "<!--"}<div id="series" class="clip" data-start="0" data-duration="{dur}" data-track-index="5" data-layout-allow-safe-zone>
        <div id="series-shorts">SHORTS</div>
        <div id="series-kn">ಸೋಮಾರಿತನ ಸರಣಿ · <b>ಭಾಗ {part}</b></div>
        <div id="series-en">LAZINESS SERIES · PART {part}</div>
      </div>{"" if SERIES else "-->"}
      <div id="speaker-tag" class="clip" data-start="0" data-duration="{dur}" data-track-index="4" data-layout-allow-safe-zone><span>{E(spec.get("speaker", "Ustadh Hisham Al-Hikami"))}</span></div>
      <img id="socials" src="assets/socials.png" alt="YouTube and Instagram: ALNOORMEDIAKSA. Facebook: KSA Riyadh Unit" />
      <div id="title" data-composition-id="title" data-composition-src="compositions/title.html" data-start="0" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{dur}" data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}"></div>
      <div id="outro" data-composition-id="outro" data-composition-src="compositions/outro.html" data-start="{dur}" data-duration="{OUTRO}" data-track-index="3" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index: 5"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{push_js}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{out_dir}/index.html", "w").write(index)
open(f"{out_dir}/compositions/title.html", "w").write(title)
open(f"{out_dir}/compositions/captions.html", "w").write(captions)
open(f"{out_dir}/compositions/outro.html", "w").write(outro)
print(json.dumps({"id": spec["id"], "dur": dur, "crop": [x0, y0, CROP], "faces": len(pts), "eye_contact": round(eye_share, 2), "pushins": len(runs)}))
