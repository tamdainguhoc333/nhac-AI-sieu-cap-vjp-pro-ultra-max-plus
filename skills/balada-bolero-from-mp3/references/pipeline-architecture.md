# Kiến trúc Pipeline MP3-to-Vocal-Track Nội bộ (v2.6)

## 1. Bộ phân tích âm thanh (`scripts/analyze_mp3.py`)
- **Giải mã an toàn:** Ưu tiên `librosa.load(sr=22050, mono=True, duration=120s)`; tự động chuyển sang `ffmpeg -> wav` tạm nếu gặp định dạng đặc biệt.
- **Chuẩn hóa Tempo:** Áp dụng quy tắc chia/nhân quãng 8 (`octave folding`) để đưa tempo về dải thực tế của Balada–Bolero (`66 – 96 BPM`).
- **Nhận diện Giọng & Điệu tính:** Tính `chroma_cqt` trung bình và đối chiếu tương quan Krumhansl-Schmuckler trên cả 12 cung Trưởng/Thứ.
- **Đánh giá Sắc thái & Âm sắc:** Tính tỷ lệ động học `RMS p90 / p10` để phân loại `intimate` (< 3.5) hoặc `dramatic` (>= 3.5), cùng `spectral_centroid` để đánh giá độ ấm.

## 2. Bộ sinh nhạc có giọng hát AI (`scripts/generate_vocal_track.py` — ACE-Step 1.5)
- **Runtime tự động:** Tự động phát hiện và chuyển tiếp sang `D:\ACE Step\python_embeded\python.exe` (PyTorch + CUDA) mà không cần cài thêm thư viện vào Python toàn cục.
- **Bộ Preset Giọng Hát Đa Dạng:** Hỗ trợ 10 preset (`solis`, `jose`, `luismiguel`, `bohemio`, `female_warm`, `female_dramatic`, `female_intimate`, `modern`, `duet_mf`, `trio_male`) phủ đủ giọng Nam, Nữ và Song/Tam ca.
- **Chế độ Batch Nạp Model 1 Lần:** Hỗ trợ `--count` + `--rotate-vocals` (xoay vòng preset & seed) và `--batch-manifest` (danh sách JSON từng bài riêng biệt về lời, giọng, BPM, tone). Khởi tạo `AceStepHandler` và `LLMHandler` một lần duy nhất, giải phóng cache (`torch.cuda.empty_cache()`) giữa các bài và xuất `batch_summary.json`.
- **Độ dài linh hoạt & Bố cục 5 phần (`v2.3`):**
  - `--duration auto` (mặc định) gửi `duration=-1.0` và `use_cot_metas=True` (vẫn khóa sẵn `bpm`, `keyscale`, `timesignature`, `caption`, `vocal_language`) để 5Hz LM tự quyết định thời lượng tự nhiên theo lời nhạc; ngoài ra hỗ trợ `--duration 3:18` / `--duration 198` hoặc `--duration-range 155-235` (tự tránh bội số tròn 30s).
  - `--structure-preset classic_break` (mặc định) chèn chỉ dẫn phối khí: intro ngắn ~5s → hát phần 1 → đoạn nghỉ nhạc cụ (requinto + piano ~15s không lời) → hát phần 2 cao trào → outro nhạc cụ ~8s.
- **Tối ưu chất giọng 4 lớp (`v2.5.1`):**
  1. **SFT Deep Tuning:** `--quality studio` dùng **`acestep-v15-sft`** với **`60` bước khuếch tán**, solver **`ode`** (mặc định an toàn — tránh lỗi upstream ACE-Step khiến `sde` + `shift!=1.0` gây rè/nhiễu tĩnh), **`cfg_interval_end=1.0`**, `use_adg=True`, `guidance_scale=7.0`, `shift=3.0` (chọn `--quality fast` để dùng `acestep-v15-turbo` 8 bước `ode`).
  2. **5Hz LM tự chọn theo số bài (`--lm-model auto`, v2.6):** chạy **1 bài** → **Chế độ 4** (`acestep-5Hz-lm-4B`, nếu đã tải); chạy **batch nhiều bài** (`--count > 1` / `--batch-manifest`) → **Chế độ 3** (`acestep-5Hz-lm-1.7B`). Luôn ghi đè được bằng `--lm-model 4b|1.7b|0.6b` hoặc tên checkpoint đầy đủ (kể cả ép Chế độ 4 cho batch).
  3. **Tách & Master riêng Vocal (`scripts/polish_vocal_stem.py`):** tách `vocals.wav` / `no_vocals.wav` bằng **Demucs (`htdemucs`)**, lọc de-ess/ấm/compressor/plate-reverb riêng cho track vocal (giữ nguyên độ sáng nhạc cụ), rồi mix lại xuất MP3 320 kbps (tắt bằng `--no-vocal-polish`).
  4. **Cổng RVC v2 tùy chọn (`--rvc-model`):** phủ giọng ca sĩ cố định lên `vocals.wav` cho bài solo (tự động bỏ qua đối với `duet_mf` và `trio_male`).
  - **Chống clipping / rè giọng:** `latent_rescale=0.95`, `normalization_db=-1.5`, mở rộng Negative Prompt chặn lỗi `metallic vocal, robotic voice, buzzing, clipping, distortion, harsh sibilance, digital artifacts, vocoder`, và tự động gấp BPM đồng thuận về dải hát tự nhiên Bolero-Filin (72–88 BPM, bỏ qua bằng `--keep-raw-bpm`).
