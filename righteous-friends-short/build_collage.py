"""Paper-collage edit: builds index.html, compositions/*.html and assets/sfx.wav.

Style taken from the person's sample: an aged map-paper ground, the speaker in a
taped torn photo at bottom-left with a name tag, paper notes, pins and string,
red stamps and marker strokes in the upper area, and word-by-word paper-chip
captions. Recited Qur'an is shown from the verse text, not the transcript.

    python3 make_assets.py      # once: paper texture and logo
    python3 build_collage.py    # after editing any cue below
"""

import html
import json
import math
import random
import wave
from pathlib import Path

import shutil
import sys

import numpy as np

ROOT = Path(__file__).parent
THEME_NAME = sys.argv[1] if len(sys.argv) > 1 else "paper"
W = json.loads((ROOT / "assets/transcript.json").read_text())
VOICE_END = 83.74
FOOTAGE_END = 82.8  # the source's own closing wipe starts after this
DURATION = 87.0  # voice + a held last verse + a short follow card

e = html.escape


def ws(i):
    return W[i]["start"]


# ------------------------------------------------------------------ themes
# Same words, timing and scenes; each theme changes colours, frames and motion.
THEMES = {
    "paper": dict(
        label="Paper Collage", dir=".", ground="paper-map.jpg", stroke="#c8302c",
        strip_top="#f3eee2", strip_main="#2b3346", strip_amp=1, strip_gap=0, rotscale=1,
        fxmap={}, capmode="slap", scene_css="", caption_css="", index_css="",
    ),
    "navy": dict(
        label="Royal Navy & Gold", dir="../righteous-friends-navy", ground="navy-stars.jpg", stroke="#f0c64f",
        strip_top="#f0c64f", strip_main="#061230", strip_amp=0, strip_gap=4, rotscale=0,
        fxmap={"slap": "flip", "drop": "flip"}, capmode="flip",
        scene_css="""
    .paper { border-radius: 12px; color: #0b2a63; box-shadow: 0 16px 34px rgba(0, 0, 0, 0.5), 0 0 0 2px rgba(240, 198, 79, 0.55); }
    .paper.yel { background: linear-gradient(160deg, #f8dc82, #f0c64f 55%, #d6a63a); }
    .paper.wht, .paper.chip, .paper.blank { background: linear-gradient(160deg, #fffaf0, #efe6d2); }
    .paper.frm { background: linear-gradient(160deg, #15408a, #0b2a63); color: #fff4d6; }
    .paper.frm::after, .paper.frm2::after { border: 2px solid #f0c64f; border-radius: 8px; }
    .paper.frm2 { color: #0b2a63; }
    .t-sub { color: #0b2a63; }
    .paper.frm .t-sub { color: #f0c64f; }
    .stamp-in { color: #d94436; border-color: #d94436; outline-color: #d94436; background: rgba(255, 250, 240, 0.92); border-radius: 10px; }
    .pin { background: radial-gradient(circle at 35% 35%, #fff3c2, #f0c64f 55%, #a37612); }
    .dot { background: #f0c64f; box-shadow: 0 0 0 7px rgba(240, 198, 79, 0.3); }
    .heart path { fill: #d94436; }
    .tape { display: none; }
    .qcard { background: radial-gradient(120% 90% at 50% 0%, #17448f, #0a2352); color: #fff4d6; border-radius: 18px; }
    .qcard::after { border: 2px solid #f0c64f; border-radius: 10px; }
    .q-head { color: #f0c64f; }
    .q-ar { color: #fff4d6; }
    .qw .hl { background: rgba(240, 198, 79, 0.42); }
    .q-quote { color: #f5ecd6; }
    .q-spoken { color: #fff4d6; }
    .q-spoken .sw.em { background: #f0c64f; color: #0b2a63; }
    .q-ref { color: #f0c64f; }
""",
        caption_css="""
    .chip { border-radius: 16px; color: #0b2a63; background: linear-gradient(170deg, #fffaf0, #eee5d0);
      box-shadow: 0 10px 22px rgba(0, 0, 0, 0.45); }
    .chip.em { background: linear-gradient(170deg, #f8dc82, #e2b13f); color: #0b2a63; box-shadow: 0 10px 22px rgba(0,0,0,0.45), 0 0 26px rgba(240,198,79,0.55); }
""",
        index_css="""
      #root, html, body { background: #0b2a63; }
      #photo svg.torn, #photo .tape, #arrow { display: none; }
      #win { left: 0; top: 0; width: 440px; height: 420px; border: 5px solid #f0c64f; border-radius: 22px;
        box-shadow: 0 0 0 9px rgba(6, 18, 48, 0.95), 0 0 0 12px #f0c64f, 0 24px 50px rgba(0, 0, 0, 0.6); }
      #footage, #footlast, #footfirst { width: 430px; height: 431px; }
      #logo { left: 360px; top: 336px; width: 130px; height: 130px; box-shadow: 0 0 0 4px #f0c64f, 0 8px 18px rgba(0,0,0,0.5); }
      #name { left: 540px; top: 1262px; }
      #name-1 { background: linear-gradient(160deg, #15408a, #0b2a63); color: #fff4d6; border: 2px solid #f0c64f; border-radius: 10px; box-shadow: 0 10px 22px rgba(0,0,0,0.5); }
      #name-2 { background: linear-gradient(160deg, #f8dc82, #e2b13f); color: #0b2a63; border-radius: 10px; }
""",
    ),
    "emerald": dict(
        label="Emerald Mihrab", dir="../righteous-friends-emerald", ground="emerald-stars.jpg", stroke="#e2be6e",
        strip_top="#e2be6e", strip_main="#04241c", strip_amp=0, strip_gap=4, rotscale=0,
        fxmap={"slap": "rise", "drop": "rise"}, capmode="rise",
        scene_css="""
    .paper { border-radius: 16px; color: #0b3b2e; box-shadow: 0 18px 38px rgba(0, 0, 0, 0.45); }
    .paper.yel { background: linear-gradient(160deg, #f5dc95, #e2be6e 60%, #c9a04e); }
    .paper.wht, .paper.chip, .paper.blank, .paper.frm { background: linear-gradient(160deg, #fcf7ec, #ece1c9); }
    .paper.frm { border-radius: 90px 90px 16px 16px; padding-top: 44px; }
    .paper.frm::after, .paper.frm2::after { border: 2px solid #c9a04e; border-radius: 82px 82px 10px 10px; inset: 8px; }
    .paper.frm2 { border-radius: 90px 90px 16px 16px; padding-top: 34px; }
    .t-sub { color: #0f5a44; }
    .stamp-in { color: #a8261d; border-color: #a8261d; outline-color: #a8261d; background: rgba(252, 247, 236, 0.94); border-radius: 60px; }
    .pin { background: radial-gradient(circle at 35% 35%, #fff3c2, #e2be6e 55%, #8f6a22); }
    .dot { background: #e2be6e; box-shadow: 0 0 0 7px rgba(226, 190, 110, 0.3); }
    .heart path { fill: #b8322a; }
    .tape { display: none; }
    .qcard { border-radius: 330px 330px 20px 20px; padding-top: 92px; padding-bottom: 26px; background: linear-gradient(160deg, #fcf7ec, #ece1c9); }
    .q-ar { font-size: 60px; line-height: 1.65; }
    .q-quote { font-size: 30px; }
    .qcard::after { border: 2px solid #c9a04e; border-radius: 320px 320px 12px 12px; inset: 12px; }
    .q-head { color: #0f5a44; }
    .qw .hl { background: rgba(201, 160, 78, 0.5); }
    .q-ref { color: #0f5a44; }
    .q-spoken .sw.em { background: #e2be6e; }
""",
        caption_css="""
    .chip { background: none; box-shadow: none; padding: 0 6px; font-size: 84px; color: #fffaf0;
      text-shadow: 0 5px 16px rgba(0, 0, 0, 0.7), 0 0 3px rgba(0, 0, 0, 0.8); }
    .chip.em { background: none; color: #f1cf7a; }
""",
        index_css="""
      #root, html, body { background: #0d4a3a; }
      #photo svg.torn, #photo .tape, #arrow { display: none; }
      #win { left: 0; top: 0; width: 440px; height: 420px; border: 5px solid #e2be6e; border-radius: 220px 220px 18px 18px;
        box-shadow: 0 0 0 9px rgba(4, 36, 28, 0.95), 0 0 0 12px #e2be6e, 0 24px 50px rgba(0, 0, 0, 0.55); }
      #footage, #footlast, #footfirst { width: 430px; height: 431px; top: 4px; }
      #cam { transform-origin: 50% 40%; }
      #logo { left: 360px; top: 336px; width: 130px; height: 130px; box-shadow: 0 0 0 4px #e2be6e, 0 8px 18px rgba(0,0,0,0.5); }
      #name { left: 540px; top: 1262px; }
      #name-1 { background: linear-gradient(160deg, #fcf7ec, #ece1c9); color: #0b3b2e; border-radius: 12px; box-shadow: 0 10px 22px rgba(0,0,0,0.45); }
      #name-2 { background: linear-gradient(160deg, #f5dc95, #d2ab58); color: #0b3b2e; border-radius: 12px; }
""",
    ),
}
THEME = THEMES[THEME_NAME]
OUT = (ROOT / THEME["dir"]).resolve()

