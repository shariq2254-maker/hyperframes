#!/usr/bin/env python3
"""Writes index.html and compositions/*.html from the JSON data in this folder.

Edit the JSON (wording, timings) or the constants below, then run:
    python3 build/gen.py
"""
import json, html, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RATE = 1.1  # speech speed for both scholars (1.0 = original)

ham = json.load(open(os.path.join(HERE, "hamras_lines.json"), encoding="utf-8"))
qs = json.load(open(os.path.join(HERE, "questions.json"), encoding="utf-8"))
aft = json.load(open(os.path.join(HERE, "afthab_lines.json"), encoding="utf-8"))

E = html.escape
import wave as _wave


def has_voice(k):
    return os.path.exists(os.path.join(ROOT, "assets", "voice", f"{k}.wav"))


def vlen(k):
    if not has_voice(k):
        return 3.0  # no recording yet: hold the card this long, silent
    w = _wave.open(os.path.join(ROOT, "assets", "voice", f"{k}.wav"))
    return w.getnframes() / w.getframerate()


def vtag(pid, k, at):
    return f'    <audio id="{pid}" class="clip" data-start="{r2(at)}" data-duration="{r2(vlen(k))}" data-track-index="7" data-volume="1" src="assets/voice/{k}.wav"></audio>'



def r2(x):
    return round(x, 2)


# ---------------------------------------------------------------- shared bits
COMMON_CSS = """
  #ID-root { position:absolute; inset:0; overflow:hidden; }
  #ID-root .abs { position:absolute; }
  #ID-root .ml { font-family:'BalooChettan', sans-serif; font-weight:800; }
  #ID-root .kn { font-family:'BalooTamma', sans-serif; font-weight:800; }
  #ID-root .en { font-family:'Oswald', sans-serif; font-weight:700; letter-spacing:.01em; }
  #ID-root .ar { font-family:'Amiri', serif; font-weight:700; }
  #ID-root .tag { display:inline-block; padding:6px 22px 4px; box-shadow:0 6px 14px rgba(40,30,10,.28); line-height:1.25; }
  #ID-root .yellow { background:#f6c935; color:#141414; }
  #ID-root .white { background:#fbf8f1; color:#141414; }
  #ID-root .black { background:#161616; color:#fff; }
  #ID-root .red { background:#c8202a; color:#fff; }
  #ID-root .green { background:#1f7a3a; color:#fff; }
  #ID-root .note { background:url(assets/note-paper.png) center/100% 100% no-repeat; filter:drop-shadow(0 10px 16px rgba(40,30,10,.3)); }
  #ID-root .stamp { border:7px double #c4141d; color:#c4141d; padding:10px 28px 6px; text-align:center; background:rgba(255,250,240,.55); line-height:1.15; }
  #ID-root .center { width:1080px; left:0; text-align:center; }
  #ID-root .frame { left:30px; top:1078px; width:610px; height:478px; }
  #ID-root .frame .back { position:absolute; left:-14px; top:14px; width:610px; height:478px; background:url(assets/torn-yellow.png) center/100% 100%; }
  #ID-root .frame .card { position:absolute; inset:0; background:url(assets/torn-white.png) center/100% 100%; }
  #ID-root .frame .pic { position:absolute; left:26px; top:26px; width:558px; height:426px; object-fit:cover; }
  #ID-root .tape { position:absolute; width:150px; height:44px; background:rgba(232,222,196,.86); box-shadow:0 2px 4px rgba(0,0,0,.15); }
  #ID-root .name { left:668px; top:1112px; width:400px; }
  #ID-root .name .who { font-size:46px; }
  #ID-root .name .hafiz { font-size:40px; margin-top:12px; padding:2px 26px 8px; }
  #ID-root .name .ver { font-size:28px; margin-top:12px; font-weight:500; }
  #ID-root .cap { top:842px; }
  #ID-root .cap .l1 { font-size:46px; max-width:1000px; }
  #ID-root .cap .l2 { font-size:34px; margin-top:12px; font-weight:500; max-width:1000px; }
  #ID-root .cap .l3 { font-size:32px; margin-top:10px; max-width:1000px; }
"""


def css(scene_id, extra=""):
    return (COMMON_CSS + extra).replace("ID", scene_id)


def frame_html(pfx, media_html, name, ver, arabic=False):
    tag = '<div class="tag yellow ar hafiz">حفظه الله</div>' if arabic else ""
    return f"""
    <div id="{pfx}-frame" class="abs frame">
      <div class="back"></div>
      <div class="card"></div>
      {media_html}
      <div class="tape" style="left:-30px;top:-6px;rotate:-32deg"></div>
      <div class="tape" style="left:490px;top:-8px;rotate:28deg"></div>
    </div>
    <svg class="abs" style="left:600px;top:1052px;width:120px;height:80px" viewBox="0 0 120 80">
      <path d="M110 38 C 80 20, 50 22, 18 42" fill="none" stroke="#c4141d" stroke-width="6" stroke-linecap="round"/>
      <path d="M30 26 L14 44 L36 54" fill="none" stroke="#c4141d" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    <div id="{pfx}-name" class="abs name">
      <div class="tag white en who">{E(name)}</div><br>
      {tag}<br>
      <div class="tag black en ver">{E(ver)}</div>
    </div>"""


