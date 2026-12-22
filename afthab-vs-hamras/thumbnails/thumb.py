# Builds social-media thumbnails (vertical, YouTube 16:9, square) with Playwright.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); A = "file://" + os.path.join(os.path.dirname(HERE), "assets")
FONTS = f"""
@font-face{{font-family:Osw;font-weight:700;src:url({A}/fonts/oswald-latin-700-normal.woff2)}}
@font-face{{font-family:Ml;font-weight:800;src:url({A}/fonts/baloo-chettan-2-malayalam-800-normal.woff2);unicode-range:U+0D00-0D7F,U+200C-200D}}
@font-face{{font-family:Ml;font-weight:800;src:url({A}/fonts/baloo-chettan-2-latin-800-normal.woff2)}}
@font-face{{font-family:Kn;font-weight:800;src:url({A}/fonts/baloo-tamma-2-kannada-800-normal.woff2);unicode-range:U+0C80-0CFF,U+200C-200D}}
@font-face{{font-family:Kn;font-weight:800;src:url({A}/fonts/baloo-tamma-2-latin-800-normal.woff2)}}
"""
CSS = FONTS + """
*{margin:0;padding:0;box-sizing:border-box}
body{width:var(--w);height:var(--h);overflow:hidden;position:relative;background:#e2d6be url(%s/paper-map.jpg) center/cover;font-family:Osw}
.abs{position:absolute}.c{left:0;right:0;text-align:center}
.tag{display:inline-block;padding:.1em .4em;line-height:1.15}
.blk{background:#111;color:#fff}.yel{background:#f6c935;color:#111}.red{background:#c8202a;color:#fff}.wht{background:#fff;color:#111}.grn{background:#1f9d4a;color:#fff}
.ml{font-family:Ml;font-weight:800}.kn{font-family:Kn;font-weight:800}
.ph{position:absolute;background:#fff;padding:var(--pad);box-shadow:0 14px 30px rgba(0,0,0,.35)}
.ph img{display:block;width:100%%;height:100%%;object-fit:cover}
.tape{position:absolute;background:rgba(232,222,196,.88);width:30%%;height:9%%;top:-4%%;left:35%%;transform:rotate(-4deg)}
.vs{position:absolute;border-radius:50%%;background:#c8202a;color:#fff;font-family:Osw;font-weight:700;display:flex;align-items:center;justify-content:center;border:.08em solid #fff;box-shadow:0 10px 24px rgba(0,0,0,.4);transform:rotate(-8deg)}
.badge{position:absolute;font-family:Osw;font-weight:700;color:#fff;border:.06em solid #fff;box-shadow:0 8px 18px rgba(0,0,0,.35);padding:.05em .3em}
.stamp{position:absolute;border:.12em solid #c8202a;color:#c8202a;font-family:Osw;font-weight:700;padding:.1em .35em;transform:rotate(-8deg);background:rgba(255,255,255,.6)}
.dark{position:absolute;left:0;right:0;bottom:0;background:#1d2438}
""" % A

def page(w, h, body):
    return f"<html><head><style>:root{{--w:{w}px;--h:{h}px;--pad:{max(10,w//90)}px}}{CSS}</style></head><body>{body}</body></html>"

LOGO = f'<img class="abs" src="{A}/logo-round.png" style="{{}}">'
AF, HM = f"{A}/afthab.jpg", f"{A}/hamras.jpg"

V = page(1080, 1920, f"""
<img class="abs" src="{A}/logo-round.png" style="left:485px;top:28px;width:110px">
<div class="abs c" style="top:150px"><div class="tag red" style="font-size:92px;white-space:nowrap;box-shadow:0 8px 18px rgba(0,0,0,.3)">KNM's JINN ALLEGATION</div></div>
<div class="abs c" style="top:320px"><div class="tag blk" style="font-size:122px;padding:0 .25em;white-space:nowrap">AFTHAB <span style="color:#f6c935">VS</span> HAMRAS</div></div>
<div class="ph" style="left:40px;top:560px;width:500px;height:560px;transform:rotate(-4deg)"><img src="{AF}" style="object-position:62% 35%"><div class="tape"></div></div>
<div class="ph" style="left:540px;top:560px;width:500px;height:560px;transform:rotate(4deg)"><img src="{HM}" style="object-position:50% 30%"><div class="tape"></div></div>
<div class="vs" style="left:440px;top:740px;width:200px;height:200px;font-size:96px">VS</div>
<div class="badge red" style="left:70px;top:1080px;font-size:64px;transform:rotate(-4deg)">STAND? ✖</div>
<div class="badge grn" style="left:640px;top:1080px;font-size:64px;transform:rotate(4deg)">CLEAR ✔</div>
<div class="abs" style="left:40px;top:1190px;width:500px;text-align:center"><div class="tag wht" style="font-size:44px">AFTHAB SIR</div><br><div class="tag yel" style="font-size:28px;margin-top:8px">TARBIYA · MANGALORE</div></div>
<div class="abs" style="left:540px;top:1190px;width:500px;text-align:center"><div class="tag wht" style="font-size:44px">HAMRAS BIN HARIS</div><br><div class="tag yel" style="font-size:28px;margin-top:8px">SHURUTI · KERALA</div></div>
<div class="dark" style="height:500px"></div>
<div class="abs c" style="top:1470px"><div class="tag yel" style="font-size:86px">WHO GAVE A CLEAR STAND?</div></div>
<div class="abs c" style="top:1600px"><div class="tag wht ml" style="font-size:54px">ആരുടെ നിലപാട് വ്യക്തം?</div></div>
<div class="abs c" style="top:1700px"><div class="tag wht kn" style="font-size:54px">ಯಾರ ನಿಲುವು ಸ್ಪಷ್ಟ?</div></div>
<div class="abs c" style="top:1812px;color:#fff;font-size:34px;letter-spacing:2px">MANGALORE DAWA INFO</div>
""")

