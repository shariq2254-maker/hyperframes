"""Build one short in the "keyword card" style (v2).

usage: python3 build_v2.py <spec.json> <out_dir> <source_video> <faces.json> <assets_dir>
env:   SERIES=1 (default) shows the series tag at the top; SERIES=0 hides it.

Layout (1080x1920): big keyword beat on top, the speaker in a wide 16:9 window,
and a branding card at the bottom (logo at its original proportions, name,
KSA Youth / Alnoor Media, Follow button, social handles). Then a follow end card.
"""
import html, json, os, re, shutil, statistics, subprocess, sys

spec_path, out_dir, src, faces_path, assets_src = sys.argv[1:6]
spec = json.load(open(spec_path))
faces = json.load(open(faces_path))
SERIES = os.environ.get("SERIES", "1") != "0"
KANNADA = os.environ.get("KANNADA", "0") != "0"
KWMODE = os.environ.get("KWMODE", "1") != "0"
E = html.escape

W, H = 1080, 1920
SRC_W, SRC_H = 2560, 1440
CW, CH = 1800, 1012          # 16:9 source crop: stays above the burned-in banner and logo
FACE_POS = 0.44              # face a little left of centre: room on the side he faces
X_MIN = 480                  # keep the source's corner logo out of frame
VID_W, VID_H = 1040, 584
OUTRO = 6.0

start, end = float(spec["start"]), float(spec["end"])
dur = round(end - start, 3)
part = int(spec.get("part", int(re.sub(r"\D", "", spec["id"]) or 1)))

os.makedirs(f"{out_dir}/assets/fonts", exist_ok=True)

# ---- speaker clip: wide 16:9 window that follows the face gently ------------
per = {int(f[0]): f[1] * SRC_W for f in faces if f[1] is not None}
pts = [v for k, v in per.items() if start <= k <= end]
fx = statistics.median(pts) if pts else 0.5 * SRC_W
xs, last = [], fx
for sec in range(int(start) - 4, int(end) + 5):
    last = per.get(sec, last); xs.append((sec, last))
def smooth(i, k=4):
    w = [v for _, v in xs[max(0, i - k):i + k + 1]]
    return sum(w) / len(w)
keys = [(sec, min(max(smooth(i) - CW * FACE_POS, X_MIN), SRC_W - CW)) for i, (sec, _) in enumerate(xs)]
cmd, t = [], 0.0
while t <= dur + 0.01:
    st = start + t
    a = max((k for k in keys if k[0] <= st), default=keys[0])
    b = min((k for k in keys if k[0] > st), default=a)
    xv = a[1] if b[0] == a[0] else a[1] + (b[1] - a[1]) * (st - a[0]) / (b[0] - a[0])
    cmd.append(f"{t:.3f} crop x {int(xv)};")
    t += 1 / 24
cmd_path = f"{out_dir}/../.crop-v2-{spec['id']}.cmd"
open(cmd_path, "w").write("\n".join(cmd))
x0 = int(cmd[0].split()[-1].rstrip(";"))
clip = f"{out_dir}/assets/speaker.mp4"
if not os.path.exists(clip) or spec.get("recut"):
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-ss", f"{start}", "-t", f"{dur}", "-i", src,
        "-vf", f"fps=24,sendcmd=f='{cmd_path}',crop={CW}:{CH}:{x0}:0,scale={VID_W}:{VID_H}:flags=lanczos",
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-g", "24", "-pix_fmt", "yuv420p",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        clip], check=True)
for f in os.listdir(assets_src):
    p = f"{assets_src}/{f}"
    if os.path.isfile(p):
        shutil.copy(p, f"{out_dir}/assets/" + ("fonts/" if f.endswith(".woff2") else "") + f)

