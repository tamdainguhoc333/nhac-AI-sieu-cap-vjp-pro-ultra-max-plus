"""Generate Balada Romantica x Bolero-Filin vocal tracks via local ACE-Step 1.5."""

import argparse
import base64
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


DEFAULT_ACESTEP_DIR = os.environ.get("ACESTEP_DIR", r"D:\ACE Step")
DEFAULT_NEGATIVE_PROMPT = (
    "reggaeton, trap, EDM, fast salsa, heavy rock drums, distorted guitar, "
    "auto-tune, harsh synth, hip-hop, rap, metallic vocal, robotic voice, "
    "buzzing, clipping, distortion, harsh sibilance, digital artifacts, "
    "vocoder, lo-fi static, grainy audio"
)

DEFAULT_CLEAN_VOCAL_FILTER = (
    "highpass=f=32,lowpass=f=15800,"
    "equalizer=f=7200:t=q:w=1.8:g=-2.5,"
    "equalizer=f=10500:t=q:w=1.5:g=-1.8,"
    "alimiter=limit=0.92:attack=5:release=50"
)

VOCAL_ARCHETYPES = {
    "solis": (
        "expressive warm male baritone vocal, velvety legato, "
        "classic Javier Solis phrasing, tender vibrato"
    ),
    "jose": (
        "expressive dramatic male tenor-baritone vocal, intimate pianissimo verses "
        "building to soaring emotional forte chorus, Jose Jose phrasing, passionate vibrato"
    ),
    "luismiguel": (
        "polished dynamic male tenor vocal, romantic Latin ballad phrasing, "
        "Luis Miguel style, rich progressive vibrato"
    ),
    "bohemio": (
        "raspy intimate late-night male vocal, smoky bolero bohemio phrasing, "
        "raw emotional guitar-and-voice intimacy"
    ),
    "female_warm": (
        "warm deep female contralto vocal, soulful velvety Bolero-Filin phrasing, "
        "Omara Portuondo and Rocio Durcal warmth, rich low register"
    ),
    "female_dramatic": (
        "expressive soaring female mezzo-soprano vocal, dramatic Spanish ballad dynamics "
        "from tender whisper to passionate forte chorus, Rocio Jurado intensity"
    ),
    "female_intimate": (
        "intimate airy contemporary female vocal, delicate breathy phrasing, "
        "organic emotional delivery, Natalia Lafourcade and Mon Laferte style"
    ),
    "modern": (
        "intimate airy contemporary female vocal, delicate breathy phrasing, "
        "organic emotional delivery, Natalia Lafourcade and Mon Laferte style"
    ),
    "duet_mf": (
        "romantic male and female vocal duet, alternating tender solo verses and lush "
        "harmonized chorus in parallel thirds and sixths, classic Latin ballad duet"
    ),
    "trio_male": (
        "classic Trio Bolero male vocal harmony, lead tenor with two warm backing voices "
        "in parallel thirds and sixths, Los Panchos romantic phrasing"
    ),
}

DISTINCT_VOCAL_PRESETS = [k for k in VOCAL_ARCHETYPES if k != "modern"]

STRUCTURE_PRESETS = {
    "classic_break": (
        "short 5-second acoustic guitar intro, vocal part one, "
        "clear 15-second instrumental requinto and piano interlude break with no vocals in the middle, "
        "vocal part two with emotional climax, gentle 8-second instrumental outro fade with no vocals"
    ),
    "standard": "",
}


def _parse_duration_value(raw: object) -> float:
    """Parse duration from 'auto', numeric seconds, or 'MM:SS' into float seconds (-1.0 for auto)."""
    if raw is None:
        return -1.0
    if isinstance(raw, (int, float)):
        val = float(raw)
        if val <= 0:
            return -1.0
        if val > 480.0:
            raise ValueError(f"Duration {val}s exceeds 480s maximum.")
        return val

    text = str(raw).strip().lower()
    if not text or text == "auto":
        return -1.0
    if ":" in text:
        parts = text.split(":")
        if len(parts) != 2:
            raise ValueError(f"Invalid MM:SS duration format: '{raw}'")
        mins = int(parts[0])
        secs = float(parts[1])
        val = mins * 60.0 + secs
    else:
        val = float(text)

    if val <= 0:
        return -1.0
    if val > 480.0:
        raise ValueError(f"Duration {val}s exceeds 480s maximum.")
    return val


def _pick_duration_from_range(range_spec: str, seed: int, idx: int) -> float:
    """Pick a deterministic non-round duration in seconds from a 'MIN-MAX' spec."""
    parts = [p.strip() for p in range_spec.split("-", 1)]
    if len(parts) != 2 or not parts[0] or not parts[1]:
        raise ValueError(f"Invalid --duration-range '{range_spec}'. Expected 'MIN-MAX', e.g. '155-235'.")
    min_s = int(round(_parse_duration_value(parts[0])))
    max_s = int(round(_parse_duration_value(parts[1])))
    if min_s <= 0 or max_s < min_s:
        raise ValueError(f"Invalid --duration-range bounds '{range_spec}'.")

    rng = random.Random(seed * 7919 + idx)
    chosen = rng.randint(min_s, max_s)
    if chosen % 30 == 0:
        if chosen + 3 <= max_s:
            chosen += 3
        elif chosen - 3 >= min_s:
            chosen -= 3
    return float(chosen)


def _print_vocal_presets() -> None:
    print("Available vocal presets (--vocal-style / --rotate-vocals):")
    for key, desc in VOCAL_ARCHETYPES.items():
        alias_note = " (alias -> female_intimate)" if key == "modern" else ""
        print(f"  - {key}{alias_note}: {desc}")


def _extract_acestep_dir(argv: list[str]) -> str:
    for idx, arg in enumerate(argv):
        if arg == "--acestep-dir" and idx + 1 < len(argv):
            return argv[idx + 1]
        if arg.startswith("--acestep-dir="):
            return arg.split("=", 1)[1]
    return DEFAULT_ACESTEP_DIR


