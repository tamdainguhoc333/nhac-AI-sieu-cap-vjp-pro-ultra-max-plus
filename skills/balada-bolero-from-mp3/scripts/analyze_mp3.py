"""Analyze 1 or more reference MP3/audio files for Balada-Bolero style synthesis."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter

import librosa
import numpy as np
import soundfile as sf

sys.stdout.reconfigure(encoding="utf-8")

PITCH_CLASSES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]

# Krumhansl-Schmuckler key profiles
MAJOR_PROFILE = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR_PROFILE = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def load_audio_safe(path: str, sr: int = 22050, duration: float = 120.0):
    """Load audio via librosa, falling back to ffmpeg -> temp wav if needed."""
    try:
        y, out_sr = librosa.load(path, sr=sr, mono=True, duration=duration)
        if len(y) > 0:
            return y, out_sr
    except Exception:
        pass

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_wav = tmp.name
    try:
        cmd = [
            "ffmpeg", "-y", "-i", path,
            "-t", str(int(duration)),
            "-ac", "1", "-ar", str(sr),
            tmp_wav,
        ]
        subprocess.run(cmd, capture_output=True, check=True)
        y, out_sr = sf.read(tmp_wav, dtype="float32")
        return y, out_sr
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)


def detect_key_and_mode(chroma_mean: np.ndarray):
    """Return (key_name, mode, confidence) via Krumhansl-Schmuckler correlation."""
    best_score = -1.0
    best_key = "D"
    best_mode = "Major"

    for shift in range(12):
        maj_rot = np.roll(MAJOR_PROFILE, shift)
        min_rot = np.roll(MINOR_PROFILE, shift)
        maj_corr = float(np.corrcoef(chroma_mean, maj_rot)[0, 1])
        min_corr = float(np.corrcoef(chroma_mean, min_rot)[0, 1])
        if maj_corr > best_score:
            best_score = maj_corr
            best_key = PITCH_CLASSES[shift]
            best_mode = "Major"
        if min_corr > best_score:
            best_score = min_corr
            best_key = PITCH_CLASSES[shift]
            best_mode = "Minor"

    return best_key, best_mode, round(best_score, 3)


def normalize_balada_bolero_bpm(raw_bpm: float) -> float:
    """Fold detected tempo into realistic Balada-Bolero range (66-96 BPM)."""
    bpm = float(raw_bpm) if raw_bpm > 0 else 78.0
    while bpm > 96.0:
        bpm /= 2.0
    while bpm < 66.0:
        bpm *= 2.0
    return round(bpm, 1)


def analyze_single_file(path: str) -> dict:
    """Extract tempo, key, mode, dynamics, and timbre warmth from one audio file."""
    y, sr = load_audio_safe(path)
    total_dur = float(librosa.get_duration(y=y, sr=sr))

    tempo_arr, _ = librosa.beat.beat_track(y=y, sr=sr)
    raw_bpm = float(np.atleast_1d(tempo_arr)[0])
    bpm = normalize_balada_bolero_bpm(raw_bpm)

    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    chroma_mean = np.mean(chroma, axis=1)
    key, mode, key_conf = detect_key_and_mode(chroma_mean)

    rms = librosa.feature.rms(y=y)[0]
    p10 = float(np.percentile(rms, 10)) + 1e-6
    p90 = float(np.percentile(rms, 90))
    dynamic_ratio = round(p90 / p10, 2)
    avg_rms = round(float(np.mean(rms)), 4)

    centroid = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)))
    timbre_character = "warm" if centroid < 1800 else ("balanced" if centroid < 2600 else "bright")
    arrangement_intensity = "dramatic" if dynamic_ratio >= 3.5 else "intimate"

    return {
        "file": os.path.basename(path),
        "path": os.path.abspath(path),
        "analyzed_duration_sec": round(total_dur, 1),
        "raw_bpm": round(raw_bpm, 1),
        "bpm": bpm,
        "key": key,
        "mode": mode,
        "key_confidence": key_conf,
        "avg_rms": avg_rms,
        "dynamic_ratio": dynamic_ratio,
        "spectral_centroid_hz": round(centroid, 1),
        "timbre_character": timbre_character,
        "arrangement_intensity": arrangement_intensity,
    }


def aggregate_profiles(items: list[dict]) -> dict:
    """Aggregate 1 or more file analyses into a single style consensus profile."""
    bpms = [x["bpm"] for x in items]
    median_bpm = round(float(np.median(bpms)), 1)

    key_mode_counts = Counter((x["key"], x["mode"]) for x in items)
    # Break ties by highest confidence
    best_km = max(
        key_mode_counts.keys(),
        key=lambda km: (
            key_mode_counts[km],
            max(x["key_confidence"] for x in items if (x["key"], x["mode"]) == km),
        ),
    )

    avg_dyn = round(float(np.mean([x["dynamic_ratio"] for x in items])), 2)
    avg_centroid = round(float(np.mean([x["spectral_centroid_hz"] for x in items])), 1)

    return {
        "source_count": len(items),
        "consensus": {
            "bpm": median_bpm,
            "key": best_km[0],
            "mode": best_km[1],
            "dynamic_ratio": avg_dyn,
            "arrangement_intensity": "dramatic" if avg_dyn >= 3.5 else "intimate",
            "spectral_centroid_hz": avg_centroid,
            "timbre_character": "warm" if avg_centroid < 1800 else ("balanced" if avg_centroid < 2600 else "bright"),
            "recommended_style": "Balada Romántica × Bolero-Filin",
        },
        "files": items,
    }


def main():
    parser = argparse.ArgumentParser(description="Analyze reference MP3 files for Balada-Bolero composition.")
    parser.add_argument("--inputs", nargs="+", required=True, help="One or more input audio files (.mp3, .wav, etc.)")
    parser.add_argument("--out", required=True, help="Output JSON profile path")
    args = parser.parse_args()

    valid_files = [p for p in args.inputs if os.path.exists(p)]
    if not valid_files:
        print("Error: None of the input files exist.", file=sys.stderr)
        sys.exit(1)

    results = []
    for p in valid_files:
        print(f"Analyzing: {p}")
        results.append(analyze_single_file(p))

    profile = aggregate_profiles(results)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)

    c = profile["consensus"]
    print(f"Consensus -> Key: {c['key']} {c['mode']} | BPM: {c['bpm']} | Intensity: {c['arrangement_intensity']} | Timbre: {c['timbre_character']}")
    print(f"Saved profile to: {args.out}")


if __name__ == "__main__":
    main()