def scene(scene_id, dur, body, script, extra_css=""):
    return f"""<template>
  <style>{css(scene_id, extra_css)}
  </style>
  <div id="{scene_id}-root" data-composition-id="{scene_id}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const pop = (sel, at, rot = 0) => tl.fromTo(sel, {{ opacity: 0, y: -34, rotation: rot - 5, scale: 1.05 }}, {{ opacity: 1, y: 0, rotation: rot, scale: 1, duration: 0.38, ease: "back.out(1.7)" }}, at);
    const stamp = (sel, at, rot = -7) => tl.fromTo(sel, {{ opacity: 0, scale: 1.9, rotation: rot - 10 }}, {{ opacity: 1, scale: 1, rotation: rot, duration: 0.24, ease: "power4.out" }}, at);
    const fadeIn = (sel, at) => tl.fromTo(sel, {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.16, ease: "power2.out" }}, at);
    const out = (sel, at) => tl.to(sel, {{ opacity: 0, duration: 0.14, ease: "power2.in" }}, at - 0.14);
{script}
    tl.set({{}}, {{}}, {dur});
    window.__timelines["{scene_id}"] = tl;
  </script>
</template>
"""


def caption_blocks(pfx, lines, total, langs):
    """lines: [(start, end, l1, l2, l3)] -> markup + script. langs = classes for l1,l3."""
    body, js = [], []
    for i, (s, e, a, b, c) in enumerate(lines):
        cid = f"{pfx}-cap{i}"
        body.append(
            f'    <div id="{cid}" class="clip abs center cap" data-start="{r2(s)}" data-duration="{r2(e - s)}" data-track-index="5">'
            f'<div class="ci"><div class="tag yellow {langs[0]} l1">{E(a)}</div><br>'
            f'<div class="tag black en l2">{E(b)}</div><br>'
            f'<div class="tag white {langs[1]} l3">{E(c)}</div></div></div>'
        )
        js.append(f'    fadeIn("#{cid} .ci", {r2(s)}); out("#{cid} .ci", {r2(e)});')
    return "\n".join(body), "\n".join(js)


# ---------------------------------------------------------------- HAMRAS
seg = ham["segments"]
offs, acc = [], 0.0
for a, b in seg:
    offs.append(acc)
    acc += b - a
HAM_SRC_LEN = acc
HAM_DUR = r2(HAM_SRC_LEN / RATE)


def hm(t_src):
    for (a, b), o in zip(seg, offs):
        if a - 0.15 <= t_src <= b + 0.15:
            return r2((o + min(b - a, max(0.0, t_src - a))) / RATE)
    raise ValueError(t_src)


def seg_end(t_src):
    for (a, b), o in zip(seg, offs):
        if a - 0.15 <= t_src <= b + 0.15:
            return r2((o + b - a) / RATE)


hl = [l for l in ham["lines"] if any(a <= l[0] < b - 0.3 for a, b in seg)]
cap = []
for i, (t, a, b, c) in enumerate(hl):
    s = hm(t)
    nxt = hm(hl[i + 1][0]) if i + 1 < len(hl) else HAM_DUR
    se = seg_end(t)
    e = min(nxt, se) if nxt > s else se
    cap.append((s + 0.05, e - 0.05, a, b, c))
cap_html, cap_js = caption_blocks("h", cap, HAM_DUR, ("ml", "kn"))

H = hm  # shorthand for board timings (source seconds)
cards = []  # (id, start, end, html, js_in)


def card(cid, s, e, inner, style, rot=0, kids=None):
    kids = kids or []
    js = [f'    pop("#{cid} .ci", {r2(s)}, {rot}); out("#{cid} .ci", {r2(e)});']
    for kid, at, kind, krot in kids:
        fn = "stamp" if kind == "stamp" else "pop"
        js.append(f'    {fn}("#{kid}", {r2(at)}, {krot});')
    cards.append(
        f'    <div id="{cid}" class="clip abs" style="{style}" data-start="{r2(s)}" data-duration="{r2(e - s)}" data-track-index="4"><div class="ci">{inner}</div></div>'
    )
    return "\n".join(js)


hj = []
# 1 — the allegation
hj.append(card("h-c1", 0, H(12.0) - 0.02, f"""
      <div class="note abs" style="left:0;top:0;width:860px;height:470px"></div>
      <div class="abs" style="left:110px;top:44px"><div class="tag red ml" style="font-size:34px">KNM-ന്റെ ആരോപണം</div> <div class="tag black en" style="font-size:28px">KNM'S ALLEGATION</div></div>
      <div class="abs ml" style="left:110px;top:150px;width:700px;font-size:58px;line-height:1.25;color:#1a1a1a">'നിങ്ങൾ ജിന്നിനോട് സഹായം തേടുന്നു'</div>
      <div class="abs en" style="left:110px;top:296px;font-size:34px;color:#333">"YOU SEEK HELP FROM THE JINN"</div>
      <div id="h-c1s" class="abs stamp" data-layout-allow-overlap style="left:330px;top:350px;padding:6px 22px 4px"><div class="ml" style="font-size:36px">ഇതൊന്ന് അവസാനിപ്പിക്കുക!</div><div class="en" style="font-size:28px">END THIS!</div></div>""",
    "left:110px;top:320px;width:860px;height:520px", -1.5, [("h-c1s", H(8.3), "stamp", -7)]))