# ---- icons (24px line icons, drawn white inside the teal circle) ------------
ICONS = {
    "question": '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.2a2.6 2.6 0 0 1 5 1c0 1.8-2.5 2.2-2.5 3.8"/><circle cx="12" cy="17.2" r=".6" fill="#fff"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
    "hourglass": '<path d="M7 3h10M7 21h10M8 3c0 5 8 5 8 9s-8 4-8 9M16 3c0 5-8 5-8 9s8 4 8 9"/>',
    "star": '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8L3.5 9.7l5.9-.8z"/>',
    "moon": '<path d="M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c1-4 4-6 7.5-6s6.5 2 7.5 6"/>',
    "heart": '<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.3 4.3 4.3 0 0 1 19.5 10C19.5 15.4 12 20 12 20z"/>',
    "ban": '<circle cx="12" cy="12" r="9"/><path d="M5.6 5.6l12.8 12.8"/>',
    "book": '<path d="M3 5.5c3-1.3 6-1.3 9 .5 3-1.8 6-1.8 9-.5V19c-3-1.3-6-1.3-9 .5-3-1.8-6-1.8-9-.5z"/><path d="M12 6v13.5"/>',
    "bulb": '<path d="M9 17.5h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2v.6h5v-.6c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z"/>',
    "bed": '<path d="M3 7v12M3 15h18v4M21 15v-3a3 3 0 0 0-3-3h-7v6"/><circle cx="7" cy="11.5" r="2"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2" fill="#fff"/>',
    "alert": '<path d="M12 3.5 2.8 19.5h18.4z"/><path d="M12 10v4.5"/><circle cx="12" cy="17" r=".6" fill="#fff"/>',
}
RULES = [
    (r"\?", "question"), (r"sleep|night|fajr|dawn|wake", "moon"), (r"bed|rest|comfort|lazy|laziness", "bed"),
    (r"death|die|grave", "hourglass"), (r"time|years?|old|age|hour|day|minute|o'clock", "clock"),
    (r"allah|blessing|prophet|reward|paradise|jannah", "star"), (r"heart|love|peace", "heart"),
    (r"plan|goal|start|form|work", "target"), (r"mind|think|brain|reason|intellect|ability", "bulb"),
    (r"don't|never|not|no |waste|lose|worse", "ban"), (r"quran|read|knowledge|learn|scholar|said", "book"),
    (r"we |you |people|man|person|someone", "user"),
]
def pick_icon(text, i):
    if text.get("icon"):
        return text["icon"]
    en = " " + text.get("en", "").lower() + " "
    for pat, name in RULES:
        if re.search(pat, en):
            return name
    return ["star", "bulb", "target", "heart"][i % 4]

def svg(name):
    return (f'<svg viewBox="0 0 24 24" width="58" height="58" fill="none" stroke="#fff" stroke-width="1.9" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>')

# ---- beats ------------------------------------------------------------------
def split_kn(kn):
    kn = kn.replace("|", " ").strip()
    m = re.search(r"\*\*(.+?)\*\*", kn)
    if not m:
        return "", kn, ""
    lead = kn[:m.start()].strip()
    tail = re.sub(r"\*\*", "", kn[m.end():]).strip()
    tail = tail.lstrip(" ,.;:—-…")
    if not re.search(r"[\u0C80-\u0CFF0-9A-Za-z]", tail):
        tail = ""
    return lead, m.group(1).strip(), tail

def kw_size(word):
    n = len(word)
    return 140 if n <= 6 else 116 if n <= 9 else 96 if n <= 13 else 80 if n <= 18 else 66

TITLE_END = 2.8
beats = []
tl_lines = spec["title_kn"].split("|")
beats.append({"s": 0.0, "e": None, "lead": tl_lines[0] if len(tl_lines) > 1 else "",
              "kw": tl_lines[-1], "tail": "", "en": spec["title_en"], "icon": spec.get("title_icon") or pick_icon({"en": spec["title_en"]}, 0)})
for i, c in enumerate(spec["captions"]):
    s = max(float(c["s"]) - start, TITLE_END)
    e = min(float(c["e"]) - start, dur)
    if e - s < 0.9:
        continue
    if KWMODE:
        if not c.get("kw_en"):
            continue
        if c.get("ks") is not None:
            s = max(float(c["ks"]) - start, TITLE_END)
    lead, kw, tail = split_kn(c["kn"])
    beats.append({"s": s, "e": e, "lead": lead, "kw": kw, "tail": tail, "en": c["en"], "kwen": c.get("kw_en", ""), "icon": pick_icon(c, i + 1)})
