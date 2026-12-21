"""Navy & Gold shorts engine for the Sūrah Al-Kahf class series.

One call to build(part) writes a complete HyperFrames project for one short:
index.html (navy star ground, speaker window, KSA logo, name tag, socials,
series header), compositions/<beat>.html (gold/white/navy cards, stamps and
Qur'an verse cards that land on the words that trigger them),
compositions/captions.html (word-by-word flip chips) and assets/sfx.wav.

Cards and verses are declared in parts.py by the phrase that triggers them, so
timing follows the speech, not hand-typed seconds.
"""

import html
import json
import math
import re
import shutil
import wave
from pathlib import Path

import numpy as np

from palettes import recolor

HERE = Path(__file__).resolve().parent
SHARED = HERE / "shared"
TRANSCRIPT = json.loads((HERE / "transcript.json").read_text())
OUTRO = 7.0  # end card: share, Instagram QR, app downloads
TITLE_HOLD = 2.9  # the hook title stays at least this long
e = html.escape

# Whisper hears Arabic terms in English mode; these put the usual spelling back.
FIXES = {
    "kahaf": "Kahf", "qahfi": "Kahf", "kahf": "Kahf", "dajjal": "Dajjāl", "fitnah": "fitnah", "shaitan": "Shayṭān",
    "tawheed": "Tawḥīd", "jannah": "Jannah", "jahannam": "Jahannam", "zikr": "dhikr", "atkar": "adhkār",
    "tawakkur": "tawakkul", "ibtīlāʿ": "ibtilā’", "qiyamah": "Qiyāmah", "dunya": "dunyā", "subh'anahu": "Subḥānahu",
    "abd": "‘abd", "shirk": "shirk", "taqwa": "taqwā", "sunnah": "Sunnah", "quran": "Qur’ān", "qur'an": "Qur’ān",
}


def norm(t):
    return re.sub(r"[^a-z0-9']", "", t.lower().replace("’", "'"))


def find(words, phrase, after=0.0, before=1e9):
    """Index of the first word of `phrase` at or after time `after`."""
    want = [norm(x) for x in phrase.split()]
    for i in range(len(words) - len(want) + 1):
        if words[i]["start"] < after - 1e-3 or words[i]["start"] > before:
            continue
        if all(norm(words[i + k]["text"]) == want[k] for k in range(len(want))):
            return i
    raise ValueError(f"phrase not found after {after:.2f}: {phrase!r}")


# ------------------------------------------------------------------ cards
# A card is (slot, kind, inner-html, fx). Slots are fixed boxes in the upper
# frame so any beat lays out cleanly; the speaker window and captions own the
# lower third.
SLOTS = {
    "top": (100, 390, 800), "mid": (170, 620, 700), "low": (120, 900, 780),
    "left": (70, 630, 410), "right": (500, 630, 400),
    "lowleft": (70, 900, 410), "lowright": (500, 900, 400),
    "stamp": (150, 700, 700),
}
ROT = {"top": -1.5, "mid": 1.2, "low": -1, "left": -3, "right": 3, "lowleft": -2.5, "lowright": 2.5, "stamp": -7}


def big(t, size=64):
    return f'<div class="t-cond" style="font-size:{size}px">{t}</div>'


def sub(t, size=30):
    return f'<div class="t-sub" style="font-size:{size}px">{t}</div>'


def ar(t, size=72):
    return f'<div class="t-ar" lang="ar" dir="rtl" style="font-size:{size}px">{t}</div>'


def G(text, s=None, slot="top", size=62):
    """Gold headline card."""
    return (slot, "paper yel", big(text, size) + (sub(s) if s else ""), "flip")


def Wc(text, s=None, slot="mid", size=56):
    """Cream card."""
    return (slot, "paper wht", big(text, size) + (sub(s) if s else ""), "flip")


def N(text, s=None, slot="left", size=56):
    """Navy framed card."""
    return (slot, "paper frm", big(text, size) + (sub(s, 28) if s else ""), "flip")


def A(arabic, s=None, slot="top", size=76, gold=True):
    """Arabic term with its transliteration/meaning."""
    return (slot, "paper yel" if gold else "paper wht", ar(arabic, size) + (sub(s, 28) if s else ""), "flip")


def S(text, slot="stamp", size=96):
    """Red stamp that thumps in and shakes the stage."""
    size = min(size, int(1180 / max(1, len(text))))
    return (slot, "stamp", f'<div class="stamp-in" style="font-size:{size}px">{text}</div>', "stamp")


def BIG(n, s=None, slot="left"):
    return (slot, "paper frm num", big(n, 120) + (sub(s, 28) if s else ""), "drop")


# ------------------------------------------------------------------ build