# ------------------------------------------------------------------ helpers
# Every animated element carries data-in (scene-local seconds), data-fx and
# data-rot; one shared script turns them into tweens, so the HTML is the edit.


class Scene:
    def __init__(self, sid, start, end):
        self.id, self.start, self.end = sid, start, end
        self.parts, self.n, self.sfx = [], 0, []

    def _id(self):
        self.n += 1
        return f"{self.id}-{self.n}"

    def local(self, t):
        return max(0.0, round(t - self.start, 3))

    def add(self, cls, x, y, w, inner, at, fx="slap", rot=0.0, h=None, z=2, style=""):
        sid = self._id()
        hh = f"height:{h}px;" if h else ""
        self.parts.append(
            f'<div id="{sid}" class="{cls}" data-in="{self.local(at)}" data-fx="{fx}" data-rot="{rot}" '
            f'style="left:{x}px;top:{y}px;width:{w}px;{hh}z-index:{z};{style}">{inner}</div>'
        )
        self.sfx.append(("thump" if fx == "stamp" else "swish", at))
        return sid

    def pin(self, x, y, at):
        sid = self._id()
        self.parts.append(
            f'<div id="{sid}" class="pin" data-in="{self.local(at)}" data-fx="pop" data-rot="0" '
            f'style="left:{x - 13}px;top:{y - 13}px"></div>'
        )
        return sid

    def stroke(self, d, at, dur=0.5, width=6, color=None, z=5, dashed=False, head=False):
        """A marker stroke drawn on (string, underline, circle, arrow)."""
        sid = self._id()
        color = color or THEME["stroke"]
        mk = f' marker-end="url(#ah-{sid})"' if head else ""
        self.parts.append(
            f'<svg id="{sid}" class="stroke" data-in="{self.local(at)}" data-fx="draw" data-dur="{dur}" '
            f'data-rot="0" viewBox="0 0 1080 1920" style="z-index:{z}">'
            f'<defs><marker id="ah-{sid}" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10" fill="none" stroke="{color}" stroke-width="2.2"/></marker></defs>'
            f'<path class="ln{" dashed" if dashed else ""}" d="{d}" pathLength="100" stroke="{color}" stroke-width="{width}"{mk}/></svg>'
        )
        self.sfx.append(("scratch", at, dur))
        return sid

    def html(self, extra_css=""):
        return SCENE_TEMPLATE.replace("%ID%", self.id).replace("%CSS%", extra_css).replace(
            "%BODY%", "\n    ".join(self.parts)
        ).replace("%DUR%", str(round(self.end - self.start, 3)))


def big(t, size=64, font="cond"):
    return f'<div class="t-{font}" style="font-size:{size}px">{t}</div>'


def sub(t, size=30):
    return f'<div class="t-sub" style="font-size:{size}px">{t}</div>'


def ar(t, size=64):
    return f'<div class="t-ar" lang="ar" dir="rtl" style="font-size:{size}px">{t}</div>'


def stamp(t, size=64):
    return f'<div class="stamp-in" style="font-size:{size}px">{t}</div>'


TAPE = '<span class="tape l"></span><span class="tape r"></span>'


def string_path(x1, y1, x2, y2, sag=40):
    mx, my = (x1 + x2) / 2, max(y1, y2) + sag
    return f"M{x1},{y1} Q{mx},{my} {x2},{y2}"


def circle_path(cx, cy, rx, ry):
    # a hand-drawn loop that overshoots its start
    pts = []
    for k in range(0, 23):
        a = -math.pi * 0.6 + k * (2.15 * math.pi / 22)
        r = 1 + 0.05 * math.sin(k * 1.7)
        pts.append(f"{cx + math.cos(a) * rx * r:.0f},{cy + math.sin(a) * ry * r:.0f}")
    return "M" + " L".join(pts)


# ------------------------------------------------------------------ scenes
scenes = []

# 1. title + "two friends"
s = Scene("s1", 0.0, 4.72)
s.add("paper yel", 100, 300, 880, big("Choosing Righteous Friends", 68), 0.0, fx="none", rot=-1.5)
s.add("paper wht", 180, 424, 720, big("Before The Day Of Judgment", 50), 0.35, rot=1.2)
s.stroke("M590,505 Q720,516 860,502", 0.9, 0.35)
s.add("paper frm", 140, 600, 330, big("FRIEND", 70) + sub("الصَّاحِب · COMPANION", 28), ws(5), rot=-4)
s.add("paper frm", 610, 600, 330, big("FRIEND", 70) + sub("الصَّاحِب · COMPANION", 28), ws(6), rot=4)
s.pin(305, 606, ws(5) + 0.12)
s.pin(775, 606, ws(6) + 0.12)
s.stroke(string_path(305, 606, 775, 606, 50), ws(6) + 0.3, 0.45, 4)
s.add("paper chip", 400, 820, 280, big("A CONVERSATION", 34), ws(2), rot=-2)
scenes.append(s)

# 2. three ayat
s = Scene("s2", 4.77, 10.1)
s.add("paper yel", 200, 300, 680, '<div class="row">' + big("3", 150) + "<div>" + big("ĀYĀT", 84) + sub("THAT COME TO MIND", 30) + "</div></div>", ws(10), rot=-1.5)
xs = [140, 420, 700]
for k, (x, t) in enumerate(zip(xs, [ws(11), ws(12), ws(13)])):
    s.add("paper frm num", x, 600, 240, big(str(k + 1), 110), t, fx="drop", rot=[-4, 2, 5][k])
    s.pin(x + 120, 606, t + 0.1)
