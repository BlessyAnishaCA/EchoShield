import librosa
import numpy as np

def analyze_audio(file_path):
    # Load the audio file
    y, sr = librosa.load(file_path, sr=None)

    # ---- Feature 1: Pitch variation ----
    # Real voices naturally wobble in pitch. AI voices are often too "flat" and steady.
    pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
    pitch_values = pitches[magnitudes > np.median(magnitudes)]
    pitch_std = np.std(pitch_values) if len(pitch_values) > 0 else 0

    # ---- Feature 2: Silence / pause ratio ----
    # Real speech has natural pauses and breathing gaps. AI speech often has unnaturally
    # even or missing pauses.
    intervals = librosa.effects.split(y, top_db=25)
    total_speech_duration = sum((end - start) for start, end in intervals) / sr
    total_duration = len(y) / sr
    silence_ratio = 1 - (total_speech_duration / total_duration) if total_duration > 0 else 0

    # ---- Feature 3: Spectral flatness ----
    # Measures how "noise-like" vs "tone-like" the sound is. Synthetic voices often
    # have unnaturally smooth/flat spectral characteristics.
    spectral_flatness = np.mean(librosa.feature.spectral_flatness(y=y))

    # ---- Scoring logic ----
    # Each of these thresholds is a starting guess based on typical voice behavior.
    # We'll likely tune these numbers once we test on real vs AI clips.
    risk_score = 0
    reasons = []

    if pitch_std < 15:
        risk_score += 35
        reasons.append("Unusually flat pitch variation")

    if silence_ratio < 0.05:
        risk_score += 30
        reasons.append("Missing natural breathing pauses")

    if spectral_flatness > 0.3:
        risk_score += 35
        reasons.append("Spectral irregularity detected")

    # Cap the score at 100
    risk_score = min(risk_score, 100)

    if risk_score >= 60:
        verdict = "Likely AI-Generated"
    elif risk_score >= 30:
        verdict = "Uncertain"
    else:
        verdict = "Likely Human"

    if not reasons:
        reasons.append("No strong synthetic-voice indicators detected")

    return {
        "risk_score": risk_score,
        "verdict": verdict,
        "reasons": reasons
    }