# each beat runs until the next one starts (no empty gaps on the card)
for j, b in enumerate(beats):
    b["e"] = beats[j + 1]["s"] if j + 1 < len(beats) else dur
    b["s"], b["e"] = round(b["s"], 3), round(b["e"], 3)

beat_html, beat_js = [], []
def kwen_size(t):
    n = max(len(w) for w in t.split())
    L = len(t)
    if L <= 7: return 168
    if L <= 11 and n <= 9: return 146
    if n <= 9 and L <= 20: return 128
    if n <= 11: return 112
    return 96
def en_size(t, first):
    n = len(t)
    base = 92 if n <= 22 else 80 if n <= 34 else 70 if n <= 50 else 62 if n <= 70 else 54
    return base + (6 if first and n <= 50 else 0)
for j, b in enumerate(beats):
    color = "#2c6b68" if j % 2 == 0 else "#a67c2e"
    d = round(b["e"] - b["s"], 3)
    if not KANNADA:
        beat_html.append(f"""
      <div class="beat clip" id="b{j}" data-start="{b['s']}" data-duration="{d}" data-track-index="2" data-layout-allow-safe-zone>
        <div class="ico" id="b{j}-ico">{svg(b['icon'])}</div>
        <div class="en big{' kwbig' if KWMODE and j else ''}" id="b{j}-en" style="font-size:{(kwen_size(b['kwen']) if KWMODE and j else en_size(b['en'], j == 0))}px;color:{color}">{E(b['kwen'] if KWMODE and j else b['en'])}</div>
        <div class="bar" id="b{j}-bar"></div>
      </div>""")
        s = b["s"]
        beat_js.append(f"""
      tl.fromTo("#b{j}-ico", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.42, ease: "back.out(2.2)" }}, {s});
      tl.fromTo("#b{j}-en", {{ y: 46, scale: 0.9, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.5, ease: "power4.out" }}, {s + 0.12:.3f});
      tl.fromTo("#b{j}-bar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.45, ease: "power3.inOut" }}, {s + 0.3:.3f});""")
        if j + 1 < len(beats):
            beat_js.append(f"""
      tl.to("#b{j} > *", {{ opacity: 0, y: -20, duration: 0.18, ease: "power2.in", stagger: 0.02 }}, {round(b['e'] - 0.24, 3)});""")
        continue
    beat_html.append(f"""
      <div class="beat clip" id="b{j}" data-start="{b['s']}" data-duration="{d}" data-track-index="2" data-layout-allow-safe-zone>
        <div class="ico" id="b{j}-ico">{svg(b['icon'])}</div>
        <div class="en" id="b{j}-en">{E(b['en'])}</div>
        <div class="bar" id="b{j}-bar"></div>
        {f'<div class="lead" id="b{j}-lead">{E(b["lead"])}</div>' if b['lead'] else ''}
        <div class="kw" id="b{j}-kw" style="font-size:{kw_size(b['kw'])}px;color:{color}">{E(b['kw'])}</div>
        {f'<div class="lead tail" id="b{j}-tail">{E(b["tail"])}</div>' if b['tail'] else ''}
      </div>""")
    s = b["s"]
    beat_js.append(f"""
      tl.fromTo("#b{j}-ico", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.42, ease: "back.out(2.2)" }}, {s});
      {f'tl.fromTo("#b{j}-lead", {{ y: 24, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.34, ease: "power3.out" }}, {s + 0.22:.3f});' if b['lead'] else ''}
      tl.fromTo("#b{j}-kw", {{ y: 46, scale: 0.86, opacity: 0 }}, {{ y: 0, scale: 1, opacity: 1, duration: 0.5, ease: "power4.out" }}, {s + 0.3:.3f});
      {f'tl.fromTo("#b{j}-tail", {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.3, ease: "power3.out" }}, {s + 0.42:.3f});' if b['tail'] else ''}
      tl.fromTo("#b{j}-bar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.45, ease: "power3.inOut" }}, {s + 0.16:.3f});
      tl.fromTo("#b{j}-en", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.32, ease: "power2.out" }}, {s + 0.08:.3f});""")
    if j + 1 < len(beats):
        beat_js.append(f"""
      tl.to("#b{j} > *", {{ opacity: 0, y: -20, duration: 0.18, ease: "power2.in", stagger: 0.02 }}, {round(b['e'] - 0.24, 3)});""")

