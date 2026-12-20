# Choosing Righteous Friends — paper-collage edit

A HyperFrames edit of the "Choosing Righteous Friends Before The Day Of Judgment" Short
(Abu Mussab Al Aqari), in the paper-collage style of the sample the person supplied:

- an aged map-paper ground with a torn navy strip carrying the social handles
- the speaker in a taped, torn-edge photo at bottom-left, with the KSA logo and a name tag
- animated paper scenes that follow the talk: pinned cards on red string, red stamps
  (ENEMY, REGRET, WOE TO ME!), marker circles and arrows, a heart, a handprint, a path on the map
- Qur'an cards (Az-Zukhruf 43:67, Al-Furqān 25:27–29) with a yellow highlighter sweeping under
  each Arabic word as it is recited
- big word-by-word paper-chip captions, key words in yellow
- paper swish, stamp and marker sounds generated in `assets/sfx.wav`

## Rebuild

Not committed (recreate from the original upload, `SOURCE.mp4`):

```bash
ffmpeg -i SOURCE.mp4 -vn -c:a aac -b:a 192k assets/voice.m4a
ffmpeg -i SOURCE.mp4 -vf "crop=630:632:44:204,scale=946:948:flags=lanczos" -an -c:v libx264 -crf 17 -pix_fmt yuv420p assets/footage.mp4
ffmpeg -i assets/footage.mp4 -c:v libx264 -crf 18 -g 30 -pix_fmt yuv420p -an -vf scale=600:600 assets/footage-sm.mp4
```

## Themes

The same edit is built in three looks. Each non-paper theme is its own project next to this one:

| Theme | Command | Project | Motion |
| --- | --- | --- | --- |
| Paper Collage | `python3 build_collage.py paper` | `righteous-friends-short/` | paper slaps, drops, stamps |
| Royal Navy & Gold (logo colours) | `python3 build_collage.py navy` | `../righteous-friends-navy/` | 3D card flips, flip-up caption chips |
| Emerald Mihrab | `python3 build_collage.py emerald` | `../righteous-friends-emerald/` | soft rise with blur, glowing captions, arch frames |

Then edit the cues in `build_collage.py` (scenes, verse words, caption groups, camera) and run:

```bash
python3 make_assets.py     # paper texture + logo, only once
python3 build_collage.py
npx hyperframes check --safe-zone shorts
npx hyperframes render -o renders/righteous-friends-collage.mp4
```

`build_v1_overlay.py` is the first version (gold overlays on the original template). It
writes into the same `compositions/` folder, so run it only to go back to that version.
