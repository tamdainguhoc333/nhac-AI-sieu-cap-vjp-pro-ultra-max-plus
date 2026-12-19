"""Separate vocal/instrumental stems via Demucs, apply optional RVC v2 voice conversion,
and mix/master cleanly for natural Bolero-Filin vocal quality."""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


VOCAL_FILTER_CHAIN = (
    "highpass=f=85,"
    "equalizer=f=240:t=q:w=1.2:g=1.5,"
    "equalizer=f=3100:t=q:w=1.5:g=1.2,"
    "equalizer=f=6800:t=q:w=2.0:g=-4.0,"
    "equalizer=f=9500:t=q:w=1.8:g=-3.0,"
    "lowpass=f=14500,"
    "acompressor=threshold=-18dB:ratio=2.5:attack=15:release=140:makeup=1.5dB,"
    "aecho=0.8:0.88:42|68:0.18|0.11"
)

INSTRUMENTAL_FILTER_CHAIN = (
    "highpass=f=30,"
    "lowpass=f=17500,"
    "equalizer=f=2800:t=q:w=1.4:g=-0.8"
)


def _detect_device(requested: str) -> str:
    if requested != "auto":
        return requested
    try:
        import torch

        return "cuda" if torch.cuda.is_available() else "cpu"
    except Exception:
        return "cpu"


def _run_demucs(input_audio: str, out_dir: str, model: str, device: str) -> tuple[str, str]:
    cmd = [
        sys.executable,
        "-m",
        "demucs.separate",
        "--two-stems=vocals",
        "-n",
        model,
        "-d",
        device,
        "-o",
        out_dir,
        input_audio,
    ]
    print(f"Running Demucs ({model}, device={device}) on '{input_audio}'...")
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0 and device == "cuda":
        print(
            f"Warning: Demucs CUDA run failed ({proc.stderr[-300:]}). Retrying on CPU...",
            file=sys.stderr,
        )
        cmd_cpu = [
            sys.executable,
            "-m",
            "demucs.separate",
            "--two-stems=vocals",
            "-n",
            model,
            "-d",
            "cpu",
            "-o",
            out_dir,
            input_audio,
        ]
        proc = subprocess.run(cmd_cpu, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"Demucs failed ({proc.returncode}):\n{proc.stderr}")

    stem_name = Path(input_audio).stem
    stem_dir = os.path.join(out_dir, model, stem_name)
    vocals_wav = os.path.join(stem_dir, "vocals.wav")
    inst_wav = os.path.join(stem_dir, "no_vocals.wav")
    if not (os.path.exists(vocals_wav) and os.path.exists(inst_wav)):
        raise FileNotFoundError(f"Expected Demucs stems not found in '{stem_dir}'.")
    return vocals_wav, inst_wav