# 2 — tawhid people vs each other
hj.append(card("h-c2", H(46.5), H(56.1) - 0.02, f"""
      <div class="abs" style="left:0;top:0;width:900px;text-align:center"><div class="tag yellow ml" style="font-size:48px">തൗഹീദിന്റെ കക്ഷികൾ പരസ്പരം</div><br><div class="tag black en" style="font-size:30px;margin-top:10px">TAWHID PEOPLE, AGAINST EACH OTHER</div></div>
      <div id="h-c2a" class="abs tag red" style="left:40px;top:190px;padding:14px 34px"><div class="ml" style="font-size:66px">'ശിർക്ക്!'</div><div class="en" style="font-size:30px">"SHIRK!"</div></div>
      <div id="h-c2b" class="abs tag red" style="left:480px;top:210px;padding:14px 34px"><div class="ml" style="font-size:66px">'ജിന്ന്!'</div><div class="en" style="font-size:30px">"JINN!"</div></div>
      <div id="h-c2c" class="abs tag white" style="left:150px;top:400px;padding:12px 30px"><div class="ml" style="font-size:40px">'ഞങ്ങൾ പ്രാർത്ഥിക്കാറില്ല'</div><div class="en" style="font-size:28px">"WE DON'T PRAY TO THEM"</div></div>""",
    "left:90px;top:320px;width:900px;height:520px", 0,
    [("h-c2a", H(48.4), "pop", -6), ("h-c2b", H(49.8), "pop", 5), ("h-c2c", H(52.6), "pop", -2)]))
# 4 — market places
hj.append(card("h-c4", H(76.6), H(90.7) - 0.02, f"""
      <div class="abs red" style="left:0;top:0;width:800px;height:340px;box-shadow:0 14px 26px rgba(40,10,10,.35);text-align:center;padding-top:40px">
        <div class="ml" style="font-size:92px;line-height:1.1">അങ്ങാടികളിൽ!?</div>
        <div class="en" style="font-size:44px;margin-top:10px">IN THE MARKET PLACES!?</div></div>
      <div id="h-c4a" class="abs tag yellow" style="left:150px;top:370px;padding:10px 30px;text-align:center"><div class="ml" style="font-size:44px">സാമാന്യബോധം വേണ്ടേ?</div><div class="en" style="font-size:28px">HAVE SOME COMMON SENSE!</div></div>""",
    "left:140px;top:330px;width:800px;height:520px", -2, [("h-c4a", H(80.4), "pop", 2)]))
# 5 — scholars' council
hj.append(card("h-c5", H(178.0), H(191.2) - 0.02, f"""
      <div class="note abs" style="left:0;top:0;width:860px;height:470px"></div>
      <div class="abs" style="left:110px;top:60px"><div class="tag white ml" style="font-size:52px">പണ്ഡിതസഭ</div></div>
      <svg class="abs" style="left:480px;top:70px;width:110px;height:70px" viewBox="0 0 120 70"><path d="M6 35 H100 M80 12 L106 35 L80 58" fill="none" stroke="#1a1a1a" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg>
      <div class="abs" style="left:610px;top:60px"><div class="tag yellow ml" style="font-size:52px">തീർപ്പ്</div></div>
      <div class="abs en" style="left:110px;top:180px;font-size:32px;color:#333">COUNCIL OF SCHOLARS → VERDICT</div>""",
    "left:110px;top:320px;width:860px;height:520px", -1, []))
# 6 — arrogance
hj.append(card("h-c6", H(202.2), H(206.6) - 0.02, f"""
      <div class="abs tag black" style="left:20px;top:10px;padding:16px 36px"><div class="ml" style="font-size:72px;color:#f6c935">അഹങ്കാരമോ?</div><div class="en" style="font-size:32px">ARROGANCE?</div></div>
      <div class="abs tag black" style="left:380px;top:190px;padding:16px 36px"><div class="ml" style="font-size:72px;color:#f6c935">ദുരഭിമാനമോ?</div><div class="en" style="font-size:32px">FALSE PRIDE?</div></div>
      <div id="h-c6a" class="abs tag green" style="left:110px;top:400px;padding:10px 30px"><div class="ml" style="font-size:42px">അല്ലാഹുവിനെ ഭയപ്പെടുക</div><div class="en" style="font-size:28px">FEAR ALLAH</div></div>""",
    "left:90px;top:320px;width:900px;height:520px", 0, [("h-c6a", H(204.0), "pop", -2)]))
# 7 — false allegations
hj.append(card("h-c7", H(206.6), H(215.3) - 0.02, f"""
      <div class="abs stamp" data-layout-allow-overlap style="left:0;top:40px;width:840px;border-width:12px;padding:24px 20px 18px;background:rgba(255,250,240,.75)">
        <div class="ml" style="font-size:88px;line-height:1.15">കള്ള ആരോപണങ്ങൾ</div>
        <div class="en" style="font-size:50px">FALSE ALLEGATIONS</div></div>
      <div id="h-c7a" class="abs tag black" style="left:180px;top:360px;padding:10px 30px;text-align:center"><div class="ml" style="font-size:46px;color:#f6c935">അവസാനിപ്പിക്കുക</div><div class="en" style="font-size:28px">END THEM</div></div>""",
    "left:120px;top:330px;width:840px;height:520px", -4, [("h-c7a", H(212.5), "pop", 2)]))