- **Mô hình sử dụng:**
  - DiT: `acestep-v15-sft` (Studio, 45 bước) hoặc `acestep-v15-turbo` (Fast, 8 bước); `use_cot_caption=False`, `use_cot_language=False` để giữ nguyên BPM/Key/Language từ hồ sơ Balada–Bolero; `use_cot_metas=True` chỉ bật khi `--duration auto`.
  - 5Hz LM: `acestep-5Hz-lm-1.7B` chạy với `backend="pt"` (tránh pre-allocate KV cache của `vllm` trên GPU 8 GB VRAM).
- **Tối ưu 8 GB VRAM (RTX 3070 Laptop):**
  - Bật `offload_to_cpu=True` và `offload_dit_to_cpu=True` cho DiT và LM, tắt `compile_model` và `flash_attention`.
  - Cơ chế tự động fallback: nếu 5Hz LM gặp lỗi hoặc OOM, giải phóng VRAM (`torch.cuda.empty_cache()`) và chạy lại ở chế độ pure DiT turbo (`thinking=False`).
- **Bảo toàn nguyên tắc không sao chép giai điệu:** Luôn chạy `task_type="text2music"`; chỉ dùng `--ref-audio` (nếu có) với `audio_cover_strength=0.2` để gợi ý âm sắc nhẹ.
- **Hậu kỳ Audio:** Chuẩn hóa độ lớn `-1.0 dBFS` trong ACE-Step, sau đó xuất MP3 stereo 44.1 kHz / 320 kbps qua `ffmpeg -codec:a libmp3lame -b:a 320k`.
- **Xuất phụ đề khớp giọng hát (`scripts/export_synced_lyrics.py`):** Dùng `faster-whisper` (`small`, tự fallback CPU `int8` nếu CUDA gặp lỗi) căn chỉnh đơn điệu lời gốc với từ có mốc thời gian, nội suy khoảng trống, xuất `<ten_bai>.srt`, `<ten_bai>.lrc` và tùy chọn `<ten_bai>_bilingual.srt` song ngữ.

## 3. Bộ Sáng tác & Xuất MIDI DAW tùy chọn (`scripts/compose_and_render.py`)
- **Cấu trúc 52 ô nhịp (`4/4`):** `Intro (4)` → `Verse 1 (8)` → `Verse 2 (8)` → `Pre-Chorus (4)` → `Chorus (8)` → `Requinto Interlude (8)` → `Final Chorus (8)` → `Outro (4)`.
- **Hệ thống 6 Track (Standard MIDI Type 1, TPQN = 480):** `Nylon Guitar`, `Requinto Lead`, `Grand Piano`, `Upright Bass`, `Lush Strings`, `Bolero Percussion & Drums`.
- **Bộ tổng hợp DSP nội bộ:** Dùng `scipy.signal.lfilter` (Karplus-Strong + hài âm + reverb) khi cần bản phối không lời tham chiếu trên DAW.

## 4. Colab L4 Remote API (v2.7)
- **`scripts/colab_api_server.py`** (FastAPI): nạp `AceStepHandler` + `LLMHandler` một lần; VRAM ≥ 20 GB (L4) → `offload_to_cpu=False`, ngược lại tự bật offload. Hàng đợi job tuần tự bằng `threading.Lock`: `GET /health`, `POST /jobs` (202), `GET /jobs/{id}`, `GET /jobs/{id}/audio` (WAV), `DELETE /jobs/{id}`. Bearer token tùy chọn; `--mock` cho test không GPU.
- **Client (`generate_vocal_track.py --api-url`)**: bỏ qua torch/acestep cục bộ, gửi tham số sinh nhạc, poll mỗi 3 s, tải WAV rồi chạy `_finalize_track` dùng chung với chế độ cục bộ (Demucs `htdemucs` + RVC tùy chọn → MP3 320k → `.srt/.lrc` → `_vocal_meta.json` có `backend: remote_api`).
- Demucs tự dùng Python có `demucs` (hiện tại hoặc `D:\ACE Step\python_embeded`).
- Tunnel: Cloudflare Quick Tunnel (`cloudflared`) trong ô 4 của notebook; token sinh ngẫu nhiên mỗi phiên.
