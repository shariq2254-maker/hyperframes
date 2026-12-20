# Sūrah Al-Kahf class — Shorts series (20 parts)

Twenty vertical shorts (1080×1920) cut from the class *Standing Firm in Faith: Sūrah Al-Kahf
Explained for Muslim Youth* by Abu Mussab Al Aqari, in the KSA Riyadh Unit style: speaker window,
KSA logo, SHORTS / AL-KAHF SERIES · PART N header, word-by-word caption chips, key-word cards,
stamps and Qur'an/hadith verse cards. Each part has its own colour palette.

Finished videos, covers and post captions: `../KSA Shorts/Al-Kahf Series/`.

| File | What it does |
|---|---|
| `parts.py` | The 20 parts: opening/closing phrase, hook title, cards and verse cards |
| `series.py` | The engine: writes one HyperFrames project per part |
| `palettes.py` | 20 colour schemes and the star-lattice backgrounds |
| `crop_speaker.py` | Cuts a part into a square clip that follows the speaker's face |
| `make.py` | `python3 make.py build [N…]` then `python3 make.py render [N…]` |
| `covers.py` | Covers (`part-NN/renders/cover-NN.jpg`) and `POST_CAPTIONS.md` |

Rebuilding needs the lecture at `src/lecture.mp4` (not in git, 477 MB) and its transcript
`transcript.json` (faster-whisper small, word timestamps).

The Arabic on the verse cards was typed by hand, not taken from the transcript: have it checked
against a mushaf / the hadith sources before posting.