class Scene:
    def __init__(self, sid, start, end):
        self.id, self.start, self.end, self.parts, self.sfx, self.n = sid, start, end, [], [], 0

    def local(self, t):
        return max(0.0, round(t - self.start, 3))

    def add(self, card, at):
        slot, cls, inner, fx = card
        x, y, w = SLOTS[slot]
        self.n += 1
        self.parts.append(
            f'<div id="{self.id}-{self.n}" class="{cls}" data-in="{self.local(at)}" data-fx="{fx}" data-rot="{ROT[slot]}" '
            f'style="left:{x}px;top:{y}px;width:{w}px;z-index:{60 if fx == "stamp" else 2 + self.n}">{inner}</div>'
        )
        self.sfx.append(("thump" if fx == "stamp" else "swish", at))


def resolve(part):
    """Set part t0/t1 (lecture seconds) from its opening and closing phrases."""
    if "t0" in part:
        return part
    a = find(TRANSCRIPT, part["from"], part.get("near", 0) - 60)
    z = find(TRANSCRIPT, part["to"], TRANSCRIPT[a]["start"]) + len(part["to"].split()) - 1
    nxt = TRANSCRIPT[z + 1]["start"] if z + 1 < len(TRANSCRIPT) else TRANSCRIPT[z]["end"] + 0.4
    prv = TRANSCRIPT[a - 1]["end"] if a > 0 else 0
    part["t0"] = round(max(prv + 0.02, TRANSCRIPT[a]["start"] - 0.2), 3)
    part["t1"] = round(min(nxt - 0.02, TRANSCRIPT[z]["end"] + 0.3), 3)
    return part