# 8 — the right way
hj.append(card("h-c8", H(222.1), HAM_DUR, f"""
      <div class="note abs" style="left:0;top:0;width:860px;height:470px"></div>
      <div id="h-c8a" class="abs" style="left:110px;top:50px"><span class="tag yellow en" style="font-size:36px">1</span> <span class="tag white ml" style="font-size:40px">പണ്ഡിതരുടെ മുന്നിൽ</span> <span class="en" style="font-size:28px;color:#333">BEFORE THE SCHOLARS</span></div>
      <div id="h-c8b" class="abs" style="left:110px;top:170px"><span class="tag yellow en" style="font-size:36px">2</span> <span class="tag white ml" style="font-size:40px">സത്യം മനസ്സിലാക്കുക</span> <span class="en" style="font-size:28px;color:#333">FIND THE TRUTH</span></div>
      <div id="h-c8c" class="abs" style="left:110px;top:290px"><span class="tag yellow en" style="font-size:36px">3</span> <span class="tag white ml" style="font-size:40px">പിൻപറ്റുക</span> <span class="en" style="font-size:28px;color:#333">FOLLOW IT</span></div>""",
    "left:110px;top:320px;width:860px;height:520px", 1,
    [("h-c8a", H(222.4), "pop", 0), ("h-c8b", H(225.7), "pop", 0), ("h-c8c", H(227.7), "pop", 0)]))

ham_verdict_at = H(212.5)
ham_body = f"""
    <video id="h-vid" class="clip abs" data-start="0" data-duration="{HAM_DUR}" data-track-index="2" data-playback-rate="{RATE}" data-has-audio="true" data-volume="1" playsinline src="assets/hamras.mp4"
      style="left:56px;top:1104px;width:558px;height:426px;object-fit:cover;z-index:2"></video>
    {frame_html("h", "", "Hamras bin Haris", "SHURUTI · KERALA VERSION")}
    <div id="h-ok" class="clip abs" style="left:668px;top:1350px" data-start="{ham_verdict_at}" data-duration="{r2(HAM_DUR - ham_verdict_at)}" data-track-index="6"><div class="ci tag green" style="padding:8px 22px"><div class="ml" style="font-size:34px">✔ വ്യക്തമായ നിലപാട്</div><div class="en" style="font-size:28px">CLEAR STAND, SAID OPENLY</div></div></div>
{chr(10).join(cards)}
{cap_html}"""
ham_js = "\n".join(hj) + "\n" + cap_js + f'\n    stamp("#h-ok .ci", {ham_verdict_at}, -3);'
# the video sits inside the frame box: frame card must not cover it


# ---------------------------------------------------------------- AFTHAB
# Afthab is split in two parts: part 1 opens the film, part 2 follows Hamras.
A_SPLIT = 24.3


