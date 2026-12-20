"""Cut one part of the lecture into a square, speaker-centred clip.

The lecture is 1280x720 with the speaker drifting across a white wall. A
640x640 window follows his face (Haar detection every few frames, smoothed so
the frame glides rather than jitters) and is written at 640x640, 30 fps.

    python3 crop_speaker.py SRC START END OUT.mp4 [STILL_FIRST.jpg STILL_LAST.jpg]
"""

import subprocess
import sys

import cv2
import numpy as np

SRC, START, END, OUT = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
SW, SH, BOX, FPS = 1280, 720, 640, 30
STEP = 3  # detect every 3rd frame


def frames(w=SW, h=SH):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{START:.3f}", "-i", SRC, "-t", f"{END - START:.3f}",
           "-vf", f"fps={FPS},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()


casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
prof = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")

# pass 1: face centre x per frame
xs, ys = [], []
for i, f in enumerate(frames(640, 360)):
    if i % STEP:
        xs.append(None)
        ys.append(None)
        continue
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    found = casc.detectMultiScale(g, 1.1, 5, minSize=(40, 40))
    if len(found) == 0:
        found = prof.detectMultiScale(g, 1.1, 5, minSize=(40, 40))
    if len(found) == 0:
        found = prof.detectMultiScale(cv2.flip(g, 1), 1.1, 5, minSize=(40, 40))
        found = [(640 - x - w, y, w, h) for x, y, w, h in found]
    if len(found):
        x, y, w, h = max(found, key=lambda r: r[2] * r[3])
        xs.append((x + w / 2) * 2)
        ys.append((y + h / 2) * 2)
    else:
        xs.append(None)
        ys.append(None)

n = len(xs)
known = [i for i in range(n) if xs[i] is not None]
if not known:
    cx = np.full(n, SW / 2)
else:
    kx = np.array([xs[i] for i in known])
    cx = np.interp(np.arange(n), known, kx)
# smooth: rolling median (kills false hits) then a slow two-way exponential glide
win = FPS
med = np.array([np.median(cx[max(0, i - win): i + win + 1]) for i in range(n)])
a = 0.06
fw = med.copy()
for i in range(1, n):
    fw[i] = fw[i - 1] + a * (med[i] - fw[i - 1])
bw = fw.copy()
for i in range(n - 2, -1, -1):
    bw[i] = bw[i + 1] + a * (fw[i] - bw[i + 1])
left = np.clip(bw - BOX / 2, 0, SW - BOX).round().astype(int)
top = 0

enc = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{BOX}x{BOX}", "-r", str(FPS), "-i", "-",
     "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", "-movflags", "+faststart", OUT],
    stdin=subprocess.PIPE,
)
first = last = None
for i, f in enumerate(frames()):
    if i >= n:
        break
    c = np.ascontiguousarray(f[top: top + BOX, left[i]: left[i] + BOX])
    if first is None:
        first = c
    last = c
    enc.stdin.write(c.tobytes())
enc.stdin.close()
enc.wait()

if len(sys.argv) > 6:
    cv2.imwrite(sys.argv[5], first, [cv2.IMWRITE_JPEG_QUALITY, 92])
    cv2.imwrite(sys.argv[6], last, [cv2.IMWRITE_JPEG_QUALITY, 92])
print(f"{OUT}: {n} frames, face found in {len(known)}/{(n + STEP - 1) // STEP} checks, x {left.min()}..{left.max()}")
