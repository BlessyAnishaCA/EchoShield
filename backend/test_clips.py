import os
from analyzer import analyze_audio

folder = "sample_audio"

for name in sorted(os.listdir(folder)):
    if name.lower().endswith((".wav", ".mp3", ".m4a", ".flac")):
        result = analyze_audio(os.path.join(folder, name))
        print(f"\n{name}")
        print(f"  score:   {result['risk_score']}  ({result['verdict']})")
        print(f"  features: {result['features']}")