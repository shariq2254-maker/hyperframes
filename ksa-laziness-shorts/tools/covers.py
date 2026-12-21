import json, subprocess, statistics, html, sys, os, base64
S="/tmp/claude-0/s/121893866393/scratchpad"; P="/home/user/hyperframes/ksa-laziness-shorts"
gaze=json.load(open(f"{S}/work/gaze.json")); os.makedirs(f"{P}/covers",exist_ok=True)
def b64(p): return base64.b64encode(open(p,"rb").read()).decode()
fonts={k:b64(f"{S}/assets_common/{k}.woff2") for k in ["anek-kannada-kn","anek-kannada-latin","archivo-latin"]}
logo=b64(f"{S}/assets_common/ksa-logo-combined.png")
pages=[]
VARIANTS=[('series',True),('plain',False)]
for n in range(1,11):
    sp=json.load(open(f"{S}/specs/part-{n:02d}.json")); st,en=sp["start"],sp["end"]
    seq=[g for g in gaze if st+1<=g[0]<=en-1 and g[1]]
    best=min(range(2,len(seq)-2),key=lambda i: sum(abs(seq[j][1]-1.15) for j in range(i-2,i+3)))
    t=seq[best][0]-st
    img=f"{S}/work/cover-{n:02d}.jpg"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{t:.2f}","-i",f"{P}/part-{n:02d}/assets/speaker.mp4","-frames:v","1","-q:v","2",img],check=True)
    kn="".join(f"<div>{html.escape(x)}</div>" for x in sp["title_kn"].split("|"))
    for vname,ser in VARIANTS:
        pages.append((f"{vname}-{n:02d}",f"""<!doctype html><html><head><meta charset=utf-8><style>
@font-face{{font-family:AK;font-weight:800;src:url(data:font/woff2;base64,{fonts['anek-kannada-kn']});unicode-range:U+0C80-0CFF,U+200C-200D}}
@font-face{{font-family:AK;font-weight:800;src:url(data:font/woff2;base64,{fonts['anek-kannada-latin']});unicode-range:U+0000-00FF,U+2000-206F}}
@font-face{{font-family:AR;font-weight:100 900;src:url(data:font/woff2;base64,{fonts['archivo-latin']})}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{width:1080px;height:1920px;overflow:hidden;background:#1b1b1e;position:relative}}
#ph{{position:absolute;left:0;top:300px;width:1080px;height:1080px;background:url(data:image/jpeg;base64,{b64(img)}) center/cover;
-webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 110px,#000 760px,transparent 1080px)}}
#logo{{position:absolute;left:44px;top:98px;width:397px;height:150px}}
#sh{{position:absolute;left:470px;top:104px;display:flex;flex-direction:column;gap:8px;align-items:flex-start}}
.r{{background:#c8281d;color:#fff;font:900 30px AR;letter-spacing:.1em;padding:4px 16px 6px;transform:rotate(-1.5deg)}}
.k{{background:#f4efe2;color:#141210;font:800 34px/1.15 AK;padding:6px 16px 2px;transform:rotate(1deg)}} .k b{{background:#f5d21b;padding:0 8px}}
.e{{color:#f4efe2;font:800 22px AR;letter-spacing:.12em}}
#pn{{position:absolute;right:40px;top:1080px;background:#f5d21b;color:#141210;font:900 120px/1 AR;padding:10px 26px;transform:rotate(4deg);box-shadow:0 10px 0 rgba(0,0,0,.35)}}
#t{{position:absolute;left:0;top:1250px;width:1080px;display:flex;justify-content:center}}
#tp{{background:#f5d21b;padding:26px 48px 20px;transform:rotate(-1.5deg);text-align:center;box-shadow:0 10px 0 rgba(0,0,0,.35);max-width:1020px}}
#tk{{font:800 84px/1.1 AK;color:#141210;white-space:nowrap}} #te{{font:900 36px AR;letter-spacing:.05em;text-transform:uppercase;color:#141210;margin-top:8px}}
#sp{{position:absolute;left:0;top:1640px;width:1080px;text-align:center}} #sp span{{background:#141210;color:#f4efe2;font:800 28px AR;letter-spacing:.08em;padding:10px 22px;text-transform:uppercase}}
</style></head><body><div id=ph></div><img id=logo style="{'' if ser else 'left:323px;top:92px;width:434px;height:164px'}" src="data:image/png;base64,{logo}">
{f'<div id=sh><div class=r>SHORTS</div><div class=k>ಸೋಮಾರಿತನ ಸರಣಿ · <b>ಭಾಗ {n}</b></div><div class=e>LAZINESS SERIES · PART {n}</div></div><div id=pn>#{n}</div>' if ser else ''}<div id=t><div id=tp><div id=tk>{kn}</div><div id=te>{html.escape(sp['title_en'])}</div></div></div>
<div id=sp><span>Ustadh Hisham Al-Hikami</span></div></body></html>"""))
open(f"{S}/work/covers.json","w").write(json.dumps(pages))
