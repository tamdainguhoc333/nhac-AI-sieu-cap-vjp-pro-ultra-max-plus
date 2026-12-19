"""Async job API server wrapping ACE-Step 1.5 for Google Colab (L4 24GB) or any remote GPU.

Run on Colab:  python colab_api_server.py --acestep-dir /content/ACE-Step-1.5
Local test  :  python colab_api_server.py --mock --port 18765 --api-token secret

Endpoints (Bearer token required when --api-token is set, except /health):
  GET    /health
  POST   /jobs              -> 202 {"job_id": ...}
  GET    /jobs/{id}         -> status queued|running|done|error
  GET    /jobs/{id}/audio   -> audio/wav
  DELETE /jobs/{id}
"""

import argparse
import base64
import math
import os
import random
import shutil
import struct
import sys
import tempfile
import threading
import time
import uuid
import wave
from typing import Any, Optional

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse

STATE: dict[str, Any] = {
    "args": None,
    "mock": False,
    "dit_handler": None,
    "llm_handler": None,
    "dit_model": None,
    "lm_model": None,
    "lm_ready": False,
    "gpu_name": None,
    "vram_gb": 0.0,
    "is_turbo": False,
}
JOBS: dict[str, dict[str, Any]] = {}
JOBS_LOCK = threading.Lock()
GPU_LOCK = threading.Lock()
WORK_DIR = tempfile.mkdtemp(prefix="balada_api_")

app = FastAPI(title="Balada-Bolero ACE-Step API")


def _check_auth(authorization: Optional[str]) -> None:
    token = STATE["args"].api_token
    if not token:
        return
    if authorization != f"Bearer {token}":
        raise HTTPException(status_code=401, detail="Invalid or missing Bearer token")


# --------------------------------------------------------------------------- model loading
def _load_models(args: argparse.Namespace) -> None:
    if args.mock:
        STATE.update(mock=True, dit_model="mock", lm_model="mock", lm_ready=True, gpu_name="mock", vram_gb=0.0)
        return

    if os.path.isdir(args.acestep_dir) and args.acestep_dir not in sys.path:
        sys.path.insert(0, args.acestep_dir)
    os.chdir(args.acestep_dir)

    import torch
    from acestep.handler import AceStepHandler
    from acestep.llm_inference import LLMHandler

    try:
        from acestep.gpu_config import get_gpu_config, set_global_gpu_config

        set_global_gpu_config(get_gpu_config())
    except Exception as exc:  # pragma: no cover
        print(f"Warning: gpu_config unavailable ({exc})", file=sys.stderr)

    props = torch.cuda.get_device_properties(0)
    vram_gb = props.total_memory / (1024 ** 3)
    STATE["gpu_name"], STATE["vram_gb"] = props.name, round(vram_gb, 1)

    if args.offload_to_cpu == "auto":
        offload = vram_gb < 20.0
    else:
        offload = args.offload_to_cpu == "true"
    lm_model = (
        ("acestep-5Hz-lm-4B" if vram_gb >= 20.0 else "acestep-5Hz-lm-1.7B")
        if args.lm_model == "auto"
        else args.lm_model
    )
    print(f"GPU={props.name} VRAM={vram_gb:.1f}GB offload_to_cpu={offload} lm_model={lm_model}")

    _init_dit(args.dit_model, offload)
    _init_lm(lm_model, offload)


def _init_dit(dit_model: str, offload: bool) -> None:
    from acestep.handler import AceStepHandler

    args = STATE["args"]
    handler = AceStepHandler()
    status, ok = handler.initialize_service(
        project_root=args.acestep_dir,
        config_path=dit_model,
        device="cuda",
        use_flash_attention=False,
        compile_model=False,
        offload_to_cpu=offload,
        offload_dit_to_cpu=offload,
    )
    if not ok:
        raise RuntimeError(f"DiT init failed: {status}")
    STATE.update(dit_handler=handler, dit_model=dit_model, is_turbo="turbo" in dit_model.lower(), offload=offload)
    print(f"DiT ready: {dit_model}")


def _init_lm(lm_model: str, offload: bool) -> None:
    from acestep.llm_inference import LLMHandler

    args = STATE["args"]
    llm = LLMHandler()
    try:
        status, ok = llm.initialize(
            checkpoint_dir=os.path.join(args.acestep_dir, "checkpoints"),
            lm_model_path=lm_model,
            backend=args.lm_backend,
            device="cuda",
            offload_to_cpu=offload,
            dtype=None,
        )
        if not ok:
            raise RuntimeError(status)
        STATE.update(lm_ready=True, lm_model=lm_model)
        print(f"LM ready: {lm_model}")
    except Exception as exc:
        print(f"Warning: LM init failed ({exc}); pure DiT mode.", file=sys.stderr)
        STATE.update(lm_ready=False, lm_model=None)
    STATE["llm_handler"] = llm


