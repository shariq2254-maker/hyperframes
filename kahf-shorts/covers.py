"""Covers (thumbnails) and post captions for every part.

    python3 covers.py | NODE_PATH=$(npm root -g) node ../righteous-friends-short/cover/shoot.mjs
    -> part-NN/renders/cover-NN.jpg, plus POST_CAPTIONS.md

The cover's first line is the part's hook title, as it should be the first
line of the post.
"""

import html
from pathlib import Path

from palettes import PALETTES
from parts import PARTS

HERE = Path(__file__).resolve().parent
e = html.escape

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: C; font-weight: 900; src: url("{A}/fonts/roboto-condensed-latin-900-normal.woff2"); }
@font-face { font-family: C; font-weight: 900; src: url("{A}/fonts/roboto-condensed-latin-ext-900-normal.woff2"); unicode-range: U+0100-02AF, U+1E00-1EFF; }
@font-face { font-family: O; font-weight: 600; src: url("{A}/fonts/oswald-latin-600-normal.woff2"); }
@font-face { font-family: O; font-weight: 600; src: url("{A}/fonts/oswald-latin-ext-600-normal.woff2"); unicode-range: U+0100-02AF, U+1E00-1EFF; }
@font-face { font-family: Am; font-weight: 700; src: url("{A}/fonts/amiri-arabic-700-normal.woff2"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 1080px; height: 1920px; position: relative; overflow: hidden; background: url("{A}/img/ground.jpg") center/cover; font-family: C, sans-serif; }
#head { position: absolute; left: 60px; top: 230px; display: flex; align-items: center; gap: 18px; }
#head > img { width: 160px; height: 160px; border-radius: 50%; box-shadow: 0 0 0 5px {acc}, 0 10px 20px rgba(0,0,0,.5); }
#yw { display: flex; flex-direction: column; align-items: flex-start; gap: 8px; }
#yw img { height: 80px; width: auto; filter: drop-shadow(1.5px 0 0 {light}) drop-shadow(-1.5px 0 0 {light}) drop-shadow(0 1.5px 0 {light}) drop-shadow(0 -1.5px 0 {light}); }
#yw div { font-family: O; font-weight: 600; font-size: 22px; letter-spacing: .1em; color: {light}; white-space: nowrap; }
.pills { display: flex; flex-direction: column; align-items: flex-start; gap: 10px; margin-left: 8px; }
.pill { padding: 6px 20px 8px; border-radius: 12px; font-weight: 900; font-size: 42px; letter-spacing: .05em; box-shadow: 0 8px 16px rgba(0,0,0,.4); }
#shorts { background: {stamp}; color: #fff; }
#series { background: linear-gradient(160deg, {f1}, {f2}); border: 2px solid {acc}; color: {light}; font-family: O; font-weight: 600; font-size: 34px; }
#part { position: absolute; right: 70px; top: 400px; width: 250px; height: 250px; border-radius: 50%; text-align: center;
  background: radial-gradient(circle at 35% 30%, {accl}, {acc} 55%, {accd}); color: {f2}; box-shadow: 0 0 0 8px {deep}, 0 0 0 12px {acc}, 0 20px 40px rgba(0,0,0,.5); }
#part .k { font-family: O; font-weight: 600; font-size: 40px; letter-spacing: .12em; margin-top: 38px; }
#part .n { font-weight: 900; font-size: 140px; line-height: 1; }
#title { position: absolute; left: 60px; right: 60px; top: 700px; padding: 34px 40px 40px; text-align: center; border-radius: 16px;
  background: linear-gradient(160deg, {accl}, {acc} 55%, {accd}); color: {f2}; font-weight: 900; font-size: {tsize}px; line-height: 1.02;
  box-shadow: 0 20px 44px rgba(0,0,0,.55); }