def build(part, out_dir):
    """Write the HyperFrames project for one part; returns its duration."""
    W = [w for w in TRANSCRIPT if part["t0"] - 0.05 <= w["start"] and w["end"] <= part["t1"] + 0.05]
    t0 = part["t0"]
    words = [dict(w, start=round(w["start"] - t0, 3), end=round(w["end"] - t0, 3)) for w in W]
    voice_end = round(part["t1"] - t0, 3)
    dur = round(voice_end + OUTRO, 3)
    fixes = {**FIXES, **{k.lower(): v for k, v in part.get("fixes", {}).items()}}

    # beats -> scenes
    scenes, cursor = [], 0.0
    beats = []
    title_beat = [(0.0, G(part["title"], None, "top", part.get("title_size", 64))),
                  (0.45, Wc(f"PART {part['n']}", "SŪRAH AL-KAHF SERIES", "mid", 52))]
    beats.append(("title", title_beat))
    for b in part["beats"]:
        items = []
        for phrase, card in b:
            at = words[find(words, phrase, cursor)]["start"] if isinstance(phrase, str) else float(phrase)
            cursor = max(cursor, at)
            items.append((max(at, TITLE_HOLD), card))
        beats.append(("beat", items))
    verses = []
    vcur = 0.0
    for v in part.get("verses", []):
        a = words[find(words, v["from"], vcur)]["start"] if isinstance(v["from"], str) else float(v["from"])
        a = max(a, TITLE_HOLD)
        if isinstance(v["to"], str):
            z = words[find(words, v["to"], a)]["end"]
            z = words[min(len(words) - 1, find(words, v["to"], a) + len(v["to"].split()) - 1)]["end"]
        else:
            z = a + float(v["to"])
        verses.append(dict(v, a=a, z=z))
        vcur = z
    # a verse card stays long enough to read its translation; cards wait for it
    for v in verses:
        v["hold"] = min(10.0, max(v["z"] - v["a"], 1.0 + 0.27 * len(v["en"].split())))
    latest = voice_end - 2.0
    for k, (kind, items) in enumerate(beats):
        if kind != "beat":
            continue
        fixed = []
        for at, card in items:
            for v in verses:
                if v["a"] - 0.3 <= at < v["a"] + v["hold"]:
                    at = v["a"] + v["hold"]
            fixed.append((min(at, latest), card))
        beats[k] = (kind, sorted(fixed, key=lambda x: x[0]))
    # a beat that now straddles a verse card is split around it
    split = []
    for kind, items in beats:
        if kind != "beat":
            split.append((kind, items))
            continue
        cur = [items[0]]
        for at, card in items[1:]:
            if any(cur[0][0] < v["a"] <= at for v in verses):
                split.append((kind, cur))
                cur = []
            cur.append((at, card))
        split.append((kind, cur))
    beats[:] = split
    # keep beats at least 2 s apart after the pushes above
    prev = TITLE_HOLD - 2.0
    for k, (kind, items) in enumerate(beats):
        if kind != "beat":
            continue
        shift = max(0.0, prev + 2.0 - items[0][0])
        items = [(min(at + shift, latest), card) for at, card in items]
        beats[k] = (kind, items)
        prev = items[0][0]
    # each beat runs from its first card to the next beat or verse
    marks = sorted([items[0][0] if k == "beat" else 0.0 for k, items in beats] + [v["a"] for v in verses] + [voice_end])
    sid = 0
    for kind, items in beats:
        st = items[0][0] if kind == "beat" else 0.0
        st = max(0.0, st - 0.12) if kind == "beat" else 0.0
        nxt = min(m for m in marks if m > items[0][0] + 1e-3) if kind == "beat" else min(m for m in marks if m > 0.5)
        sid += 1
        sc = Scene(f"b{sid}", st, max(st + 1.2, nxt - 0.05))
        for at, card in items:
            sc.add(card, at)
        scenes.append(sc)
    for vi, v in enumerate(verses):
        nxt = min([m for m in marks if m > v["a"] + 1e-3])
        end = max(nxt - 0.05, v["z"] + 0.6)
        sc = Scene(f"v{vi + 1}", max(0.0, v["a"] - 0.1), min(end, voice_end))
        sc.verse = v
        scenes.append(sc)
    scenes.sort(key=lambda s: s.start)
    # trim overlaps: a scene ends where the next begins
    for i in range(len(scenes) - 1):
        scenes[i].end = min(scenes[i].end, scenes[i + 1].start - 0.02)
    outro = Scene("outro", voice_end, dur)
    nxt_txt = f"PART {part['n'] + 1} COMING NEXT" if not part.get("last") else "SŪRAH AL-KAHF SERIES · COMPLETE"
    outro.add(G("Share this reminder", nxt_txt, "top", 64), voice_end)
    outro.parts.append(
        '<div id="outro-ig" class="cut igqr" data-in="0.4" data-fx="pop" data-rot="0" style="left:330px;top:548px;width:420px;z-index:5">'
        '<img src="assets/img/ig-qr.png" alt="Instagram QR code: @ALNOORMEDIAKSA" />'
        '<div class="ig-cap">SCAN TO FOLLOW ON INSTAGRAM</div></div>'
    )
    outro.parts.append(
        '<div id="outro-apps" class="cut apps" data-in="1.2" data-fx="flip" data-rot="0" style="left:40px;top:1062px;width:1000px;z-index:5">'
        '<div class="apps-k">DOWNLOAD FREE</div><div class="apps-h">Qur’an &amp; Duas in your pocket</div>'
        '<div class="apps-row"><div class="apps-col">'
        '<div class="app"><img class="tile" src="assets/img/app-quran.png" alt="Quran in Kannada app" /><div class="apps-l">KANNADA</div></div>'
        '<div class="app"><img class="tile" src="assets/img/app-hisnul.png" alt="Hisnul Muslim app: daily duas and adhkar" /><div class="apps-l">ENGLISH · KANNADA · URDU · MALAYALAM · TAMIL</div></div></div>'
        '<div class="apps-scan"><img class="qr" src="assets/img/app-qr.png" alt="QR code to download the apps" />'
        '<div class="apps-k">SCAN ME</div></div></div></div>'
    )
    outro.sfx.append(("swish", voice_end + 0.4))
    outro.sfx.append(("swish", voice_end + 1.2))
    scenes.append(outro)

    # ---- write project
    out_dir.mkdir(parents=True, exist_ok=True)
    comp = out_dir / "compositions"
    comp.mkdir(exist_ok=True)
    for old in comp.glob("*.html"):
        old.unlink()
    sfx = []
    for sc in scenes:
        if hasattr(sc, "verse"):
            page = verse_html(sc)
            sfx.append(("swish", sc.start))
        else:
            page = scene_html(sc, last=sc.id == "outro")
            sfx += sc.sfx
        (comp / f"{sc.id}.html").write_text(recolor(page, part["pal"]))
    verse_spans = [(v["a"] - 0.1, v["z"]) for v in verses if v.get("mute")]
    (comp / "captions.html").write_text(recolor(captions_html(words, part, fixes, verse_spans, voice_end), part["pal"]))
    (out_dir / "index.html").write_text(recolor(index_html(part, scenes, dur, voice_end), part["pal"]))
    synth_sfx(sfx, dur, out_dir / "assets" / "sfx.wav")
    return dur


# ------------------------------------------------------------------ html
FONTS = """
    @font-face { font-family: "Cond HF"; font-weight: 900; src: url("assets/fonts/roboto-condensed-latin-900-normal.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2013-201D, U+2026; }
    @font-face { font-family: "Cond HF"; font-weight: 900; src: url("assets/fonts/roboto-condensed-latin-ext-900-normal.woff2") format("woff2"); unicode-range: U+0100-02AF, U+1E00-1EFF; }
    @font-face { font-family: "Oswald HF"; font-weight: 600; src: url("assets/fonts/oswald-latin-600-normal.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2013-201D, U+2026; }
    @font-face { font-family: "Oswald HF"; font-weight: 600; src: url("assets/fonts/oswald-latin-ext-600-normal.woff2") format("woff2"); unicode-range: U+0100-02AF, U+1E00-1EFF; }
    @font-face { font-family: "Amiri HF"; font-weight: 700; src: url("assets/fonts/amiri-arabic-700-normal.woff2") format("woff2"); unicode-range: U+0600-06FF, U+0750-077F, U+08A0-08FF, U+FB50-FDFF, U+FE70-FEFF, U+200C-200F, U+25CC; }
    @font-face { font-family: "Amiri HF"; font-weight: 700; src: url("assets/fonts/amiri-latin-700-normal.woff2") format("woff2"); unicode-range: U+0000-00FF; }
"""

