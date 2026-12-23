# Release-announcement posters (vertical story + square feed), screenshotted by shoot.cjs.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thumb import page, A, AF, HM, HERE

def time_box(fs):
    return f"""<div style="display:inline-flex;gap:{fs//2}px;align-items:stretch">
  <div class="tag blk" style="font-size:{fs}px;padding:.15em .5em;text-align:center"><div style="color:#f6c935;font-size:.55em;letter-spacing:2px">SAUDI ARABIA · KSA</div>2:30 PM</div>
  <div class="tag blk" style="font-size:{fs}px;padding:.15em .5em;text-align:center"><div style="color:#f6c935;font-size:.55em;letter-spacing:2px">INDIA · IST</div>5:00 PM</div>
</div>"""

V = page(1080, 1920, f"""
<img class="abs" src="{A}/logo-round.png" style="left:485px;top:28px;width:110px">
<div class="abs c" style="top:160px"><div class="stamp" style="position:relative;display:inline-block;font-size:120px;border-width:12px;background:rgba(255,255,255,.75)">RELEASING TODAY</div></div>
<div class="abs c" style="top:395px"><div class="tag red" style="font-size:70px;white-space:nowrap">KNM's JINN ALLEGATION</div></div>
<div class="abs c" style="top:505px"><div class="tag blk" style="font-size:118px;padding:0 .25em;white-space:nowrap">AFTHAB <span style="color:#f6c935">VS</span> HAMRAS</div></div>
<div class="ph" style="left:50px;top:720px;width:480px;height:520px;transform:rotate(-4deg)"><img src="{AF}" style="object-position:62% 35%"><div class="tape"></div></div>
<div class="ph" style="left:550px;top:720px;width:480px;height:520px;transform:rotate(4deg)"><img src="{HM}" style="object-position:50% 30%"><div class="tape"></div></div>
<div class="vs" style="left:445px;top:880px;width:190px;height:190px;font-size:90px">VS</div>
<div class="abs" style="left:50px;top:1265px;width:480px;text-align:center"><div class="tag wht" style="font-size:40px">AFTHAB SIR</div><br><div class="tag yel" style="font-size:26px;margin-top:6px">TARBIYA · MANGALORE</div></div>
<div class="abs" style="left:550px;top:1265px;width:480px;text-align:center"><div class="tag wht" style="font-size:40px">HAMRAS BIN HARIS</div><br><div class="tag yel" style="font-size:26px;margin-top:6px">SHURUTI · KERALA</div></div>
<div class="dark" style="height:500px"></div>
<div class="abs c" style="top:1450px"><div class="tag yel" style="font-size:60px">RELEASE TIME · TODAY</div></div>
<div class="abs c" style="top:1545px">{time_box(78)}</div>
<div class="abs c" style="top:1745px"><div class="tag wht kn" style="font-size:40px">ಇಂದು ಬಿಡುಗಡೆ</div> <div class="tag wht ml" style="font-size:40px">ഇന്ന് റിലീസ്</div></div>
<div class="abs c" style="top:1850px;color:#fff;font-size:30px;letter-spacing:2px">MANGALORE DAWA INFO</div>
""")

S = page(1080, 1080, f"""
<img class="abs" src="{A}/logo-round.png" style="left:24px;top:20px;width:104px">
<div class="abs c" style="top:24px;padding-left:100px"><div class="stamp" style="position:relative;display:inline-block;font-size:78px;border-width:9px;background:rgba(255,255,255,.75)">RELEASING TODAY</div></div>
<div class="abs c" style="top:200px"><div class="tag blk" style="font-size:96px;padding:0 .25em;white-space:nowrap">AFTHAB <span style="color:#f6c935">VS</span> HAMRAS</div></div>
<div class="ph" style="left:60px;top:350px;width:450px;height:390px;transform:rotate(-4deg)"><img src="{AF}" style="object-position:62% 35%"><div class="tape"></div></div>
<div class="ph" style="left:570px;top:350px;width:450px;height:390px;transform:rotate(4deg)"><img src="{HM}" style="object-position:50% 30%"><div class="tape"></div></div>
<div class="vs" style="left:460px;top:465px;width:160px;height:160px;font-size:76px">VS</div>
<div class="abs c" style="top:705px;z-index:3"><div class="tag red" style="font-size:46px">KNM's JINN ALLEGATION</div></div>
<div class="dark" style="height:290px"></div>
<div class="abs c" style="top:815px">{time_box(64)}</div>
<div class="abs c" style="top:990px"><div class="tag wht kn" style="font-size:32px">ಇಂದು ಬಿಡುಗಡೆ</div> <div class="tag wht ml" style="font-size:32px">ഇന്ന് റിലീസ്</div> <span style="color:#fff;font-size:26px;letter-spacing:2px;margin-left:10px">MANGALORE DAWA INFO</span></div>
""")

for name, html in [("poster-release-vertical-1080x1920", V), ("poster-release-square-1080x1080", S)]:
    open(os.path.join(HERE, name + ".html"), "w", encoding="utf-8").write(html); print(name)