#kahf { position: absolute; left: 60px; top: 470px; color: {acc}; font-family: Am; font-weight: 700; font-size: 92px; text-shadow: 0 6px 18px rgba(0,0,0,.5); }
#kahf2 { position: absolute; left: 66px; top: 600px; color: {light}; font-family: O; font-weight: 600; font-size: 34px; letter-spacing: .14em; }
#photo { position: absolute; left: 60px; top: {py}px; width: 470px; height: 470px; overflow: hidden; border: 6px solid {acc}; border-radius: 24px;
  box-shadow: 0 0 0 10px {deep}, 0 0 0 13px {acc}, 0 24px 50px rgba(0,0,0,.6); }
#photo img { width: 100%; height: 100%; object-fit: cover; transform: scale(1.12); transform-origin: 50% 30%; }
#name { position: absolute; left: 560px; top: {ny}px; }
#name div { display: inline-block; padding: 10px 22px 12px; border-radius: 12px; font-weight: 900; font-size: 50px;
  background: linear-gradient(160deg, {f1}, {f2}); color: {light}; border: 2px solid {acc}; box-shadow: 0 10px 20px rgba(0,0,0,.45); }
#name .ar { margin: 14px 0 0 90px; padding: 0 26px 6px; font-family: Am; font-weight: 700; font-size: 48px;
  background: linear-gradient(160deg, {accl}, {accd}); color: {f2}; border: none; }
