"""Generates index.html and compositions/*.html for the Islamic word-by-word edit.

Word timings come from assets/transcript.json (faster-whisper, small).
Recited Qur'an is shown from the verse text itself, not the transcript,
which garbles Arabic. Re-run after editing the cue lists below:

    python3 build_compositions.py
"""

import html
import json
from pathlib import Path

ROOT = Path(__file__).parent
W = json.loads((ROOT / "assets/transcript.json").read_text())
DURATION = 83.7

# Footage box of the source template, in 1080x1920 space.
BOX = {"x": 66, "y": 306, "w": 946, "h": 948}

# ---------------------------------------------------------------- captions
# Each group: list of word specs "idx" or "a-b" (merged tokens), optional
# display override after "=", and "*" for an emphasised (gold) word.
GROUPS = [
    "0 1 2",
    "3 4 5 6*",
    "7 8 9",
    "10* 11=āyāt* 12",
    "13 14 15",
    "16 17 18",
    "19=Sūrah* 20-21=Az-Zukhruf*",
    # verse card 43:67
    "35-37=Al-Akhillā'*",
    "38 39 40",
    "41-42=Al-Khalīl* 43",
    "44 45 46",
    "47 48",
    "49 50 51* 52*",
    "53 54 55",
    "56 57 58*",
    "59 60*",
    "61 62 63",
    "64-65=baʿḍuhum* 66-68=li-baʿḍin* 69-70=ʿaduww*",
    "71 72 73",
    "74 75 76=dunyā*",
    "77 78",
    "79 80* 81*",
    "82 83 84",
    "85 86=Judgment*",
    "87-89=illal-Muttaqīn*",
    "90 91 92",
    "93 94*",
    "95 96 97",
    "98 99*",
    "100 101",
    "102 103 104 105",
    # verse cards 25:27, 25:28
    "136 137 138",
    "139 140 141*",
    "142 143* 144",
    "145 146*",
    "147 148 149",
    "150 151 152 153*",
    "154 155 156",
    "157 158* 159",
    "160 161",
    "162 163 164=Messenger*",
    "165 166*",
    "167 168=sabīlā*",
    "169=yā_waylatā*",
    "170* 171 172",
    "173=Laytanī* 174 175",
    "176-177=lam_attakhidh*",
    "178 179 180",
    "181 182",
    "183=Fulānan* 184 185 186",
    "187=Khalīlā* 188 189 190",
    # verse card 25:29 carries the rest
]

# ---------------------------------------------------------------- verses
# (arabic word, transcript index for its timing or a time in seconds)
VERSES = [
    {
        "id": "v1",
        "ref": "Sūrah Az-Zukhruf · 43:67",
        "start": 10.15,
        "end": 16.6,
        "words": [
            ("الْأَخِلَّاءُ", 22),
            ("يَوْمَئِذٍ", 25),
            ("بَعْضُهُمْ", 27),
            ("لِبَعْضٍ", 29),
            ("عَدُوٌّ", 32),
            ("إِلَّا", 34),
            ("الْمُتَّقِينَ", 16.0),
        ],
        "pulses": [],
        "translation": "Close friends, that Day, will be enemies to one another — except the righteous.",
    },
    {
        "id": "v2",
        "ref": "Sūrah Al-Furqān · 25:27",
        "start": 41.15,
        "end": 48.25,
        "words": [
            ("وَيَوْمَ", 106),
            ("يَعَضُّ", 107),
            ("الظَّالِمُ", 109),
            ("عَلَىٰ", 111),
            ("يَدَيْهِ", 112),
            ("يَقُولُ", 115),
            ("يَا", 117),
            ("لَيْتَنِي", 118),
            ("اتَّخَذْتُ", 119),
            ("مَعَ", 121),
            ("الرَّسُولِ", 122),
            ("سَبِيلًا", 124),
        ],
        "pulses": [(4, 113)],
        "translation": "And the Day the wrongdoer will bite his hands, saying: “I wish I had taken a path with the Messenger.”",
    },
    {
        "id": "v3",
        "ref": "Sūrah Al-Furqān · 25:28",
        "start": 48.28,
        "end": 57.1,
        "words": [
            ("يَا", 126),
            ("وَيْلَتَىٰ", 48.75),
            ("لَيْتَنِي", 127),
            ("لَمْ", 129),
            ("أَتَّخِذْ", 131),
            ("فُلَانًا", 132),
            ("خَلِيلًا", 133),
        ],
        "pulses": [(6, 135)],
        "translation": "Woe to me! I wish I had not taken so-and-so as a close friend.",
    },
    {
        "id": "v4",
        "ref": "Sūrah Al-Furqān · 25:29",
        "start": 76.7,
        "end": 83.4,
        "words": [
            ("لَقَدْ", 191),
            ("أَضَلَّنِي", 193),
            ("عَنِ", 195),
            ("الذِّكْرِ", 196),
            ("بَعْدَ", 197),
            ("إِذْ", 198),
            ("جَاءَنِي", 79.62),
        ],
        "pulses": [],
        # spoken explanation, revealed word by word: (text, transcript index, emphasis)
        "spoken": [
            ("He", 199, False), ("misled", 200, True), ("me", 201, False),
            ("from", 202, False), ("the", 203, False), ("dhikr,", 204, True),
            ("from", 205, False), ("the", 206, False), ("Reminder", 207, True),
            ("after", 208, False), ("it", 209, False), ("had", 210, False),
            ("come", 211, False), ("to", 212, False), ("me.", 213, False),
        ],
    },
]