CARD_CSS = """
    .paper, .stamp, .cut { position: absolute; }
    .paper { padding: 18px 26px; text-align: center; border-radius: 12px; color: #0b2a63;
      box-shadow: 0 16px 34px rgba(0, 0, 0, 0.5), 0 0 0 2px rgba(240, 198, 79, 0.55); }
    .paper.yel { background: linear-gradient(160deg, #f8dc82, #f0c64f 55%, #d6a63a); }
    .paper.wht { background: linear-gradient(160deg, #fffaf0, #efe6d2); }
    .paper.frm { background: linear-gradient(160deg, #15408a, #0b2a63); color: #fff4d6; padding: 28px 22px 22px; }
    .paper.frm::after { content: ""; position: absolute; inset: 9px; border: 2px solid #f0c64f; border-radius: 8px; pointer-events: none; }
    .paper.num { padding-top: 18px; }
    .t-cond { font-family: "Cond HF", sans-serif; font-weight: 900; line-height: 1.02; }
    .t-sub { font-family: "Oswald HF", sans-serif; font-weight: 600; letter-spacing: 0.06em; line-height: 1.2; margin-top: 6px; color: #0b2a63; }
    .paper.frm .t-sub { color: #f0c64f; }
    .t-ar { font-family: "Amiri HF", serif; font-weight: 700; line-height: 1.5; }
    .stamp { text-align: center; }
    .stamp-in { display: inline-block; font-family: "Cond HF", sans-serif; font-weight: 900; letter-spacing: 0.04em; white-space: nowrap;
      color: #d94436; border: 7px solid #d94436; outline: 3px solid #d94436; outline-offset: 5px; padding: 2px 26px;
      border-radius: 10px; background: rgba(255, 250, 240, 0.94); }
    .cut.logo img { width: 100%; height: 100%; border-radius: 50%; box-shadow: 0 0 0 5px #f0c64f, 0 12px 26px rgba(0,0,0,0.5); }
    .igqr img { display: block; width: 420px; height: 418px; border-radius: 26px; box-shadow: 0 0 0 6px #f0c64f, 0 20px 40px rgba(0,0,0,0.55); }
    .ig-cap { margin-top: 22px; text-align: center; font-family: "Oswald HF", sans-serif; font-weight: 600; font-size: 30px; letter-spacing: 0.1em; color: #fff4d6; white-space: nowrap; }
    .apps { padding: 26px 34px 30px; border-radius: 24px; background: #03241d; border: 4px solid #f0c814; box-shadow: 0 20px 44px rgba(0,0,0,0.6); }
    .apps-k { font-family: "Oswald HF", sans-serif; font-weight: 600; font-size: 30px; letter-spacing: 0.18em; color: #f0c814; }
    .apps-h { font-family: "Cond HF", sans-serif; font-weight: 900; font-size: 56px; line-height: 1.05; color: #ffffff; margin: 4px 0 16px; }
    .apps-l { font-family: "Oswald HF", sans-serif; font-weight: 500; font-size: 28px; letter-spacing: 0.06em; color: #ffffff; opacity: 0.92; margin: 6px 0 0; white-space: nowrap; }
    .apps-row { display: flex; align-items: center; justify-content: space-between; }
    .apps-col { display: flex; flex-direction: column; gap: 14px; }
    .apps-col .tile { display: block; height: 160px; width: auto; }
    .apps-scan { display: flex; flex-direction: column; align-items: center; gap: 10px; }
    .apps-scan .qr { display: block; width: 300px; height: 300px; image-rendering: pixelated; }
    .qcard { padding: 56px 46px 34px; display: flex; flex-direction: column; align-items: center; justify-content: center;
      background: radial-gradient(120% 90% at 50% 0%, #17448f, #0a2352); color: #fff4d6; border-radius: 18px; }
    .qcard::after { content: ""; position: absolute; inset: 14px; border: 2px solid #f0c64f; border-radius: 10px; pointer-events: none; }
    .q-head { font-family: "Amiri HF", serif; font-weight: 700; font-size: 42px; color: #f0c64f; }
    .q-ar { font-family: "Amiri HF", serif; font-weight: 700; line-height: 1.75; color: #fff4d6; margin: 6px 0 12px; text-align: center; }
    .qw { position: relative; display: inline-block; opacity: 0.2; padding: 0 4px; }
    .qw .hl { position: absolute; left: -2px; right: -2px; top: 36%; bottom: 14%; background: rgba(240, 198, 79, 0.42); z-index: 0; transform-origin: 100% 50%; }
    .qw .tx { position: relative; z-index: 1; }
    .q-quote { font-family: "Oswald HF", sans-serif; font-weight: 600; line-height: 1.3; letter-spacing: 0.03em; text-transform: uppercase; color: #f5ecd6; text-align: center; }
    .q-ref { margin-top: 16px; font-family: "Oswald HF", sans-serif; font-weight: 600; font-size: 28px; letter-spacing: 0.08em; color: #f0c64f; }
"""

