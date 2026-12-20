# Choosing Righteous Friends — Islamic word-by-word edit

A HyperFrames edit of the "Choosing Righteous Friends Before The Day Of Judgment" Short
(Abu Mussab Al Aqari). On top of the original video:

- word-by-word captions in emerald and gold; key words pop with a Rub el Hizb star glint
- Qur'an cards for Az-Zukhruf 43:67 and Al-Furqān 25:27–29: each Arabic word lights up as it is recited, with the meaning below
- punch-in camera moves inside the footage box (they also crop out the screen recorder's "Stop recording" tooltip)
- a gold frame drawn around the footage, corner stars that turn on each verse, a gold sheen across the title and a progress bar

## Rebuild

The two video files are not committed. Recreate them from the original upload (`SOURCE.mp4`):

```bash
ffmpeg -i SOURCE.mp4 -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k assets/source.mp4
ffmpeg -i SOURCE.mp4 -vf "crop=630:632:44:204,scale=946:948:flags=lanczos" -an -c:v libx264 -crf 17 -pix_fmt yuv420p assets/footage.mp4
```

Edit the cue lists in `build_compositions.py` (caption groups, verse words, camera moves), then:

```bash
python3 build_compositions.py
npx hyperframes check --safe-zone shorts
npx hyperframes render -o renders/righteous-friends-islamic.mp4
```