def _ensure_acestep_runtime(acestep_dir: str) -> None:
    """Re-exec under D:\\ACE Step\\python_embeded\\python.exe if torch+CUDA/acestep is missing."""
    if os.path.isdir(acestep_dir) and acestep_dir not in sys.path:
        sys.path.insert(0, acestep_dir)

    needs_reexec = False
    try:
        import torch  # noqa: F401
        import acestep  # noqa: F401

        if not torch.cuda.is_available():
            needs_reexec = True
    except ImportError:
        needs_reexec = True

    if not needs_reexec:
        return

    embedded_py = os.path.join(acestep_dir, "python_embeded", "python.exe")
    if not os.path.exists(embedded_py):
        print(
            f"Error: ACE-Step embedded Python not found at '{embedded_py}' "
            "and current Python lacks torch+CUDA/acestep.",
            file=sys.stderr,
        )
        sys.exit(1)

    if os.path.normcase(os.path.abspath(sys.executable)) == os.path.normcase(
        os.path.abspath(embedded_py)
    ):
        print("Error: Embedded Python still cannot import torch+CUDA/acestep.", file=sys.stderr)
        sys.exit(1)

    print(f"Bootstrapping to ACE-Step runtime: {embedded_py}")
    proc = subprocess.run([embedded_py, os.path.abspath(__file__), *sys.argv[1:]])
    sys.exit(proc.returncode)


def _normalize_vocal_bpm(bpm: float) -> int:
    """Fold detected BPM into the natural Bolero-Filin vocal range (72-88 BPM)."""
    if 66.0 <= bpm <= 98.0:
        return int(round(bpm))
    if bpm > 98.0:
        folded = bpm / 1.5
        while folded > 92.0:
            folded /= 1.25
        return max(72, min(88, int(round(folded))))
    doubled = bpm * 2.0 if bpm * 2.0 <= 94.0 else bpm
    return max(72, min(86, int(round(doubled))))


def _resolve_dit_model(acestep_dir: str, quality: str, dit_model_override: str | None) -> str:
    """Resolve DiT model folder name, falling back to turbo if SFT is unavailable."""
    if dit_model_override:
        candidate = dit_model_override.strip()
        return candidate
    if quality == "studio":
        sft_dir = os.path.join(acestep_dir, "checkpoints", "acestep-v15-sft")
        if os.path.isdir(sft_dir):
            return "acestep-v15-sft"
        print(
            f"Warning: '{sft_dir}' not found. Falling back to 'acestep-v15-turbo'.",
            file=sys.stderr,
        )
    return "acestep-v15-turbo"


def build_style_caption(
    bpm: int,
    key: str,
    mode: str,
    intensity: str,
    timbre: str,
    vocal_style: str,
    custom_caption: str | None = None,
    structure_preset: str = "classic_break",
) -> str:
    """Build a Balada Romantica x Bolero-Filin Style Prompt from profile & archetype."""
    if custom_caption and custom_caption.strip():
        return custom_caption.strip()

    vocal_desc = VOCAL_ARCHETYPES[vocal_style]
    intensity_desc = (
        "dramatic orchestral swell in chorus, emotional crescendo"
        if intensity == "dramatic"
        else "intimate acoustic warmth, tender dynamic arc"
    )
    timbre_desc = {
        "warm": "warm vintage analog mix, nylon resonance",
        "balanced": "rich balanced studio acoustics",
        "bright": "crisp acoustic clarity, shimmering strings",
    }.get(timbre, "rich balanced studio acoustics")

    parts = [
        f"Romantic Latin Ballad, Classic Bolero-Filin, {bpm} BPM, 4/4, {key} {mode}",
        "nylon acoustic guitar arpeggio, requinto guitar fills, warm grand piano",
        "upright bass, soft bongo martillo, subtle maracas, lush orchestral strings",
        vocal_desc,
        "clean warm studio condenser microphone vocal, organic human breath, smooth de-essed treble, crystal-clear natural voice",
        intensity_desc,
        timbre_desc,
    ]
    structure_desc = STRUCTURE_PRESETS.get(structure_preset, "")
    if structure_desc:
        parts.append(structure_desc)
    return ", ".join(parts)


def _load_profile(profile_path: str | None) -> dict:
    if not profile_path:
        return {}
    with open(profile_path, "r", encoding="utf-8") as f:
        return json.load(f)


def _load_lyrics(lyrics_file: str | None, lyrics_inline: str | None) -> str:
    if lyrics_file:
        with open(lyrics_file, "r", encoding="utf-8") as f:
            text = f.read().strip()
        if not text:
            raise ValueError(f"Lyrics file is empty: {lyrics_file}")
        return text
    if lyrics_inline and lyrics_inline.strip():
        return lyrics_inline.strip()
    raise ValueError("Either lyrics_file or lyrics must be provided.")


def _parse_rotate_vocals(rotate_spec: str | None, default_style: str) -> list[str]:
    if not rotate_spec:
        return [default_style]
    if rotate_spec.strip().lower() == "all":
        return list(DISTINCT_VOCAL_PRESETS)
    styles = [s.strip() for s in rotate_spec.split(",") if s.strip()]
    invalid = [s for s in styles if s not in VOCAL_ARCHETYPES]
    if invalid:
        raise ValueError(
            f"Unknown vocal preset(s) in --rotate-vocals: {invalid}. "
            f"Valid options: {list(VOCAL_ARCHETYPES.keys())}"
        )
    return styles or [default_style]


def _resolve_job_duration(
    item_duration: object,
    item_range: str | None,
    arg_duration: str,
    arg_range: str | None,
    seed: int,
    idx: int,
) -> tuple[float, str]:
    """Resolve duration (seconds, or -1.0 for auto) and duration_mode ('fixed'|'range'|'auto')."""
    if item_duration is not None:
        val = _parse_duration_value(item_duration)
        return val, ("auto" if val <= 0 else "fixed")
    if item_range:
        return _pick_duration_from_range(item_range, seed, idx), "range"
    if arg_range:
        return _pick_duration_from_range(arg_range, seed, idx), "range"
    val = _parse_duration_value(arg_duration)
    return val, ("auto" if val <= 0 else "fixed")