SCENE_JS = """
    (function () {
      const tl = gsap.timeline({ paused: true });
      const all = Array.from(document.querySelectorAll('[data-composition-id="%ID%"]'));
      const scope = all.find((el) => el.hasAttribute("data-scene-duration")) || all.find((el) => el.querySelector(".stage")) || all[0];
      const D = %DUR%;
      const stage = scope.querySelector(".stage");
      const FX = {
        flip: (el, r, t) => tl.fromTo(el, { opacity: 0, rotationY: -100, transformPerspective: 1100, rotation: r * 0.4, y: 10 },
          { opacity: 1, rotationY: 0, rotation: r * 0.4, y: 0, duration: 0.5, ease: "back.out(1.4)" }, t),
        drop: (el, r, t) => tl.fromTo(el, { opacity: 0, y: -90, rotation: r - 8 },
          { opacity: 1, y: 0, rotation: r * 0.4, duration: 0.45, ease: "bounce.out" }, t),
        pop: (el, r, t) => tl.fromTo(el, { opacity: 0, scale: 0 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.6)" }, t),
        stamp: (el, r, t) => {
          tl.fromTo(el, { opacity: 0, scale: 2.3, rotation: r - 14 }, { opacity: 0.95, scale: 1, rotation: r, duration: 0.17, ease: "power4.in" }, t);
          tl.fromTo(stage, { x: 0, y: 0 }, { keyframes: [{ x: -9, y: 5, duration: 0.04 }, { x: 7, y: -4, duration: 0.05 }, { x: -3, y: 2, duration: 0.05 }, { x: 0, y: 0, duration: 0.06 }], immediateRender: false }, t + 0.17);
        },
      };
      scope.querySelectorAll("[data-in]").forEach((el) => FX[el.dataset.fx](el, parseFloat(el.dataset.rot || "0"), parseFloat(el.dataset.in)));
      scope.querySelectorAll(".qw").forEach((w) => {
        const t = parseFloat(w.dataset.t);
        tl.fromTo(w, { opacity: 0.2 }, { opacity: 1, duration: 0.2, ease: "power1.out" }, t);
        tl.fromTo(w.querySelector(".hl"), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power2.out" }, t);
      });
      if (%EXIT%) tl.to(stage, { opacity: 0, y: -26, duration: 0.2, ease: "power2.in" }, D - 0.2);
      window.__timelines["%ID%"] = tl;
    })();
"""


def scene_page(sid, dur, body, exit_=True):
    return (
        "<template>\n  <style>\n" + FONTS
        + "    #root { position: absolute; inset: 0; pointer-events: none; }\n    .stage { position: absolute; inset: 0; }\n"
        + CARD_CSS + "  </style>\n"
        + f'  <div id="root" data-composition-id="{sid}" data-scene-duration="{round(dur, 3)}" data-width="1080" data-height="1920" data-layout-allow-overlap>\n'
        + '   <div class="stage">\n    ' + body + "\n   </div>\n  </div>\n  <script>"
        + SCENE_JS.replace("%ID%", sid).replace("%DUR%", str(round(dur, 3))).replace("%EXIT%", "true" if exit_ else "false")
        + "  </script>\n</template>\n"
    )


def scene_html(sc, last=False):
    return scene_page(sc.id, sc.end - sc.start, "\n    ".join(sc.parts), exit_=not last)


def verse_html(sc):
    v = sc.verse
    toks = v["ar"].split()
    span = max(0.6, min(v["z"] - v["a"], 0.55 * len(toks) + 1.0))
    body_words = " ".join(
        f'<span id="{sc.id}-w{i}" class="qw" data-t="{sc.local(v["a"] + span * i / len(toks))}"><span class="hl"></span><span class="tx">{t}</span></span>'
        for i, t in enumerate(toks)
    )
    arsize = v.get("size", 64 if len(toks) <= 8 else 54 if len(toks) <= 14 else 46)
    qsize = 32 if len(v["en"]) < 110 else 28
    inner = (
        '<div class="q-head" lang="ar" dir="rtl">قَالَ اللَّهُ تَعَالَىٰ</div>'
        if v.get("kind", "quran") == "quran" else '<div class="q-head">' + e(v.get("head", "The Prophet ﷺ said")) + "</div>"
    )
    inner += (f'<div class="q-ar" lang="ar" dir="rtl" style="font-size:{arsize}px">{body_words}</div>' if toks else "")
    inner += f'<div class="q-quote" style="font-size:{qsize}px">{e(v["en"])}</div><div class="q-ref">{e(v["ref"])}</div>'
    card = (
        f'<div id="{sc.id}-card" class="paper qcard" data-in="0" data-fx="flip" data-rot="0" '
        f'style="left:80px;top:380px;width:840px;min-height:520px;z-index:2">{inner}</div>'
    )
    return scene_page(sc.id, sc.end - sc.start, card)


