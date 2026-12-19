---
name: balada-bolero-from-mp3
description: >-
  Phân tích 1 hoặc nhiều file MP3 tham chiếu (tempo, giọng, sắc thái, âm sắc) ngay
  trên máy và tự động sáng tác một hoặc nhiều bản nhạc Balada Romántica × Bolero Romántico
  mới hoàn toàn CÓ GIỌNG HÁT AI đa dạng Nam / Nữ / Song ca (mặc định tiếng Tây Ban Nha `es`)
  bằng ACE-Step 1.5 cục bộ, xuất trực tiếp file MP3 320kbps (`_vocal.mp3`) cùng tùy chọn
  chế độ batch, MIDI đa track (`.mid`) và bản đồ hợp âm (`_blueprint.md`).
---

# Balada-Bolero Local MP3-to-Vocal-Track Generator (v2.7)

## Mục tiêu
Nhận 1 hoặc nhiều tệp `.mp3` mẫu từ người dùng, trích xuất đặc trưng phong cách bằng `librosa`, tự động sáng tác lời mới hoàn toàn theo chuẩn `balada-bolero-lyric-structure` & `balada-bolero-vocal-direction`, và sinh trực tiếp **1 hoặc nhiều bản nhạc mới có giọng hát AI** (nạp model 1 lần cho chế độ batch) bằng **ACE-Step 1.5** cục bộ (`D:\ACE Step`):
1. `<ten_bai>_vocal.mp3` (Audio stereo 320 kbps, 44.1 kHz có giọng hát AI + phối khí Balada–Bolero).
2. `<ten_bai>.srt` & `<ten_bai>.lrc` (Lời bài hát khớp mốc thời gian thật theo giọng hát AI bằng `faster-whisper`, hỗ trợ thêm `<ten_bai>_bilingual.srt` song ngữ khi truyền `--translation-file`).
3. `<ten_bai>_vocal_meta.json` (Thông số sinh nhạc, Style Prompt, lời bài hát, hồ sơ phân tích) và `batch_summary.json` khi chạy nhiều bài.
4. *(Tùy chọn mở DAW)* `<ten_bai>.mid` + `<ten_bai>_blueprint.md` (Standard MIDI Type 1 & bản đồ hợp âm 52 ô nhịp).

## Dữ liệu cần cung cấp
- **Tệp tham chiếu:** 1 hoặc nhiều đường dẫn file `.mp3` (hoặc `.wav`, `.m4a`, `.flac`).
- **Tên bản nhạc đầu ra & Thư mục lưu** (mặc định lưu vào thư mục làm việc hoặc `scratch/`).
- **Ngôn ngữ giọng hát:** Mặc định **`es` (tiếng Tây Ban Nha)**; có thể đổi sang `vi` (tiếng Việt) hoặc ngôn ngữ khác qua `--lang`.

## Bảng hình mẫu giọng hát (`--vocal-style` / `--rotate-vocals`)
| Preset | Nhóm giọng | Đặc trưng phong cách |
|---|---|---|
| `solis` | Nam | Nam trầm ấm mượt như nhung (*Javier Solís*), hợp Bolero cổ điển chậm |
| `jose` | Nam | Nam trung–cao kịch tính *pianissimo → forte* (*José José*), vibrato nhanh |
| `luismiguel` | Nam | Nam cao sang trọng, năng động (*Luis Miguel*), Pop-Bolero hiện đại |
| `bohemio` | Nam | Nam trầm hơi khàn đêm khuya, mộc mạc gần gũi |
| `female_warm` | Nữ | Nữ trầm ấm sâu lắng (*Omara Portuondo / Rocío Dúrcal*), đậm chất Bolero-Filin |
| `female_dramatic` | Nữ | Nữ trung trữ tình nội lực (*Rocío Jurado*), cao trào Balada mạnh mẽ |
| `female_intimate` | Nữ | Nữ thanh nhẹ thì thầm đương đại (*Natalia Lafourcade / Mon Laferte*) *(alias: `modern`)* |
| `duet_mf` | Song ca | Song ca Nam – Nữ luân phiên solo và hòa bè điệp khúc quãng 3/6 |
| `trio_male` | Song/Tam ca | Hòa bè nam kiểu Trío Bolero (*Los Panchos*) quãng 3/6 |