def _build_jobs(args: argparse.Namespace, consensus: dict) -> list[dict]:
    """Validate inputs and construct the list of track generation jobs before loading models."""
    raw_consensus_bpm = float(consensus.get("bpm", 78))
    if args.bpm is not None:
        default_bpm = args.bpm
    elif args.keep_raw_bpm:
        default_bpm = int(round(raw_consensus_bpm))
    else:
        default_bpm = _normalize_vocal_bpm(raw_consensus_bpm)
    default_key = args.key if args.key else consensus.get("key", "D")
    default_mode = args.mode if args.mode else consensus.get("mode", "Minor")
    default_intensity = consensus.get("arrangement_intensity", "intimate")
    default_timbre = consensus.get("timbre_character", "balanced")

    jobs: list[dict] = []

    if args.batch_manifest:
        with open(args.batch_manifest, "r", encoding="utf-8") as f:
            raw_manifest = json.load(f)
        entries = raw_manifest.get("tracks", []) if isinstance(raw_manifest, dict) else raw_manifest
        if not isinstance(entries, list) or not entries:
            raise ValueError("--batch-manifest must be a non-empty list or contain a non-empty 'tracks' list.")

        for idx, item in enumerate(entries):
            if not isinstance(item, dict):
                raise ValueError(f"Manifest entry #{idx + 1} must be an object.")
            name = item.get("name")
            if not name:
                raise ValueError(f"Manifest entry #{idx + 1} is missing required 'name'.")
            out_dir = item.get("out_dir") or args.out_dir
            if not out_dir:
                raise ValueError(f"Manifest entry '{name}' has no 'out_dir' and --out-dir was not set.")

            vocal_style = item.get("vocal_style") or args.vocal_style
            if vocal_style not in VOCAL_ARCHETYPES:
                raise ValueError(f"Manifest entry '{name}' has invalid vocal_style '{vocal_style}'.")

            lyrics = _load_lyrics(item.get("lyrics_file"), item.get("lyrics"))
            bpm = int(round(float(item["bpm"]))) if item.get("bpm") is not None else default_bpm
            key = item.get("key") or default_key
            mode = item.get("mode") or default_mode
            ref_audio = item.get("ref_audio") or args.ref_audio
            ref_audio_path = os.path.abspath(ref_audio) if ref_audio and os.path.exists(ref_audio) else None
            seed = int(item.get("seed") if item.get("seed") is not None else (args.seed + idx))
            duration_val, duration_mode = _resolve_job_duration(
                item_duration=item.get("duration"),
                item_range=item.get("duration_range"),
                arg_duration=args.duration,
                arg_range=args.duration_range,
                seed=seed,
                idx=idx,
            )
            structure_preset = item.get("structure_preset") or args.structure_preset
            if structure_preset not in STRUCTURE_PRESETS:
                raise ValueError(f"Manifest entry '{name}' has invalid structure_preset '{structure_preset}'.")

            jobs.append(
                {
                    "name": name,
                    "out_dir": os.path.abspath(out_dir),
                    "lyrics": lyrics,
                    "lang": item.get("lang") or args.lang,
                    "vocal_style": vocal_style,
                    "bpm": bpm,
                    "key": key,
                    "mode": mode,
                    "intensity": default_intensity,
                    "timbre": default_timbre,
                    "duration": duration_val,
                    "duration_mode": duration_mode,
                    "structure_preset": structure_preset,
                    "seed": seed,
                    "caption": build_style_caption(
                        bpm=bpm,
                        key=key,
                        mode=mode,
                        intensity=default_intensity,
                        timbre=default_timbre,
                        vocal_style=vocal_style,
                        custom_caption=item.get("caption") or args.caption,
                        structure_preset=structure_preset,
                    ),
                    "negative_prompt": item.get("negative_prompt") or args.negative_prompt,
                    "ref_audio": ref_audio_path,
                    "ref_strength": float(
                        item.get("ref_strength") if item.get("ref_strength") is not None else args.ref_strength
                    ),
                }
            )
        return jobs

    if not args.out_dir or not args.name:
        raise ValueError("--out-dir and --name are required when --batch-manifest is not provided.")
    if args.count < 1:
        raise ValueError("--count must be >= 1.")

    lyrics = _load_lyrics(args.lyrics_file, args.lyrics)
    vocal_cycle = _parse_rotate_vocals(args.rotate_vocals, args.vocal_style)
    ref_audio_path = os.path.abspath(args.ref_audio) if args.ref_audio and os.path.exists(args.ref_audio) else None
    out_dir = os.path.abspath(args.out_dir)

    for idx in range(args.count):
        track_name = args.name if args.count == 1 else f"{args.name}_{idx + 1:02d}"
        vocal_style = vocal_cycle[idx % len(vocal_cycle)]
        seed = int(args.seed + idx)
        duration_val, duration_mode = _resolve_job_duration(
            item_duration=None,
            item_range=None,
            arg_duration=args.duration,
            arg_range=args.duration_range,
            seed=seed,
            idx=idx,
        )
        jobs.append(
            {
                "name": track_name,
                "out_dir": out_dir,
                "lyrics": lyrics,
                "lang": args.lang,
                "vocal_style": vocal_style,
                "bpm": default_bpm,
                "key": default_key,
                "mode": default_mode,
                "intensity": default_intensity,
                "timbre": default_timbre,
                "duration": duration_val,
                "duration_mode": duration_mode,
                "structure_preset": args.structure_preset,
                "seed": seed,
                "caption": build_style_caption(
                    bpm=default_bpm,
                    key=default_key,
                    mode=default_mode,
                    intensity=default_intensity,
                    timbre=default_timbre,
                    vocal_style=vocal_style,
                    custom_caption=args.caption,
                    structure_preset=args.structure_preset,
                ),
                "negative_prompt": args.negative_prompt,
                "ref_audio": ref_audio_path,
                "ref_strength": float(args.ref_strength),
            }
        )
    return jobs


