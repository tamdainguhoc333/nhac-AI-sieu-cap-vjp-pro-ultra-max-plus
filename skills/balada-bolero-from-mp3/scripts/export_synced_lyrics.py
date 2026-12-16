"""Export synced .srt, .lrc, and optional bilingual .srt lyrics from vocal audio."""

import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

import numpy as np
import soundfile as sf

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def extract_lyric_lines(text: str) -> list[str]:
    """Keep sung lyric lines; drop blank lines, [Section] headers, and (vocal cues)."""
    lines: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if re.match(r"^\[.*\]$", line):
            continue
        if re.match(r"^\(.*\)$", line):
            continue
        lines.append(line)
    return lines


def _normalize_text(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    ascii_ish = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    cleaned = re.sub(r"[^a-z0-9\s]", " ", ascii_ish.lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def get_audio_duration(audio_path: str) -> float:
    """Return audio duration in seconds via ffprobe, fallback 180.0."""
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        audio_path,
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
        val = float(proc.stdout.strip())
        if val > 0:
            return val
    except Exception:
        pass
    return 180.0


def _load_audio_16k_mono(audio_path: str) -> np.ndarray:
    """Decode audio to 16kHz mono float32 numpy array via ffmpeg, bypassing PyAV metadata_errors."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp_wav = tmp.name
    try:
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            audio_path,
            "-ac",
            "1",
            "-ar",
            "16000",
            "-f",
            "wav",
            tmp_wav,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            raise RuntimeError(f"ffmpeg 16kHz decode failed:\n{proc.stderr}")
        audio, _sr = sf.read(tmp_wav, dtype="float32")
        if audio.ndim > 1:
            audio = np.mean(audio, axis=1)
        return audio.astype(np.float32, copy=False)
    finally:
        if os.path.exists(tmp_wav):
            os.remove(tmp_wav)


def transcribe_with_faster_whisper(
    audio_path: str,
    lang: str,
    model_size: str,
    device_pref: str,
    initial_prompt: str,
) -> tuple[list[tuple[float, float, str]], list[tuple[float, float, str]], str]:
    """Return (timed_words, timed_segments, engine_label)."""
    from faster_whisper import WhisperModel

    audio_16k = _load_audio_16k_mono(audio_path)

    attempts = (
        [("cuda", "float16"), ("cpu", "int8")]
        if device_pref == "auto"
        else [("cuda", "float16")] if device_pref == "cuda" else [("cpu", "int8")]
    )

    last_err = None
    for dev, compute in attempts:
        try:
            model = WhisperModel(model_size, device=dev, compute_type=compute)
            segments_iter, _ = model.transcribe(
                audio_16k,
                language=lang,
                word_timestamps=True,
                vad_filter=True,
                initial_prompt=initial_prompt[:800] if initial_prompt else None,
            )
            words: list[tuple[float, float, str]] = []
            segments: list[tuple[float, float, str]] = []
            for seg in segments_iter:
                seg_text = (seg.text or "").strip()
                if seg_text:
                    segments.append((float(seg.start), float(seg.end), seg_text))
                if getattr(seg, "words", None):
                    for w in seg.words:
                        w_text = (w.word or "").strip()
                        if w_text:
                            words.append((float(w.start), float(w.end), w_text))
            return words, segments, f"faster-whisper:{model_size}:{dev}"
        except Exception as exc:
            last_err = exc
            print(f"Warning: faster-whisper ({dev}/{compute}) failed: {exc}", file=sys.stderr)

    raise RuntimeError(f"All faster-whisper attempts failed: {last_err}")


def _proportional_timings(count: int, start_t: float, end_t: float) -> list[tuple[float, float]]:
    if count <= 0:
        return []
    span = max(end_t - start_t, count * 1.5)
    step = span / count
    out = []
    for i in range(count):
        s = start_t + i * step
        e = min(end_t, s + max(step - 0.12, 0.8))
        out.append((round(s, 3), round(max(e, s + 0.5), 3)))
    return out


def align_lines_to_words(
    lines: list[str],
    timed_words: list[tuple[float, float, str]],
    duration: float,
) -> tuple[list[tuple[float, float, str]], int]:
    """Monotonically align lyric lines to Whisper timed words and interpolate gaps."""
    n = len(lines)
    if n == 0:
        return [], 0
    if not timed_words:
        timings = _proportional_timings(n, 5.0, max(10.0, duration - 5.0))
        return [(s, e, lines[i]) for i, (s, e) in enumerate(timings)], 0

    norm_words = [_normalize_text(w[2]) for w in timed_words]
    matched_spans: list[tuple[float, float] | None] = [None] * n
    cursor = 0
    matched_count = 0

    for i, line in enumerate(lines):
        target_norm = _normalize_text(line)
        target_tokens = target_norm.split()
        if not target_tokens or cursor >= len(timed_words):
            continue

        t_len = len(target_tokens)
        remaining_lines = max(1, n - i)
        max_lookahead = min(len(timed_words), cursor + max(35, (len(timed_words) - cursor) // remaining_lines * 3 + 20))

        best_score = 0.0
        best_span = None
        min_w = max(1, t_len - 2)
        max_w = min(t_len + 4, max_lookahead - cursor)

        for start_idx in range(cursor, max_lookahead):
            for w_len in range(min_w, max_w + 1):
                end_idx = start_idx + w_len
                if end_idx > max_lookahead:
                    break
                cand = " ".join(x for x in norm_words[start_idx:end_idx] if x)
                if not cand:
                    continue
                score = difflib.SequenceMatcher(None, target_norm, cand).ratio()
                if score > best_score:
                    best_score = score
                    best_span = (start_idx, end_idx)

        if best_span is not None and best_score >= 0.42:
            s_idx, e_idx = best_span
            s_t = timed_words[s_idx][0]
            e_t = max(s_t + 0.8, timed_words[e_idx - 1][1])
            matched_spans[i] = (s_t, e_t)
            cursor = e_idx
            matched_count += 1

    if matched_count == 0:
        timings = _proportional_timings(n, 5.0, max(10.0, duration - 5.0))
        return [(s, e, lines[i]) for i, (s, e) in enumerate(timings)], 0

    # Interpolate unmatched lines between matched anchors
    resolved: list[tuple[float, float]] = [(0.0, 0.0)] * n
    idx = 0
    while idx < n:
        if matched_spans[idx] is not None:
            resolved[idx] = matched_spans[idx]  # type: ignore[assignment]
            idx += 1
            continue

        gap_start = idx
        while idx < n and matched_spans[idx] is None:
            idx += 1
        gap_end = idx
        gap_count = gap_end - gap_start

        prev_end = resolved[gap_start - 1][1] + 0.15 if gap_start > 0 else 4.0
        next_start = matched_spans[gap_end][0] - 0.15 if gap_end < n else max(prev_end + gap_count * 2.0, duration - 4.0)
        if next_start <= prev_end + 0.5:
            next_start = min(duration, prev_end + gap_count * 1.8)

        interp = _proportional_timings(gap_count, prev_end, next_start)
        for offset, span in enumerate(interp):
            resolved[gap_start + offset] = span

    # Enforce monotonic non-overlapping bounds within [0, duration]
    final_entries: list[tuple[float, float, str]] = []
    prev_e = 0.0
    for i, (s, e) in enumerate(resolved):
        s_clamped = max(prev_e + 0.05 if i > 0 else 0.0, min(s, duration - 0.6))
        e_clamped = max(s_clamped + 0.5, min(e, duration))
        final_entries.append((round(s_clamped, 3), round(e_clamped, 3), lines[i]))
        prev_e = e_clamped

    return final_entries, matched_count


def _format_srt_time(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    hours, rem = divmod(ms_total, 3600000)
    minutes, rem = divmod(rem, 60000)
    seconds, millis = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def _format_lrc_time(sec: float) -> str:
    cs_total = max(0, int(round(sec * 100)))
    minutes, rem = divmod(cs_total, 6000)
    seconds, centis = divmod(rem, 100)
    return f"[{minutes:02d}:{seconds:02d}.{centis:02d}]"


def write_srt(entries: list[tuple[float, float, str]], path: str) -> None:
    blocks = []
    for idx, (s, e, text) in enumerate(entries, start=1):
        blocks.append(f"{idx}\n{_format_srt_time(s)} --> {_format_srt_time(e)}\n{text}\n")
    Path(path).write_text("\n".join(blocks), encoding="utf-8")


def write_lrc(entries: list[tuple[float, float, str]], path: str) -> None:
    lines = [f"{_format_lrc_time(s)}{text}" for s, _e, text in entries]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Export synced .srt and .lrc lyrics from vocal audio.")
    parser.add_argument("--audio", required=True, help="Path to generated vocal MP3/WAV audio")
    parser.add_argument("--lyrics-file", default=None, help="Optional structured lyrics .txt file")
    parser.add_argument("--translation-file", default=None, help="Optional translated lyrics .txt file (1 line per sung line)")
    parser.add_argument("--out-dir", default=None, help="Output directory (defaults to audio directory)")
    parser.add_argument("--name", default=None, help="Base output name (defaults to audio stem without _vocal)")
    parser.add_argument("--lang", default="es", help="Vocal language code (default: es)")
    parser.add_argument("--whisper-model", default="small", help="faster-whisper model size (default: small)")
    parser.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"], help="Inference device")
    args = parser.parse_args()

    audio_path = os.path.abspath(args.audio)
    if not os.path.exists(audio_path):
        print(f"Error: Audio file not found: {audio_path}", file=sys.stderr)
        sys.exit(1)

    out_dir = os.path.abspath(args.out_dir) if args.out_dir else os.path.dirname(audio_path)
    os.makedirs(out_dir, exist_ok=True)

    stem = Path(audio_path).stem
    base_name = args.name if args.name else (stem[:-6] if stem.endswith("_vocal") else stem)
    duration = get_audio_duration(audio_path)

    lyric_lines: list[str] = []
    if args.lyrics_file and os.path.exists(args.lyrics_file):
        lyric_lines = extract_lyric_lines(Path(args.lyrics_file).read_text(encoding="utf-8"))

    engine = "proportional-fallback"
    matched_count = 0
    entries: list[tuple[float, float, str]] = []

    try:
        words, segments, engine = transcribe_with_faster_whisper(
            audio_path=audio_path,
            lang=args.lang,
            model_size=args.whisper_model,
            device_pref=args.device,
            initial_prompt=" ".join(lyric_lines),
        )
        if lyric_lines:
            entries, matched_count = align_lines_to_words(lyric_lines, words, duration)
        elif segments:
            entries = [(round(s, 3), round(e, 3), txt) for s, e, txt in segments]
            matched_count = len(entries)
    except Exception as exc:
        print(f"Warning: Whisper alignment failed ({exc}); using proportional timing fallback.", file=sys.stderr)
        if lyric_lines:
            timings = _proportional_timings(len(lyric_lines), 5.0, max(10.0, duration - 5.0))
            entries = [(s, e, lyric_lines[i]) for i, (s, e) in enumerate(timings)]

    if not entries:
        print("Warning: No lyric lines or transcribed segments to export.", file=sys.stderr)
        sys.exit(0)

    srt_path = os.path.join(out_dir, f"{base_name}.srt")
    lrc_path = os.path.join(out_dir, f"{base_name}.lrc")
    write_srt(entries, srt_path)
    write_lrc(entries, lrc_path)

    bilingual_path = None
    if args.translation_file and os.path.exists(args.translation_file):
        trans_lines = extract_lyric_lines(Path(args.translation_file).read_text(encoding="utf-8"))
        if len(trans_lines) == len(entries):
            bilingual_entries = [
                (s, e, f"{orig}\n{trans_lines[i]}") for i, (s, e, orig) in enumerate(entries)
            ]
            bilingual_path = os.path.join(out_dir, f"{base_name}_bilingual.srt")
            write_srt(bilingual_entries, bilingual_path)
        else:
            print(
                f"Warning: Translation line count ({len(trans_lines)}) != lyric line count ({len(entries)}); "
                "skipping bilingual SRT.",
                file=sys.stderr,
            )

    summary = {
        "engine": engine,
        "duration_sec": round(duration, 2),
        "total_lines": len(entries),
        "matched_lines": matched_count,
        "srt_path": srt_path,
        "lrc_path": lrc_path,
        "bilingual_srt_path": bilingual_path,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