# ---------------------------------------------------------------- camera
# (time, scale, y offset px, duration, ease). Minimum scale 1.17 keeps the
# screen-recorder tooltip and cursor in the top-left corner out of frame.
CAMERA = [
    (0.0, 1.18, 0, 0, "none"),
    (0.05, 1.23, 0, 4.6, "sine.inOut"),
    (4.77, 1.31, -10, 0.3, "power3.out"),
    (5.1, 1.34, -10, 2.4, "sine.inOut"),
    (7.69, 1.2, 0, 0.35, "power3.out"),
    (10.15, 1.27, -110, 0.5, "power2.inOut"),
    (10.7, 1.31, -116, 5.7, "sine.inOut"),
    (16.6, 1.19, 0, 0.45, "power2.inOut"),
    (19.83, 1.3, -6, 0.3, "power3.out"),
    (20.2, 1.33, -6, 2.8, "sine.inOut"),
    (23.21, 1.2, 0, 0.35, "power3.out"),
    (23.6, 1.25, 0, 2.9, "sine.inOut"),
    (26.65, 1.31, -8, 0.3, "power3.out"),
    (30.01, 1.19, 0, 0.35, "power3.out"),
    (32.37, 1.38, -14, 0.25, "power4.out"),
    (32.7, 1.4, -14, 1.9, "sine.inOut"),
    (34.79, 1.21, 0, 0.35, "power3.out"),
    (36.89, 1.3, -6, 0.3, "power3.out"),
    (38.91, 1.19, 0, 0.35, "power3.out"),
    (41.15, 1.27, -110, 0.5, "power2.inOut"),
    (41.7, 1.32, -116, 15.2, "sine.inOut"),
    (57.25, 1.19, 0, 0.45, "power2.inOut"),
    (59.13, 1.32, -10, 0.25, "power4.out"),
    (59.5, 1.34, -10, 2.2, "sine.inOut"),
    (61.85, 1.2, 0, 0.35, "power3.out"),
    (64.59, 1.28, -6, 0.3, "power3.out"),
    (67.51, 1.38, -14, 0.25, "power4.out"),
    (67.8, 1.4, -14, 1.8, "sine.inOut"),
    (69.75, 1.2, 0, 0.35, "power3.out"),
    (73.93, 1.29, -6, 0.3, "power3.out"),
    (76.7, 1.27, -110, 0.5, "power2.inOut"),
    (77.25, 1.32, -116, 5.6, "sine.inOut"),
]

# Rub el Hizb (eight-pointed star) as two overlapping squares.
STAR = (
    '<svg viewBox="-50 -50 100 100" aria-hidden="true">'
    '<rect x="-32" y="-32" width="64" height="64" />'
    '<rect x="-32" y="-32" width="64" height="64" transform="rotate(45)" />'
    '<circle r="11" /></svg>'
)