def make_aft(p, src, final_stamp):
    dur = r2((src[1] - src[0]) / RATE)
    al = [l for l in aft["lines"] if src[0] - 0.01 <= l[0] < src[1]]
    acap = []
    for i, (t, a, b, c) in enumerate(al):
        s = r2((t - src[0]) / RATE)
        e = r2((al[i + 1][0] - src[0]) / RATE) if i + 1 < len(al) else dur
        acap.append((s + 0.05, e - 0.05, a, b, c))
    cap_html, cap_js = caption_blocks(p, acap, dur, ("kn", "ml"))
    bars = f'<div id="{p}-bars" class="abs" style="left:0;top:0;width:860px;height:200px">' + "".join(
        f'<div class="bar" style="left:{60 + i * 17}px"></div>' for i in range(28)
    ) + "</div>"
    bjs = "\n".join(
        f'    tl.fromTo("#{p}-bars .bar:nth-child({i + 1})", {{ scaleY: 0.2 }}, {{ scaleY: {0.5 + ((i * 37) % 11) / 20:.2f}, duration: {0.22 + ((i * 13) % 7) / 40:.3f}, ease: "sine.inOut", repeat: {int(dur / (0.22 + ((i * 13) % 7) / 40))}, yoyo: true }}, 0);'
        for i in range(28)
    )
    cards = []
    for i, (s, e, ml, en, kn) in enumerate(aft["cards"]):
        if not (src[0] - 0.01 <= s < src[1]):
            continue
        cards.append((f"{p}-k{i}", r2((s - src[0]) / RATE), r2((min(e, src[1]) - src[0]) / RATE), ml, en, kn))
    card_html = "\n".join(
        f'    <div id="{cid}" class="clip abs" style="left:110px;top:560px;width:860px" data-start="{s}" data-duration="{r2(e - s)}" data-track-index="4"><div class="ci tag white" style="padding:14px 30px;text-align:center;width:860px">'
        f'<div class="kn" style="font-size:40px">{E(kn)}</div><div class="en" style="font-size:28px">{E(en)}</div><div class="ml" style="font-size:34px">{E(ml)}</div></div></div>'
        for cid, s, e, ml, en, kn in cards
    )
    card_js = "\n".join(
        f'    pop("#{cid} .ci", {s}, {(-2 if j % 2 else 2)}); out("#{cid} .ci", {e});'
        for j, (cid, s, e, *_r) in enumerate(cards)
    )
    extra = f"""
  #{p}-wave {{ left:110px; top:330px; width:860px; height:200px; }}
  #{p}-wave .bar {{ position:absolute; bottom:30px; width:14px; height:120px; background:#c8202a; border-radius:7px; transform-origin:50% 100%; }}
"""
    stamp_html = ""
    js = bjs + "\n" + card_js + "\n" + cap_js
    if final_stamp:
        stamp_html = f'    <div id="{p}-no" class="clip abs center" style="top:548px" data-start="{r2(dur - 3.6)}" data-duration="3.6" data-track-index="6"><div class="ci"><div class="stamp" data-layout-allow-overlap style="display:inline-block;border-width:10px;padding:14px 36px"><div class="kn" style="font-size:52px">ನಿಲುವು ಹೇಳಿಲ್ಲ ✗</div><div class="ml" style="font-size:44px">നിലപാട് പറഞ്ഞില്ല</div><div class="en" style="font-size:36px">STAND NOT STATED</div></div></div></div>'
        js += f'\n    stamp("#{p}-no .ci", {r2(dur - 3.6)}, -6);'
    body = f"""
    <audio id="{p}-audio" class="clip" data-start="0" data-duration="{dur}" data-track-index="2" data-media-start="{src[0]}" data-playback-rate="{RATE}" data-volume="1.6" src="assets/afthab.m4a"></audio>
    <div id="{p}-wave" class="abs note"><div class="abs tag black en" style="left:40px;top:-26px;font-size:28px">AUDIO · ಧ್ವನಿ</div><div class="abs stamp" data-layout-allow-overlap style="left:560px;top:50px;rotate:-6deg"><div class="ml" style="font-size:40px">നിലപാട്?</div><div class="en" style="font-size:28px">HIS STAND?</div></div>{bars}</div>
    {frame_html(p, '<img class="pic" src="assets/afthab.jpg" alt="">', "Afthab Sir", "TARBIYA · MANGALORE VERSION")}
    <div id="{p}-sum" class="abs" style="left:40px;top:772px"><div class="tag black en" style="font-size:28px;font-weight:500">SUMMARY · ಸಾರಾಂಶ · സംഗ്രഹം</div></div>
{stamp_html}
{card_html}
{cap_html}"""
    return dur, body, js, extra


A1_DUR, aft1_body, aft1_js, aft1_extra = make_aft("a1", [aft["range"][0], A_SPLIT], False)
A2_DUR, aft2_body, aft2_js, aft2_extra = make_aft("a2", [A_SPLIT, aft["range"][1]], True)
A_DUR = r2(A1_DUR + A2_DUR)

# ---------------------------------------------------------------- COVER
COVER = 5.5
cover_extra = """
  #ID-root .ph { position:absolute; width:470px; height:420px; }
  #ID-root .ph .card { position:absolute; inset:0; background:url(assets/torn-white.png) center/100% 100%; }
  #ID-root .ph img { position:absolute; left:20px; top:20px; width:430px; height:380px; object-fit:cover; }
"""
cover_body = """
    <div id="cv-top" class="abs center" style="top:290px"><div class="ci"><div class="tag red ml" style="font-size:44px">KNM-ന്റെ ജിന്ന് ആരോപണം</div><br><div class="tag black en" style="font-size:30px;margin-top:10px">KNM'S JINN ALLEGATION AGAINST SALAFIS</div><br><div class="tag white kn" style="font-size:32px;margin-top:8px">ಸಲಫಿಗಳ ಮೇಲೆ KNM ನ ಜಿನ್ನ್ ಆರೋಪ</div></div></div>
    <div id="cv-a" class="ph" style="left:40px;top:510px"><div class="card"></div><img src="assets/afthab.jpg" alt=""><div class="tape" style="left:150px;top:-18px;width:160px;height:44px;position:absolute;background:rgba(232,222,196,.86)"></div></div>
    <div id="cv-b" class="ph" style="left:570px;top:510px"><div class="card"></div><img src="assets/hamras.jpg" alt=""><div class="tape" style="left:150px;top:-18px;width:160px;height:44px;position:absolute;background:rgba(232,222,196,.86)"></div></div>
    <div id="cv-na" class="abs" style="left:40px;top:945px;width:470px;text-align:center"><div class="tag white en" style="font-size:44px">AFTHAB SIR</div><br><div class="tag yellow en" style="font-size:28px;margin-top:8px">(TARBIYA · MANGALORE VERSION)</div></div>
    <div id="cv-nb" class="abs" style="left:570px;top:945px;width:470px;text-align:center"><div class="tag white en" style="font-size:44px">HAMRAS BIN HARIS</div><br><div class="tag yellow en" style="font-size:28px;margin-top:8px">(SHURUTI · KERALA VERSION)</div></div>
    <div id="cv-vs" class="abs" style="left:430px;top:640px;width:220px;height:220px;border-radius:50%;background:#c8202a;box-shadow:0 12px 26px rgba(0,0,0,.4);text-align:center;line-height:220px"><span class="en" style="font-size:110px;color:#fff">VS</span></div>
    <div id="cv-q" class="abs center" style="top:1100px"><div class="ci"><div class="tag black" style="padding:12px 30px"><div class="ml" style="font-size:42px;color:#f6c935">ആരുടെ നിലപാട് വ്യക്തം?</div><div class="kn" style="font-size:38px;color:#fff">ಯಾರ ನಿಲುವು ಸ್ಪಷ್ಟ?</div><div class="en" style="font-size:32px;color:#fff">WHO GAVE A CLEAR STAND?</div></div></div></div>
"""
cover_js = """
    tl.fromTo("#cv-a", { x: -40, rotation: -8 }, { x: 0, rotation: -4, duration: 0.6, ease: "power3.out" }, 0);
    tl.fromTo("#cv-b", { x: 40, rotation: 8 }, { x: 0, rotation: 4, duration: 0.6, ease: "power3.out" }, 0);
    tl.fromTo("#cv-vs", { scale: 1.6, rotation: -20 }, { scale: 1, rotation: -8, duration: 0.45, ease: "back.out(2)" }, 0.15);
    tl.fromTo("#cv-q .ci", { y: 20 }, { y: 0, duration: 0.5, ease: "power2.out" }, 0.3);
    tl.to("#cv-vs", { scale: 1.08, duration: 0.25, ease: "power2.out", yoyo: true, repeat: 1 }, 2.6);
"""