Xem nhanh toàn bộ danh sách trên CLI:
```bash
python ./scripts/generate_vocal_track.py --list-vocals
```

## Quy trình thực hiện (v2.7)
1. **Phân tích các file MP3 mẫu** để tạo tệp hồ sơ phong cách `profile.json`:
   ```bash
   python ./scripts/analyze_mp3.py --inputs "<file1.mp3>" "<file2.mp3>" --out "<out_dir>/profile.json"
   ```
2. **Viết lời bài hát mới 100% + gắn Vocal Meta-Tags** (mặc định tiếng Tây Ban Nha `es`) theo chuẩn bố cục 5 phần (cấu trúc `classic_break`), lưu thành `<out_dir>/<ten_bai>_lyrics.txt` (không sao chép giai điệu hay ca từ từ MP3 mẫu):
   - `[Short Intro]` *(4–7 giây, guitar nylon & piano nhẹ, không lời)*
   - **Phần 1 có lời:** `[Verse 1]` → `[Pre-Chorus]` → `[Chorus]`
   - **Nhạc dạo nghỉ ngắt hơi (12–20 giây):** `[Instrumental Break]` + `[Requinto Guitar Solo]` *(không lời)*
   - **Phần 2 có lời:** `[Verse 2]` *(hoặc `[Bridge]`)* → `[Final Chorus]`
   - `[Instrumental Outro]` *(7–10 giây, guitar nylon & piano lắng dần, không lời)*
3. **Sinh bài hát có giọng hát AI cục bộ** bằng ACE-Step 1.5 (mặc định **`--quality studio`**: **LM tự động theo số bài — 1 bài dùng Chế độ 4 (`acestep-5Hz-lm-4B`, ~9 phút/bài), chạy batch (`--count > 1` hoặc `--batch-manifest` nhiều bài) dùng Chế độ 3 (`acestep-5Hz-lm-1.7B`, ~2m45s/bài)**; ép Chế độ 4 cho batch bằng `--lm-model 4b` (hoặc `1.7b` / `0.6b` / tên đầy đủ) + **`acestep-v15-sft` 60 bước, solver `ode`, `cfg_interval_end=1.0`, ADG, `shift=3.0`** + tách/master riêng giọng bằng **Demucs `htdemucs`** + cổng **RVC v2** tùy chọn qua `--rvc-model`):
   - **Tạo 1 bài (full 4 bước tối ưu chất giọng, độ dài tự nhiên, tự gấp BPM về dải 72–88 BPM):**
     ```bash
     python ./scripts/generate_vocal_track.py --profile "<out_dir>/profile.json" --lyrics-file "<out_dir>/<ten_bai>_lyrics.txt" --out-dir "<out_dir>" --name "<ten_bai>" --lang es --vocal-style jose --quality studio --duration auto --structure-preset classic_break --seed 2026
     ```
   - **Tùy chọn phủ giọng cố định bằng RVC v2 (bài solo; tự bỏ qua cho `duet_mf`/`trio_male`):**
     Thêm `--rvc-model "<voice.pth>" --rvc-index "<voice.index>" --rvc-pitch 0`.
   - **Tạo nhiều biến thể cùng lúc (mặc định Chế độ 3 / `1.7B`; thêm `--lm-model 4b` để ép Chế độ 4 cho cả batch; nạp model 1 lần, xoay vòng giọng & độ dài tự nhiên lẻ phút):**
     ```bash
     python ./scripts/generate_vocal_track.py --profile "<out_dir>/profile.json" --lyrics-file "<out_dir>/<ten_bai>_lyrics.txt" --out-dir "<out_dir>" --name "<ten_bai>" --count 4 --rotate-vocals "solis,female_warm,jose,duet_mf" --duration-range 155-235 --seed 2026
     ```
   - **Tạo hàng loạt bài khác nhau hoàn toàn lời + giọng + tempo qua `--batch-manifest <manifest.json>`:**
     ```bash
     python ./scripts/generate_vocal_track.py --profile "<out_dir>/profile.json" --batch-manifest "<out_dir>/manifest.json" --out-dir "<out_dir>"
     ```
   - **Xuất phụ đề song ngữ `.srt` / `.lrc` riêng (tùy chọn):**
     ```bash
     python ./scripts/export_synced_lyrics.py --audio "<out_dir>/<ten_bai>_vocal.mp3" --lyrics-file "<out_dir>/<ten_bai>_lyrics.txt" --translation-file "<out_dir>/<ten_bai>_vi.txt" --lang es
     ```
     *(Mặc định `generate_vocal_track.py` đã tự động xuất `<ten_bai>.srt` và `<ten_bai>.lrc`; thêm `--no-export-lyrics` nếu muốn bỏ qua).*