# ---- social icons (small, coloured) ------------------------------------------
YT = '<svg viewBox="0 0 24 24" width="30" height="30"><rect x="1.5" y="5" width="21" height="14" rx="4" fill="#e62117"/><path d="M10 9l5 3-5 3z" fill="#fff"/></svg>'
IG = '<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="#c13584" stroke-width="2.2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".8" fill="#c13584"/></svg>'
FB = '<svg viewBox="0 0 24 24" width="30" height="30"><circle cx="12" cy="12" r="10.5" fill="#1877f2"/><path d="M13.3 19v-6h2l.3-2.4h-2.3V9.2c0-.7.2-1.1 1.2-1.1h1.2V6a16 16 0 0 0-1.8-.1c-1.8 0-3 1.1-3 3.1v1.6H9v2.4h1.9v6z" fill="#fff"/></svg>'
socials = (f'<span class="soc">{YT}{IG}<b>ALNOORMEDIAKSA</b></span>'
           f'<span class="soc">{FB}<b>KSA RIYADH UNIT</b></span>')

series_tag = (f'<div id="series" class="clip" data-start="0" data-duration="{dur}" data-track-index="5" data-layout-allow-safe-zone>'
              + (f'<span class="kn">ಸೋಮಾರಿತನ ಸರಣಿ · ಭಾಗ {part}</span>' if KANNADA else f'<span class="kn lat-pill">LAZINESS SERIES</span>') + '<span class="dot"></span>'
              + (f'<span class="lat">LAZINESS SERIES · PART {part}</span></div>' if KANNADA else f'<span class="lat lat-big">PART {part}</span></div>')) if SERIES else ""
follow_at = round(min(dur * 0.55, dur - 1.5), 2)

FONTS = """
      @font-face { font-family: "Anek Kannada"; font-weight: 800; src: url("assets/fonts/anek-kannada-kn.woff2") format("woff2"); unicode-range: U+0C80-0CFF, U+200C-200D, U+25CC; }
      @font-face { font-family: "Anek Kannada"; font-weight: 800; src: url("assets/fonts/anek-kannada-latin.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2000-206F; }
      @font-face { font-family: "Archivo"; font-weight: 100 900; src: url("assets/fonts/archivo-latin.woff2") format("woff2"); }"""

# 8-point star lattice, drawn once as an SVG tile
PATTERN = ("data:image/svg+xml;utf8," +
    "%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120'%3E"
    "%3Cg fill='none' stroke='%23b8945a' stroke-opacity='.16' stroke-width='2'%3E"
    "%3Crect x='38' y='38' width='44' height='44'/%3E%3Crect x='38' y='38' width='44' height='44' transform='rotate(45 60 60)'/%3E"
    "%3C/g%3E%3C/svg%3E")

