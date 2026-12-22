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

## 2. Plan the shots and visuals

Write `cues.json`:

```json
{
  "effects": 0.7,
  "greyscale": [[3.8, 29.2]],
  "shots": [{ "at": 0, "focus": 0.5 }, { "at": 11.4, "focus": 0.76, "scale": 0.6 }],
  "cues": [
    { "start": 3.8, "end": 11.38, "visual": "road" },
    { "start": 6.3, "end": 9.2, "visual": "danger-sign", "text": "Danger\nahead", "x": 0.16, "y": 0.56, "size": 0.92, "tall": { "x": 0.42, "y": 0.33, "size": 0.37 } },
    { "start": 30, "end": 34, "visual": "image", "src": "photo.jpg", "full": true }
  ]
}
```

- `shots`: one per camera cut in the footage, plus extra reframes on emphasis. `focus` is where the speaker's head is, as a share of the source width. `scale` is the footage height in a tall frame (default 0.56; 1 fills it, for stretches with no visual). `push` is the slow zoom over the shot (default 1.05; below 1 pulls out).
- `x`, `y`: centre of the visual, as a share of the frame. `size`: its height as a share of the frame height. `tall` overrides them for `--tall`, where visuals go above the head, inside y 0.15 to 0.45.
- `danger-sign`, `school-sign`, `crash-sign` and `road-closed` accept `text`. The others are `curve-sign`, `traffic-light`, `blind-eye`, `idea`, `hourglass` and `clock`, whose hand reaches twelve as the cue ends.
- `road` fills the background with a night drive (`speed` in m/s). A sign inside a road cue drives in from the horizon and passes the camera. `image` is the person's own picture, and fills the background with `"full": true`.
- `effects`: volume of the synthesised sound effects; 0 turns them off. There is no music; ask before adding any to a religious talk.
- `greyscale`: stretches where the footage is black and white but the speaker picked up a tint from an old graphic.
- Start on the word, or up to 0.2 s before. Never carry a visual across a camera cut: end it on the cut.
- One idea at a time, on the side the speaker is not pointing to.
- The cutout drops thin microphone arms, so in a shot with a side microphone keep visuals clear of the arm and do not use `road`.
- A new object: add a function to `scripts/visuals.mjs`.

## 3. Build, check, render

```bash
node <skill>/scripts/build.mjs --video talk.mp4 --cues cues.json --out wide
node <skill>/scripts/build.mjs --video talk.mp4 --cues cues.json --out tall --tall   # 9:16 for Reels and Shorts
cd tall
npx hyperframes check --json
npx hyperframes render --output out.mp4
```

The first build makes the cutout, at a few frames a second on a CPU (about 10 minutes for a 50 s clip), and fills the holes the model leaves where a microphone crosses the face. Copy `assets/cutout.webm` into the second project to reuse it. Look at a snapshot of every cue (`npx hyperframes snapshot --at 7.5,10.5`) before the full render, and test a stretch with `render --start 6 --end 9`. A visual that is missing or frozen means a script error: an exception in one `onUpdate` stops every later tween in the timeline.