# ---------------------------------------------------------------- VERDICT
VERDICT = 7.0
ver_rows = [
    ("KNM ആരോപണം 'കള്ളം' എന്ന് പറഞ്ഞോ?", "Called KNM's allegation false?", "KNM ಆರೋಪ ಸುಳ್ಳು ಎಂದರೇ?"),
    ("സ്വന്തം നിലപാട് വ്യക്തമാക്കിയോ?", "Made his own stand clear?", "ತನ್ನ ನಿಲುವು ಸ್ಪಷ್ಟಪಡಿಸಿದರೇ?"),
    ("പരസ്യമായി, ധൈര്യത്തോടെ?", "Openly, with courage?", "ಬಹಿರಂಗವಾಗಿ, ಧೈರ್ಯದಿಂದ?"),
]
vrows = ""
for i, (ml, en, kn) in enumerate(ver_rows):
    top = 560 + i * 170
    vrows += f"""
    <div id="v-r{i}" class="abs" style="left:40px;top:{top}px;width:1000px;height:150px">
      <div class="abs tag white" style="left:0;top:0;width:560px;padding:10px 20px"><div class="ml" style="font-size:32px">{E(ml)}</div><div class="en" style="font-size:28px">{E(en)}</div><div class="kn" style="font-size:28px">{E(kn)}</div></div>
      <div class="abs tag green en" style="left:610px;top:20px;width:170px;height:100px;font-size:70px;text-align:center;line-height:96px">✔</div>
      <div class="abs tag red en" style="left:810px;top:20px;width:170px;height:100px;font-size:70px;text-align:center;line-height:96px">✖</div>
    </div>"""
ver_body = f"""
    <div id="v-t" class="abs center" style="top:300px"><div class="tag black" style="padding:10px 30px"><div class="ml" style="font-size:46px;color:#f6c935">താരതമ്യം</div><div class="en" style="font-size:30px;color:#fff">SIDE BY SIDE · ಹೋಲಿಕೆ</div></div></div>
    <div id="v-h1" class="abs tag yellow en" style="left:640px;top:470px;width:180px;font-size:28px;text-align:center">HAMRAS</div>
    <div id="v-h2" class="abs tag yellow en" style="left:840px;top:470px;width:180px;font-size:28px;text-align:center">AFTHAB</div>{vrows}
"""
ver_js = "\n".join(
    f'    pop("#v-r{i}", {0.4 + i * 0.9}, 0); tl.fromTo("#v-r{i} .green", {{ scale: 0 }}, {{ scale: 1, duration: 0.3, ease: "back.out(2.5)" }}, {0.9 + i * 0.9}); tl.fromTo("#v-r{i} .red", {{ scale: 0 }}, {{ scale: 1, duration: 0.3, ease: "back.out(2.5)" }}, {1.2 + i * 0.9});'
    for i in range(3)
) + '\n    pop("#v-t", 0, -1); pop("#v-h1", 0.2, 0); pop("#v-h2", 0.25, 0);'