PATTERN_DEFS = """
<svg width="0" height="0" style="position:absolute">
  <defs>
    <pattern id="PID" width="64" height="64" patternUnits="userSpaceOnUse">
      <g fill="none" stroke="#d9b45a" stroke-width="1.2">
        <rect x="16" y="16" width="32" height="32" />
        <rect x="16" y="16" width="32" height="32" transform="rotate(45 32 32)" />
        <path d="M0 0 L16 16 M64 0 L48 16 M0 64 L16 48 M64 64 L48 48" />
        <circle cx="32" cy="32" r="6" />
      </g>
    </pattern>
  </defs>
</svg>"""


def t(idx):
    return float(idx) if isinstance(idx, float) else W[idx]["start"]


def parse_groups():
    groups = []
    for spec in GROUPS:
        words = []
        for tok in spec.split():
            emph = tok.endswith("*")
            tok = tok.rstrip("*")
            disp = None
            if "=" in tok:
                tok, disp = tok.split("=", 1)
            if "-" in tok:
                a, b = (int(x) for x in tok.split("-"))
            else:
                a = b = int(tok)
            text = (disp or "").replace("_", " ") or "".join(W[i]["text"] for i in range(a, b + 1))
            words.append({"text": text, "start": W[a]["start"], "end": W[b]["end"], "emph": emph})
        groups.append(words)
    return groups


