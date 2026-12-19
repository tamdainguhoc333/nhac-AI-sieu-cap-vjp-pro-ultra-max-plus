# nhạc AI siêu cấp vjp pro ultra max plus+++

Hệ thống **7 Skill Antigravity** chuyên sâu để sáng tác và sinh trực tiếp nhạc **Balada Romántica × Bolero Romántico (Bolero-Filin)** có giọng hát AI cục bộ bằng **ACE-Step 1.5** từ 1 hoặc nhiều file `.mp3` tham chiếu.

> **Lưu ý tên repository trên GitHub:** GitHub chỉ cho phép ký tự ASCII (`[A-Za-z0-9._-]`) trong đường dẫn URL, nên slug repository là `nhac-AI-sieu-cap-vjp-pro-ultra-max-plus`, tên hiển thị đầy đủ là **nhạc AI siêu cấp vjp pro ultra max plus+++**.

## Tính năng chính
- **Tầng 1 — 6 Skill quy chuẩn âm nhạc học (`skills/balada-bolero-*`):**
  1. `balada-bolero-lyric-structure`: Cấu trúc ca từ lai Balada × Bolero (`Yo – Tú`, chừa khoảng nghỉ cho Requinto/Piano).
  2. `balada-bolero-harmony`: Hòa âm 52 ô nhịp (*Bolero-Filin*, `dim7` bắc cầu, vay mượn điệu thức, *Line Cliché*, `V9sus4 → V7(b9,13)`).
  3. `balada-bolero-arrangement`: Phân vai Guitar Nylon, Requinto, Piano, Strings không chồng chéo dải tần.
  4. `balada-bolero-rhythm-section`: Khóa groove `4/4` ở `72–86 BPM` (Bass Bolero, Bongó *Martillo*, Maracas, Cross-stick).
  5. `balada-bolero-vocal-direction`: Chỉ đạo kỹ thuật thanh nhạc & diễn cảm.
  6. `balada-bolero-ai-prompt-qa`: Đóng gói Style/Exclude Prompt & kiểm duyệt QA 5 tiêu chí.
- **Tầng 2 — `balada-bolero-from-mp3` (v2.7):**
  - `analyze_mp3.py`: Trích xuất BPM, Key/Mode, động học, âm sắc từ 1 hoặc nhiều file MP3 thành `profile.json` (không sao chép giai điệu cũ).
  - `generate_vocal_track.py`: Sinh trực tiếp bài hát mới **có giọng hát AI** (mặc định tiếng Tây Ban Nha `es`, hỗ trợ đa ngôn ngữ) bằng **ACE-Step 1.5** cục bộ hoặc từ xa qua **Google Colab L4/T4 API** (`--api-url`, `--api-token`).
  - **Chế độ Google Colab L4/T4 API (v2.7):** Mở `skills/balada-bolero-from-mp3/colab/balada_bolero_colab_l4.ipynb` trên Colab (chọn **L4 GPU** hoặc **T4 GPU**), chạy 4 ô để nhận `API URL` và `API TOKEN` rồi nối về máy Windows (tự chọn `4B` trên L4 ≥ 20 GB / `1.7B` trên T4 < 20 GB; hậu kỳ Demucs, RVC, `faster-whisper`, FFmpeg vẫn chạy cục bộ). Xem hướng dẫn trực quan tại `docs/Huong_Dan_Balada_Bolero_Colab_L4.docx`.
  - **10 Preset giọng Nam / Nữ / Song ca:** `solis`, `jose`, `luismiguel`, `bohemio`, `female_warm`, `female_dramatic`, `female_intimate` (`modern`), `duet_mf`, `trio_male`.
  - **Chế độ Batch nạp model 1 lần:** Hỗ trợ `--count` + `--rotate-vocals` và `--batch-manifest <manifest.json>`, tự xuất `batch_summary.json`.
  - `compose_and_render.py`: Xuất thêm Standard MIDI Type 1 (`.mid`) và `_blueprint.md` cho DAW.

## Cài đặt nhanh
1. Copy 7 thư mục trong `skills/` vào `C:\Users\<User>\.gemini\config\skills\`.
2. Cài sẵn **ACE-Step 1.5** (ví dụ tại `D:\ACE Step`) và `ffmpeg` trong `PATH`.
3. Chạy thử:
   ```bash
   python skills/balada-bolero-from-mp3/scripts/generate_vocal_track.py --list-vocals
   python skills/balada-bolero-from-mp3/scripts/generate_vocal_track.py --profile profile.json --lyrics-file lyrics.txt --out-dir output --name bai_moi --count 4 --rotate-vocals "solis,female_warm,jose,duet_mf"
   ```