# ---------------------------------------------------------------- QUESTIONS
QD = 6.2
qitems = qs["questions"]
qbody, qjs = [], []
t_q = 1.2
for i, (kn, en, ml) in enumerate(qitems):
    d = r2(max(6.0, vlen(f'q{i}') + 2.4))
    qbody.append(vtag(f'q{i}-vo', f'q{i}', t_q + 0.5))
    s, e = r2(t_q), r2(t_q + d)
    t_q += d
    big = len(en) > 110
    qbody.append(
        f'    <div id="q{i}" class="clip abs" style="left:70px;top:{360 if big else 410}px;width:940px;height:{690 if big else 620}px" data-start="{s}" data-duration="{r2(e - s)}" data-track-index="4"><div class="ci">'
        f'<div class="note abs" style="left:0;top:0;width:940px;height:{680 if big else 600}px"></div>'
        f'<div class="abs tag red en" style="left:60px;top:-30px;font-size:40px">Q{i + 1}</div>'
        f'<div class="abs en" style="left:120px;top:60px;width:770px;font-size:{44 if big else 50 if len(en) > 60 else 58}px;line-height:1.22;color:#151515">{E(en)}</div>'
        f'<div class="abs" style="left:120px;top:{350 if big else 330 if len(en) > 60 else 300}px;width:770px"><div class="tag yellow ml" style="font-size:28px">{E(ml)}</div><br><div class="tag white kn" style="font-size:28px;margin-top:10px">{E(kn)}</div></div>'
        f'</div></div>'
    )
    qjs.append(f'    pop("#q{i} .ci", {s}, {(-1.5 if i % 2 else 1.5)}); tl.to("#q{i} .ci", {{ scale: 1.03, duration: {r2(d - 0.8)}, ease: "none" }}, {r2(s + 0.4)}); out("#q{i} .ci", {e});')
c = qs["courage"]
c_s = r2(t_q)
c_e = r2(c_s + vlen('courage') + 1.3)
qbody.append(vtag('q-cour-vo', 'courage', c_s + 0.4))
qbody.append(
    f'    <div id="q-cour" class="clip abs center" style="top:520px" data-start="{c_s}" data-duration="{r2(c_e - c_s)}" data-track-index="4"><div class="ci">'
    f'<div class="stamp" data-layout-allow-overlap style="display:inline-block;border-width:12px;padding:20px 40px"><div class="en" style="font-size:64px">{E(c[1].upper())}</div><div class="ml" style="font-size:40px">{E(c[2])}</div><div class="kn" style="font-size:40px">{E(c[0])}</div></div></div></div>'
)
qjs.append(f'    stamp("#q-cour .ci", {c_s}, -5); out("#q-cour .ci", {c_e});')
af = qs["afraid"]
af_s = c_e
QUEST = r2(af_s + vlen('afraid') + 2.0)
qbody.append(vtag('q-af-vo', 'afraid', af_s + 0.5))
qbody.append(
    f'    <div id="q-af" class="clip abs center" style="top:430px" data-start="{af_s}" data-duration="{r2(QUEST - af_s)}" data-track-index="4"><div class="ci">'
    f'<div class="tag red" style="padding:26px 40px;max-width:900px"><div class="en" style="font-size:60px">{E(af[1].upper())}</div><div class="ml" style="font-size:44px">{E(af[2])}</div><div class="kn" style="font-size:44px">{E(af[0])}</div></div></div></div>'
)
qjs.append(f'    stamp("#q-af .ci", {af_s}, -3);')
q_head = '    <div id="q-head" class="abs center" style="top:300px"><div class="tag black" style="padding:8px 26px"><div class="en" style="font-size:40px;color:#f6c935">AFTHAB SIR, OUR QUESTIONS</div><div class="ml" style="font-size:28px;color:#fff">അഫ്താബ് സർ, ഞങ്ങളുടെ ചോദ്യങ്ങൾ</div></div></div>'
quest_body = q_head + "\n" + "\n".join(qbody) + "\n" + frame_html("q", '<img class="pic" src="assets/afthab.jpg" alt="">', "Afthab Sir", "TARBIYA · MANGALORE VERSION")
quest_js = '    pop("#q-head", 0, 0);\n' + "\n".join(qjs)

# ---------------------------------------------------------------- ENDING
END = r2(0.3 + vlen('answer') + 0.5 + vlen('lamp') + 1.5)
an, lp = qs["answer"], qs["lamp"]
end_body = f"""
    <div id="e-a" class="abs center" style="top:380px"><div class="tag black" style="padding:20px 40px"><div class="en" style="font-size:76px;color:#f6c935">{E(an[1].upper())}</div><div class="ml" style="font-size:40px;color:#fff;line-height:1.6">{E(an[2])}</div><div class="kn" style="font-size:38px;color:#fff;line-height:1.6;margin-top:6px">{E(an[0])}</div></div></div>
    <div id="e-b" class="abs center" style="top:760px"><div class="stamp" data-layout-allow-overlap style="display:inline-block;max-width:960px"><div class="en" style="font-size:46px">{E(lp[1].upper())}</div><div class="ml" style="font-size:32px">{E(lp[2])}</div><div class="kn" style="font-size:32px">{E(lp[0])}</div></div></div>
{frame_html("e", '<img class="pic" src="assets/afthab.jpg" alt="">', "Afthab Sir", "TARBIYA · MANGALORE VERSION")}"""
LAMP_AT = r2(0.3 + vlen("answer") + 0.5)
end_body += "\n" + vtag("e-vo1", "answer", 0.3) + ("\n" + vtag("e-vo2", "lamp", LAMP_AT) if has_voice("lamp") else "")
end_js = f'    stamp("#e-a", 0.1, -2); stamp("#e-b", {LAMP_AT - 0.2}, -4);'