def _apply_rvc_if_requested(
    vocals_wav: str,
    rvc_model: str | None,
    rvc_index: str | None,
    rvc_pitch: int,
    rvc_index_rate: float,
    rvc_cli: str | None,
    tmp_dir: str,
) -> tuple[str, bool]:
    if not rvc_model:
        return vocals_wav, False
    if not os.path.exists(rvc_model):
        print(f"Warning: RVC model not found at '{rvc_model}'. Skipping RVC.", file=sys.stderr)
        return vocals_wav, False

    out_rvc_wav = os.path.join(tmp_dir, "vocals_rvc.wav")

    try:
        from rvc_python.infer import RVCInference

        print(f"Running RVC v2 voice conversion ({rvc_model})...")
        rvc = RVCInference(device=_detect_device("auto"))
        rvc.load_model(rvc_model)
        if rvc_index and os.path.exists(rvc_index):
            rvc.set_params(f0up_key=rvc_pitch, index_rate=rvc_index_rate, index_path=rvc_index)
        else:
            rvc.set_params(f0up_key=rvc_pitch, index_rate=0.0)
        rvc.infer_file(vocals_wav, out_rvc_wav)
        if os.path.exists(out_rvc_wav):
            return out_rvc_wav, True
    except ImportError:
        pass
    except Exception as exc:
        print(f"Warning: rvc_python inference failed ({exc}).", file=sys.stderr)

    if rvc_cli:
        formatted = rvc_cli.format(
            input=vocals_wav,
            output=out_rvc_wav,
            model=rvc_model,
            index=rvc_index or "",
            pitch=rvc_pitch,
            index_rate=rvc_index_rate,
        )
        print(f"Running external RVC CLI: {formatted}")
        proc = subprocess.run(formatted, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode == 0 and os.path.exists(out_rvc_wav):
            return out_rvc_wav, True
        print(f"Warning: External RVC CLI failed ({proc.returncode}): {proc.stderr[-300:]}", file=sys.stderr)
    else:
        print(
            "Warning: RVC model provided but neither 'rvc_python' nor '--rvc-cli' is available. "
            "Continuing with Demucs vocals stem.",
            file=sys.stderr,
        )

    return vocals_wav, False


def _mix_and_master_mp3(vocals_wav: str, inst_wav: str, output_mp3: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(output_mp3)), exist_ok=True)
    filter_complex = (
        f"[0:a]{VOCAL_FILTER_CHAIN}[v];"
        f"[1:a]{INSTRUMENTAL_FILTER_CHAIN}[i];"
        "[v][i]amix=inputs=2:duration=longest:normalize=0,"
        "alimiter=limit=0.92:attack=5:release=50[out]"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        vocals_wav,
        "-i",
        inst_wav,
        "-filter_complex",
        filter_complex,
        "-map",
        "[out]",
        "-codec:a",
        "libmp3lame",
        "-b:a",
        "320k",
        "-ar",
        "44100",
        "-ac",
        "2",
        output_mp3,
    ]
    print(f"Mastering dual stems -> '{output_mp3}'...")
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg dual-stem mastering failed:\n{proc.stderr}")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Polish vocal stem via Demucs separation, optional RVC v2 conversion, and dual-stem FFmpeg mastering."
    )
    parser.add_argument("--input", required=True, help="Input WAV or MP3 audio file")
    parser.add_argument("--output", required=True, help="Output mastered MP3 path")
    parser.add_argument("--demucs-model", default="htdemucs", help="Demucs model name (default: htdemucs)")
    parser.add_argument("--device", choices=["auto", "cuda", "cpu"], default="auto", help="Compute device")
    parser.add_argument("--keep-stems", action="store_true", help="Save vocals.wav and no_vocals.wav next to output")
    parser.add_argument("--rvc-model", default=None, help="Optional RVC v2 .pth voice model path")
    parser.add_argument("--rvc-index", default=None, help="Optional RVC v2 .index file path")
    parser.add_argument("--rvc-pitch", type=int, default=0, help="RVC pitch shift in semitones (default: 0)")
    parser.add_argument("--rvc-index-rate", type=float, default=0.5, help="RVC index retrieval rate (default: 0.5)")
    parser.add_argument(
        "--rvc-cli",
        default=None,
        help="Optional external RVC CLI template using {input} {output} {model} {index} {pitch} {index_rate}",
    )
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    device = _detect_device(args.device)
    with tempfile.TemporaryDirectory() as tmp_dir:
        vocals_wav, inst_wav = _run_demucs(args.input, tmp_dir, args.demucs_model, device)
        final_vocals, rvc_used = _apply_rvc_if_requested(
            vocals_wav=vocals_wav,
            rvc_model=args.rvc_model,
            rvc_index=args.rvc_index,
            rvc_pitch=args.rvc_pitch,
            rvc_index_rate=args.rvc_index_rate,
            rvc_cli=args.rvc_cli,
            tmp_dir=tmp_dir,
        )
        _mix_and_master_mp3(final_vocals, inst_wav, args.output)

        if args.keep_stems:
            out_base = os.path.splitext(os.path.abspath(args.output))[0]
            shutil.copy2(final_vocals, f"{out_base}_vocals.wav")
            shutil.copy2(inst_wav, f"{out_base}_instrumental.wav")
            print(f"Saved stems: {out_base}_vocals.wav & {out_base}_instrumental.wav")

    print(f"Vocal polish complete (rvc_used={rvc_used}): {args.output}")


if __name__ == "__main__":
    main()