4. **Xuất thêm MIDI & Blueprint cho DAW (tùy chọn):**
   ```bash
   python ./scripts/compose_and_render.py --profile "<out_dir>/profile.json" --out-dir "<out_dir>" --name "<ten_bai>" --seed 101
   ```
5. **Kiểm duyệt QA:** Đối chiếu sản phẩm với 5 tiêu chí trong `balada-bolero-ai-prompt-qa`.
6. Tham khảo kiến trúc chi tiết tại [pipeline-architecture.md](./references/pipeline-architecture.md) và quy trình mẫu tại [sample-workflow-run.md](./examples/sample-workflow-run.md).

## Tiêu chuẩn đầu ra & Kiểm tra
- [ ] `profile.json` hợp lệ, có đủ `bpm` (66–96 BPM), `key`, `mode`, `arrangement_intensity`.
- [ ] File `<ten_bai>_vocal.mp3` tồn tại, dung lượng > 2 MB, stereo 44.1 kHz / 320 kbps, có giọng hát AI đúng ngôn ngữ (`es` mặc định) và đúng chất Balada–Bolero.
- [ ] File `<ten_bai>_vocal_meta.json` (và `batch_summary.json` nếu chạy nhiều bài) ghi nhận đầy đủ `caption`, `lyrics`, `bpm`, `keyscale`, `time_costs`.
- [ ] Không có từ khóa bị cấm (`reggaeton`, `trap`, `EDM`, `fast salsa`, `auto-tune`).

## Chế độ Colab L4 API (v2.7)
Sinh nhạc ACE-Step chạy trên Google Colab L4 (24 GB, không offload, sft + LM 4B); Demucs / RVC / Whisper / MP3 320k vẫn chạy cục bộ.
1. Mở `colab/balada_bolero_colab_l4.ipynb` trên Colab, chọn runtime **L4 GPU**, chạy 4 ô. Ô 4 in ra `API URL` và `API TOKEN`.
2. Trên máy Windows, thêm `--api-url` / `--api-token` (hoặc biến môi trường `ACESTEP_API_URL` / `ACESTEP_API_TOKEN`) vào mọi lệnh `generate_vocal_track.py`:
   ```bash
   python ./scripts/generate_vocal_track.py --api-url "https://xxx.trycloudflare.com" --api-token "<token>" --profile "<out_dir>/profile.json" --lyrics-file "<out_dir>/<ten_bai>_lyrics.txt" --out-dir "<out_dir>" --name "<ten_bai>" --lang es --vocal-style jose
   ```
   Hỗ trợ `--count`, `--batch-manifest`, `--ref-audio`, `--api-timeout` (mặc định 1200 s). Bỏ `--api-url` để quay về GPU cục bộ.
3. API là hàng đợi bất đồng bộ (`POST /jobs` → poll `GET /jobs/{id}` → tải `/audio`) để không bị Cloudflare cắt ở 100 s. Server tự test không GPU: `python scripts/colab_api_server.py --mock --port 18765 --api-token secret`.