CAPTIONS = """<template>
  <style>
%FONTS%
    #root { position: absolute; inset: 0; pointer-events: none; }
    .cap { position: absolute; left: 80px; width: 860px; bottom: 760px; overflow: visible; }
    .cap-row { display: flex; flex-wrap: wrap; justify-content: center; align-items: flex-end; gap: 12px 14px; }
    .chip { display: inline-block; opacity: 0; padding: 4px 18px 8px; font-family: "Cond HF", sans-serif; font-weight: 900;
      font-size: 74px; line-height: 1.02; border-radius: 16px; color: #0b2a63; background: linear-gradient(170deg, #fffaf0, #eee5d0);
      box-shadow: 0 10px 22px rgba(0, 0, 0, 0.45); }
    .chip.em { background: linear-gradient(170deg, #f8dc82, #e2b13f); box-shadow: 0 10px 22px rgba(0,0,0,0.45), 0 0 26px rgba(240,198,79,0.55); }
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
%BODY%
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
    document.querySelectorAll(".cap").forEach((cap) => {
      const start = parseFloat(cap.dataset.start);
      const end = start + parseFloat(cap.dataset.duration);
      cap.querySelectorAll(".chip").forEach((c) => {
        const at = Math.max(start, parseFloat(c.dataset.t));
        const em = c.classList.contains("em");
        tl.fromTo(c, { opacity: 0, rotationX: -95, transformPerspective: 700, y: 24, scale: 0.9 },
          { opacity: 1, rotationX: 0, y: 0, scale: em ? 1.1 : 1, duration: 0.3, ease: "back.out(2)" }, at);
        if (em) tl.to(c, { scale: 1, duration: 0.3, ease: "power2.out" }, at + 0.3);
      });
      tl.to(cap.querySelector(".cap-row"), { opacity: 0, y: 12, duration: 0.12, ease: "power2.in" }, end - 0.12);
    });
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


def captions_html(words, part, fixes, verse_spans, voice_end):
    emph = {norm(x) for x in part.get("emph", [])}
    ws = [w for w in words if not any(a <= w["start"] < z for a, z in verse_spans)]
    groups, cur = [], []
    for i, w in enumerate(ws):
        if cur:
            gap = w["start"] - cur[-1]["end"]
            chars = sum(len(x["text"]) + 1 for x in cur) + len(w["text"])
            if gap > 0.35 or len(cur) >= 3 or chars > 20 or re.search(r"[.,?!;:]$", cur[-1]["text"]):
                groups.append(cur)
                cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    blocks = []
    for gi, g in enumerate(groups):
        start = max(0.05, g[0]["start"] - 0.08)
        nxt = groups[gi + 1][0]["start"] - 0.08 if gi + 1 < len(groups) else voice_end
        end = min(nxt - 0.02, g[-1]["end"] + 0.7)
        for a, z in verse_spans:
            if start < a < end:
                end = a - 0.02
        if end - start < 0.2:
            end = start + 0.2
        chips = []
        for wi, w in enumerate(g):
            raw = w["text"].strip()
            core = norm(raw)
            text = raw
            key = core.strip("'")
            if key in fixes:
                text = re.sub(r"[A-Za-z'ʿāīūḥ’]+", fixes[key], raw, count=1)
            cls = "chip em" if key in emph else "chip"
            chips.append(f'<span id="c{gi}-{wi}" class="{cls}" data-t="{w["start"]:.3f}">{e(text)}</span>')
        blocks.append(
            f'    <div id="cap{gi}" class="clip cap" data-start="{start:.3f}" data-duration="{end - start:.3f}" data-track-index="0">'
            f'<div class="cap-row">{"".join(chips)}</div></div>'
        )
    return CAPTIONS.replace("%FONTS%", FONTS).replace("%BODY%", "\n".join(blocks))


INDEX = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
%FONTS%
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0b2a63; }
      #root { position: relative; width: 100%; height: 100%; background: #0b2a63; }
      #ground { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      #strip { position: absolute; left: 0; top: 1545px; width: 1080px; height: 375px; background: #061230; border-top: 4px solid #f0c64f; z-index: 1; }
      #socials { position: absolute; left: 60px; top: 1752px; width: 960px; height: 82px; mix-blend-mode: screen; z-index: 2; }
      #head { position: absolute; left: 56px; top: 226px; width: 960px; height: 150px; z-index: 7; }
      #head-logo { position: absolute; left: 0; top: 0; width: 150px; height: 150px; border-radius: 50%; box-shadow: 0 0 0 4px #f0c64f, 0 8px 18px rgba(0,0,0,0.5); }
      #youth { position: absolute; left: 520px; top: 1590px; width: 520px; height: 130px; z-index: 3; display: flex; align-items: center; gap: 20px; }
      #youth img { width: 124px; height: 124px; border-radius: 50%; box-shadow: 0 0 0 4px #f0c64f, 0 8px 18px rgba(0,0,0,0.5); }
      #youth .yk { font-family: "Oswald HF", sans-serif; font-weight: 600; font-size: 40px; letter-spacing: 0.06em; color: #fff4d6; line-height: 1.05; }
      #youth .yh { font-family: "Oswald HF", sans-serif; font-weight: 600; font-size: 30px; letter-spacing: 0.04em; color: #f0c64f; }
      #head-shorts { position: absolute; left: 172px; top: 42px; padding: 6px 18px 8px; border-radius: 10px; background: #d94436; color: #fff;
        font-family: "Cond HF", sans-serif; font-weight: 900; font-size: 44px; letter-spacing: 0.06em; box-shadow: 0 8px 16px rgba(0,0,0,0.4); }
      #head-series { position: absolute; left: 370px; top: 42px; padding: 6px 20px 8px; border-radius: 10px; border: 2px solid #f0c64f;
        background: linear-gradient(160deg, #15408a, #0b2a63); color: #fff4d6; font-family: "Oswald HF", sans-serif; font-weight: 600;
        font-size: 38px; letter-spacing: 0.05em; box-shadow: 0 8px 16px rgba(0,0,0,0.4); white-space: nowrap; }
      #head-series b { color: #f0c64f; font-weight: 600; }
      #photo { position: absolute; left: 34px; top: 1186px; width: 440px; height: 420px; z-index: 6; }
      #win { position: absolute; left: 0; top: 0; width: 440px; height: 420px; overflow: hidden; background: #0b2a63; border: 5px solid #f0c64f; border-radius: 22px;
        box-shadow: 0 0 0 9px rgba(6, 18, 48, 0.95), 0 0 0 12px #f0c64f, 0 24px 50px rgba(0, 0, 0, 0.6); }
      #cam { position: absolute; inset: 0; transform-origin: 50% 32%; }
      #footage, #footlast { position: absolute; left: 0; top: 0; width: 430px; height: 430px; object-fit: cover; }
      #logo { position: absolute; left: 360px; top: 336px; width: 130px; height: 130px; border-radius: 50%; box-shadow: 0 0 0 4px #f0c64f, 0 8px 18px rgba(0,0,0,0.5); }
      #name { position: absolute; left: 540px; top: 1262px; z-index: 6; }
      #name-1 { display: inline-block; padding: 8px 20px 10px; font-family: "Cond HF", sans-serif; font-weight: 900; font-size: 48px;
        background: linear-gradient(160deg, #15408a, #0b2a63); color: #fff4d6; border: 2px solid #f0c64f; border-radius: 10px; box-shadow: 0 10px 22px rgba(0,0,0,0.5); }
      #name-2 { display: inline-block; margin: 12px 0 0 90px; padding: 0 26px 4px; font-family: "Amiri HF", serif; font-weight: 700; font-size: 46px;
        background: linear-gradient(160deg, #f8dc82, #e2b13f); color: #0b2a63; border-radius: 10px; box-shadow: 0 10px 22px rgba(0,0,0,0.5); }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="%DUR%" data-width="1080" data-height="1920">
      <img id="ground" src="assets/img/navy-stars.jpg" alt="" />
      <div id="strip"></div>
      <img id="socials" src="assets/img/socials.png" alt="YouTube and Instagram: ALNOORMEDIAKSA. Facebook: KSA RIYADH UNIT" />
      <div id="youth"><img src="assets/img/youth-logo.png" alt="KSA Youth logo" /><div><div class="yk">KSA YOUTH WING</div><div class="yh">@ksa.youth.official</div></div></div>
      <div id="head">
        <img id="head-logo" src="assets/img/ksa-logo.png" alt="Karnataka Salafi Association, Riyadh Unit" />
        <div id="head-shorts">SHORTS</div>
        <div id="head-series">AL-KAHF SERIES · <b>PART %N%</b></div>
      </div>
      <div id="photo" data-layout-allow-overlap>
        <div id="win">
          <div id="cam">
            <video id="footage" class="clip" src="assets/footage.mp4" data-start="0" data-duration="%VOICE%" data-track-index="1" muted playsinline></video>
            <img id="footlast" class="clip" src="assets/img/foot-last.jpg" alt="" data-start="%VOICE%" data-duration="%OUTRO%" data-track-index="1" />
          </div>
        </div>
      </div>
      <div id="name">
        <div id="name-1">Abu Mussab Al Aqari</div><br />
        <div id="name-2" lang="ar" dir="rtl">حفظه الله</div>
      </div>
      <audio id="voice" src="assets/voice.m4a" data-start="0" data-duration="%VOICE%" data-track-index="3"></audio>
      <audio id="sfx" src="assets/sfx.wav" data-start="0" data-duration="%DUR%" data-track-index="4" data-volume="0.7"></audio>
%HOSTS%
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="%VOICE%" data-track-index="5" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:8"></div>
    </div>
    <script>
      const tl = gsap.timeline({ paused: true });
      tl.fromTo("#head", { opacity: 0, y: -40 }, { opacity: 1, y: 0, duration: 0.5, ease: "back.out(1.6)" }, 0.1);
      tl.fromTo("#head-shorts", { scale: 1 }, { keyframes: [{ scale: 1.12, duration: 0.18 }, { scale: 1, duration: 0.3 }], immediateRender: false }, 0.7);
      tl.to(["#photo", "#name", "#youth"], { opacity: 0, y: 40, duration: 0.45, ease: "power2.in" }, %VOICE%);
%CAM%
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


def index_html(part, scenes, dur, voice_end):
    hosts = [
        f'      <div id="{s.id}" data-composition-id="{s.id}" data-composition-src="compositions/{s.id}.html" '
        f'data-start="{round(s.start, 3)}" data-duration="{round(s.end - s.start, 3)}" data-track-index="2" '
        f'data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:4"></div>'
        for s in scenes
    ]
    # camera: a slow push during each beat, a quick punch-in on each new beat
    cam = ['      tl.set("#cam", { scale: 1.08, y: 0 }, 0);']
    for k, s in enumerate(scenes):
        if s.id == "outro":
            break
        tight = k % 2 == 1
        cam.append(f'      tl.to("#cam", {{ scale: {1.2 if tight else 1.08}, y: {-8 if tight else 0}, duration: 0.35, ease: "power3.out" }}, {round(s.start, 3)});')
        nxt = scenes[k + 1].start if k + 1 < len(scenes) else s.end
        push = round(min(s.end, nxt) - s.start - 0.5, 3)
        if push > 0.8:
            cam.append(f'      tl.to("#cam", {{ scale: {1.26 if tight else 1.13}, duration: {push}, ease: "sine.inOut" }}, {round(s.start + 0.36, 3)});')
    page = INDEX
    for k, v in {"%FONTS%": FONTS, "%DUR%": str(dur), "%VOICE%": str(voice_end), "%OUTRO%": str(round(dur - voice_end, 3)),
                 "%N%": str(part["n"]), "%HOSTS%": "\n".join(hosts), "%CAM%": "\n".join(cam)}.items():
        page = page.replace(k, v)
    return page


# ------------------------------------------------------------------ sound
SR = 44100


def synth_sfx(events, dur, path):
    rng = np.random.default_rng(3)
    out = np.zeros(int(dur * SR) + SR, np.float32)

    def place(sig, t):
        i = int(max(0, t) * SR)
        out[i : i + len(sig)] += sig[: len(out) - i]

    def band(noise, lo, hi):
        f = np.fft.rfft(noise)
        fr = np.fft.rfftfreq(len(noise), 1 / SR)
        f[(fr < lo) | (fr > hi)] = 0
        return np.fft.irfft(f, len(noise)).astype(np.float32)

    for kind, t in events:
        if kind == "swish":
            n = int(0.22 * SR)
            env = np.sin(np.linspace(0, math.pi, n)) ** 2
            sig = band(rng.normal(0, 1, n), 900, 6000) * env
            place(sig / (np.abs(sig).max() + 1e-6) * 0.2, t - 0.04)
        else:
            n = int(0.28 * SR)
            tt = np.arange(n) / SR
            body = np.sin(2 * math.pi * 78 * tt) * np.exp(-tt * 22)
            click = band(rng.normal(0, 1, n), 200, 3000) * np.exp(-tt * 60)
            place((body * 0.8 + click / (np.abs(click).max() + 1e-6) * 0.5) * 0.6, t)
    out = np.clip(out, -0.95, 0.95)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((out * 32767).astype(np.int16).tobytes())


def copy_shared(out_dir, part_name):
    (out_dir / "assets").mkdir(parents=True, exist_ok=True)
    for d in ("fonts", "img", "vendor"):
        shutil.copytree(SHARED / d, out_dir / "assets" / d, dirs_exist_ok=True)
    for f in ("hyperframes.json", "CLAUDE.md", "AGENTS.md"):
        shutil.copy2(SHARED / f, out_dir / f)
    (out_dir / "package.json").write_text((SHARED / "package.json").read_text().replace("righteous-friends-short", part_name))
    (out_dir / "meta.json").write_text(json.dumps({"id": part_name, "name": part_name}, indent=2) + "\n")