s.stroke(string_path(260, 606, 540, 606, 30) + " " + string_path(540, 606, 820, 606, 30), ws(13) + 0.25, 0.5, 4)
s.stroke(circle_path(260, 690, 150, 120), ws(16), 0.6, 7)
s.add("paper wht", 110, 860, 520, big("Sūrah Az-Zukhruf", 54), ws(19), rot=-2)
scenes.append(s)

# 3-5 verse cards are built below (verse scenes).

# 6. al-khalil
s = Scene("s3", 16.65, 23.15)
s.add("paper yel", 170, 300, 740, ar("الْأَخِلَّاءُ", 92) + sub("AL-AKHILLĀ’ · CLOSE FRIENDS", 32), ws(35), rot=-1.5)
s.add("paper wht", 330, 520, 420, ar("الْخَلِيل", 70) + sub("AL-KHALĪL = ?", 32), ws(41), rot=2)
s.add("paper frm", 110, 760, 340, big("FRIEND", 70) + sub("JUST A FRIEND", 28), ws(48), rot=-3)
s.add("paper yel frm2", 580, 740, 400, big("CLOSEST", 70) + big("FRIEND", 70), ws(51), rot=3)
s.stroke("M455,830 Q520,790 575,815", ws(51) + 0.1, 0.35, 6, head=True)
s.stroke("M610,900 Q780,915 950,898", ws(52) + 0.1, 0.35)
scenes.append(s)

# 7. into the heart
s = Scene("s4", 23.15, 26.6)
heart = (
    '<svg viewBox="0 0 200 180" class="heart"><path d="M100 170 C40 120 6 90 6 52 C6 22 30 4 56 4 '
    'C76 4 92 16 100 32 C108 16 124 4 144 4 C170 4 194 22 194 52 C194 90 160 120 100 170 Z"/></svg>'
)
s.add("cut", 330, 330, 420, heart, ws(56), rot=-3, h=380)
s.add("paper chip", 380, 470, 320, big("FRIENDSHIP", 50), ws(56) + 0.25, rot=4, z=4)
s.add("paper yel", 170, 760, 740, big("Has penetrated your heart", 58), ws(58), rot=-1.5)
s.stroke("M300,860 Q520,876 790,858", ws(60), 0.35)
scenes.append(s)

# 8. friend -> enemy, except the righteous
s = Scene("s5", 26.65, 36.85)
s.add("paper yel", 250, 300, 580, ar("يَوْمَئِذٍ", 74) + sub("ON THAT DAY", 34), ws(61), rot=-2)
s.add("paper frm", 120, 540, 340, big("CLOSEST", 54) + big("FRIEND", 54), ws(72), rot=-4)
s.add("paper frm", 620, 540, 340, big("IN THE", 54) + big("DUNYĀ", 54), ws(76), rot=4)
s.pin(290, 546, ws(72) + 0.12)
s.pin(790, 546, ws(76) + 0.12)
s.stroke(string_path(290, 546, 790, 546, 46), ws(76) + 0.3, 0.4, 4)
s.add("stamp", 300, 580, 480, stamp("ENEMY", 110), ws(81), fx="stamp", rot=-9, z=6)
s.add("paper wht", 150, 800, 780, ar("إِلَّا الْمُتَّقِينَ", 70) + sub("EXCEPT THE RIGHTEOUS", 34), ws(87), rot=1.5, z=7)
s.stroke(circle_path(540, 905, 360, 105), ws(94), 0.6, 7, z=8)
scenes.append(s)

# 9. that's one, where's the other?
s = Scene("s6", 36.89, 41.1)
s.add("paper yel", 230, 320, 620, big("Unless both are righteous", 56), ws(95), rot=-1.5)
s.add("paper frm num", 170, 560, 300, big("1", 130) + sub("AZ-ZUKHRUF 43:67", 28), ws(100), fx="drop", rot=-4)
s.stroke("M330,640 L362,676 L430,590", ws(101), 0.35, 10)
s.add("paper frm num", 610, 560, 300, big("2", 130) + sub("WHERE IS IT?", 28), ws(102), fx="drop", rot=4)
s.add("stamp", 820, 500, 120, stamp("?", 90), ws(105), fx="stamp", rot=12, z=6)
scenes.append(s)

# 10. the oppressor bites his hand
hand = (
    '<svg viewBox="0 0 200 240" class="hand"><path d="M58 232 C30 200 18 160 20 130 L22 96 C22 84 40 82 42 96 L46 122 '
    "L44 46 C44 30 64 30 64 46 L68 110 L70 26 C70 8 92 8 92 26 L94 108 L98 34 C98 18 120 18 120 34 L118 114 "
    'L126 62 C128 46 148 48 146 64 L138 140 C150 120 166 110 178 116 C190 124 178 140 168 152 L132 206 C120 224 96 236 58 232 Z"/></svg>'
)
s = Scene("s7", 57.2, 61.8)
s.add("paper wht", 100, 300, 480, ar("الظَّالِمُ", 70) + sub("THE OPPRESSOR", 32), ws(141), rot=-2)
s.add("paper blank", 600, 330, 370, hand, ws(143), fx="stamp", rot=6, h=400)
s.add("paper chip", 120, 600, 360, big("BITES HIS HANDS", 44), ws(145), rot=-3)
s.add("stamp", 200, 800, 460, stamp("REGRET", 92), ws(153), fx="stamp", rot=-7, z=6)
scenes.append(s)

# 11. a path with the Messenger, woe to me
s = Scene("s8", 61.85, 69.7)
s.add("paper wht", 130, 300, 400, big("“I wish…”", 66), ws(157), rot=-3)
s.add("paper yel", 470, 330, 500, big("with the Messenger", 46) + '<div class="t-ar" style="font-size:110px;line-height:1.1">ﷺ</div>', ws(164), rot=2)
s.add("dot", 150, 660, 40, "", ws(166) - 0.1, fx="pop", h=40)
s.stroke("M170,680 C300,600 360,760 520,690 S760,600 880,650", ws(166), 0.9, 7, dashed=True, head=True)
s.add("paper chip", 330, 745, 420, big("SABĪLĀ · A PATH", 44), ws(168), rot=-2)
s.add("paper yel", 120, 850, 470, ar("يَا وَيْلَتَىٰ", 62) + sub("YĀ WAYLATĀ", 28), ws(169), rot=-2, z=5)
s.add("stamp", 560, 865, 440, stamp("WOE TO ME!", 56), ws(170), fx="stamp", rot=-8, z=6)
scenes.append(s)

# 12. laytani / lam attakhidh / fulanan / khalila
s = Scene("s9", 69.75, 76.65)
s.add("paper yel", 230, 300, 620, ar("خَلِيلًا", 84) + sub("KHALĪLĀ · AS A CLOSE FRIEND", 30), ws(187), rot=-1.5, z=5)
cards = [
    ("لَيْتَنِي", "LAYTANĪ", "I WISH", ws(173), 70, -4),
    ("لَمْ أَتَّخِذْ", "LAM ATTAKHIDH", "I DID NOT TAKE", ws(176), 390, 2),
    ("فُلَانًا", "FULĀNAN", "SO-AND-SO", ws(183), 710, 5),
]
for arw, tr, en, t, x, r in cards:
    s.add("paper frm trio", x, 590, 300, ar(arw, 58) + big(tr, 34) + sub(en, 28), t, rot=r)
    s.pin(x + 150, 596, t + 0.1)
