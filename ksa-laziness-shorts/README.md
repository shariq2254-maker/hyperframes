# How Laziness Is Stopping You (Part 2): Shorts

Five vertical shorts (1080×1920, 30 fps) cut from *How Laziness Is Stopping You! Part 2* by
Ustadh Hisham Al-Hikami (Beary speech, KSA Riyadh Unit). The layout puts the speaker's face in the
centre, with a yellow torn-paper title in Kannada and English, Kannada subtitle strips with a
yellow keyword, a small English line underneath, KSA Riyadh + KSA Youth branding, and a 6-second
closing card with the Instagram and app QR codes.

| Short | Source | Title (Kannada / English) |
|---|---|---|
| `short-01` | 3:16–3:35 | 20 ವರ್ಷಗಳ ಯೋಜನೆ ಇನ್ನೂ ಆರಂಭವಾಗಿಲ್ಲ! / 20 years of plans. Still not started. |
| `short-02` | 4:38–5:19 | ದೌರ್ಬಲ್ಯವೋ? ಸೋಮಾರಿತನವೋ? / Weakness or laziness? |
| `short-03` | 20:48–22:05 | ನಾವು ಕಳೆದುಕೊಳ್ಳುವ ಎರಡು ಅನುಗ್ರಹಗಳು / Two blessings we waste |
| `short-04` | 27:27–28:26 | ಸಮಯ ವ್ಯರ್ಥ ಸಾವಿಗಿಂತ ಕಠಿಣ / Wasting time is worse than death |
| `short-05` | 12:48–14:10 | ವಿಶ್ರಾಂತಿ ಇದೆ, ಮನಶ್ಶಾಂತಿ ಇಲ್ಲ / Rest, but no peace of mind |

Rendered files go to `renders/` (not in git). Post captions: `POST_CAPTIONS.md`.

## Rebuilding

`tools/build_short.py <spec.json> <out_dir> <source_video> <faces.json> <assets_dir>` writes one
project. Each `tools/specs/short-NN.json` holds the cut times, the titles and the subtitles
("|" splits Kannada lines, `**word**` gets the yellow highlight). `tools/faces.json` is the
per-second face and eye position (`tools/faces.py`, OpenCV YuNet); `tools/transcript-en.txt` is
the Whisper (medium) English translation the subtitles were written from. The source video
(873 MB) is not in git.

## Before posting

The speech is in Beary. Subtitles went Beary → English (machine translation) → Kannada
(hand-written from the English). Have a Kannada speaker proofread every subtitle and title, and
check the hadith (short 3) and the Ibn al-Qayyim quote (short 4) wording against the sources.