def _resolve_lm_model(acestep_dir: str, lm_model_arg: str, num_jobs: int = 1) -> str:
    """Resolve 5Hz LM: 'auto' = 4B (Mode 4) for a single track, 1.7B (Mode 3) for batch."""
    aliases = {
        "4b": "acestep-5Hz-lm-4B",
        "1.7b": "acestep-5Hz-lm-1.7B",
        "0.6b": "acestep-5Hz-lm-0.6B",
    }
    if lm_model_arg and lm_model_arg.strip().lower() != "auto":
        key = lm_model_arg.strip()
        return aliases.get(key.lower(), key)
    lm_4b = os.path.join(acestep_dir, "checkpoints", "acestep-5Hz-lm-4B")
    if num_jobs == 1 and os.path.isdir(lm_4b):
        return "acestep-5Hz-lm-4B"
    return "acestep-5Hz-lm-1.7B"


def _find_demucs_python(acestep_dir: str) -> str:
    """Return a Python interpreter that can import demucs (current, else ACE-Step embedded)."""
    try:
        import demucs  # noqa: F401

        return sys.executable
    except ImportError:
        pass
    embedded_py = os.path.join(acestep_dir, "python_embeded", "python.exe")
    return embedded_py if os.path.exists(embedded_py) else sys.executable


def _polish_vocal_track(
    input_audio: str,
    output_mp3: str,
    demucs_model: str,
    keep_stems: bool,
    rvc_model: str | None,
    rvc_index: str | None,
    rvc_pitch: int,
    rvc_index_rate: float,
    rvc_cli: str | None,
    acestep_dir: str = DEFAULT_ACESTEP_DIR,
) -> bool:
    """Run polish_vocal_stem.py (Demucs + optional RVC v2 + dual-stem mastering)."""
    polish_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "polish_vocal_stem.py")
    if not os.path.exists(polish_script):
        return False

    cmd = [
        _find_demucs_python(acestep_dir),
        polish_script,
        "--input",
        input_audio,
        "--output",
        output_mp3,
        "--demucs-model",
        demucs_model,
        "--device",
        "auto",
    ]
    if keep_stems:
        cmd.append("--keep-stems")
    if rvc_model:
        cmd.extend(["--rvc-model", rvc_model, "--rvc-pitch", str(rvc_pitch), "--rvc-index-rate", str(rvc_index_rate)])
        if rvc_index:
            cmd.extend(["--rvc-index", rvc_index])
        if rvc_cli:
            cmd.extend(["--rvc-cli", rvc_cli])

    proc = subprocess.run(cmd)
    return proc.returncode == 0 and os.path.exists(output_mp3)


def _convert_to_mp3_320(src_audio: str, dst_mp3: str, clean_vocal: bool = True) -> None:
    cmd = ["ffmpeg", "-y", "-i", src_audio]
    if clean_vocal:
        cmd.extend(["-af", DEFAULT_CLEAN_VOCAL_FILTER])
    cmd.extend([
        "-codec:a",
        "libmp3lame",
        "-b:a",
        "320k",
        "-ar",
        "44100",
        "-ac",
        "2",
        dst_mp3,
    ])
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg MP3 conversion failed:\n{proc.stderr}")


def _find_lyrics_python(acestep_dir: str) -> str:
    """Return system Python (which has faster-whisper) rather than ACE-Step embedded Python."""
    embedded_py = os.path.normcase(os.path.abspath(os.path.join(acestep_dir, "python_embeded", "python.exe")))
    which_py = shutil.which("python")
    if which_py and os.path.normcase(os.path.abspath(which_py)) != embedded_py:
        return which_py
    local_py312 = os.path.expandvars(r"%LOCALAPPDATA%\Programs\Python\Python312\python.exe")
    if os.path.exists(local_py312):
        return local_py312
    return sys.executable


