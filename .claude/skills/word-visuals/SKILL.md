---
name: word-visuals
description: Take a talk or lecture video of one speaker and show animated pictures BEHIND them that match what they are saying (road signs, traffic light, road closed barrier, night road, hourglass, clock, or the person's own images), timed to the words. Use when someone sends a talking-head, sermon or lecture clip and asks for background images, signs or animation that follow the speech.
metadata:
  internal: true
---

# Word visuals

The speaker says "danger ahead" and a danger sign springs up behind their shoulder. Three layers: the footage, the visuals, then a cutout of the speaker on top.

Run everything in a working folder outside the repo.

## 1. Find out what is said

```bash
pip install faster-whisper
HF_HUB_DISABLE_XET=1 python <skill>/scripts/transcribe.py talk.mp4 transcript.json   # add --language ml, ur, ar ... when known
```

It prints an English translation with times; `transcript.json` also has word times in the original language. Machine translation of a talk is approximate: show the person the lines you built on, and never put translated words on screen as a quote without their approval.

Look at the footage as well, at one frame per second. Note where the free space beside the speaker is, where the shot cuts, and any graphics already burned in.

## 2. Choose the visuals

Write `cues.json`, one entry per idea:

```json
[
  { "start": 6.3, "end": 9.2, "visual": "danger-sign", "text": "Danger\nahead", "x": 0.17, "y": 0.62, "size": 0.95 },
  { "start": 19.1, "end": 25.4, "visual": "road" },
  { "start": 30, "end": 34, "visual": "image", "src": "photo.jpg", "full": true }
]
```

- `x`, `y`: centre of the visual, as a share of the frame. `size`: its height as a share of the frame height.
- `danger-sign`, `school-sign`, `crash-sign` and `road-closed` accept `text`. The others are `curve-sign`, `traffic-light`, `blind-eye`, `idea`, `hourglass` and `clock`.
- `road` fills the whole background. `image` is the person's own picture, and fills it with `"full": true`.
- Start on the word, or up to 0.2 s before. Never carry a visual across a camera cut: end it on the cut.
- One idea at a time, on the side the speaker is not pointing to. Leave quiet stretches.
- The cutout drops thin microphone arms, so in a shot with a side microphone keep visuals clear of the arm and do not use a full background.
- Footage that already has graphics burned in: place yours to cover them, or skip that stretch. An arm that passed over an old graphic keeps its tint.
- A new object: add a function to `scripts/visuals.mjs`.

## 3. Build, check, render

```bash
node <skill>/scripts/build.mjs --video talk.mp4 --cues cues.json --out project
cd project
npx hyperframes check --json
npx hyperframes snapshot --at 7.5,10.5,21
npx hyperframes render --output out.mp4
```

The first build makes the cutout, at a few frames a second on a CPU (about 10 minutes for a 50 s clip), and fills the holes the model leaves where a microphone crosses the face. Later builds reuse `project/assets/cutout.webm`, so changing cues is quick. Look at a snapshot of every cue before rendering.