def _ensure_requested_models(dit_req: Optional[str], lm_req: Optional[str]) -> None:
    """Reload checkpoints only if the client explicitly asked for different ones."""
    import torch

    offload = bool(STATE.get("offload", True))
    if dit_req and dit_req != "auto" and dit_req != STATE["dit_model"]:
        STATE["dit_handler"] = None
        torch.cuda.empty_cache()
        _init_dit(dit_req, offload)
    if lm_req and lm_req != "auto" and lm_req != STATE["lm_model"]:
        STATE["llm_handler"] = None
        torch.cuda.empty_cache()
        _init_lm(lm_req, offload)


# --------------------------------------------------------------------------- generation
def _mock_generate(job: dict[str, Any], out_path: str) -> None:
    dur = float(job["params"].get("duration") or 2.0)
    dur = 2.0 if dur <= 0 else min(dur, 3.0)
    sr = 44100
    with wave.open(out_path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        frames = bytearray()
        for i in range(int(sr * dur)):
            v = int(9000 * math.sin(2 * math.pi * 440 * i / sr))
            frames += struct.pack("<hh", v, v)
        w.writeframes(bytes(frames))
    job["thinking_used"] = False
    job["time_costs"] = {"mock": True}
    job["dit_model"] = job["lm_model"] = "mock"


def _real_generate(job: dict[str, Any], out_path: str, tmp_dir: str) -> None:
    import torch
    from acestep.inference import GenerationConfig, GenerationParams, generate_music

    p = job["params"]
    _ensure_requested_models(p.get("dit_model"), p.get("lm_model"))
    dit, llm = STATE["dit_handler"], STATE["llm_handler"]
    is_turbo = STATE["is_turbo"]

    steps = int(p.get("steps") or (8 if is_turbo else 60))
    infer_method = p.get("infer_method") or "ode"
    shift = float(p.get("shift", 3.0))
    if infer_method == "sde" and shift != 1.0:
        shift = 1.0
    duration = float(p.get("duration", -1.0))
    seed = int(p.get("seed", 2026))

    ref_path = None
    if p.get("reference_audio_b64"):
        ext = (p.get("reference_audio_ext") or "mp3").lstrip(".")
        ref_path = os.path.join(tmp_dir, f"ref.{ext}")
        with open(ref_path, "wb") as f:
            f.write(base64.b64decode(p["reference_audio_b64"]))

    def build(use_thinking: bool) -> GenerationParams:
        if duration <= 0:
            if use_thinking:
                target, cot_metas = -1.0, True
            else:
                sec = random.Random(seed).randint(168, 224)
                target, cot_metas = float(sec + 3 if sec % 30 == 0 else sec), False
        else:
            target, cot_metas = duration, False
        kw = dict(
            task_type="text2music",
            caption=p["caption"],
            lyrics=p["lyrics"],
            instrumental=False,
            vocal_language=p.get("lang", "es"),
            bpm=int(p["bpm"]),
            keyscale=p["keyscale"],
            timesignature="4",
            duration=target,
            inference_steps=steps,
            shift=shift,
            infer_method=infer_method,
            seed=seed,
            latent_rescale=0.95,
            enable_normalization=True,
            normalization_db=-1.5,
            thinking=use_thinking,
            use_cot_metas=cot_metas,
            use_cot_caption=False,
            use_cot_language=False,
            lm_negative_prompt=p.get("negative_prompt", ""),
        )
        if not is_turbo:
            kw.update(
                guidance_scale=float(p.get("guidance_scale", 7.0)),
                use_adg=bool(p.get("use_adg", True)),
                cfg_interval_start=float(p.get("cfg_interval_start", 0.0)),
                cfg_interval_end=float(p.get("cfg_interval_end", 1.0)),
            )
        if ref_path:
            kw.update(reference_audio=ref_path, audio_cover_strength=float(p.get("ref_strength", 0.2)))
        return GenerationParams(**kw)

    cfg = GenerationConfig(batch_size=1, use_random_seed=False, seeds=[seed], audio_format="wav")
    result, thinking_used = None, False
    if STATE["lm_ready"] and not p.get("no_thinking"):
        try:
            result = generate_music(dit, llm, build(True), cfg, save_dir=tmp_dir)
            if not result.success or not result.audios:
                raise RuntimeError(result.error or result.status_message or "LM+DiT failed")
            thinking_used = True
        except Exception as exc:
            print(f"LM inference failed ({exc}); falling back to pure DiT.", file=sys.stderr)
            torch.cuda.empty_cache()
            result = None
    if result is None:
        result = generate_music(dit, llm, build(False), cfg, save_dir=tmp_dir)
        if not result.success or not result.audios:
            raise RuntimeError(result.error or result.status_message or "DiT failed")

    shutil.move(result.audios[0]["path"], out_path)
    job["thinking_used"] = thinking_used
    job["time_costs"] = result.extra_outputs.get("time_costs", {})
    job["dit_model"], job["lm_model"] = STATE["dit_model"], STATE["lm_model"]
    torch.cuda.empty_cache()


def _worker(job_id: str) -> None:
    job = JOBS[job_id]
    with GPU_LOCK:
        job["status"], job["started"] = "running", time.time()
        tmp_dir = os.path.join(WORK_DIR, job_id)
        os.makedirs(tmp_dir, exist_ok=True)
        out_path = os.path.join(WORK_DIR, f"{job_id}.wav")
        try:
            if STATE["mock"]:
                _mock_generate(job, out_path)
            else:
                _real_generate(job, out_path, tmp_dir)
            job["audio_path"], job["status"] = out_path, "done"
        except Exception as exc:
            job["status"], job["error"] = "error", f"{type(exc).__name__}: {exc}"
            print(f"Job {job_id} failed: {job['error']}", file=sys.stderr)
        finally:
            job["finished"] = time.time()
            shutil.rmtree(tmp_dir, ignore_errors=True)


# --------------------------------------------------------------------------- routes
@app.get("/health")
def health() -> dict:
    return {
        "ok": True,
        "mock": STATE["mock"],
        "gpu": STATE["gpu_name"],
        "vram_gb": STATE["vram_gb"],
        "dit_model": STATE["dit_model"],
        "lm_model": STATE["lm_model"],
        "lm_ready": STATE["lm_ready"],
        "busy": GPU_LOCK.locked(),
        "auth_required": bool(STATE["args"].api_token),
    }


@app.post("/jobs", status_code=202)
def create_job(payload: dict, authorization: Optional[str] = Header(None)) -> dict:
    _check_auth(authorization)
    for key in ("caption", "lyrics", "bpm", "keyscale"):
        if payload.get(key) in (None, ""):
            raise HTTPException(status_code=422, detail=f"Missing field '{key}'")
    job_id = uuid.uuid4().hex[:12]
    with JOBS_LOCK:
        JOBS[job_id] = {"id": job_id, "status": "queued", "created": time.time(), "params": payload}
    threading.Thread(target=_worker, args=(job_id,), daemon=True).start()
    return {"job_id": job_id}


def _get_job(job_id: str) -> dict[str, Any]:
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Unknown job")
    return job


@app.get("/jobs/{job_id}")
def job_status(job_id: str, authorization: Optional[str] = Header(None)) -> dict:
    _check_auth(authorization)
    job = _get_job(job_id)
    start = job.get("started") or time.time()
    end = job.get("finished") or time.time()
    return {
        "job_id": job_id,
        "status": job["status"],
        "elapsed_sec": round(end - start, 1) if job.get("started") else 0.0,
        "error": job.get("error"),
        "dit_model": job.get("dit_model"),
        "lm_model": job.get("lm_model"),
        "thinking_used": job.get("thinking_used"),
        "time_costs": job.get("time_costs"),
    }


@app.get("/jobs/{job_id}/audio")
def job_audio(job_id: str, authorization: Optional[str] = Header(None)):
    _check_auth(authorization)
    job = _get_job(job_id)
    if job["status"] != "done" or not os.path.exists(job.get("audio_path", "")):
        raise HTTPException(status_code=409, detail=f"Job not ready (status={job['status']})")
    return FileResponse(job["audio_path"], media_type="audio/wav", filename=f"{job_id}.wav")


@app.delete("/jobs/{job_id}")
def delete_job(job_id: str, authorization: Optional[str] = Header(None)) -> dict:
    _check_auth(authorization)
    job = _get_job(job_id)
    if job["status"] == "running":
        raise HTTPException(status_code=409, detail="Job is running")
    path = job.get("audio_path")
    if path and os.path.exists(path):
        os.remove(path)
    JOBS.pop(job_id, None)
    return {"deleted": job_id}


# --------------------------------------------------------------------------- entry point
def _parse_args() -> argparse.Namespace:
    env = os.environ.get
    p = argparse.ArgumentParser(description="ACE-Step async job API for Colab L4")
    p.add_argument("--acestep-dir", default=env("ACESTEP_DIR", "/content/ACE-Step-1.5"))
    p.add_argument("--dit-model", default=env("ACESTEP_DIT_MODEL", "acestep-v15-sft"))
    p.add_argument("--lm-model", default=env("ACESTEP_LM_MODEL", "auto"))
    p.add_argument("--lm-backend", default=env("ACESTEP_LM_BACKEND", "pt"), choices=["pt", "vllm"])
    p.add_argument("--api-token", default=env("ACESTEP_API_TOKEN"))
    p.add_argument("--host", default="0.0.0.0")
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--offload-to-cpu", default="auto", choices=["auto", "true", "false"])
    p.add_argument("--mock", action="store_true", help="No GPU: serve a sine-wave WAV for testing")
    return p.parse_args()


def main() -> None:
    import uvicorn

    args = _parse_args()
    STATE["args"] = args
    _load_models(args)
    print(f"Serving on {args.host}:{args.port} (auth={'on' if args.api_token else 'off'}, mock={args.mock})")
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
