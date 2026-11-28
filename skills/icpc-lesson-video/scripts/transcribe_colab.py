# Runs ON the Colab VM (sent with `colab exec -f`). Transcribes /content/audio16k.mp3 with
# Whisper large-v3 and writes /content/transcript.txt in the same format as the local Step 4b:
#   "   start      end text"   (seconds, one line per segment)
# Uses openai-whisper on Colab's own torch: faster-whisper fails there (PyAV and libcublas.so.12 errors).
import subprocess, sys

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "openai-whisper"], check=True)

import torch, whisper

gpu = torch.cuda.is_available()
print("device:", torch.cuda.get_device_name(0) if gpu else "CPU (slow)")
model = whisper.load_model("large-v3", device="cuda" if gpu else "cpu")
result = model.transcribe("/content/audio16k.mp3", fp16=gpu, temperature=0.0, condition_on_previous_text=False)

segs = result["segments"]
with open("/content/transcript.txt", "w", encoding="utf-8") as f:
    for s in segs:
        f.write(f"{s['start']:8.1f} {s['end']:8.1f} {s['text'].strip()}\n")
print(f"language {result['language']}, {len(segs)} lines, TRANSCRIPT_DONE")