#strip { position: absolute; left: 0; right: 0; top: 1700px; bottom: 0; background: {deep}; border-top: 5px solid {acc}; }
#socials { position: absolute; left: 60px; top: 1752px; width: 960px; height: 82px; mix-blend-mode: screen; }
#logo { position: absolute; left: 440px; top: {ly}px; width: 140px; height: 140px; border-radius: 50%; box-shadow: 0 0 0 5px {acc}, 0 10px 20px rgba(0,0,0,.5); }
</style></head><body>
<div id="head"><img src="{A}/img/ksa-logo.png"><div id="yw"><img src="{A}/img/youth-mark.png"><div>KSA RIYADH YOUTH WING</div></div><div class="pills"><div class="pill" id="shorts">SHORTS</div><div class="pill" id="series">AL-KAHF SERIES</div></div></div>
<div id="kahf" dir="rtl" lang="ar">سُورَةُ الْكَهْف</div>
<div id="kahf2">SŪRAH AL-KAHF · LESSONS</div>
<div id="part"><div class="k">PART</div><div class="n">{n}</div></div>
<div id="title">{title}</div>
<div id="photo"><img src="{A}/img/foot-first.jpg"></div>
<div id="name"><div>Abu Mussab Al Aqari</div><br><div class="ar" dir="rtl" lang="ar">حفظه الله</div></div>
<div id="strip"></div>
<img id="socials" src="{A}/img/socials.png">
</body></html>"""

POSTS = {
    1: "One Muslim hears the truth and says “I listen and I obey” — even with all his shortcomings. The other looks for an exit and wants to negotiate. Which one are you?",
    2: "Coming late is not “our culture” — it is laziness and irresponsibility. Leave early, sit in the car, recite Qur’an and remember Allah.",
    3: "Allah says: “Call upon Me; I will respond to you.” So why do people call on a dead man in a grave who cannot even help himself?",
    4: "The main theme of Sūrah Al-Kahf is ibtilā’ — tests. The People of the Cave, the man with two gardens, Mūsā and Al-Khaḍir, Dhul-Qarnayn: every story is a test.",
    5: "It is okay to be rich. The Companions were rich. But the dunyā was in their hands, never in their hearts.",
    6: "Abu Lahab only had to pretend to be Muslim to prove the Qur’an wrong — and he could not even do that. A miracle of the Qur’an.",
    7: "The real pandemic of the Ummah: the divorce between Muslims and knowledge — replaced with culture, innovation and blind following.",
    8: "“Each of you is a shepherd, and each of you will be asked about his flock.” You cannot control their hearts, but keeping them in check is on you.",
    9: "Two languages, three degrees, an answer for everything — but still repeating the duʿā’ of travel after the airline announcement?",
    10: "“O you who have believed, protect yourselves and your families from a Fire.” Save yourself first — a drowning man cannot save his friend.",
    11: "Maryam (ʿalayhā as-salām), exhausted after giving birth, was told to shake a palm tree. True tawakkul = taking the means + a heart that relies on Allah.",
    12: "Raising children who cannot face life? The fitan are coming from every corner — your child needs to be a fortress, and there is no greater fortress than Tawḥīd.",
    13: "Shirk is the one sin Allah does not forgive if a person dies upon it. That is why we speak about Tawḥīd all day.",
    14: "We will all die and enter the grave alone. Your family remembers you for a few days — what are you preparing for yourself?",
    15: "Not everyone on YouTube is qualified to teach Islam. You would not let any doctor operate on your child — be even more selective with your Dīn.",
    16: "Al-Bāqiyāt aṣ-Ṣāliḥāt: the easiest act of worship, on your tongue while you drive, walk or wait — and every word of it is Tawḥīd.",
    17: "Reading a medical book in Italian every day will never make you a doctor. Read the Qur’an in a language you understand.",
    18: "“Shall We inform you of the greatest losers?” Those whose effort is lost — while they think they are doing well. (Al-Kahf 18:103–104)",
    19: "“When they deviated, Allah caused their hearts to deviate.” Say “I am weak” — but never say the truth is not acceptable.",
    20: "The last āyah of Sūrah Al-Kahf: the Prophet ﷺ is a man like us who receives revelation — so worship Allah alone and associate no one with Him.",
}

TAGS = "#shorts #islamicreminder #surahalkahf #quran #dawah #tawheed #sunnah #islam #muslim #reminder"


def main():
    md = ["# Sūrah Al-Kahf Series — post captions", "",
          "Speaker: Abu Mussab Al Aqari (حفظه الله) · Karnataka Salafi Association, Riyadh Unit", "",
          "For each part: the title is the first line of the post and of the cover. "
          "The Qur’an and hadith text on the verse cards was typed by hand; please have it checked before posting.", ""]
    for p in PARTS:
        pal = PALETTES[(p["n"] - 1) % len(PALETTES)]
        proj = HERE / f"part-{p['n']:02d}"
        a = (proj / "assets").as_uri()
        title = p["title"]
        tsize = 104 if len(title) <= 24 else 92 if len(title) <= 34 else 80
        lines = 1 if len(title) * tsize * 0.5 < 900 else 2 if len(title) * tsize * 0.5 < 1800 else 3
        py = 700 + 34 + 40 + int(lines * tsize * 1.02) + 120
        vals = {**pal, "A": a, "n": p["n"], "title": e(title), "tsize": tsize, "py": py, "ny": py + 150, "ly": py + 380}
        page = PAGE
        for k, v in vals.items():
            page = page.replace("{" + k + "}", str(v))
        out = proj / "renders" / f".cover-{p['n']:02d}.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page)
        print(out)

        hook = title
        topic = POSTS.get(p["n"], "")
        md += [f"---", "", f"## Part {p['n']} — {title}", "",
               f"**YouTube title:** {title} | Sūrah Al-Kahf Series Part {p['n']} #shorts", "",
               "**Description / Instagram / Facebook caption:**", "",
               f"> {hook}", ">",
               f"> {topic}" if topic else "> Lessons from Sūrah Al-Kahf for every Muslim.", ">",
               f"> 📖 Sūrah Al-Kahf Series · Part {p['n']} of {len(PARTS)}", ">",
               "> 🎙 Abu Mussab Al Aqari حفظه الله", "> 📍 Karnataka Salafi Association, Riyadh Unit", ">",
               "> ▶ YouTube & Instagram: @alnoormediaksa · 📘 Facebook: KSA Riyadh Unit", ">",
               "> Share this reminder — the one who guides to good gets the reward of the one who does it.", ">",
               f"> {TAGS}", ""]
    (HERE / "POST_CAPTIONS.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