def fmt(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def build_captions():
    groups = parse_groups()
    blocks = []
    for gi, words in enumerate(groups):
        start = max(0.15, words[0]["start"] - 0.12)
        nxt = groups[gi + 1][0]["start"] - 0.12 if gi + 1 < len(groups) else DURATION
        end = min(nxt - 0.02, words[-1]["end"] + 0.55)
        for v in VERSES:  # never under a verse card
            if start < v["start"] < end:
                end = v["start"] - 0.02
        spans = []
        for wi, w in enumerate(words):
            cls = "cw emph" if w["emph"] else "cw"
            star = f'<span class="glint">{STAR}</span>' if w["emph"] else ""
            spans.append(
                f'<span id="c{gi}-w{wi}" class="{cls}" data-t="{fmt(w["start"])}">'
                f"{html.escape(w['text'])}{star}</span>"
            )
        blocks.append(
            f'    <div id="cap{gi}" class="clip cap" data-start="{fmt(start)}" '
            f'data-duration="{fmt(end - start)}" data-track-index="0">\n'
            f'      <div class="cap-in"><span class="cap-plate">'
            f'<span class="cap-orn l">{STAR}</span>'
            f'{" ".join(spans)}'
            f'<span class="cap-orn r">{STAR}</span></span></div>\n    </div>'
        )
    return f"""<template>
  <style>
    @font-face {{ font-family: "Montserrat HF"; font-weight: 900; src: url("assets/fonts/montserrat-latin-900-normal.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2013-201D; }}
    @font-face {{ font-family: "Montserrat HF"; font-weight: 900; src: url("assets/fonts/montserrat-latin-ext-900-normal.woff2") format("woff2"); unicode-range: U+0100-02AF, U+1E00-1EFF; }}
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .cap {{ position: absolute; left: 120px; width: 790px; bottom: 690px; text-align: center; overflow: visible; }}
    .cap-in {{ display: block; }}
    #cap-endwipe {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; background: #000; }}
    .cap-plate {{
      position: relative; display: inline-block; padding: 14px 58px 18px;
      background: linear-gradient(180deg, rgba(6, 34, 26, 0.78), rgba(3, 18, 14, 0.86));
      border: 2px solid rgba(217, 180, 90, 0.85); border-radius: 26px;
      box-shadow: 0 0 0 5px rgba(3, 18, 14, 0.55), 0 14px 40px rgba(0, 0, 0, 0.45);
      font-family: "Montserrat HF", sans-serif; font-weight: 900; font-size: 58px;
      line-height: 1.16; letter-spacing: -0.01em; color: #fffaf0;
    }}
    .cap-orn {{ position: absolute; top: 50%; width: 30px; height: 30px; margin-top: -15px; }}
    .cap-orn.l {{ left: 18px; }}
    .cap-orn.r {{ right: 18px; }}
    .cap-orn svg, .glint svg {{ width: 100%; height: 100%; overflow: visible; }}
    .cap-orn rect, .cap-orn circle {{ fill: none; stroke: #e4c06a; stroke-width: 7; }}
    .cw {{ position: relative; display: inline-block; opacity: 0; text-shadow: 0 3px 10px rgba(0,0,0,0.55); }}
    .cw.emph {{
      color: #f3cf6b;
      text-shadow: 0 0 22px rgba(243, 196, 82, 0.55), 0 3px 10px rgba(0,0,0,0.6);
    }}
    .glint {{ position: absolute; left: 50%; top: -34px; width: 44px; height: 44px; margin-left: -22px; opacity: 0; }}
    .glint rect, .glint circle {{ fill: rgba(243, 207, 107, 0.25); stroke: #ffe39a; stroke-width: 5; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(blocks)}
    <div id="cap-endwipe"></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    document.querySelectorAll(".cap").forEach((cap) => {{
      const start = parseFloat(cap.dataset.start);
      const end = start + parseFloat(cap.dataset.duration);
      const plate = cap.querySelector(".cap-plate");
      tl.fromTo(plate, {{ opacity: 0, scale: 0.9, y: 18 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.18, ease: "back.out(2)" }}, start);
      tl.fromTo(cap.querySelectorAll(".cap-orn"), {{ rotation: -90 }}, {{ rotation: 0, duration: 0.5, ease: "power3.out" }}, start);
      cap.querySelectorAll(".cw").forEach((w) => {{
        const at = Math.max(start, parseFloat(w.dataset.t));
        const emph = w.classList.contains("emph");
        tl.fromTo(w, {{ opacity: 0, y: 26, scale: emph ? 0.4 : 0.6, filter: "blur(6px)" }},
          {{ opacity: 1, y: 0, scale: emph ? 1.12 : 1, filter: "blur(0px)", duration: emph ? 0.3 : 0.2, ease: emph ? "back.out(3)" : "back.out(2.2)" }}, at);
        if (emph) {{
          tl.to(w, {{ scale: 1, duration: 0.35, ease: "power2.out" }}, at + 0.3);
          const g = w.querySelector(".glint");
          tl.fromTo(g, {{ opacity: 0, scale: 0.2, rotation: -60 }}, {{ opacity: 1, scale: 1, rotation: 45, duration: 0.3, ease: "power3.out" }}, at);
          tl.to(g, {{ opacity: 0, scale: 0.6, rotation: 90, duration: 0.35, ease: "power2.in" }}, at + 0.45);
        }} else {{
          tl.fromTo(w, {{ color: "#f3cf6b" }}, {{ color: "#fffaf0", duration: 0.35, ease: "power1.out" }}, at + 0.12);
        }}
      }});
      tl.to(plate, {{ opacity: 0, scale: 0.96, duration: 0.12, ease: "power2.in" }}, end - 0.12);
    }});
    // match the source's own closing wipe: black sweeps in from the left
    tl.fromTo("#cap-endwipe", {{ xPercent: -100 }}, {{ xPercent: 0, duration: 0.85, ease: "power1.in" }}, 82.85);
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


def build_verses():
    cards = []
    for v in VERSES:
        vid = v["id"]
        words = []
        for wi, (ar, idx) in enumerate(v["words"]):
            words.append(
                f'<span id="{vid}-w{wi}" class="aw" data-t="{fmt(t(idx))}">{ar}'
                f'<span class="spark">{STAR}</span></span>'
            )
        pulses = " ".join(f"{wi}@{fmt(t(idx))}" for wi, idx in v["pulses"])
        if "spoken" in v:
            spoken = " ".join(
                f'<span id="{vid}-s{si}" class="sw{" emph" if e else ""}" data-t="{fmt(W[i]["start"])}">'
                f"{html.escape(txt)}</span>"
                for si, (txt, i, e) in enumerate(v["spoken"])
            )
            tr = f'<div class="tr spoken">{spoken}</div>'
        else:
            tr = f'<div class="tr static">{html.escape(v["translation"])}</div>'
        pat = PATTERN_DEFS.replace("PID", f"pat-{vid}")
        cards.append(
            f"""    <div id="{vid}" class="clip verse" data-start="{fmt(v['start'])}" data-duration="{fmt(v['end'] - v['start'])}" data-track-index="0" data-pulses="{pulses}">
      <div class="card">
        {pat}
        <svg class="card-pat" width="100%" height="100%" aria-hidden="true"><rect width="100%" height="100%" fill="url(#pat-{vid})" /></svg>
        <svg class="card-border" viewBox="0 0 794 368" preserveAspectRatio="none" aria-hidden="true">
          <rect x="6" y="6" width="782" height="356" rx="30" pathLength="100" />
          <rect class="inner" x="18" y="18" width="758" height="332" rx="22" pathLength="100" />
        </svg>
        <span class="corner tl">{STAR}</span><span class="corner tr2">{STAR}</span>
        <span class="corner bl">{STAR}</span><span class="corner br">{STAR}</span>
        <div class="ref"><span>{html.escape(v['ref'])}</span></div>
        <div class="ar" dir="rtl" lang="ar">{' '.join(words)}</div>
        {tr}
      </div>
    </div>"""
        )
    return f"""<template>
  <style>
    @font-face {{ font-family: "Amiri HF"; font-weight: 700; src: url("assets/fonts/amiri-arabic-700-normal.woff2") format("woff2"); unicode-range: U+0600-06FF, U+0750-077F, U+08A0-08FF, U+FB50-FDFF, U+FE70-FEFF, U+200C-200F, U+25CC; }}
    @font-face {{ font-family: "Amiri HF"; font-weight: 700; src: url("assets/fonts/amiri-latin-700-normal.woff2") format("woff2"); unicode-range: U+0000-00FF; }}
    @font-face {{ font-family: "Montserrat HF"; font-weight: 600; src: url("assets/fonts/montserrat-latin-600-normal.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2013-201D; }}
    @font-face {{ font-family: "Montserrat HF"; font-weight: 600; src: url("assets/fonts/montserrat-latin-ext-600-normal.woff2") format("woff2"); unicode-range: U+0100-02AF, U+1E00-1EFF; }}
    @font-face {{ font-family: "Montserrat HF"; font-weight: 800; src: url("assets/fonts/montserrat-latin-800-normal.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2013-201D; }}
    @font-face {{ font-family: "Montserrat HF"; font-weight: 800; src: url("assets/fonts/montserrat-latin-ext-800-normal.woff2") format("woff2"); unicode-range: U+0100-02AF, U+1E00-1EFF; }}
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .verse {{ position: absolute; left: 118px; width: 794px; top: 878px; height: 368px; }}
    .card {{
      position: absolute; inset: 0; border-radius: 30px; overflow: visible;
      background: radial-gradient(120% 90% at 50% 0%, rgba(14, 74, 56, 0.9), rgba(4, 26, 20, 0.93));
      box-shadow: 0 18px 60px rgba(0, 0, 0, 0.55);
      display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 30px 44px 24px;
    }}
    .card-pat {{ position: absolute; inset: 0; opacity: 0.1; border-radius: 30px; }}
    .card-border {{ position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }}
    .card-border rect {{ fill: none; stroke: #d9b45a; stroke-width: 3; stroke-dasharray: 100 120; stroke-dashoffset: 110; }}
    .card-border rect.inner {{ stroke-width: 1.2; stroke: rgba(217, 180, 90, 0.7); }}
    .corner {{ position: absolute; width: 46px; height: 46px; }}
    .corner svg {{ width: 100%; height: 100%; overflow: visible; }}
    .corner rect, .corner circle {{ fill: #0b3b2d; stroke: #e4c06a; stroke-width: 6; }}
    .corner.tl {{ left: -14px; top: -14px; }}
    .corner.tr2 {{ right: -14px; top: -14px; }}
    .corner.bl {{ left: -14px; bottom: -14px; }}
    .corner.br {{ right: -14px; bottom: -14px; }}
    .ref {{ position: absolute; top: -24px; left: 0; right: 0; text-align: center; }}
    .ref span {{
      display: inline-block; padding: 8px 26px; border-radius: 999px;
      background: linear-gradient(180deg, #f1d27e, #c9973a); color: #10261e;
      font-family: "Montserrat HF", sans-serif; font-weight: 800; font-size: 28px; letter-spacing: 0.04em;
    }}
    .ar {{
      position: relative; text-align: center; font-family: "Amiri HF", serif; font-weight: 700;
      font-size: 54px; line-height: 1.7; color: #f6dc8f; margin-top: 6px;
    }}
    .aw {{ position: relative; display: inline-block; opacity: 0.16; }}
    .spark {{ position: absolute; left: 50%; top: -6px; width: 34px; height: 34px; margin-left: -17px; opacity: 0; }}
    .spark svg {{ width: 100%; height: 100%; overflow: visible; }}
    .spark rect, .spark circle {{ fill: rgba(255, 227, 154, 0.3); stroke: #ffe39a; stroke-width: 6; }}
    .tr {{
      position: relative; margin-top: 10px; text-align: center; font-family: "Montserrat HF", sans-serif;
      font-weight: 600; font-size: 28px; line-height: 1.35; color: #f4ecd8;
    }}
    .tr.static {{ opacity: 0; font-style: italic; }}
    .tr.spoken {{ font-weight: 800; font-size: 34px; }}
    .sw {{ display: inline-block; opacity: 0; }}
    .sw.emph {{ color: #f3cf6b; }}
  </style>
  <div id="root" data-composition-id="verses" data-width="1080" data-height="1920">
{chr(10).join(cards)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    document.querySelectorAll(".verse").forEach((v) => {{
      const start = parseFloat(v.dataset.start);
      const end = start + parseFloat(v.dataset.duration);
      const card = v.querySelector(".card");
      tl.fromTo(card, {{ opacity: 0, scale: 0.9, y: 40 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.45, ease: "power3.out" }}, start);
      tl.to(v.querySelectorAll(".card-border rect"), {{ strokeDashoffset: 0, autoRound: false, duration: 0.9, ease: "power2.inOut", stagger: 0.12 }}, start + 0.05);
      tl.fromTo(v.querySelectorAll(".corner"), {{ scale: 0, rotation: -135 }}, {{ scale: 1, rotation: 0, duration: 0.55, ease: "back.out(2)", stagger: 0.06 }}, start + 0.2);
      tl.fromTo(v.querySelector(".ref span"), {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, start + 0.25);
      const st = v.querySelector(".tr.static");
      if (st) tl.fromTo(st, {{ opacity: 0, y: 10 }}, {{ opacity: 0.92, y: 0, duration: 0.5, ease: "power2.out" }}, start + 0.6);
      const aws = v.querySelectorAll(".aw");
      aws.forEach((w) => {{
        const at = Math.max(start + 0.1, parseFloat(w.dataset.t));
        tl.fromTo(w, {{ opacity: 0.16, y: 12, scale: 1.25, textShadow: "0 0 0px rgba(255,214,110,0)" }},
          {{ opacity: 1, y: 0, scale: 1, textShadow: "0 0 26px rgba(255,214,110,0.95)", duration: 0.35, ease: "back.out(2.4)" }}, at);
        tl.to(w, {{ textShadow: "0 0 10px rgba(255,214,110,0.35)", duration: 0.6, ease: "power1.out" }}, at + 0.35);
        const s = w.querySelector(".spark");
        tl.fromTo(s, {{ opacity: 0, scale: 0.2, rotation: -45, y: 0 }}, {{ opacity: 1, scale: 1, rotation: 45, y: -22, duration: 0.3, ease: "power3.out" }}, at);
        tl.to(s, {{ opacity: 0, rotation: 90, y: -34, duration: 0.3, ease: "power2.in" }}, at + 0.35);
      }});
      (v.dataset.pulses || "").split(" ").filter(Boolean).forEach((p) => {{
        const [i, at] = p.split("@");
        tl.fromTo(aws[parseInt(i, 10)], {{ scale: 1.2, textShadow: "0 0 30px rgba(255,214,110,1)" }},
          {{ scale: 1, textShadow: "0 0 10px rgba(255,214,110,0.35)", duration: 0.6, ease: "power2.out", immediateRender: false }}, parseFloat(at));
      }});
      v.querySelectorAll(".sw").forEach((w) => {{
        const at = Math.max(start, parseFloat(w.dataset.t));
        tl.fromTo(w, {{ opacity: 0, y: 16, scale: 0.7 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.22, ease: "back.out(2.2)" }}, at);
      }});
      if (end < {DURATION} - 0.05) tl.to(card, {{ opacity: 0, scale: 0.96, duration: 0.25, ease: "power2.in" }}, end - 0.25);
    }});
    window.__timelines["verses"] = tl;
  </script>
</template>
"""


def build_ornaments():
    b = BOX
    pad = 10
    fw, fh = b["w"] + pad * 2, b["h"] + pad * 2
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    #orn-frame {{ position: absolute; left: {b['x'] - pad}px; top: {b['y'] - pad}px; width: {fw}px; height: {fh}px; overflow: visible; }}
    #orn-frame rect {{ fill: none; stroke: #d9b45a; stroke-dasharray: 100 120; stroke-dashoffset: 110; }}
    #orn-frame .outer {{ stroke-width: 4; }}
    #orn-frame .inner {{ stroke-width: 1.5; stroke: rgba(217, 180, 90, 0.75); }}
    .orn-corner {{ position: absolute; width: 54px; height: 54px; margin: -27px 0 0 -27px; }}
    .orn-corner svg {{ width: 100%; height: 100%; overflow: visible; }}
    .orn-corner rect, .orn-corner circle {{ fill: #0a0a0a; stroke: #e4c06a; stroke-width: 6; }}
    #orn-sheen {{ position: absolute; left: 0; top: 1300px; width: 1080px; height: 230px; overflow: hidden; mix-blend-mode: screen; }}
    #orn-sheen-bar {{
      position: absolute; top: -40px; left: 0; width: 160px; height: 320px;
      background: linear-gradient(90deg, rgba(255, 215, 120, 0), rgba(255, 223, 140, 0.42), rgba(255, 215, 120, 0));
    }}
    #orn-progress {{ position: absolute; left: {b['x']}px; top: {b['y'] + b['h'] + 18}px; width: {b['w']}px; height: 6px; border-radius: 3px; background: rgba(217, 180, 90, 0.18); }}
    #orn-progress-fill {{ position: absolute; left: 0; top: 0; height: 100%; width: 100%; border-radius: 3px; background: linear-gradient(90deg, #b8862f, #f3d27a); transform-origin: 0 50%; }}
    #orn-progress-star {{ position: absolute; top: -11px; left: -14px; width: 28px; height: 28px; }}
    #orn-progress-star svg {{ width: 100%; height: 100%; overflow: visible; }}
    #orn-progress-star rect, #orn-progress-star circle {{ fill: #f3d27a; stroke: #fff1c4; stroke-width: 4; }}
  </style>
  <div id="root" data-composition-id="ornaments" data-width="1080" data-height="1920">
    <svg id="orn-frame" viewBox="0 0 {fw} {fh}" aria-hidden="true">
      <rect class="outer" x="2" y="2" width="{fw - 4}" height="{fh - 4}" rx="10" pathLength="100" />
      <rect class="inner" x="{pad - 1}" y="{pad - 1}" width="{b['w'] + 2}" height="{b['h'] + 2}" rx="4" pathLength="100" />
    </svg>
    <span id="orn-c1" class="orn-corner" style="left:{b['x']}px;top:{b['y']}px">{STAR}</span>
    <span id="orn-c2" class="orn-corner" style="left:{b['x'] + b['w']}px;top:{b['y']}px">{STAR}</span>
    <span id="orn-c3" class="orn-corner" style="left:{b['x']}px;top:{b['y'] + b['h']}px">{STAR}</span>
    <span id="orn-c4" class="orn-corner" style="left:{b['x'] + b['w']}px;top:{b['y'] + b['h']}px">{STAR}</span>
    <div id="orn-sheen"><div id="orn-sheen-bar"></div></div>
    <div id="orn-progress"><div id="orn-progress-fill"></div><span id="orn-progress-star">{STAR}</span></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const D = {DURATION};
    tl.to("#orn-frame rect", {{ strokeDashoffset: 0, autoRound: false, duration: 1.1, ease: "power2.inOut", stagger: 0.15 }}, 0.05);
    tl.fromTo(".orn-corner", {{ scale: 0, rotation: -180 }}, {{ scale: 1, rotation: 0, duration: 0.7, ease: "back.out(2)", stagger: 0.08 }}, 0.25);
    // a single turn of the corner stars on each verse, marking the recitation
    [10.15, 41.15, 48.28, 76.7].forEach((at) => {{
      tl.fromTo(".orn-corner", {{ rotation: 0, scale: 1 }}, {{ rotation: 90, scale: 1.25, duration: 0.5, ease: "power3.out", stagger: 0.05, immediateRender: false }}, at);
      tl.to(".orn-corner", {{ scale: 1, duration: 0.4, ease: "power2.out" }}, at + 0.55);
    }});
    // gold sheen across the burned-in title
    [1.2, 16.8, 34.8, 57.4, 69.8].forEach((at, i) => {{
      tl.fromTo("#orn-sheen-bar", {{ x: -220, skewX: -20 }}, {{ x: 1180, skewX: -20, duration: 1.3, ease: "power2.inOut", immediateRender: i === 0 }}, at);
    }});
    tl.fromTo("#orn-progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: D, ease: "none" }}, 0);
    tl.fromTo("#orn-progress-star", {{ x: 0, rotation: 0 }}, {{ x: {b['w']}, rotation: 720, duration: D, ease: "none" }}, 0);
    window.__timelines["ornaments"] = tl;
  </script>
</template>
"""


def build_index():
    b = BOX
    cam = []
    for at, s, y, d, ease in CAMERA:
        if d == 0:
            cam.append(f'    tl.set("#cam", {{ scale: {s}, y: {y} }}, {at});')
        else:
            cam.append(f'    tl.to("#cam", {{ scale: {s}, y: {y}, duration: {d}, ease: "{ease}" }}, {at});')
    hosts = []
    for i, cid in enumerate(["ornaments", "verses", "captions"]):
        kind = "captions" if cid == "captions" else "graphics"
        hosts.append(
            f'      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" '
            f'data-start="0" data-duration="{DURATION}" data-track-index="{i + 2}" data-track-kind="{kind}" '
            f'data-width="1080" data-height="1920" style="z-index:{i + 3}"></div>'
        )
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; background: #000; }}
      #base {{ position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 0; }}
      #win {{ position: absolute; left: {b['x']}px; top: {b['y']}px; width: {b['w']}px; height: {b['h']}px; overflow: hidden; z-index: 1; background: #ddd; }}
      #cam {{ position: absolute; inset: 0; transform-origin: 50% 42%; }}
      #footage {{ position: absolute; left: 0; top: 0; width: {b['w']}px; height: {b['h']}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DURATION}" data-width="1080" data-height="1920">
      <video id="base" class="clip" src="assets/source.mp4" data-start="0" data-duration="{DURATION}" data-track-index="0" data-has-audio="true" playsinline></video>
      <div id="win" data-layout-allow-overlap>
        <div id="cam">
          <video id="footage" class="clip" src="assets/footage.mp4" data-start="0" data-duration="{DURATION}" data-track-index="1" muted playsinline></video>
        </div>
      </div>
{chr(10).join(hosts)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cam)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


def main():
    (ROOT / "compositions").mkdir(exist_ok=True)
    (ROOT / "compositions/captions.html").write_text(build_captions())
    (ROOT / "compositions/verses.html").write_text(build_verses())
    (ROOT / "compositions/ornaments.html").write_text(build_ornaments())
    (ROOT / "index.html").write_text(build_index())
    print("wrote index.html and compositions/{captions,verses,ornaments}.html")


if __name__ == "__main__":
    main()