s.stroke(string_path(220, 596, 540, 596, 30), ws(176) + 0.25, 0.4, 4)
s.stroke(string_path(540, 596, 860, 596, 30), ws(183) + 0.25, 0.4, 4)
s.stroke(circle_path(860, 700, 185, 140), ws(186), 0.6, 7)
scenes.append(s)

# 13. follow card
s = Scene("s10", 84.3, DURATION)
s.add("paper yel", 160, 360, 760, big("Share this reminder", 70), 84.3, rot=-2)
s.add("paper wht", 220, 520, 640, big("Follow", 44) + big("@ALNOORMEDIAKSA", 58), 84.7, rot=1.5)
s.add("cut logo", 440, 740, 200, '<img src="assets/img/ksa-logo.png" alt="KSA logo" />', 85.1, fx="pop", h=200)
scenes.append(s)

# ------------------------------------------------------------------ verses
VERSES = [
    dict(sid="v1", ref="Sūrah Az-Zukhruf · 43:67", start=10.15, end=16.6,
         words=[("الْأَخِلَّاءُ", 22), ("يَوْمَئِذٍ", 25), ("بَعْضُهُمْ", 27), ("لِبَعْضٍ", 29),
                ("عَدُوٌّ", 32), ("إِلَّا", 34), ("الْمُتَّقِينَ", 16.0)],
         pulses=[], quote="“Close friends, that Day, will be enemies to one another — except the righteous.”"),
    dict(sid="v2", ref="Sūrah Al-Furqān · 25:27", start=41.15, end=48.25,
         words=[("وَيَوْمَ", 106), ("يَعَضُّ", 107), ("الظَّالِمُ", 109), ("عَلَىٰ", 111), ("يَدَيْهِ", 112),
                ("يَقُولُ", 115), ("يَا", 117), ("لَيْتَنِي", 118), ("اتَّخَذْتُ", 119), ("مَعَ", 121),
                ("الرَّسُولِ", 122), ("سَبِيلًا", 124)],
         pulses=[(4, 113)], quote="“And the Day the wrongdoer will bite his hands, saying: I wish I had taken a path with the Messenger.”"),
    dict(sid="v3", ref="Sūrah Al-Furqān · 25:28", start=48.28, end=57.15,
         words=[("يَا", 126), ("وَيْلَتَىٰ", 48.75), ("لَيْتَنِي", 127), ("لَمْ", 129), ("أَتَّخِذْ", 131),
                ("فُلَانًا", 132), ("خَلِيلًا", 133)],
         pulses=[(6, 135)], quote="“Woe to me! I wish I had not taken so-and-so as a close friend.”"),
    dict(sid="v4", ref="Sūrah Al-Furqān · 25:29", start=76.7, end=84.3,
         words=[("لَقَدْ", 191), ("أَضَلَّنِي", 193), ("عَنِ", 195), ("الذِّكْرِ", 196), ("بَعْدَ", 197),
                ("إِذْ", 198), ("جَاءَنِي", 79.62)],
         pulses=[], spoken=[("He", 199), ("misled", 200), ("me", 201), ("from", 202), ("the", 203),
                             ("dhikr,", 204), ("from", 205), ("the", 206), ("Reminder", 207), ("after", 208),
                             ("it", 209), ("had", 210), ("come", 211), ("to", 212), ("me.", 213)],
         emph={"misled", "dhikr,", "Reminder"}),
]


def tt(x):
    return float(x) if isinstance(x, float) else ws(x)


def verse_scene(v):
    s = Scene(v["sid"], v["start"], v["end"])
    words = " ".join(
        f'<span id="{v["sid"]}-w{i}" class="qw" data-t="{s.local(tt(idx))}"><span class="hl"></span><span class="tx">{a}</span></span>'
        for i, (a, idx) in enumerate(v["words"])
    )
    pulses = " ".join(f"{i}@{s.local(tt(idx))}" for i, idx in v["pulses"])
    if "spoken" in v:
        lower = '<div class="q-spoken">' + " ".join(
            f'<span id="{v["sid"]}-s{i}" class="sw{" em" if t in v["emph"] else ""}" data-t="{s.local(ws(idx))}">{e(t)}</span>'
            for i, (t, idx) in enumerate(v["spoken"])
        ) + "</div>"
    else:
        lower = f'<div class="q-quote">{e(v["quote"])}</div>'
    inner = (
        TAPE
        + '<div class="q-head" lang="ar" dir="rtl">قَالَ اللَّهُ تَعَالَىٰ</div>'
        + f'<div class="q-ar" lang="ar" dir="rtl" data-pulses="{pulses}">{words}</div>'
        + lower
        + f'<div class="q-ref">{e(v["ref"])}</div>'
    )
    s.add("paper qcard", 110, 290, 830, inner, v["start"], rot=-1, h=700)
    s.sfx.append(("swish", v["start"]))
    return s


verse_scenes = [verse_scene(v) for v in VERSES]

# ------------------------------------------------------------------ captions
GROUPS = [
    "0 1", "2 3", "4 5 6*",
    "7 8 9", "10* 11=āyāt*", "12 13 14 15",
    "16 17 18", "19=Sūrah* 20-21=Az-Zukhruf*",
    "35-37=Al-Akhillā’*", "38 39 40", "41-42=Al-Khalīl* 43",
    "44 45 46", "47 48*", "49 50", "51* 52*",
    "53 54 55", "56* 57", "58* 59 60*",
    "61 62 63", "64-65=baʿḍuhum* 66-68=li-baʿḍin* 69-70=ʿaduww*",
    "71 72* 73*", "74 75 76=dunyā*", "77 78", "79 80* 81*",
    "82 83 84", "85 86=Judgment*", "87-89=illal-Muttaqīn*", "90 91 92", "93 94*",
    "95 96 97", "98 99*", "100 101", "102 103", "104 105*",
    "136 137 138", "139 140 141*", "142 143* 144", "145 146*", "147 148 149", "150 151", "152 153*",
    "154 155 156", "157 158* 159", "160 161", "162 163 164=Messenger*", "165 166*", "167 168=sabīlā*",
    "169=yā_waylatā*", "170* 171 172",
    "173=Laytanī* 174 175", "176-177=lam_attakhidh*", "178 179 180", "181 182",
    "183=Fulānan* 184", "185 186", "187=Khalīlā* 188", "189 190*",
]


def parse_groups():
    out = []
    for spec in GROUPS:
        words = []
        for tok in spec.split():
            emph = tok.endswith("*")
            tok = tok.rstrip("*")
            disp = None
            if "=" in tok:
                tok, disp = tok.split("=", 1)
                disp = disp.replace("_", " ")
            a, b = (int(x) for x in tok.split("-")) if "-" in tok else (int(tok), int(tok))
            text = disp or "".join(W[i]["text"] for i in range(a, b + 1))
            words.append(dict(text=text, start=W[a]["start"], end=W[b]["end"], emph=emph))
        out.append(words)
    return out


