"""Build, check and render the Al-Kahf series.

    python3 make.py build [N ...]    # crop footage, cut voice, write projects
    python3 make.py render [N ...]   # render each project to renders/part-NN.mp4
"""

import subprocess
import sys
from pathlib import Path

from palettes import PALETTES, ground
from parts import PARTS
from series import build, copy_shared, resolve

HERE = Path(__file__).resolve().parent
SRC = HERE / "src" / "lecture.mp4"
CLI = HERE.parent / "skills" / "hyperframes" / "scripts" / "plugin-cli.mjs"


def run(cmd, **kw):
    subprocess.run(cmd, check=True, **kw)


def project(p):
    return HERE / f"part-{p['n']:02d}"


def do_build(p):
    resolve(p)
    p["pal"] = PALETTES[(p["n"] - 1) % len(PALETTES)]
    out = project(p)
    copy_shared(out, out.name)
    a = out / "assets"
    ground(p["pal"], a / "img" / "ground.jpg")
    if not (a / "footage.mp4").exists():
        run(["python3", str(HERE / "crop_speaker.py"), str(SRC), str(p["t0"]), str(p["t1"]), str(a / "footage.mp4"),
             str(a / "img" / "foot-first.jpg"), str(a / "img" / "foot-last.jpg")])
    if not (a / "voice.m4a").exists():
        d = p["t1"] - p["t0"]
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{p['t0']:.3f}", "-t", f"{d:.3f}", "-i", str(SRC), "-vn",
             "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.08,afade=t=out:st={d - 0.25:.3f}:d=0.25",
             "-ar", "48000", "-c:a", "aac", "-b:a", "192k", str(a / "voice.m4a")])
    (out / ".gitignore").write_text(".hyperframes/\nrenders/\nassets/footage.mp4\nassets/voice.m4a\nassets/sfx.wav\n")
    dur = build(p, out)
    print(f"part {p['n']:02d} built: {dur:.1f}s · {p['pal']['name']} · {p['title']}", flush=True)


def do_render(p):
    out = project(p)
    (out / "renders").mkdir(exist_ok=True)
    run(["node", str(CLI), "render", "-o", f"renders/part-{p['n']:02d}.mp4"], cwd=out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    pick = {int(x) for x in sys.argv[2:]}
    for p in PARTS:
        if pick and p["n"] not in pick:
            continue
        {"build": do_build, "render": do_render}[cmd](p)
