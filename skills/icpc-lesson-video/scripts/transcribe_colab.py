import whisper
import json
import torch

print("CUDA available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("Device name:", torch.cuda.get_device_name(0))

print("Loading whisper large-v3 model...")
model = whisper.load_model("large-v3", device="cuda" if torch.cuda.is_available() else "cpu")

audio_file = "/content/audio_16k.mp3"
print(f"Starting transcription of {audio_file}...")
result = model.transcribe(
    audio_file,
    language="ar",
    verbose=False,
    beam_size=5,
    temperature=0.0
)

segments = result.get("segments", [])
print(f"Transcription complete! Got {len(segments)} segments. Saving files...")

with open("/content/transcript.json", "w", encoding="utf-8") as f:
    json.dump(segments, f, ensure_ascii=False, indent=2)

with open("/content/transcript.txt", "w", encoding="utf-8") as f:
    for s in segments:
        t0 = s.get("start", 0.0)
        t1 = s.get("end", 0.0)
        h0, m0, s0 = int(t0 // 3600), int((t0 % 3600) // 60), int(t0 % 60)
        h1, m1, s1 = int(t1 // 3600), int((t1 % 3600) // 60), int(t1 % 60)
        time_str = f"{h0}:{m0:02d}:{s0:02d} -> {h1}:{m1:02d}:{s1:02d}" if h0 > 0 or h1 > 0 else f"{m0:02d}:{s0:02d} -> {m1:02d}:{s1:02d}"
        f.write(f"[{time_str}] {s.get('text', '').strip()}\n")

print("Saved /content/transcript.json and /content/transcript.txt successfully!")
