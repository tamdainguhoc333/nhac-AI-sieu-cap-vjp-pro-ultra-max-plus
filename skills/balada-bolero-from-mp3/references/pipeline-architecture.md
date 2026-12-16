# Kiến trúc Pipeline MP3-to-Vocal-Track Nội bộ (v2.2)

## 1. Bộ phân tích âm thanh (`scripts/analyze_mp3.py`)
- **Giải mã an toàn:** Ưu tiên `librosa.load(sr=22050, mono=True, duration=120s)`; tự động chuyển sang `ffmpeg -> wav` tạm nếu gặp định dạng đặc biệt.
- **Chuẩn hóa Tempo:** Áp dụng quy tắc chia/nhân quãng 8 (`octave folding`) để đưa tempo về dải thực tế của Balada–Bolero (`66 – 96 BPM`).
- **Nhận diện Giọng & Điệu tính:** Tính `chroma_cqt` trung bình và đối chiếu tương quan Krumhansl-Schmuckler trên cả 12 cung Trưởng/Thứ.
- **Đánh giá Sắc thái & Âm sắc:** Tính tỷ lệ động học `RMS p90 / p10` để phân loại `intimate` (< 3.5) hoặc `dramatic` (>= 3.5), cùng `spectral_centroid` để đánh giá độ ấm.

## 2. Bộ sinh nhạc có giọng hát AI (`scripts/generate_vocal_track.py` — ACE-Step 1.5)
- **Runtime tự động:** Tự động phát hiện và chuyển tiếp sang `D:\ACE Step\python_embeded\python.exe` (PyTorch + CUDA) mà không cần cài thêm thư viện vào Python toàn cục.
- **Bộ Preset Giọng Hát Đa Dạng:** Hỗ trợ 10 preset (`solis`, `jose`, `luismiguel`, `bohemio`, `female_warm`, `female_dramatic`, `female_intimate`, `modern`, `duet_mf`, `trio_male`) phủ đủ giọng Nam, Nữ và Song/Tam ca.
- **Chế độ Batch Nạp Model 1 Lần:** Hỗ trợ `--count` + `--rotate-vocals` (xoay vòng preset & seed) và `--batch-manifest` (danh sách JSON từng bài riêng biệt về lời, giọng, BPM, tone). Khởi tạo `AceStepHandler` và `LLMHandler` một lần duy nhất, giải phóng cache (`torch.cuda.empty_cache()`) giữa các bài và xuất `batch_summary.json`.
- **Mô hình sử dụng:**
  - DiT: `acestep-v15-turbo` (8 bước khuếch tán, `use_cot_metas=False`, `use_cot_caption=False`, `use_cot_language=False` để giữ nguyên BPM/Key/Language từ hồ sơ Balada–Bolero).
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
