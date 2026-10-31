import librosa
import numpy as np

def extract_features(file_path):
    y, sr = librosa.load(file_path, sr=16000)

    # Pitch variation in semitones (voiced frames only)
    f0 = librosa.yin(y, fmin=75, fmax=400, sr=sr)
    rms = librosa.feature.rms(y=y)[0]
    n = min(len(f0), len(rms))
    f0, rms = f0[:n], rms[:n]
    mask = (rms > 0.1 * rms.max()) & (f0 > 76) & (f0 < 395)
    fv = f0[mask]
    pitch_std = float(np.std(12 * np.log2(fv / np.median(fv)))) if len(fv) > 10 else 0.0

    # Silence ratio
    intervals = librosa.effects.split(y, top_db=25)
    speech = sum(e - s for s, e in intervals) / sr
    silence_ratio = float(1 - speech / (len(y) / sr))

    # Spectral flatness
    flat = float(np.mean(librosa.feature.spectral_flatness(y=y)))

    return {"pitch_std": round(pitch_std, 3),
            "silence_ratio": round(silence_ratio, 3),
            "spectral_flatness": round(flat, 4)}

def analyze_audio(file_path):
    f = extract_features(file_path)
    score, reasons = 0, []

    if f["pitch_std"] < 4.5:
        score += 40
        reasons.append("Unusually flat pitch variation")
    if f["silence_ratio"] < 0.30:
        score += 30
        reasons.append("Missing natural breathing pauses")
    if f["spectral_flatness"] < 0.030:
        score += 30
        reasons.append("Unnaturally smooth spectrum")

    if score >= 60:
        verdict = "Likely AI-Generated"
    elif score >= 30:
        verdict = "Uncertain"
    else:
        verdict = "Likely Human"
    if not reasons:
        reasons.append("No strong synthetic-voice indicators detected")

    return {"risk_score": score, "verdict": verdict,
            "reasons": reasons, "features": f}