Y = page(1280, 720, f"""
<div class="dark" style="height:150px"></div>
<div class="ph" style="left:30px;top:120px;width:470px;height:470px;transform:rotate(-4deg)"><img src="{AF}" style="object-position:62% 35%"><div class="tape"></div></div>
<div class="ph" style="left:780px;top:120px;width:470px;height:470px;transform:rotate(4deg)"><img src="{HM}" style="object-position:50% 30%"><div class="tape"></div></div>
<div class="badge red" style="left:60px;top:520px;font-size:52px;transform:rotate(-4deg)">STAND? ✖</div>
<div class="badge grn" style="left:960px;top:520px;font-size:52px;transform:rotate(4deg)">CLEAR ✔</div>
<div class="abs c" style="top:14px;z-index:5"><div class="tag red" style="font-size:64px;white-space:nowrap;box-shadow:0 8px 18px rgba(0,0,0,.35)">KNM's JINN ALLEGATION</div></div>
<img class="abs" src="{A}/logo-round.png" style="left:40px;top:604px;width:104px;z-index:5">
<img class="abs" src="{A}/logo-round.png" style="left:1136px;top:604px;width:104px;z-index:5">
<div class="abs" style="left:470px;top:125px;width:340px;text-align:center">
  <div style="font-size:120px;line-height:1;color:#111;margin-top:6px;text-shadow:3px 3px 0 #fff">AFTHAB</div>
  <div class="vs" style="position:relative;display:inline-flex;width:130px;height:130px;font-size:64px;margin:6px 0">VS</div>
  <div style="font-size:120px;line-height:1;color:#111;text-shadow:3px 3px 0 #fff">HAMRAS</div>
</div>
<div class="abs c" style="top:620px"><div class="tag yel" style="font-size:66px;box-shadow:0 8px 18px rgba(0,0,0,.35)">WHO GAVE A CLEAR STAND?</div></div>
""")

S = page(1080, 1080, f"""
<img class="abs" src="{A}/logo-round.png" style="left:24px;top:20px;width:112px">
<div class="abs c" style="top:34px;padding-left:110px"><div class="tag red" style="font-size:66px;white-space:nowrap;box-shadow:0 8px 18px rgba(0,0,0,.3)">KNM's JINN ALLEGATION</div></div>
<div class="abs c" style="top:165px"><div class="tag blk" style="font-size:120px;padding:0 .25em">AFTHAB <span style="color:#f6c935">VS</span> HAMRAS</div></div>
<div class="ph" style="left:50px;top:350px;width:470px;height:460px;transform:rotate(-4deg)"><img src="{AF}" style="object-position:62% 35%"><div class="tape"></div></div>
<div class="ph" style="left:560px;top:350px;width:470px;height:460px;transform:rotate(4deg)"><img src="{HM}" style="object-position:50% 30%"><div class="tape"></div></div>
<div class="vs" style="left:450px;top:490px;width:180px;height:180px;font-size:86px">VS</div>
<div class="badge red" style="left:80px;top:760px;font-size:56px;transform:rotate(-4deg)">STAND? ✖</div>
<div class="badge grn" style="left:660px;top:760px;font-size:56px;transform:rotate(4deg)">CLEAR ✔</div>
<div class="dark" style="height:200px"></div>
<div class="abs c" style="top:905px"><div class="tag yel" style="font-size:72px">WHO GAVE A CLEAR STAND?</div></div>
<div class="abs c" style="top:1010px;color:#fff;font-size:30px;letter-spacing:2px">MANGALORE DAWA INFO</div>
""")

for name, html in [("thumb-vertical-1080x1920", V), ("thumb-youtube-1280x720", Y), ("thumb-square-1080x1080", S)]:
    open(os.path.join(HERE, name + ".html"), "w", encoding="utf-8").write(html); print(name)