def _export_synced_subtitles(
    acestep_dir: str,
    audio_mp3: str,
    lyrics_text: str,
    out_dir: str,
    name: str,
    lang: str,
    whisper_model: str,
) -> tuple[str | None, str | None]:
    """Run export_synced_lyrics.py to produce <name>.srt and <name>.lrc."""
    export_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "export_synced_lyrics.py")
    if not os.path.exists(export_script):
        return None, None

    py_exe = _find_lyrics_python(acestep_dir)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tmp:
        tmp.write(lyrics_text)
        tmp_lyrics = tmp.name

    try:
        cmd = [
            py_exe,
            export_script,
            "--audio",
            audio_mp3,
            "--lyrics-file",
            tmp_lyrics,
            "--out-dir",
            out_dir,
            "--name",
            name,
            "--lang",
            lang,
            "--whisper-model",
            whisper_model,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            print(f"Warning: Subtitles export returned {proc.returncode}: {proc.stderr}", file=sys.stderr)
            return None, None
        srt_path = os.path.join(out_dir, f"{name}.srt")
        lrc_path = os.path.join(out_dir, f"{name}.lrc")
        return (
            srt_path if os.path.exists(srt_path) else None,
            lrc_path if os.path.exists(lrc_path) else None,
        )
    finally:
        if os.path.exists(tmp_lyrics):
            os.remove(tmp_lyrics)


def _finalize_track(
    args: argparse.Namespace,
    job: dict,
    raw_audio_path: str,
    consensus: dict,
    use_vocal_polish: bool,
    clean_vocal: bool,
    thinking_used: bool,
    time_costs: dict,
    meta_extra: dict,
) -> dict:
    """Shared post-processing: Demucs/RVC polish -> MP3 320k -> .srt/.lrc -> meta JSON. Returns batch entry."""
    out_mp3 = os.path.join(job["out_dir"], f"{job['name']}_vocal.mp3")
    vocal_polish_used = False
    rvc_applied_model = None
    if use_vocal_polish:
        rvc_for_job = (
            args.rvc_model if args.rvc_model and job["vocal_style"] not in {"duet_mf", "trio_male"} else None
        )
        vocal_polish_used = _polish_vocal_track(
            input_audio=raw_audio_path,
            output_mp3=out_mp3,
            demucs_model=args.demucs_model,
            keep_stems=args.keep_stems,
            rvc_model=rvc_for_job,
            rvc_index=args.rvc_index,
            rvc_pitch=args.rvc_pitch,
            rvc_index_rate=args.rvc_index_rate,
            rvc_cli=args.rvc_cli,
            acestep_dir=args.acestep_dir,
        )
        if vocal_polish_used:
            rvc_applied_model = rvc_for_job
        else:
            print("Warning: Demucs vocal polish unavailable; falling back to single-pass FFmpeg mastering.", file=sys.stderr)
    if not vocal_polish_used:
        _convert_to_mp3_320(raw_audio_path, out_mp3, clean_vocal=clean_vocal)
    if os.path.exists(raw_audio_path):
        os.remove(raw_audio_path)

    srt_path, lrc_path = None, None
    if not args.no_export_lyrics:
        try:
            print(f"Exporting synced .srt / .lrc lyrics ({args.whisper_model})...")
            srt_path, lrc_path = _export_synced_subtitles(
                acestep_dir=args.acestep_dir,
                audio_mp3=out_mp3,
                lyrics_text=job["lyrics"],
                out_dir=job["out_dir"],
                name=job["name"],
                lang=job["lang"],
                whisper_model=args.whisper_model,
            )
        except Exception as exc:
            print(f"Warning: Failed to export synced subtitles ({exc})", file=sys.stderr)

    keyscale = f"{job['key']} {job['mode']}"
    meta_path = os.path.join(job["out_dir"], f"{job['name']}_vocal_meta.json")
    meta = {
        "name": job["name"],
        "output_mp3": out_mp3,
        "srt_path": srt_path,
        "lrc_path": lrc_path,
        "vocal_language": job["lang"],
        "vocal_style": job["vocal_style"],
        "bpm": job["bpm"],
        "keyscale": keyscale,
        "timesignature": "4/4",
        "duration_requested_sec": job["duration"],
        "duration_mode": job["duration_mode"],
        "structure_preset": job["structure_preset"],
        "seed": job["seed"],
        "clean_vocal": clean_vocal,
        "vocal_polish_used": vocal_polish_used,
        "rvc_model": rvc_applied_model,
        "thinking_used": thinking_used,
        "reference_audio": job["ref_audio"],
        "caption": job["caption"],
        "negative_prompt": job["negative_prompt"],
        "lyrics": job["lyrics"],
        "profile_consensus": consensus,
        "time_costs": time_costs,
        **meta_extra,
    }
    Path(meta_path).write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved vocal MP3: {out_mp3}")
    if srt_path:
        print(f"Saved SRT      : {srt_path}")
    if lrc_path:
        print(f"Saved LRC      : {lrc_path}")
    print(f"Saved metadata : {meta_path}")
    return {
        "name": job["name"],
        "vocal_style": job["vocal_style"],
        "lang": job["lang"],
        "seed": job["seed"],
        "output_mp3": out_mp3,
        "srt_path": srt_path,
        "lrc_path": lrc_path,
        "meta_path": meta_path,
        "time_costs": time_costs,
    }


def _write_batch_summary(args: argparse.Namespace, jobs: list[dict], batch_results: list[dict]) -> None:
    if len(jobs) <= 1:
        return
    summary_dir = os.path.abspath(args.out_dir) if args.out_dir else jobs[0]["out_dir"]
    os.makedirs(summary_dir, exist_ok=True)
    summary_path = os.path.join(summary_dir, "batch_summary.json")
    Path(summary_path).write_text(
        json.dumps({"total_tracks": len(batch_results), "tracks": batch_results}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"\nBatch complete! Summary saved to: {summary_path}")


# --------------------------------------------------------------------------- remote (Colab) API client
API_USER_AGENT = "BaladaBoleroClient/2.7"


def _api_open(url: str, method: str, token: str | None, payload: dict | None, timeout: float):
    headers = {"User-Agent": API_USER_AGENT, "Accept": "application/json"}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:300]
        if exc.code == 401:
            raise RuntimeError("API returned 401 Unauthorized: check --api-token / ACESTEP_API_TOKEN.") from exc
        raise RuntimeError(f"API {method} {url} failed: HTTP {exc.code} {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Cannot reach API at {url}: {exc.reason}") from exc


def _api_request_json(url: str, method: str = "GET", payload: dict | None = None, token: str | None = None, timeout: float = 60) -> dict:
    with _api_open(url, method, token, payload, timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _api_download_file(url: str, dst_path: str, token: str | None = None, timeout: float = 300) -> None:
    with _api_open(url, "GET", token, None, timeout) as resp, open(dst_path, "wb") as f:
        shutil.copyfileobj(resp, f, length=1024 * 1024)


def _run_remote_generation(args: argparse.Namespace, jobs: list[dict], consensus: dict) -> None:
    base = args.api_url.rstrip("/")
    token = args.api_token
    health = _api_request_json(f"{base}/health", token=None, timeout=30)
    print(
        f"Remote API OK: gpu={health.get('gpu')} vram={health.get('vram_gb')}GB "
        f"dit={health.get('dit_model')} lm={health.get('lm_model')} busy={health.get('busy')}"
    )
    if health.get("auth_required") and not token:
        raise RuntimeError("Server requires a token: pass --api-token or set ACESTEP_API_TOKEN.")

    dit_req = args.dit_model or ("acestep-v15-turbo" if args.quality == "fast" else None)
    lm_req = None if args.lm_model.strip().lower() == "auto" else _resolve_lm_model(args.acestep_dir, args.lm_model)
    use_vocal_polish = (args.quality == "studio") and (not args.no_vocal_polish)
    clean_vocal = not args.no_clean_vocal
    infer_method = args.infer_method or "ode"
    shift = 1.0 if (infer_method == "sde" and args.shift != 1.0) else float(args.shift)

    batch_results = []
    for idx, job in enumerate(jobs):
        print(f"\n=== [{idx + 1}/{len(jobs)}] Remote '{job['name']}' ({job['vocal_style']}, seed={job['seed']}) ===")
        os.makedirs(job["out_dir"], exist_ok=True)
        payload = {
            "caption": job["caption"],
            "lyrics": job["lyrics"],
            "lang": job["lang"],
            "bpm": job["bpm"],
            "keyscale": f"{job['key']} {job['mode']}",
            "duration": job["duration"],
            "seed": job["seed"],
            "negative_prompt": job["negative_prompt"],
            "steps": args.steps,
            "shift": shift,
            "infer_method": infer_method,
            "guidance_scale": float(args.guidance_scale),
            "use_adg": not args.no_adg,
            "cfg_interval_start": float(args.cfg_interval_start),
            "cfg_interval_end": float(args.cfg_interval_end),
            "dit_model": dit_req,
            "lm_model": lm_req,
            "no_thinking": bool(args.no_thinking),
            "ref_strength": job["ref_strength"],
        }
        if job["ref_audio"]:
            with open(job["ref_audio"], "rb") as f:
                payload["reference_audio_b64"] = base64.b64encode(f.read()).decode("ascii")
            payload["reference_audio_ext"] = Path(job["ref_audio"]).suffix.lstrip(".") or "mp3"

        job_id = _api_request_json(f"{base}/jobs", "POST", payload, token, timeout=300)["job_id"]
        print(f"Submitted job {job_id}; polling every 3s (timeout {args.api_timeout}s)...")
        started = time.time()
        status: dict = {}
        try:
            while True:
                status = _api_request_json(f"{base}/jobs/{job_id}", token=token, timeout=60)
                if status["status"] == "done":
                    break
                if status["status"] == "error":
                    raise RuntimeError(f"Remote job failed: {status.get('error')}")
                if time.time() - started > args.api_timeout:
                    raise RuntimeError(f"Remote job {job_id} timed out after {args.api_timeout}s")
                time.sleep(3)

            with tempfile.TemporaryDirectory() as tmp_dir:
                raw_audio_path = os.path.join(tmp_dir, f"{job['name']}.wav")
                _api_download_file(f"{base}/jobs/{job_id}/audio", raw_audio_path, token)
                batch_results.append(
                    _finalize_track(
                        args=args,
                        job=job,
                        raw_audio_path=raw_audio_path,
                        consensus=consensus,
                        use_vocal_polish=use_vocal_polish,
                        clean_vocal=clean_vocal,
                        thinking_used=bool(status.get("thinking_used")),
                        time_costs=status.get("time_costs") or {},
                        meta_extra={
                            "backend": "remote_api",
                            "api_url": base,
                            "remote_job_id": job_id,
                            "quality": args.quality,
                            "dit_model": status.get("dit_model"),
                            "lm_model": status.get("lm_model"),
                            "steps": args.steps,
                            "shift": shift,
                            "infer_method": infer_method,
                            "remote_elapsed_sec": status.get("elapsed_sec"),
                        },
                    )
                )
        finally:
            try:
                _api_request_json(f"{base}/jobs/{job_id}", "DELETE", token=token, timeout=30)
            except Exception:
                pass

    _write_batch_summary(args, jobs, batch_results)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate Balada Romantica x Bolero-Filin vocal tracks using local ACE-Step 1.5."
    )
    parser.add_argument("--acestep-dir", default=DEFAULT_ACESTEP_DIR, help="Path to ACE-Step 1.5 directory")
    parser.add_argument("--profile", default=None, help="Path to profile.json from analyze_mp3.py")
    parser.add_argument("--lyrics-file", default=None, help="Path to UTF-8 structured lyrics file")
    parser.add_argument("--lyrics", default=None, help="Inline structured lyrics string")
    parser.add_argument("--out-dir", default=None, help="Output directory")
    parser.add_argument("--name", default=None, help="Output base filename (without extension)")
    parser.add_argument("--lang", default="es", help="Vocal language code (default: es)")
    parser.add_argument(
        "--vocal-style",
        choices=list(VOCAL_ARCHETYPES.keys()),
        default="solis",
        help="Bolero/Balada vocal archetype (male, female, or duet)",
    )
    parser.add_argument("--list-vocals", action="store_true", help="List all vocal presets and exit")
    parser.add_argument("--batch-manifest", default=None, help="JSON manifest file for multi-track batch generation")
    parser.add_argument("--count", type=int, default=1, help="Number of distinct variations to generate (single mode)")
    parser.add_argument(
        "--rotate-vocals",
        default=None,
        help="Comma-separated vocal presets or 'all' to rotate across --count tracks",
    )
    parser.add_argument("--caption", default=None, help="Optional custom Style Prompt override")
    parser.add_argument("--negative-prompt", default=DEFAULT_NEGATIVE_PROMPT, help="Negative prompt for LM")
    parser.add_argument("--bpm", type=int, default=None, help="BPM override")
    parser.add_argument("--key", default=None, help="Musical key override (e.g. D)")
    parser.add_argument("--mode", choices=["Major", "Minor"], default=None, help="Mode override")
    parser.add_argument(
        "--duration",
        type=str,
        default="auto",
        help="Target duration: 'auto' (5Hz LM picks natural length), seconds (e.g. 198), or 'MM:SS' (e.g. '3:18')",
    )
    parser.add_argument(
        "--duration-range",
        default=None,
        help="Pick deterministic natural duration in MIN-MAX range per track (e.g. '155-235' or '2:35-3:55')",
    )
    parser.add_argument(
        "--structure-preset",
        choices=list(STRUCTURE_PRESETS.keys()),
        default="classic_break",
        help="Arrangement structure cue injected into Style Prompt (default: classic_break)",
    )
    parser.add_argument(
        "--quality",
        choices=["studio", "fast"],
        default="studio",
        help="Quality preset: 'studio' uses acestep-v15-sft (45 steps + ADG), 'fast' uses acestep-v15-turbo (8 steps)",
    )
    parser.add_argument(
        "--dit-model",
        default=None,
        help="Explicit DiT model checkpoint override (e.g. acestep-v15-sft, acestep-v15-turbo, acestep-v15-base)",
    )
    parser.add_argument("--seed", type=int, default=2026, help="Base random seed")
    parser.add_argument(
        "--steps",
        type=int,
        default=None,
        help="Diffusion inference steps (default: 60 for non-turbo, 8 for turbo)",
    )
    parser.add_argument("--shift", type=float, default=3.0, help="Timestep shift factor to reduce high-frequency buzz (default: 3.0)")
    parser.add_argument("--guidance-scale", type=float, default=7.0, help="CFG guidance scale for non-turbo models (default: 7.0)")
    parser.add_argument("--cfg-interval-start", type=float, default=0.0, help="CFG start ratio (default: 0.0)")
    parser.add_argument("--cfg-interval-end", type=float, default=1.0, help="CFG end ratio (default: 1.0 for Flow Matching t=1->0)")
    parser.add_argument("--no-adg", action="store_true", help="Disable Adaptive Dual Guidance (ADG) on non-turbo models")
    parser.add_argument(
        "--infer-method",
        choices=["ode", "sde"],
        default="ode",
        help="Diffusion solver method (default: ode; sde auto-resets shift=1.0 due to upstream ACE-Step timestep bug)",
    )
    parser.add_argument(
        "--lm-model",
        default="auto",
        help="5Hz LM checkpoint: 'auto' (Mode 4 / 4B for a single track, Mode 3 / 1.7B for batch), or explicit '4b'/'1.7b'/'0.6b'/'acestep-5Hz-lm-4B'",
    )
    parser.add_argument("--no-clean-vocal", action="store_true", help="Disable FFmpeg de-ess/warm mastering filter chain")
    parser.add_argument("--no-vocal-polish", action="store_true", help="Disable Demucs vocal stem mastering in studio mode")
    parser.add_argument("--keep-stems", action="store_true", help="Save separated vocals and instrumental WAV stems")
    parser.add_argument("--demucs-model", default="htdemucs", help="Demucs model for vocal separation (default: htdemucs)")
    parser.add_argument("--rvc-model", default=None, help="Optional RVC v2 .pth voice model (skipped automatically for duet/trio)")
    parser.add_argument("--rvc-index", default=None, help="Optional RVC v2 .index file path")
    parser.add_argument("--rvc-pitch", type=int, default=0, help="RVC pitch shift in semitones (default: 0)")
    parser.add_argument("--rvc-index-rate", type=float, default=0.5, help="RVC index retrieval rate (default: 0.5)")
    parser.add_argument("--rvc-cli", default=None, help="Optional external RVC CLI template")
    parser.add_argument("--keep-raw-bpm", action="store_true", help="Keep raw consensus BPM instead of folding to 72-88 BPM")
    parser.add_argument("--ref-audio", default=None, help="Optional reference audio path for timbre guidance")
    parser.add_argument("--ref-strength", type=float, default=0.2, help="Reference audio strength (0.0-1.0)")
    parser.add_argument("--no-thinking", action="store_true", help="Disable 5Hz LM and use pure DiT turbo mode")
    parser.add_argument("--lm-backend", default="pt", choices=["pt", "vllm"], help="LM backend (default: pt)")
    parser.add_argument("--no-export-lyrics", action="store_true", help="Skip automatic .srt and .lrc export")
    parser.add_argument("--whisper-model", default="small", help="faster-whisper model for .srt/.lrc sync (default: small)")
    parser.add_argument(
        "--api-url",
        default=os.environ.get("ACESTEP_API_URL"),
        help="Remote ACE-Step API (Colab L4, e.g. https://xxx.trycloudflare.com). Skips local GPU generation.",
    )
    parser.add_argument("--api-token", default=os.environ.get("ACESTEP_API_TOKEN"), help="Bearer token for the remote API")
    parser.add_argument("--api-timeout", type=int, default=1200, help="Max seconds to wait per remote job (default: 1200)")
    return parser


def main() -> None:
    if "--list-vocals" in sys.argv[1:]:
        _print_vocal_presets()
        return

    parser = _build_parser()
    args = parser.parse_args()

    profile = _load_profile(args.profile)
    consensus = profile.get("consensus", {})
    jobs = _build_jobs(args, consensus)

    if args.api_url:
        _run_remote_generation(args, jobs, consensus)
        return

    acestep_dir = _extract_acestep_dir(sys.argv[1:])
    _ensure_acestep_runtime(acestep_dir)

    for proxy_var in ["http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"]:
        os.environ.pop(proxy_var, None)

    import torch
    from acestep.gpu_config import get_gpu_config, set_global_gpu_config
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music
    from acestep.llm_inference import LLMHandler

    gpu_config = get_gpu_config()
    set_global_gpu_config(gpu_config)

    dit_model = _resolve_dit_model(args.acestep_dir, args.quality, args.dit_model)
    is_turbo = "turbo" in dit_model.lower()
    steps = int(args.steps) if args.steps is not None else (8 if is_turbo else 60)
    infer_method = args.infer_method or "ode"
    effective_shift = float(args.shift)
    if infer_method == "sde" and effective_shift != 1.0:
        print(
            f"Warning: ACE-Step's SDE solver uses unshifted next_timestep; overriding shift {effective_shift} -> 1.0 "
            "to prevent static/noise artifacts. Use '--infer-method ode' for shift=3.0.",
            file=sys.stderr,
        )
        effective_shift = 1.0
    use_adg = (not is_turbo) and (not args.no_adg)
    clean_vocal = not args.no_clean_vocal
    use_vocal_polish = (args.quality == "studio") and (not args.no_vocal_polish)
    latent_rescale = 0.95
    normalization_db = -1.5
    vram_gb = float(getattr(gpu_config, "gpu_memory_gb", 0.0) or 0.0)
    selected_lm_model = _resolve_lm_model(args.acestep_dir, args.lm_model, num_jobs=len(jobs))

    print(
        f"Initializing AceStep DiT handler from '{args.acestep_dir}' "
        f"(model={dit_model}, quality={args.quality}, steps={steps}, solver={infer_method}, "
        f"shift={effective_shift}, adg={use_adg}, lm={selected_lm_model}, vram={vram_gb:.1f}GB, vocal_polish={use_vocal_polish})..."
    )
    dit_handler = AceStepHandler()
    dit_status, dit_ok = dit_handler.initialize_service(
        project_root=args.acestep_dir,
        config_path=dit_model,
        device="cuda",
        use_flash_attention=False,
        compile_model=False,
        offload_to_cpu=True,
        offload_dit_to_cpu=True,
    )
    if not dit_ok:
        raise RuntimeError(f"DiT initialization failed: {dit_status}")
    print(f"DiT ready: {dit_status}")

    def _init_lm(lm_model_name: str) -> bool:
        try:
            print(f"Initializing 5Hz LM ({lm_model_name}, backend={args.lm_backend}, offload_to_cpu=True)...")
            lm_status, lm_ok = llm_handler.initialize(
                checkpoint_dir=os.path.join(args.acestep_dir, "checkpoints"),
                lm_model_path=lm_model_name,
                backend=args.lm_backend,
                device="cuda",
                offload_to_cpu=True,
                dtype=None,
            )
            if not lm_ok:
                raise RuntimeError(f"LM initialization failed: {lm_status}")
            print(f"LM ready ({lm_model_name}): {lm_status}")
            return True
        except Exception as exc:
            print(f"Warning: 5Hz LM ({lm_model_name}) initialization failed ({exc}).", file=sys.stderr)
            torch.cuda.empty_cache()
            return False

    llm_handler = LLMHandler()
    lm_ready = False
    active_lm_model = None
    if not args.no_thinking:
        if _init_lm(selected_lm_model):
            lm_ready = True
            active_lm_model = selected_lm_model
        elif selected_lm_model != "acestep-5Hz-lm-1.7B":
            print("Falling back to acestep-5Hz-lm-1.7B...", file=sys.stderr)
            if _init_lm("acestep-5Hz-lm-1.7B"):
                lm_ready = True
                active_lm_model = "acestep-5Hz-lm-1.7B"
        if not lm_ready:
            print("Warning: No 5Hz LM available. Using pure DiT mode...", file=sys.stderr)

    batch_results = []
    for idx, job in enumerate(jobs):
        print(f"\n=== [{idx + 1}/{len(jobs)}] Generating '{job['name']}' ({job['vocal_style']}, seed={job['seed']}) ===")
        os.makedirs(job["out_dir"], exist_ok=True)
        keyscale = f"{job['key']} {job['mode']}"

        def _build_params(use_thinking: bool) -> GenerationParams:
            if job["duration"] <= 0:
                if use_thinking:
                    target_duration = -1.0
                    use_cot_metas = True
                else:
                    fallback_sec = random.Random(job["seed"]).randint(168, 224)
                    if fallback_sec % 30 == 0:
                        fallback_sec += 3
                    target_duration = float(fallback_sec)
                    use_cot_metas = False
            else:
                target_duration = job["duration"]
                use_cot_metas = False

            kwargs = dict(
                task_type="text2music",
                caption=job["caption"],
                lyrics=job["lyrics"],
                instrumental=False,
                vocal_language=job["lang"],
                bpm=job["bpm"],
                keyscale=keyscale,
                timesignature="4",
                duration=target_duration,
                inference_steps=steps,
                shift=effective_shift,
                infer_method=infer_method,
                seed=job["seed"],
                latent_rescale=latent_rescale,
                enable_normalization=True,
                normalization_db=normalization_db,
                thinking=use_thinking,
                use_cot_metas=use_cot_metas,
                use_cot_caption=False,
                use_cot_language=False,
                lm_negative_prompt=job["negative_prompt"],
            )
            if not is_turbo:
                kwargs["guidance_scale"] = float(args.guidance_scale)
                kwargs["use_adg"] = use_adg
                kwargs["cfg_interval_start"] = float(args.cfg_interval_start)
                kwargs["cfg_interval_end"] = float(args.cfg_interval_end)
            if job["ref_audio"]:
                kwargs["reference_audio"] = job["ref_audio"]
                kwargs["audio_cover_strength"] = job["ref_strength"]
            return GenerationParams(**kwargs)

        gen_config = GenerationConfig(
            batch_size=1,
            use_random_seed=False,
            seeds=[job["seed"]],
            audio_format="wav",
        )

        thinking_used = False
        result = None
        with tempfile.TemporaryDirectory() as tmp_dir:
            if lm_ready:
                try:
                    result = generate_music(
                        dit_handler,
                        llm_handler,
                        _build_params(use_thinking=True),
                        gen_config,
                        save_dir=tmp_dir,
                    )
                    if not result.success or not result.audios:
                        raise RuntimeError(result.error or result.status_message or "LM+DiT generation failed")
                    thinking_used = True
                except Exception as exc:
                    print(
                        f"Warning: 5Hz LM inference failed ({exc}). Falling back to pure DiT turbo mode...",
                        file=sys.stderr,
                    )
                    torch.cuda.empty_cache()
                    result = None

            if result is None:
                result = generate_music(
                    dit_handler,
                    llm_handler,
                    _build_params(use_thinking=False),
                    gen_config,
                    save_dir=tmp_dir,
                )
                if not result.success or not result.audios:
                    raise RuntimeError(result.error or result.status_message or "DiT generation failed")

            raw_audio_path = result.audios[0]["path"]
            torch.cuda.empty_cache()
            batch_entry = _finalize_track(
                args=args,
                job=job,
                raw_audio_path=raw_audio_path,
                consensus=consensus,
                use_vocal_polish=use_vocal_polish,
                clean_vocal=clean_vocal,
                thinking_used=thinking_used,
                time_costs=result.extra_outputs.get("time_costs", {}),
                meta_extra={
                    "backend": "local",
                    "quality": args.quality,
                    "dit_model": dit_model,
                    "lm_model": active_lm_model,
                    "steps": steps,
                    "shift": effective_shift,
                    "guidance_scale": float(args.guidance_scale) if not is_turbo else None,
                    "cfg_interval_start": float(args.cfg_interval_start) if not is_turbo else None,
                    "cfg_interval_end": float(args.cfg_interval_end) if not is_turbo else None,
                    "use_adg": use_adg,
                    "infer_method": infer_method,
                    "latent_rescale": latent_rescale,
                    "normalization_db": normalization_db,
                },
            )

        torch.cuda.empty_cache()
        batch_results.append(batch_entry)

    _write_batch_summary(args, jobs, batch_results)


if __name__ == "__main__":
    main()
