# Laziness Series (ಸೋಮಾರಿತನ ಸರಣಿ): 10 shorts

Ten vertical shorts (1080×1920, 30 fps) cut from *How Laziness Is Stopping You! Part 2* by
Ustadh Hisham Al-Hikami (Beary speech, KSA Riyadh Unit), in lecture order.

Each part has:
- the KSA Riyadh + KSA Youth logo and a SHORTS · ಸೋಮಾರಿತನ ಸರಣಿ · ಭಾಗ N / LAZINESS SERIES · PART N header
- a face-centred speaker crop that pushes in while he looks into the camera
- a yellow torn-paper title in Kannada and English
- Kannada subtitle strips with yellow keywords and an English line underneath
- the speaker name tag and the social-handles strip
- a 6-second closing card with the Instagram and app QR codes

| Part | Source | Length | Title (Kannada / English) |
|---|---|---|---|
| 1 | 3:16–3:35 | 0:19 | 20 ವರ್ಷಗಳ ಯೋಜನೆ ಇನ್ನೂ ಆರಂಭವಾಗಿಲ್ಲ! / 20 years of plans. Still not started. |
| 2 | 4:38–5:19 | 0:41 | ದೌರ್ಬಲ್ಯವೋ? ಸೋಮಾರಿತನವೋ? / Weakness or laziness? |
| 3 | 7:47–8:33 | 0:46 | ನಮಗೆ ಆರಾಮ ಬೇಕು, ಶ್ರಮ ಬೇಡ / We love comfort, we hate effort |
| 4 | 11:35–12:20 | 0:45 | ನಿಮ್ಮ ಫಾರ್ಮ್ ಕಳೆದುಕೊಳ್ಳಬೇಡಿ / Don't lose your form |
| 5 | 12:48–14:10 | 1:22 | ವಿಶ್ರಾಂತಿ ಇದೆ, ಮನಶ್ಶಾಂತಿ ಇಲ್ಲ / Rest, but no peace of mind |
| 6 | 14:43–16:11 | 1:28 | ದೊಡ್ಡ ಯೋಜನೆಗಳು… 50ರಲ್ಲೂ ಅದೇ ಸ್ಥಿತಿ / Big plans… still the same at 50 |
| 7 | 16:27–17:10 | 0:43 | ತಡರಾತ್ರಿ, ತಪ್ಪಿದ ಫಜ್ರ್ / Late nights, missed Fajr |
| 8 | 20:48–22:05 | 1:17 | ನಾವು ಕಳೆದುಕೊಳ್ಳುವ ಎರಡು ಅನುಗ್ರಹಗಳು / Two blessings we waste |
| 9 | 25:41–26:55 | 1:13 | ನಿಮಗೆ ಬುದ್ಧಿ ಕೊಡಲಾಗಿದೆ / You were given a mind |
| 10 | 27:27–28:26 | 0:59 | ಸಮಯ ವ್ಯರ್ಥ ಸಾವಿಗಿಂತ ಕಠಿಣ / Wasting time is worse than death |

Lengths are the speech only; each part adds the 6-second closing card.

Two versions of every part:
- `part-NN/` → `renders/With series/`: with the SHORTS · ಸೋಮಾರಿತನ ಸರಣಿ · ಭಾಗ N header
- `plain/part-NN/` → `renders/Without series/`: logo only, no series or part number

Covers for both versions are in `covers/`. The videos are not in git. Post captions are in
`POST_CAPTIONS.md`.

Framing: a 1100 px square crop of the 2560×1440 source, about 1:1 instead of the first
version's 1.2× zoom. The crop follows his face (smoothed per-second face position), with his
face at 40% across, which leaves room on the side he faces. It pushes in a gentle 4% during eye
contact.

## Rebuilding

```bash
FACE_POS=0.40 GAZE_THR=1.45 [SERIES=0] python3 tools/build_short.py tools/specs/part-NN.json part-NN <source_video> \
  tools/faces.json <assets_dir> tools/gaze.json
```

- `tools/specs/part-NN.json`: cut times, titles and subtitles ("|" splits Kannada lines;
  `**word**` gets the yellow highlight).
- `tools/faces.json` (`faces.py`): the face and eye position once per second, which sets the crop.
- `tools/gaze.json` (`gaze.py`): head pitch twice per second. At 1.45 or below he is looking into
  the camera, and the frame pushes in.
- `tools/covers.py` + `shoot_covers.js` make the covers from eye-contact frames.
- `tools/transcript-en.txt`: the Whisper (medium) English translation the subtitles were written
  from.

The source video (873 MB) and `<assets_dir>` (fonts, GSAP, logos) are not in git; the logos come
from `KSA Shorts/Logos` on the `claude/hopeful-fermi-cngbv8` branch.

## Before posting

The speech is in Beary. Subtitles went Beary → English (machine translation) → Kannada
(hand-written from the English). Have a Kannada speaker proofread every subtitle and title. Also
check these against their sources:
- the hadith in Part 8 (Bukhari: health and free time)
- the Ibn al-Qayyim quote in Part 10
- the readings in Part 4 ("tawfiq"), Part 7 ("Subh bang" read as the Fajr adhan; 8 and 12
  o'clock) and Part 9 (the comparison with animals)