def build_captions():
    groups = parse_groups()
    blocks = []
    for gi, words in enumerate(groups):
        start = max(0.12, words[0]["start"] - 0.1)
        nxt = groups[gi + 1][0]["start"] - 0.1 if gi + 1 < len(groups) else VOICE_END
        end = min(nxt - 0.02, words[-1]["end"] + 0.6)
        for v in VERSES:
            if start < v["start"] < end:
                end = v["start"] - 0.02
        chips = []
        for wi, w in enumerate(words):
            rot = [-2.0, 1.6, -1.2, 2.2][(gi + wi) % 4]
            cls = "chip em" if w["emph"] else "chip"
            chips.append(f'<span id="c{gi}-{wi}" class="{cls}" data-t="{w["start"]:.3f}" data-rot="{rot}">{e(w["text"])}</span>')
        blocks.append(
            f'    <div id="cap{gi}" class="clip cap" data-start="{start:.3f}" data-duration="{end - start:.3f}" '
            f'data-track-index="0"><div class="cap-row">{"".join(chips)}</div></div>'
        )
    page = CAPTIONS_TEMPLATE.replace("%BODY%", "\n".join(blocks))
    return page.replace("%THEMECSS%", THEME["caption_css"]).replace("%CAPMODE%", THEME["capmode"])


# ------------------------------------------------------------------ camera
CAMERA = [
    (0.0, 1.26, 0, 0, "none"), (0.05, 1.3, 0, 4.6, "sine.inOut"),
    (4.77, 1.38, -6, 0.3, "power3.out"), (7.69, 1.27, 0, 0.35, "power3.out"),
    (10.15, 1.3, 0, 6.3, "sine.inOut"), (16.6, 1.27, 0, 0.4, "power2.inOut"),
    (19.83, 1.38, -6, 0.3, "power3.out"), (23.21, 1.27, 0, 0.35, "power3.out"),
    (26.65, 1.36, -6, 0.3, "power3.out"), (30.01, 1.27, 0, 0.35, "power3.out"),
    (32.37, 1.46, -12, 0.25, "power4.out"), (34.79, 1.28, 0, 0.35, "power3.out"),
    (36.89, 1.36, -6, 0.3, "power3.out"), (38.91, 1.27, 0, 0.35, "power3.out"),
    (41.15, 1.32, -4, 15.9, "sine.inOut"), (57.25, 1.27, 0, 0.4, "power2.inOut"),
    (59.13, 1.42, -10, 0.25, "power4.out"), (61.85, 1.28, 0, 0.35, "power3.out"),
    (64.59, 1.35, -6, 0.3, "power3.out"), (67.51, 1.46, -12, 0.25, "power4.out"),
    (69.75, 1.28, 0, 0.35, "power3.out"), (73.93, 1.36, -6, 0.3, "power3.out"),
    (76.7, 1.3, 0, 6.0, "sine.inOut"),
]

# ------------------------------------------------------------------ sound
SR = 44100


