# Mangalore Dawa Info brand kit: transparent logos, profile picture and follow/info cards.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thumb import page, A, HERE
B = "file://" + os.path.join(os.path.dirname(HERE), "branding")
EMAIL, WA = "mangaloredawainfo@gmail.com", "whatsapp.com/channel/0029VagEH56HQbS4yhvb2H1m"
CLEAR = "<style>html,body{background:none!important}</style>"
NAVY = "#1d2438"

def wordmark(fs, light=False):
    c = "#fff" if light else NAVY
    return f"""<div style="font-family:Osw;font-weight:700;line-height:.95;color:{c}">
  <div style="font-size:{fs}px;letter-spacing:2px">MANGALORE</div>
  <div style="font-size:{fs}px;letter-spacing:2px">DAWA <span style="color:#c8202a">INFO</span></div>
  <div class="tag red" style="font-size:{int(fs*.32)}px;letter-spacing:4px;margin-top:{fs//8}px;color:#fff">UNMASKING</div>
</div>"""

LOGO_H = page(1600, 520, CLEAR + f"""
<div class="abs" style="left:30px;top:30px;display:flex;align-items:center;gap:44px">
  <img src="{A}/logo-round.png" style="width:440px;height:440px">
  {wordmark(150)}
</div>""")

LOGO_H_WHITE = page(1600, 520, CLEAR + f"""
<div class="abs" style="left:30px;top:30px;display:flex;align-items:center;gap:44px">
  <img src="{A}/logo-round.png" style="width:440px;height:440px">
  {wordmark(150, light=True)}
</div>""")

PROFILE = page(1080, 1080, f"""
<div class="abs" style="left:40px;top:40px;width:1000px;height:1000px;border-radius:50%;background:{NAVY};border:18px solid #f6c935"></div>
<img class="abs" src="{A}/logo-round.png" style="left:400px;top:110px;width:280px">
<div class="abs c" style="top:420px;font-family:Osw;font-weight:700;color:#fff;line-height:.95">
  <div style="font-size:120px;letter-spacing:3px">MANGALORE</div>
  <div style="font-size:120px;letter-spacing:3px">DAWA <span style="color:#f6c935">INFO</span></div>
</div>
<div class="abs c" style="top:705px"><div class="tag red" style="font-size:52px;letter-spacing:6px">UNMASKING</div></div>
""")

def follow_block(qr_w, fs):
    return f"""<div style="display:inline-flex;gap:{fs}px;align-items:flex-start">
  <div style="background:#fff;padding:{fs//2}px;box-shadow:0 10px 24px rgba(0,0,0,.3);transform:rotate(-2deg)">
    <div style="font-family:Osw;font-weight:700;font-size:{fs}px;color:#1f9d4a;text-align:center">WhatsApp CHANNEL</div>
    <img src="{B}/qr-whatsapp-channel.png" style="display:block;width:{qr_w}px;margin-top:{fs//3}px">
    <div class="kn" style="font-size:{int(fs*.8)}px;text-align:center;margin-top:6px">ಸ್ಕ್ಯಾನ್ ಮಾಡಿ · SCAN</div>
  </div>
  <div style="background:#fff;padding:{fs//2}px;box-shadow:0 10px 24px rgba(0,0,0,.3);transform:rotate(2deg)">
    <div style="font-family:Osw;font-weight:700;font-size:{fs}px;color:#111;text-align:center">EMAIL US</div>
    <img src="{B}/qr-email.png" style="display:block;width:{qr_w}px;margin-top:{fs//3}px">
    <div class="kn" style="font-size:{int(fs*.8)}px;text-align:center;margin-top:6px">ಇಮೇಲ್ · EMAIL</div>
  </div>
</div>"""

CARD_V = page(1080, 1920, f"""
<div class="abs c" style="top:70px"><div style="display:inline-flex;align-items:center;gap:30px;text-align:left"><img src="{A}/logo-round.png" style="width:250px">{wordmark(96)}</div></div>
<div class="abs c" style="top:430px"><div class="tag yel" style="font-size:58px">FOLLOW US FOR MORE VIDEOS</div></div>
<div class="abs c" style="top:520px"><div class="tag wht kn" style="font-size:40px">ಇನ್ನಷ್ಟು ವೀಡಿಯೊಗಳಿಗಾಗಿ ನಮ್ಮ ಚಾನೆಲ್ ಫಾಲೋ ಮಾಡಿ</div></div>
<div class="abs c" style="top:600px"><div class="tag wht ml" style="font-size:38px">കൂടുതൽ വീഡിയോകൾക്കായി ഫോളോ ചെയ്യൂ</div></div>
<div class="abs c" style="top:730px">{follow_block(360, 46)}</div>
<div class="dark" style="height:520px"></div>
<div class="abs c" style="top:1450px"><div class="tag grn" style="font-size:46px">JOIN OUR WhatsApp CHANNEL</div></div>
<div class="abs c" style="top:1535px;color:#fff;font-size:34px;letter-spacing:1px">{WA}</div>
<div class="abs c" style="top:1620px"><div class="tag wht" style="font-size:52px">{EMAIL}</div></div>
<div class="abs c" style="top:1740px;color:#f6c935;font-size:40px;letter-spacing:2px">SHARE · ಹಂಚಿಕೊಳ್ಳಿ · ഷെയർ ചെയ്യൂ</div>
<div class="abs c" style="top:1810px;color:#fff;font-family:Amiri;font-size:46px">جزاكم الله خيرا</div>
""")

CARD_S = page(1080, 1080, f"""
<div class="abs c" style="top:40px"><div style="display:inline-flex;align-items:center;gap:24px;text-align:left"><img src="{A}/logo-round.png" style="width:190px">{wordmark(74)}</div></div>
<div class="abs c" style="top:320px">{follow_block(270, 36)}</div>
<div class="dark" style="height:270px"></div>
<div class="abs c" style="top:835px"><div class="tag grn" style="font-size:38px">FOLLOW OUR WhatsApp CHANNEL</div></div>
<div class="abs c" style="top:910px"><div class="tag wht" style="font-size:42px">{EMAIL}</div></div>
<div class="abs c" style="top:1000px;color:#f6c935;font-size:30px;letter-spacing:2px">SHARE · ಹಂಚಿಕೊಳ್ಳಿ · ഷെയർ ചെയ്യൂ</div>
""")

for name, html in [("logo-horizontal-1600x520", LOGO_H), ("logo-horizontal-white-1600x520", LOGO_H_WHITE),
                   ("brand-profile-picture-1080x1080", PROFILE), ("brand-follow-card-vertical-1080x1920", CARD_V),
                   ("brand-follow-card-square-1080x1080", CARD_S)]:
    open(os.path.join(HERE, name + ".html"), "w", encoding="utf-8").write(html); print(name)
