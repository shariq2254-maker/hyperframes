"""Renders a 1080x1920 cover (thumbnail) for each theme with Playwright.

    python3 cover/cover.py | node cover/shoot.mjs

Writes renders/cover-<theme>.jpg in each theme's project.
"""

from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent  # righteous-friends-short

THEMES = {
    "paper": dict(
        project=BASE, ground="paper-map.jpg", ink="#141414", accent="#f2c22c", card="#fbf8f1",
        stamp="#c8302c", stripe="#2b3346", line="#f3eee2", frame="border:12px solid #f7f2e6; box-shadow:0 0 0 10px #f1c330, 0 20px 40px rgba(0,0,0,.35);",
        tilt=-2, sub="#141414",
    ),
    "navy": dict(
        project=BASE.parent / "righteous-friends-navy", ground="navy-stars.jpg", ink="#0b2a63", accent="#f0c64f",
        card="#fffaf0", stamp="#d94436", stripe="#061230", line="#f0c64f",
        frame="border:6px solid #f0c64f; border-radius:24px; box-shadow:0 0 0 10px #061230, 0 0 0 13px #f0c64f, 0 24px 50px rgba(0,0,0,.6);",
        tilt=0, sub="#f0c64f",
    ),
    "emerald": dict(
        project=BASE.parent / "righteous-friends-emerald", ground="emerald-stars.jpg", ink="#0b3b2e", accent="#e2be6e",
        card="#fcf7ec", stamp="#a8261d", stripe="#04241c", line="#e2be6e",
        frame="border:6px solid #e2be6e; border-radius:260px 260px 22px 22px; box-shadow:0 0 0 10px #04241c, 0 0 0 13px #e2be6e, 0 24px 50px rgba(0,0,0,.55);",
        tilt=0, sub="#e2be6e",
    ),
}

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face { font-family: C; font-weight: 900; src: url("{A}/fonts/roboto-condensed-latin-900-normal.woff2"); }
@font-face { font-family: O; font-weight: 600; src: url("{A}/fonts/oswald-latin-600-normal.woff2"); }
@font-face { font-family: Am; font-weight: 700; src: url("{A}/fonts/amiri-arabic-700-normal.woff2"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 1080px; height: 1920px; position: relative; overflow: hidden; background: url("{A}/img/{ground}") center/cover; font-family: C, sans-serif; }
.card { position: absolute; left: 80px; right: 80px; text-align: center; color: {ink}; box-shadow: 0 16px 34px rgba(0,0,0,.4); }
#top { top: 300px; padding: 30px 30px 34px; background: {card}; transform: rotate({tilt}deg); border-radius: 10px; }
#top .q { font-weight: 900; font-size: 104px; line-height: .98; }
#enemy { position: absolute; left: 0; right: 0; top: 650px; text-align: center; }
#enemy span { display: inline-block; font-weight: 900; font-size: 190px; letter-spacing: .03em; color: {stamp};
  border: 12px solid {stamp}; outline: 5px solid {stamp}; outline-offset: 9px; padding: 0 40px; border-radius: 14px;
  background: rgba(255,250,240,.93); transform: rotate(-6deg); box-shadow: 0 20px 40px rgba(0,0,0,.35); }
#ar { top: 980px; padding: 14px 24px 22px; background: {accent}; transform: rotate({tilt2}deg); border-radius: 10px; }
#ar .a { font-family: Am, serif; font-weight: 700; font-size: 74px; line-height: 1.5; }
#ar .e { font-family: O; font-weight: 600; font-size: 34px; letter-spacing: .06em; }
#photo { position: absolute; left: 60px; top: 1240px; width: 430px; height: 410px; overflow: hidden; {frame} transform: rotate({tilt}deg); }
#photo img { width: 100%; height: 108%; object-fit: cover; transform: scale(1.22); transform-origin: 50% 36%; }
#name { position: absolute; left: 540px; top: 1330px; }
#name div { display: inline-block; padding: 8px 20px 10px; background: {card}; color: {ink}; font-weight: 900; font-size: 48px; border-radius: 8px; box-shadow: 0 10px 20px rgba(0,0,0,.35); }
#title { position: absolute; left: 540px; top: 1430px; width: 470px; font-family: O; font-weight: 600; font-size: 34px; letter-spacing: .05em; color: {sub}; line-height: 1.25; text-shadow: 0 2px 8px rgba(0,0,0,.3); }
#strip { position: absolute; left: 0; right: 0; top: 1700px; bottom: 0; background: {stripe}; border-top: 6px solid {line}; }
#logo { position: absolute; left: 440px; top: 1600px; width: 170px; height: 170px; border-radius: 50%; box-shadow: 0 10px 24px rgba(0,0,0,.45); }
</style></head><body>
<div class="card" id="top"><div class="q">Your closest friend could become your…</div></div>
<div id="enemy"><span>ENEMY</span></div>
<div class="card" id="ar"><div class="a" dir="rtl" lang="ar">إِلَّا الْمُتَّقِينَ</div><div class="e">EXCEPT THE RIGHTEOUS · AZ-ZUKHRUF 43:67</div></div>
<div id="photo"><img src="{A}/img/footage-first.jpg"></div>
<div id="name"><div>Abu Mussab Al Aqari</div></div>
<div id="title">CHOOSING RIGHTEOUS FRIENDS BEFORE THE DAY OF JUDGMENT</div>
<div id="strip"></div>
<img id="logo" src="{A}/img/ksa-logo.png">
</body></html>"""


def main():
    """Writes one cover page per theme; cover/shoot.mjs turns them into JPEGs."""
    for name, t in THEMES.items():
        assets = (t["project"] / "assets").as_uri()
        html = PAGE
        for k, v in {**t, "A": assets, "tilt2": t["tilt"] * -0.8}.items():
            html = html.replace("{" + k + "}", str(v))
        out = t["project"] / "renders" / f".cover-{name}.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(html)
        print(out)


main()