# ---------------------------------------------------------------- OUTRO (Mangalore Dawa Info end screen)
OUTRO = 10.0
outro_body = f"""
    <video id="o-vid" class="clip abs" data-start="0" data-duration="{OUTRO}" data-track-index="2" muted playsinline src="assets/outro.mp4" style="left:0;top:0;width:1080px;height:1920px;object-fit:cover"></video>"""

# ---------------------------------------------------------------- BG
bg_body = """
    <img id="bg-paper" class="abs" src="assets/paper-map.jpg" alt="" style="left:0;top:0;width:1080px;height:1920px">
    <img id="bg-torn" class="abs" src="assets/torn-dark.png" alt="" style="left:0;top:1500px;width:1080px;height:760px;z-index:3">
    <img id="bg-logo" class="abs" src="assets/logo-round.png" alt="" style="left:480px;top:34px;width:120px;height:120px;z-index:4">
    <div id="bg-title" class="abs center" style="top:160px;z-index:4"><div class="tag black" style="padding:8px 14px;box-shadow:0 8px 18px rgba(0,0,0,.35);display:inline-flex;align-items:center;gap:16px"><img src="assets/afthab.jpg" alt="" style="width:92px;height:92px;border-radius:50%;object-fit:cover;object-position:68% 40%;border:4px solid #fff"><span class="en" style="font-size:54px;color:#fff">AFTHAB</span><span class="en" style="font-size:54px;color:#f6c935">VS</span><span class="en" style="font-size:54px;color:#fff">HAMRAS</span><img src="assets/hamras.jpg" alt="" style="width:92px;height:92px;border-radius:50%;object-fit:cover;object-position:50% 35%;border:4px solid #fff"></div></div>"""

# ---------------------------------------------------------------- assemble
order = [
    ("cover", COVER, cover_body, cover_js, cover_extra),
    ("afthab1", A1_DUR, aft1_body, aft1_js, aft1_extra),
    ("hamras", HAM_DUR, ham_body, ham_js, ""),
    ("afthab2", A2_DUR, aft2_body, aft2_js, aft2_extra),
    ("verdict", VERDICT, ver_body, ver_js, ""),
    ("quest", QUEST, quest_body, quest_js, ""),
    ("ending", END, end_body, end_js, ""),
    ("outro", OUTRO, outro_body, "", ""),
]
prefix = {"cover": "cv", "hamras": "h", "afthab1": "a1", "afthab2": "a2", "verdict": "v", "quest": "q", "ending": "e", "outro": "o"}
os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
t = 0.0
hosts = []
for sid, dur, body, js, extra in order:
    p = prefix[sid]
    src = scene(sid, r2(dur), body.replace(f'id="{p}-root"', ""), js, extra)
    # scene root id must equal composition id; css uses #<prefix>-root, so alias
    src = src.replace(f'<div id="{sid}-root" data-composition-id="{sid}"', f'<div id="root" data-composition-id="{sid}"')
    src = src.replace(f"#{sid}-root", "#root")
    open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w", encoding="utf-8").write(src)
    hosts.append(
        f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{r2(t)}" data-duration="{r2(dur)}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:2"></div>'
    )
    t += dur
TOTAL = r2(t)
bg_scene = scene("bg", TOTAL, bg_body, "", "").replace('<div id="bg-root" data-composition-id="bg"', '<div id="root" data-composition-id="bg"').replace("#bg-root", "#root")
open(os.path.join(ROOT, "compositions", "bg.html"), "w", encoding="utf-8").write(bg_scene)

index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      @font-face {{ font-family:'BalooChettan'; font-weight:800; src:url(assets/fonts/baloo-chettan-2-malayalam-800-normal.woff2) format('woff2'); unicode-range:U+0D00-0D7F,U+200C-200D,U+25CC; }}
      @font-face {{ font-family:'BalooChettan'; font-weight:800; src:url(assets/fonts/baloo-chettan-2-latin-800-normal.woff2) format('woff2'); }}
      @font-face {{ font-family:'BalooTamma'; font-weight:800; src:url(assets/fonts/baloo-tamma-2-kannada-800-normal.woff2) format('woff2'); unicode-range:U+0C80-0CFF,U+200C-200D,U+25CC; }}
      @font-face {{ font-family:'BalooTamma'; font-weight:800; src:url(assets/fonts/baloo-tamma-2-latin-800-normal.woff2) format('woff2'); }}
      @font-face {{ font-family:'Amiri'; font-weight:700; src:url(assets/fonts/amiri-arabic-700-normal.woff2) format('woff2'); unicode-range:U+0600-06FF,U+FD3E-FD3F,U+FE70-FEFF; }}
      @font-face {{ font-family:'Oswald'; font-weight:500; src:url(assets/fonts/oswald-latin-500-normal.woff2) format('woff2'); }}
      @font-face {{ font-family:'Oswald'; font-weight:700; src:url(assets/fonts/oswald-latin-700-normal.woff2) format('woff2'); }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#e2d6be; }}
      #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#e2d6be; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <div id="bg" data-composition-id="bg" data-composition-src="compositions/bg.html" data-start="0" data-duration="{TOTAL}" data-track-index="0" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:1"></div>
{chr(10).join(hosts)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(index)
print("total", TOTAL, "hamras", HAM_DUR, "afthab", A_DUR, "questions", QUEST)
