import sys, json
from faster_whisper import WhisperModel
audio, model_name, task, out = sys.argv[1:5]
m = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=4)
import wave, numpy as np
w=wave.open(audio); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
segs, info = m.transcribe(a, task=task, language="ml", beam_size=1, vad_filter=True)
print("lang", info.language, info.language_probability, flush=True)
res=[]
with open(out,"w") as f:
    for s in segs:
        line=f"[{s.start:7.1f}-{s.end:7.1f}] {s.text.strip()}"
        f.write(line+"\n"); f.flush()