index = f"""<!doctype html>
<html lang="kn">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="assets/gsap.min.js"></script>
    <style>{FONTS}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #f3e6cf; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden;
        background: radial-gradient(120% 70% at 50% 0%, #fbf3e3 0%, #f3e4c8 55%, #ead5b0 100%); }}
      #pattern {{ position: absolute; inset: 0; background-image: url("{PATTERN}"); background-size: 120px 120px; }}
      #series {{ position: absolute; left: 0; top: 54px; width: {W}px; display: flex; justify-content: center; align-items: center; gap: 16px; }}
      #series .kn {{ font-family: "Anek Kannada", sans-serif; font-weight: 800; font-size: 34px; color: #fff; background: #2c6b68; padding: 10px 22px 6px; border-radius: 40px; }}
      #series .dot {{ width: 10px; height: 10px; border-radius: 50%; background: #b8945a; }}
      #series .lat {{ font-family: "Archivo", sans-serif; font-weight: 800; font-size: 28px; letter-spacing: .12em; color: #2c6b68; }}
      .beat {{ position: absolute; left: 80px; top: 128px; width: 920px; height: 604px;
        display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; }}
      .ico {{ width: 104px; height: 104px; border-radius: 50%; background: #2c6b68; display: flex; align-items: center; justify-content: center;
        box-shadow: 0 10px 24px rgba(44,107,104,.28); margin-bottom: 18px; }}
      .lead {{ font-family: "Anek Kannada", sans-serif; font-weight: 800; font-size: 54px; line-height: 1.2; color: #3b3227; max-width: 900px; }}
      .tail {{ margin-top: 4px; }}
      .kw {{ font-family: "Anek Kannada", sans-serif; font-weight: 800; line-height: 1.12; letter-spacing: -.01em; max-width: 920px; margin-top: 6px; }}
      .en.kwbig {{ text-transform: uppercase; line-height: 1.0; letter-spacing: -.015em; }}
      .en.big {{ font-weight: 800; line-height: 1.12; letter-spacing: -.01em; max-width: 920px; text-wrap: balance; }}
      #series .lat-pill {{ font-family: "Archivo", sans-serif; font-size: 30px; letter-spacing: .08em; padding: 10px 24px; }}
      #end-kn.lat {{ font-family: "Archivo", sans-serif; font-size: 58px; }}
      #series .lat-big {{ font-size: 34px; }}
      .bar {{ width: 170px; height: 10px; border-radius: 6px; background: #b8945a; margin: 20px 0 18px; }}
      .en {{ font-family: "Archivo", sans-serif; font-weight: 800; font-size: 44px; line-height: 1.2; color: #1f4e4c; max-width: 900px; }}
      #vidbox {{ position: absolute; left: {(W - VID_W) // 2 - 7}px; top: 752px; width: {VID_W + 14}px; height: {VID_H + 14}px;
        border-radius: 30px; background: linear-gradient(135deg, #c9a35f, #8f6a2a); padding: 7px; box-shadow: 0 18px 40px rgba(80,55,20,.28); }}
      #speaker {{ position: absolute; left: {(W - VID_W) // 2}px; top: 759px; width: {VID_W}px; height: {VID_H}px; border-radius: 24px; object-fit: cover; }}
      #card {{ position: absolute; left: 30px; top: 1378px; width: 1020px; height: 220px; }}
      #logo {{ position: absolute; left: 0; top: 0; width: 370px; height: 140px; }}
      #info {{ position: absolute; left: 390px; top: 2px; width: 630px; }}
      #name {{ font-family: "Archivo", sans-serif; font-weight: 800; font-size: 34px; color: #1f4e4c; white-space: nowrap; }}
      #prog {{ height: 5px; background: rgba(166,124,46,.22); border-radius: 3px; margin: 10px 0 12px; overflow: hidden; }}
      #prog i {{ display: block; height: 100%; width: 100%; background: #a67c2e; transform-origin: left center; }}
      #row {{ display: flex; align-items: center; justify-content: space-between; }}
      #brand {{ font-family: "Archivo", sans-serif; font-weight: 800; font-size: 30px; color: #8a6521; white-space: nowrap; }}
      #brand em {{ font-style: normal; color: #2c6b68; }}
      #follow {{ position: relative; width: 188px; height: 58px; flex: none; border-radius: 34px; background: #1f4e4c; color: #fff;
        font-family: "Archivo", sans-serif; font-weight: 800; font-size: 28px; }}
      #follow span {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; }}
      #socials {{ position: absolute; left: 0; top: 162px; width: 1020px; display: flex; justify-content: center; gap: 56px; }}
      .soc {{ display: flex; align-items: center; gap: 6px; white-space: nowrap; }}
      .soc b {{ font-family: "Archivo", sans-serif; font-weight: 700; font-size: 28px; color: #3b3227; letter-spacing: .01em; margin-left: 4px; }}
      #end {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: flex-start; padding-top: 190px; text-align: center;
        background: radial-gradient(120% 70% at 50% 0%, #fbf3e3 0%, #f3e4c8 55%, #ead5b0 100%); }}
      #end .pat {{ position: absolute; inset: 0; background-image: url("{PATTERN}"); background-size: 120px 120px; }}
      #end > *:not(.pat) {{ position: relative; }}
      #end-logo {{ width: 640px; height: 242px; }}
      #end-kn {{ font-family: "Anek Kannada", sans-serif; font-weight: 800; font-size: 60px; color: #2c6b68; margin-top: 40px; }}
      #end-en {{ font-family: "Archivo", sans-serif; font-weight: 800; font-size: 40px; color: #8a6521; margin-top: 6px; }}
      #end-pill {{ font-family: "Archivo", sans-serif; font-weight: 800; font-size: 30px; color: #fff; background: #1f4e4c; border-radius: 40px; padding: 14px 34px; margin: 34px 0 30px; }}
      #end-qr {{ width: 440px; height: 438px; border-radius: 28px; background: #fff; padding: 18px; box-shadow: 0 16px 36px rgba(80,55,20,.22); }}
      #end-qr img {{ width: 100%; height: 100%; }}
      #end-soc {{ display: flex; gap: 30px; margin-top: 40px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{round(dur + OUTRO, 3)}" data-width="{W}" data-height="{H}">
      <div id="pattern"></div>
      {series_tag}
      {"".join(beat_html)}
      <div id="vidbox"></div>
      <video id="speaker" class="clip" src="assets/speaker.mp4" data-start="0" data-duration="{dur}" data-track-index="0" data-has-audio="true" playsinline></video>
      <div id="card" class="clip" data-start="0" data-duration="{dur}" data-track-index="3" data-layout-allow-safe-zone>
        <img id="logo" src="assets/ksa-logo-dark.png" alt="KSA Riyadh and KSA Youth" />
        <div id="info">
          <div id="name">{E(spec.get("speaker", "Ustadh Hisham Al-Hikami"))}</div>
          <div id="prog"><i id="prog-fill"></i></div>
          <div id="row">
            <div id="brand">KSA <em>Youth</em> · Alnoor Media</div>
            <div id="follow"><span id="f1">+ Follow</span><span id="f2" style="opacity:0">Following ✓</span></div>
          </div>
        </div>
        <div id="socials">{socials}</div>
      </div>
      <div id="end" class="clip" data-start="{dur}" data-duration="{OUTRO}" data-track-index="4" data-layout-allow-safe-zone>
        <div class="pat"></div>
        <img id="end-logo" src="assets/ksa-logo-dark.png" alt="KSA Riyadh and KSA Youth" />
        <div id="end-kn"{"" if KANNADA else " class=\"lat\""}>{"ಈ ಸಂದೇಶವನ್ನು ಹಂಚಿಕೊಳ್ಳಿ" if KANNADA else "Share this reminder"}</div>
        <div id="end-en">Follow KSA Youth · Alnoor Media</div>
        <div id="end-pill">Scan to follow us</div>
        <div id="end-qr"><img src="assets/ig-qr.png" alt="Instagram QR ALNOORMEDIAKSA" /></div>
        <div id="end-soc">{socials}</div>
      </div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#vidbox, #speaker", {{ y: 60, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.6, ease: "power3.out" }}, 0);
      tl.fromTo("#card", {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }}, 0.15);
      {'tl.fromTo("#series", { y: -30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "power3.out" }, 0.1);' if SERIES else ''}
      tl.fromTo("#prog-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur}, ease: "none" }}, 0);
      tl.to("#follow", {{ scale: 0.9, duration: 0.12, ease: "power2.in" }}, {follow_at});
      tl.to("#follow", {{ scale: 1, backgroundColor: "#a67c2e", duration: 0.3, ease: "back.out(2.5)" }}, {follow_at + 0.12:.2f});
      tl.to("#f1", {{ opacity: 0, duration: 0.15 }}, {follow_at + 0.1:.2f});
      tl.to("#f2", {{ opacity: 1, duration: 0.2 }}, {follow_at + 0.15:.2f});{"".join(beat_js)}
      tl.fromTo("#end-logo", {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }}, {dur + 0.05:.3f});
      tl.fromTo("#end-kn", {{ y: 30, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.4, ease: "power3.out" }}, {dur + 0.25:.3f});
      tl.fromTo("#end-en", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.4, ease: "power3.out" }}, {dur + 0.4:.3f});
      tl.fromTo("#end-pill", {{ scale: 0.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.45, ease: "back.out(2)" }}, {dur + 0.6:.3f});
      tl.fromTo("#end-qr", {{ y: 50, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.55, ease: "power3.out" }}, {dur + 0.8:.3f});
      tl.fromTo("#end-soc", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, {dur + 1.1:.3f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

# ---- colour theme: one per part ---------------------------------------------
# keys: bg1 bg2 bg3 primary primaryDark accent accentDark bar text en
THEMES = [
    ("Cream & Teal",     "#fbf3e3", "#f3e4c8", "#ead5b0", "#2c6b68", "#1f4e4c", "#a67c2e", "#8a6521", "#b8945a", "#3b3227", "#6a5737"),
    ("Mint & Copper",    "#f2f9f3", "#dcefe1", "#c6e3cd", "#1e6b45", "#144d31", "#a85a1c", "#8a4914", "#cf8a42", "#24332a", "#4f5f52"),
    ("Sky & Coral",      "#f1f6fc", "#dce8f6", "#c6d8ef", "#1d4f91", "#143a6b", "#b2432c", "#933522", "#e0a33a", "#1f2a3a", "#45556b"),
    ("Rose & Teal",      "#fdf3f3", "#f6dfdf", "#eecaca", "#8e2f4a", "#6b2238", "#2c6b68", "#1f4e4c", "#c98a5a", "#3a2429", "#6a4b52"),
    ("Lavender & Gold",  "#f6f3fb", "#e7e0f5", "#d7ccee", "#4b2e83", "#37215f", "#a06c12", "#835810", "#c9a35f", "#2c2440", "#574c6b"),
    ("Sand & Terracotta","#fcf2e9", "#f4ddc8", "#ecc7a8", "#9c3d1f", "#7a2f17", "#2f5d50", "#23463c", "#d49a5a", "#3a2a20", "#6b5243"),
    ("Dawn Navy",        "#eff3f9", "#dae3ef", "#c3d1e3", "#1b2f5b", "#121f3d", "#a87512", "#875e0f", "#d8a840", "#1c2333", "#46506a"),
    ("Olive & Rust",     "#f6f7ec", "#e7ead1", "#d6dbb5", "#4f5d1c", "#3a4514", "#a3501e", "#86411a", "#c69246", "#2b2f1c", "#55593f"),
    ("Aqua & Brick",     "#eff9f9", "#d6efef", "#bde4e4", "#0f6670", "#0a4b53", "#ad432b", "#8f3622", "#e09a4a", "#1d3033", "#46605f"),
    ("Stone & Crimson",  "#f5f3f0", "#e5e1db", "#d3cdc4", "#2e2e2e", "#1a1a1a", "#a8322d", "#8a2925", "#c79a4a", "#252525", "#555048"),
]
def _rgb(h):
    return ",".join(str(int(h[i:i + 2], 16)) for i in (1, 3, 5))
th = THEMES[(int(os.environ["THEME"]) if os.environ.get("THEME") else part - 1) % len(THEMES)]
name, bg1, bg2, bg3, pri, prid, acc, accd, bar, txt, en = th
cmap = {"#fbf3e3": bg1, "#f3e4c8": bg2, "#f3e6cf": bg2, "#ead5b0": bg3, "#2c6b68": pri, "#1f4e4c": prid,
        "#a67c2e": acc, "#8a6521": accd, "#b8945a": bar, "%23b8945a": "%23" + bar[1:], "#c9a35f": bar,
        "#8f6a2a": accd, "#3b3227": txt, "#6a5737": en,
        "rgba(166,124,46,.22)": f"rgba({_rgb(acc)},.22)", "rgba(44,107,104,.28)": f"rgba({_rgb(pri)},.28)"}
index = re.sub("|".join(re.escape(k) for k in sorted(cmap, key=len, reverse=True)), lambda m: cmap[m.group(0)], index)
open(f"{out_dir}/index.html", "w").write(index)
shutil.copy("/home/user/hyperframes/ksa-laziness-shorts/part-01/hyperframes.json", f"{out_dir}/hyperframes.json")
print(json.dumps({"id": spec["id"], "dur": dur, "theme": name, "beats": len(beats), "icons": [b["icon"] for b in beats]}, ensure_ascii=False))
