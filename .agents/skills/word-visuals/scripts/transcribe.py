"""Transcribe a talk with word times and an English translation, on this machine.

Usage: HF_HUB_DISABLE_XET=1 python transcribe.py talk.mp4 transcript.json [--language ml] [--model large-v3]
Needs: pip install faster-whisper, and ffmpeg on PATH.
"""

import argparse
import json
import subprocess

import numpy as np
from faster_whisper import WhisperModel

p = argparse.ArgumentParser()
p.add_argument("video")
p.add_argument("out")
p.add_argument("--language")
p.add_argument("--model", default="large-v3")
a = p.parse_args()

pcm = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", a.video, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
    check=True,
    capture_output=True,
).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
model = WhisperModel(a.model, device="cpu", compute_type="int8")


def run(task, words):
    segments, info = model.transcribe(
        audio,
        task=task,
        language=a.language,
        beam_size=1,
        word_timestamps=words,
        condition_on_previous_text=False,
    )
    rows = []
    for s in segments:
        row = {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
        if s.words:
            row["words"] = [[round(w.start, 2), w.word.strip()] for w in s.words]
        rows.append(row)
    return rows, info


original, info = run("transcribe", True)
english = original if info.language == "en" else run("translate", False)[0]
with open(a.out, "w", encoding="utf-8") as f:
    json.dump(
        {"language": info.language, "confidence": round(info.language_probability, 2), "original": original, "english": english},
        f,
        ensure_ascii=False,
        indent=1,
    )
for row in english:
    print(f"{row['start']:7.2f} - {row['end']:6.2f}  {row['text']}")