def synth_sfx(events):
    rng = np.random.default_rng(3)
    out = np.zeros(int(DURATION * SR) + SR, np.float32)

    def place(sig, t):
        i = int(t * SR)
        out[i : i + len(sig)] += sig[: len(out) - i]

    def band(noise, lo, hi):
        f = np.fft.rfft(noise)
        fr = np.fft.rfftfreq(len(noise), 1 / SR)
        f[(fr < lo) | (fr > hi)] = 0
        return np.fft.irfft(f, len(noise)).astype(np.float32)

    for ev in events:
        kind, t = ev[0], ev[1]
        if kind == "swish":
            n = int(0.22 * SR)
            env = np.sin(np.linspace(0, math.pi, n)) ** 2
            sig = band(rng.normal(0, 1, n), 900, 6000) * env
            place(sig / (np.abs(sig).max() + 1e-6) * 0.22, max(0, t - 0.04))
        elif kind == "thump":
            n = int(0.28 * SR)
            tt_ = np.arange(n) / SR
            body = np.sin(2 * math.pi * 78 * tt_) * np.exp(-tt_ * 22)
            click = band(rng.normal(0, 1, n), 200, 3000) * np.exp(-tt_ * 60)
            sig = body * 0.8 + click / (np.abs(click).max() + 1e-6) * 0.5
            place(sig * 0.6, t)
        elif kind == "scratch":
            n = int(max(0.15, ev[2]) * SR)
            tt_ = np.arange(n) / SR
            wob = 0.6 + 0.4 * np.sin(2 * math.pi * 11 * tt_)
            env = np.minimum(1, np.minimum(tt_ * 30, (n / SR - tt_) * 30))
            sig = band(rng.normal(0, 1, n), 2500, 9000) * wob * env
            place(sig / (np.abs(sig).max() + 1e-6) * 0.07, t)
    out = np.clip(out, -0.95, 0.95)
    with wave.open(str(OUT / "assets/sfx.wav"), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((out * 32767).astype(np.int16).tobytes())


# ------------------------------------------------------------------ templates
FONTS = """
    @font-face { font-family: "Cond HF"; font-weight: 900; src: url("assets/fonts/roboto-condensed-latin-900-normal.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2013-201D, U+2026; }
    @font-face { font-family: "Cond HF"; font-weight: 900; src: url("assets/fonts/roboto-condensed-latin-ext-900-normal.woff2") format("woff2"); unicode-range: U+0100-02AF, U+1E00-1EFF; }
    @font-face { font-family: "Cond HF"; font-weight: 700; src: url("assets/fonts/roboto-condensed-latin-700-normal.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2013-201D, U+2026; }
    @font-face { font-family: "Cond HF"; font-weight: 700; src: url("assets/fonts/roboto-condensed-latin-ext-700-normal.woff2") format("woff2"); unicode-range: U+0100-02AF, U+1E00-1EFF; }
    @font-face { font-family: "Oswald HF"; font-weight: 600; src: url("assets/fonts/oswald-latin-600-normal.woff2") format("woff2"); unicode-range: U+0000-00FF, U+2013-201D, U+2026; }
    @font-face { font-family: "Oswald HF"; font-weight: 600; src: url("assets/fonts/oswald-latin-ext-600-normal.woff2") format("woff2"); unicode-range: U+0100-02AF, U+1E00-1EFF; }
    @font-face { font-family: "Amiri HF"; font-weight: 700; src: url("assets/fonts/amiri-arabic-700-normal.woff2") format("woff2"); unicode-range: U+0600-06FF, U+0750-077F, U+08A0-08FF, U+FB50-FDFF, U+FE70-FEFF, U+200C-200F, U+25CC; }
    @font-face { font-family: "Amiri HF"; font-weight: 700; src: url("assets/fonts/amiri-latin-700-normal.woff2") format("woff2"); unicode-range: U+0000-00FF; }
"""

PAPER_CSS = """
    .paper, .stamp, .cut, .dot, .pin { position: absolute; }
    .paper { padding: 18px 26px; text-align: center; color: #141414;
      box-shadow: 0 10px 18px rgba(40, 28, 10, 0.28), 0 2px 3px rgba(40, 28, 10, 0.25); }
    .paper.yel { background: linear-gradient(170deg, #fbd64a, #f2c22c 70%, #e8b51f); }
    .paper.wht, .paper.chip, .paper.blank { background: linear-gradient(170deg, #fbf8f1, #efe9dc); }
    .paper.frm { background: linear-gradient(170deg, #fbf8f1, #efe9dc); padding: 30px 24px 24px; }
    .paper.frm::after, .paper.frm2::after { content: ""; position: absolute; inset: 10px; border: 3px solid #1b1b1b; pointer-events: none; }
    .paper.chip { padding: 8px 18px; }
    .paper.blank { padding: 10px; }
    .paper.num { padding-top: 22px; }
    .t-cond { font-family: "Cond HF", sans-serif; font-weight: 900; line-height: 1.02; letter-spacing: -0.005em; }
    .t-sub { font-family: "Oswald HF", sans-serif; font-weight: 600; letter-spacing: 0.06em; line-height: 1.2; margin-top: 6px; color: #1d1d1d; }
    .t-ar { font-family: "Amiri HF", serif; font-weight: 700; line-height: 1.5; }
    .row { display: flex; align-items: center; justify-content: center; gap: 26px; }
    .stamp { text-align: center; }
    .stamp-in { display: inline-block; font-family: "Cond HF", sans-serif; font-weight: 900; letter-spacing: 0.04em;
      white-space: nowrap; color: #c8302c; border: 7px solid #c8302c; outline: 3px solid #c8302c; outline-offset: 5px;
      padding: 2px 26px; border-radius: 6px; background: rgba(255, 250, 240, 0.25); }
    .pin { width: 26px; height: 26px; border-radius: 50%; z-index: 9;
      background: radial-gradient(circle at 35% 35%, #ff8f86, #c8302c 55%, #861612); box-shadow: 0 3px 4px rgba(0,0,0,0.35); }
    .dot { border-radius: 50%; background: #c8302c; box-shadow: 0 0 0 6px rgba(200, 48, 44, 0.25); }
    .stroke { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; overflow: visible; pointer-events: none; }
    .stroke path { fill: none; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 100 120; stroke-dashoffset: 110; }
    .stroke path.dashed { stroke-dasharray: 100 120; }
    .heart path { fill: #c8302c; }
    .heart { width: 100%; height: 100%; filter: drop-shadow(0 10px 12px rgba(60, 10, 10, 0.35)); }
    .hand { width: 100%; height: 100%; }
    .hand path { fill: rgba(196, 36, 32, 0.9); }
    .cut.logo img { width: 100%; height: 100%; border-radius: 50%; box-shadow: 0 8px 16px rgba(0,0,0,0.35); }
    .tape { position: absolute; top: -18px; width: 150px; height: 42px; background: rgba(236, 224, 190, 0.78);
      box-shadow: 0 1px 2px rgba(0,0,0,0.12); }
    .tape.l { left: 40px; transform: rotate(-8deg); }
    .tape.r { right: 40px; transform: rotate(7deg); }
    .qcard { padding: 56px 46px 34px; display: flex; flex-direction: column; align-items: center; justify-content: center; }
    .qcard::after { content: ""; position: absolute; inset: 14px; border: 2px solid rgba(120, 92, 50, 0.55); pointer-events: none; }
    .q-head { font-family: "Amiri HF", serif; font-weight: 700; font-size: 44px; color: #8a6a3a; }
    .q-ar { font-family: "Amiri HF", serif; font-weight: 700; font-size: 66px; line-height: 1.75; color: #141414; margin: 6px 0 10px; }
    .qw { position: relative; display: inline-block; opacity: 0.18; padding: 0 4px; }
    .qw .hl { position: absolute; left: -2px; right: -2px; top: 34%; bottom: 14%; background: #f6cd3d; z-index: 0; transform-origin: 100% 50%; }
    .qw .tx { position: relative; z-index: 1; }
    .q-quote { font-family: "Oswald HF", sans-serif; font-weight: 600; font-size: 32px; line-height: 1.3; letter-spacing: 0.03em; text-transform: uppercase; color: #1d1d1d; }
    .q-spoken { font-family: "Cond HF", sans-serif; font-weight: 900; font-size: 44px; line-height: 1.2; color: #141414; }
    .q-spoken .sw { display: inline-block; opacity: 0; }
    .q-spoken .sw.em { background: #f6cd3d; padding: 0 6px; }
    .q-ref { margin-top: 16px; font-family: "Oswald HF", sans-serif; font-weight: 600; font-size: 28px; letter-spacing: 0.08em; color: #7a5c30; }
"""

SCENE_SCRIPT = """
    (function () {
      const tl = gsap.timeline({ paused: true });
      const scope = document.querySelector('[data-composition-id="%ID%"]');
      const D = parseFloat(scope.dataset.sceneDuration);
      const REMAP = %FXMAP%;
      const RS = %ROTSCALE%;
      const FX = {
        none: (el, r) => tl.set(el, { rotation: r, opacity: 1 }, 0),
        flip: (el, r, t) => tl.fromTo(el, { opacity: 0, rotationY: -100, transformPerspective: 1100, rotation: r, y: 10 },
          { opacity: 1, rotationY: 0, rotation: r, y: 0, duration: 0.5, ease: "back.out(1.4)" }, t),
        rise: (el, r, t) => tl.fromTo(el, { opacity: 0, y: 46, scale: 0.94, rotation: r, filter: "blur(10px)" },
          { opacity: 1, y: 0, scale: 1, rotation: r, filter: "blur(0px)", duration: 0.55, ease: "power3.out" }, t),
        slap: (el, r, t) => tl.fromTo(el, { opacity: 0, scale: 1.22, rotation: r + 7, y: -14 },
          { opacity: 1, scale: 1, rotation: r, y: 0, duration: 0.3, ease: "back.out(1.7)" }, t),
        drop: (el, r, t) => tl.fromTo(el, { opacity: 0, y: -90, rotation: r - 10 },
          { opacity: 1, y: 0, rotation: r, duration: 0.42, ease: "bounce.out" }, t),
        stamp: (el, r, t) => {
          tl.fromTo(el, { opacity: 0, scale: 2.3, rotation: r - 14 }, { opacity: 0.94, scale: 1, rotation: r, duration: 0.17, ease: "power4.in" }, t);
          tl.fromTo(scope.querySelector(".stage"), { x: 0, y: 0 }, { keyframes: [{ x: -9, y: 5, duration: 0.04 }, { x: 7, y: -4, duration: 0.05 }, { x: -3, y: 2, duration: 0.05 }, { x: 0, y: 0, duration: 0.06 }], immediateRender: false }, t + 0.17);
        },
        pop: (el, r, t) => tl.fromTo(el, { opacity: 0, scale: 0 }, { opacity: 1, scale: 1, rotation: r, duration: 0.3, ease: "back.out(3)" }, t),
        draw: (el, r, t) => {
          const p = el.querySelector("path.ln");
          tl.to(p, { strokeDashoffset: 0, autoRound: false, duration: parseFloat(el.dataset.dur || "0.5"), ease: "power1.inOut" }, t);
        },
      };
      scope.querySelectorAll("[data-in]").forEach((el) => {
        const fx = REMAP[el.dataset.fx] || el.dataset.fx;
        FX[fx](el, parseFloat(el.dataset.rot || "0") * RS, parseFloat(el.dataset.in));
      });
      // Qur'an words: a yellow highlighter sweeps under each word as it is recited
      scope.querySelectorAll(".qw").forEach((w) => {
        const t = parseFloat(w.dataset.t);
        tl.fromTo(w, { opacity: 0.18 }, { opacity: 1, duration: 0.18, ease: "power1.out" }, t);
        tl.fromTo(w.querySelector(".hl"), { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: "power2.out" }, t);
      });
      scope.querySelectorAll(".q-ar[data-pulses]").forEach((row) => {
        const ws = row.querySelectorAll(".qw");
        (row.dataset.pulses || "").split(" ").filter(Boolean).forEach((p) => {
          const [i, at] = p.split("@");
          tl.fromTo(ws[parseInt(i, 10)], { scale: 1.18 }, { scale: 1, duration: 0.5, ease: "power2.out", immediateRender: false }, parseFloat(at));
        });
      });
      scope.querySelectorAll(".sw").forEach((w) => {
        tl.fromTo(w, { opacity: 0, y: 14, scale: 0.7 }, { opacity: 1, y: 0, scale: 1, duration: 0.2, ease: "back.out(2.2)" }, parseFloat(w.dataset.t));
      });
      if (D < %LAST%) tl.to(scope.querySelector(".stage"), { opacity: 0, y: -26, duration: 0.2, ease: "power2.in" }, D - 0.2);
      window.__timelines["%ID%"] = tl;
    })();
"""

SCENE_TEMPLATE = (
    """<template>
  <style>
"""
    + FONTS
    + """    #root { position: absolute; inset: 0; pointer-events: none; }
    .stage { position: absolute; inset: 0; }
"""
    + PAPER_CSS
    + """%THEMECSS%
%CSS%
  </style>
  <div id="root" data-composition-id="%ID%" data-scene-duration="%DUR%" data-width="1080" data-height="1920" data-layout-allow-overlap>
   <div class="stage">
    %BODY%
   </div>
  </div>
  <script>"""
    + SCENE_SCRIPT
    + """  </script>
</template>
"""
)

CAPTIONS_TEMPLATE = (
    """<template>
  <style>
"""
    + FONTS
    + """    #root { position: absolute; inset: 0; pointer-events: none; }
    .cap { position: absolute; left: 90px; width: 900px; bottom: 742px; overflow: visible; }
    .cap-row { display: flex; flex-wrap: wrap; justify-content: center; align-items: flex-end; gap: 12px 14px; }
    .chip { display: inline-block; opacity: 0; padding: 4px 18px 8px; font-family: "Cond HF", sans-serif; font-weight: 900;
      font-size: 76px; line-height: 1.02; color: #111; background: linear-gradient(170deg, #fdfaf3, #ede6d6);
      box-shadow: 0 8px 14px rgba(40, 28, 10, 0.3), 0 2px 2px rgba(40, 28, 10, 0.25); }
    .chip.em { background: linear-gradient(170deg, #fbd64a, #efbf27); }
%THEMECSS%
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
        const r = parseFloat(c.dataset.rot);
        const em = c.classList.contains("em");
        const MODE = "%CAPMODE%";
        if (MODE === "flip") {
          tl.fromTo(c, { opacity: 0, rotationX: -95, transformPerspective: 700, y: 24, scale: 0.9 },
            { opacity: 1, rotationX: 0, y: 0, scale: em ? 1.1 : 1, duration: 0.32, ease: "back.out(2)" }, at);
          if (em) tl.to(c, { scale: 1, duration: 0.3, ease: "power2.out" }, at + 0.32);
        } else if (MODE === "rise") {
          tl.fromTo(c, { opacity: 0, y: 40, filter: "blur(12px)", scale: em ? 1.25 : 1 },
            { opacity: 1, y: 0, filter: "blur(0px)", scale: 1, duration: 0.4, ease: "power3.out" }, at);
          if (em) tl.fromTo(c, { textShadow: "0 0 0px rgba(241,207,122,0)" }, { textShadow: "0 0 34px rgba(241,207,122,0.95)", duration: 0.3, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, at + 0.1);
        } else {
          tl.fromTo(c, { opacity: 0, scale: em ? 1.6 : 1.35, rotation: r + (em ? 10 : 6), y: -10 },
            { opacity: 1, scale: 1, rotation: r, y: 0, duration: em ? 0.26 : 0.2, ease: "back.out(2.4)" }, at);
          if (em) tl.fromTo(c, { x: 0 }, { keyframes: [{ x: -6, duration: 0.04 }, { x: 5, duration: 0.05 }, { x: 0, duration: 0.05 }], immediateRender: false }, at + 0.26);
        }
      });
      tl.to(cap.querySelector(".cap-row"), { opacity: 0, y: 12, duration: 0.12, ease: "power2.in" }, end - 0.12);
    });
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
)


def torn_poly(x0, y0, x1, y1, step=14, amp=7, seed=1, edges="tblr"):
    rnd = random.Random(seed)
    pts = []

    def jag(a, b, n):
        return [rnd.uniform(-amp, amp) if 0 < k < n else 0 for k in range(n + 1)]

    n = int((x1 - x0) / step)
    m = int((y1 - y0) / step)
    tj = jag(0, 0, n) if "t" in edges else [0] * (n + 1)
    rj = jag(0, 0, m) if "r" in edges else [0] * (m + 1)
    bj = jag(0, 0, n) if "b" in edges else [0] * (n + 1)
    lj = jag(0, 0, m) if "l" in edges else [0] * (m + 1)
    pts += [(x0 + k * (x1 - x0) / n, y0 + tj[k]) for k in range(n + 1)]
    pts += [(x1 + rj[k], y0 + k * (y1 - y0) / m) for k in range(m + 1)]
    pts += [(x1 - k * (x1 - x0) / n, y1 + bj[k]) for k in range(n + 1)]
    pts += [(x0 + lj[k], y1 - k * (y1 - y0) / m) for k in range(m + 1)]
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def build_index(all_scenes):
    cam = []
    for at, sc, y, d, ease in CAMERA:
        if d == 0:
            cam.append(f'      tl.set("#cam", {{ scale: {sc}, y: {y} }}, {at});')
        else:
            cam.append(f'      tl.to("#cam", {{ scale: {sc}, y: {y}, duration: {d}, ease: "{ease}" }}, {at});')
    hosts = []
    for sc in all_scenes:
        hosts.append(
            f'      <div id="{sc.id}" data-composition-id="{sc.id}" data-composition-src="compositions/{sc.id}.html" '
            f'data-start="{sc.start}" data-duration="{round(sc.end - sc.start, 3)}" data-track-index="2" '
            f'data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:4"></div>'
        )
    amp = THEME["strip_amp"]
    navy = torn_poly(-20, 1545, 1100, 1960, step=12, amp=9 * amp, seed=4, edges="t")
    fiber = torn_poly(-20, 1534 + THEME["strip_gap"], 1100, 1960, step=9, amp=8 * amp, seed=5, edges="t")
    yel = torn_poly(0, 0, 470, 450, step=12, amp=6, seed=8)
    white = torn_poly(0, 0, 458, 438, step=10, amp=5, seed=9)
    page = INDEX_TEMPLATE
    for k, v in {
        "%DUR%": str(DURATION), "%VOICE%": str(VOICE_END), "%FOOT%": str(FOOTAGE_END),
        "%FOOTREST%": str(round(DURATION - FOOTAGE_END, 3)), "%FOOTV%": str(round(FOOTAGE_END - 0.9, 3)), "%NAVY%": navy, "%FIBER%": fiber,
        "%YEL%": yel, "%WHITE%": white, "%HOSTS%": "\n".join(hosts), "%CAM%": "\n".join(cam), "%FONTS%": FONTS,
        "%GROUNDIMG%": THEME["ground"], "%STRIPTOP%": THEME["strip_top"], "%STRIPMAIN%": THEME["strip_main"],
        "%THEMECSS%": THEME["index_css"], "%ROTSCALE%": str(THEME["rotscale"]),
    }.items():
        page = page.replace(k, v)
    return page


INDEX_TEMPLATE = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
%FONTS%
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #e2d8c2; }
      #root { position: relative; width: 100%; height: 100%; background: #e2d8c2; }
      #ground { position: absolute; inset: 0; width: 1080px; height: 1920px; }
      #navy { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 1; }
      #socials { position: absolute; left: 60px; top: 1752px; width: 960px; height: 82px; mix-blend-mode: screen; z-index: 2; }
      #photo { position: absolute; left: 34px; top: 1186px; width: 470px; height: 450px; z-index: 6; }
      #photo svg.torn { position: absolute; overflow: visible; }
      #photo .yel { left: 10px; top: 6px; width: 470px; height: 450px; }
      #photo .wht { left: 0; top: 0; width: 458px; height: 438px; }
      #win { position: absolute; left: 18px; top: 18px; width: 422px; height: 402px; overflow: hidden; background: #ddd; }
      #cam { position: absolute; inset: 0; transform-origin: 50% 36%; }
      #footage, #footlast, #footfirst { position: absolute; left: 0; top: -10px; width: 422px; height: 423px; object-fit: cover; }
      #photo .tape { position: absolute; width: 150px; height: 44px; background: rgba(236, 224, 190, 0.8); box-shadow: 0 1px 2px rgba(0,0,0,0.15); }
      #logo { position: absolute; left: 372px; top: 348px; width: 120px; height: 120px; border-radius: 50%; box-shadow: 0 6px 12px rgba(0,0,0,0.35); }
      #name { position: absolute; left: 548px; top: 1268px; z-index: 6; }
      #name-1 { display: inline-block; padding: 8px 20px 10px; background: linear-gradient(170deg, #fdfaf3, #ede6d6);
        font-family: "Cond HF", sans-serif; font-weight: 900; font-size: 48px; color: #111; box-shadow: 0 8px 14px rgba(40,28,10,0.3); }
      #name-2 { display: inline-block; margin: 12px 0 0 90px; padding: 0 26px 4px; background: linear-gradient(170deg, #fbd64a, #efbf27);
        font-family: "Amiri HF", serif; font-weight: 700; font-size: 46px; color: #111; box-shadow: 0 8px 14px rgba(40,28,10,0.3); }
      #arrow { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; z-index: 7; overflow: visible; }
      #arrow path { fill: none; stroke: #c8302c; stroke-width: 6; stroke-linecap: round; stroke-linejoin: round; }
%THEMECSS%
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="%DUR%" data-width="1080" data-height="1920">
      <img id="ground" src="assets/img/%GROUNDIMG%" alt="" />
      <svg id="navy" viewBox="0 0 1080 1920" aria-hidden="true">
        <polygon points="%FIBER%" fill="%STRIPTOP%" />
        <polygon points="%NAVY%" fill="%STRIPMAIN%" />
      </svg>
      <img id="socials" src="assets/img/socials.png" alt="YouTube and Instagram: ALNOORMEDIAKSA. Facebook: KSA RIYADH UNIT" />
      <div id="photo" data-layout-allow-overlap>
        <svg class="torn yel" viewBox="0 0 470 450" aria-hidden="true"><polygon points="%YEL%" fill="#f1c330" /></svg>
        <svg class="torn wht" viewBox="0 0 458 438" aria-hidden="true"><polygon points="%WHITE%" fill="#f7f2e6" /></svg>
        <div id="win">
          <div id="cam">
            <img id="footfirst" class="clip" src="assets/img/footage-first.jpg" alt="" data-start="0" data-duration="0.9" data-track-index="1" />
            <video id="footage" class="clip" src="assets/footage-sm.mp4" data-start="0.9" data-media-start="0.9" data-duration="%FOOTV%" data-track-index="1" muted playsinline></video>
            <img id="footlast" class="clip" src="assets/img/footage-last.jpg" alt="" data-start="%FOOT%" data-duration="%FOOTREST%" data-track-index="1" />
          </div>
        </div>
        <span class="tape" style="left:-30px;top:-6px;transform:rotate(-32deg)"></span>
        <span class="tape" style="left:300px;top:396px;transform:rotate(-24deg)"></span>
        <img id="logo" src="assets/img/ksa-logo.png" alt="Karnataka Salafi Association logo" />
      </div>
      <svg id="arrow" viewBox="0 0 1080 1920" aria-hidden="true">
        <path id="arrow-line" d="M560,1252 C548,1236 536,1232 516,1236" pathLength="100" />
        <path id="arrow-head" d="M530,1224 L514,1236 L530,1250" pathLength="100" />
      </svg>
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
      tl.set("#photo", { rotation: -2 * %ROTSCALE% }, 0);
      tl.set("#logo", { rotation: 10 * %ROTSCALE% }, 0);
      tl.set("#name-1", { rotation: -1.5 * %ROTSCALE% }, 0);
      tl.set("#name-2", { rotation: 2 * %ROTSCALE% }, 0);
%CAM%
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


def prepare_out():
    """A theme other than paper is its own HyperFrames project next to this one."""
    if OUT == ROOT:
        return
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    for d in ("fonts", "img", "vendor"):
        shutil.copytree(ROOT / "assets" / d, OUT / "assets" / d, dirs_exist_ok=True)
    for f in ("voice.m4a", "footage-sm.mp4", "transcript.json"):
        shutil.copy2(ROOT / "assets" / f, OUT / "assets" / f)
    for f in ("hyperframes.json", "package.json", "CLAUDE.md", "AGENTS.md"):
        shutil.copy2(ROOT / f, OUT / f)
    (OUT / "meta.json").write_text(json.dumps({"id": OUT.name, "name": OUT.name}, indent=2) + "\n")
    (OUT / ".gitignore").write_text(".hyperframes/\nrenders/\nassets/footage-sm.mp4\nassets/voice.m4a\nassets/sfx.wav\n")
    (OUT / "README.md").write_text(
        f"# Choosing Righteous Friends — {THEME['label']}\n\nGenerated by `../righteous-friends-short/build_collage.py {THEME_NAME}`; "
        "edit cues there and rebuild rather than editing these files. See that project's README for the media files.\n"
    )


def main():
    prepare_out()
    comp = OUT / "compositions"
    comp.mkdir(exist_ok=True)
    for old in comp.glob("*.html"):
        old.unlink()
    all_scenes = sorted(scenes + verse_scenes, key=lambda x: x.start)
    events = []
    for sc in all_scenes:
        last = "0" if sc.end >= DURATION - 0.01 else "1e9"
        page = sc.html().replace("%LAST%", last).replace("%THEMECSS%", THEME["scene_css"])
        page = page.replace("%FXMAP%", json.dumps(THEME["fxmap"])).replace("%ROTSCALE%", str(THEME["rotscale"]))
        (comp / f"{sc.id}.html").write_text(page)
        events += sc.sfx
    (comp / "captions.html").write_text(build_captions())
    (OUT / "index.html").write_text(build_index(all_scenes))
    synth_sfx(events)
    print(f"{THEME['label']}: wrote {OUT.name}/index.html, {len(all_scenes)} scenes, captions, sfx ({len(events)} sounds)")


if __name__ == "__main__":
    main()
