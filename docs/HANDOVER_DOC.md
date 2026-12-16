# TÀI LIỆU BÀN GIAO DỰ ÁN: HỆ THỐNG SKILL TẠO NHẠC AI BALADA ROMÁNTICA × BOLERO ROMÁNTICO

---

## 1. TỔNG QUAN DỰ ÁN

### Mục đích chính (ĐÃ XÁC NHẬN)
Xây dựng một hệ thống **Skill chuyên biệt, có thể tái sử dụng** trong Antigravity nhằm tự động hóa quy trình tạo nhạc thể loại **Balada Romántica** (Ballad lãng mạn Tây Ban Nha / Mỹ Latin) kết hợp **Bolero Romántico** (Bolero tình ca cổ điển Cuba – Mexico) từ nguồn nghiên cứu chuyên sâu, tiến tới khả năng **nhận 1 hoặc nhiều file `.mp3` mẫu và xuất trực tiếp ra một bản nhạc hoàn toàn mới có cả nhạc nền lẫn giọng hát AI**.

### Vấn đề cần giải quyết & Kết quả cuối cùng mong muốn (ĐÃ XÁC NHẬN)
- **Vấn đề ban đầu:** Cần hệ thống hóa kiến thức âm nhạc học & thực hành chuẩn mực (hòa âm *Bolero-Filin*, tiết tấu Guitar/Requinto/Piano, Bass, Bongó *Martillo*, thanh nhạc) thành các quy trình/Skill để AI tạo nhạc đúng chất, không bị lai tạp sang Reggaeton/Trap/EDM/Salsa nhanh.
- **Yêu cầu mở rộng mới nhất (QUYẾT ĐỊNH MỚI NHẤT):** Người dùng muốn gửi **1 hoặc nhiều file `.mp3` tham chiếu** và AI tạo trực tiếp ra **1 bản nhạc hoàn toàn mới có giọng hát AI (AI singing vocal)**, chạy cục bộ trên máy mới có cấu hình cao hơn (do máy cũ chỉ có GPU GT 730 1 GB VRAM không chạy nổi mô hình sinh giọng hát AI cục bộ).

### Phạm vi công việc, đối tượng sử dụng & môi trường triển khai
- **Đối tượng sử dụng:** Cá nhân người dùng sản xuất nhạc AI (kết hợp DAW/MIDI và công cụ sinh nhạc/giọng hát AI).
- **Môi trường cũ (đã chạy thử nghiệm):** Windows, PowerShell 5.1, Python có sẵn `numpy`, `scipy`, `librosa`, `pydub`, `soundfile`, `ffmpeg`, `yt-dlp`; không có `mido`, `midiutil`, `fluidsynth`; GPU `NVIDIA GeForce GT 730 (1024 MiB)` — **không đủ cấu hình** để chạy mô hình sinh nhạc có giọng hát cục bộ.
- **Môi trường mới (CHƯA XÁC ĐỊNH cấu hình cụ thể):** Máy mới/phiên mới của người dùng có cấu hình mạnh hơn; AI ở phiên mới cần kiểm tra lại GPU/VRAM và các thư viện trước khi cài mô hình sinh giọng hát AI.

### Nguyên tắc & định hướng đã thống nhất (ĐÃ XÁC NHẬN)
1. **Không sao chép giai điệu hay ca từ cũ** từ file MP3 mẫu — chỉ trích xuất đặc trưng phong cách (Tempo, Key/Mode, năng lượng, sắc thái, âm sắc) để sáng tác bài mới hoàn toàn.
2. **Chạy nội bộ (Hướng B)** được người dùng ưu tiên lựa chọn trước đó thay vì phụ thuộc web bên ngoài; tuy nhiên nếu cần giọng hát AI chất lượng phòng thu thì có thể triển khai mô hình open-source cục bộ trên máy mới (nếu đủ VRAM) hoặc kết nối API/trình duyệt theo xác nhận của người dùng.
3. Toàn bộ Skill tuân thủ cấu trúc chuẩn của Antigravity (`~/.gemini/config/skills/<skill-name>/SKILL.md`, `references/`, `examples/`, `scripts/`).

---

## 2. KIẾN TRÚC VÀ CẤU TRÚC KỸ THUẬT

### Mô hình hoạt động tổng thể
Hệ thống hiện có **2 tầng**:
1. **Tầng 1 — Chuỗi 6 Skill sáng tác & đóng gói Prompt (SOP-01 → SOP-06):**
   `balada-bolero-lyric-structure` → `balada-bolero-harmony` → (`balada-bolero-arrangement` + `balada-bolero-rhythm-section` + `balada-bolero-vocal-direction`) → `balada-bolero-ai-prompt-qa`.
2. **Tầng 2 — Skill điều phối xử lý trực tiếp từ MP3 (Hướng B — Hiện chỉ xuất nhạc không lời):**
   `balada-bolero-from-mp3`:
   - `scripts/analyze_mp3.py`: Nhận 1 hoặc nhiều file `.mp3` → dùng `librosa` (+ fallback `ffmpeg`) trích xuất hồ sơ phong cách `profile.json`.
   - `scripts/compose_and_render.py`: Nhận `profile.json` → sáng tác bản nhạc không lời 52 ô nhịp (6 track) → xuất 3 tệp: `.mid` (Standard MIDI Type 1), `.mp3` (320 kbps DSP nội bộ hoặc FluidSynth nếu có `.sf2`), và `_blueprint.md`.

### Cấu trúc thư mục đã cài đặt trên máy cũ (ĐÃ XÁC NHẬN)
Tất cả 7 Skill được cài tại thư mục cấu hình toàn cục: `C:\Users\HUNG MUOT\.gemini\config\skills\`

```text
C:\Users\HUNG MUOT\.gemini\config\skills\
├── balada-bolero-lyric-structure\
│   ├── SKILL.md
│   ├── references\lyric-structure-guide.md
│   └── examples\lluvia-en-tu-ausencia-lyrics.md
├── balada-bolero-harmony\
│   ├── SKILL.md
│   ├── references\harmony-formulas.md
│   └── examples\d-major-chord-map.md
├── balada-bolero-arrangement\
│   ├── SKILL.md
│   ├── references\instrument-roles-techniques.md
│   └── examples\arrangement-blueprint-example.md
├── balada-bolero-rhythm-section\
│   ├── SKILL.md
│   ├── references\rhythm-patterns-catalog.md
│   └── examples\groove-sheet-78bpm.md
├── balada-bolero-vocal-direction\
│   ├── SKILL.md
│   ├── references\vocal-techniques-archetypes.md
│   └── examples\vocal-direction-script.md
├── balada-bolero-ai-prompt-qa\
│   ├── SKILL.md
│   ├── references\ai-prompt-qa-rubric.md
│   └── examples\suno-udio-ready-package.md
└── balada-bolero-from-mp3\
    ├── SKILL.md
    ├── scripts\analyze_mp3.py
    ├── scripts\compose_and_render.py
    ├── references\pipeline-architecture.md
    └── examples\sample-workflow-run.md
```

### Tiêu chuẩn, định dạng & quy ước đang dùng (ĐÃ XÁC NHẬN)
- **YAML Frontmatter trong `SKILL.md`:** Bắt buộc có `name` (khớp chính xác tên thư mục, chữ thường nối bằng gạch ngang) và `description` (mô tả kích hoạt rõ ràng, đa dòng dùng `>-`).
- **Liên kết nội bộ Skill:** Dùng đường dẫn tương đối `./references/...`, `./examples/...`, `./scripts/...` (Progressive Disclosure theo chuẩn `agy-customizations`).
- **Định dạng MIDI:** Standard MIDI File (SMF) Type 1, `TPQN = 480`, 7 track (Track 0 Tempo/Time Signature `4/4` + 6 track nhạc cụ GM: Ch0 `Nylon Guitar` Prog 24, Ch1 `Requinto Lead` Prog 24, Ch2 `Grand Piano` Prog 0, Ch3 `Upright Bass` Prog 32, Ch4 `Lush Strings` Prog 48, Ch9 `Bolero Percussion & Drums`).
- **Định dạng Audio:** Stereo 44.1 kHz, 16-bit PCM tạm → nén MP3 320 kbps bằng `ffmpeg -codec:a libmp3lame -b:a 320k`.
- **Encoding:** Bắt buộc UTF-8 (`encoding="utf-8"`, `sys.stdout.reconfigure(encoding="utf-8")`) cho tiếng Việt và tiếng Tây Ban Nha.

---

## 3. NHỮNG GÌ ĐÃ THỰC HIỆN

### Các hạng mục đã hoàn thành (ĐÃ XÁC NHẬN)
1. **Nghiên cứu 30 video YouTube chuyên môn:** Dùng `yt-dlp` tìm và kiểm chứng 30 video thực tế thuộc 6 nhóm (Hòa âm/Lý thuyết, Guitar, Requinto, Piano, Thanh nhạc, Bass/Bộ gõ/Trống).
2. **Trích xuất phụ đề & tổng hợp cơ sở tri thức:**
   - Trích xuất thành công phụ đề gốc `es-orig` của **29/30 video** (duy nhất video `#14` `E6IyPTrWPfs` không có dữ liệu phụ đề).
   - Loại bỏ trùng lặp, trích dẫn chéo `[#1]`–`[#30]`, tạo tài liệu `balada_bolero_knowledge_base.md`.
3. **Chuyển hóa thành 6 Quy trình SOP (SOP-01 → SOP-06):**
   - Tạo tài liệu `balada_bolero_ai_workflows.md` với đủ 5 phần/SOP (Mục tiêu, Đầu vào, Các bước, Tiêu chuẩn đầu ra, Ví dụ thực tế xuyên suốt trên bài mẫu *"Lluvia en Tu Ausencia"*, `D Major`, `78 BPM`, `4/4`).
4. **Cài đặt 6 Skill chuyên biệt (`balada-bolero-*`):**
   - Tạo đủ 18 tệp (6 `SKILL.md`, 6 `references/`, 6 `examples/`) tại `C:\Users\HUNG MUOT\.gemini\config\skills\`, đã kiểm tra tự động: `ALL_VERIFIED: True`.
5. **Xây dựng, cài đặt và kiểm thử Skill `balada-bolero-from-mp3` (Hướng B):**
   - Viết bộ phân tích `analyze_mp3.py` và bộ sáng tác + tổng hợp MIDI/DSP `compose_and_render.py` không phụ thuộc thư viện MIDI ngoài.
   - Kiểm thử end-to-end thành công (`seed_track` → `analyze_mp3.py` → `new_original_track.mid/.mp3`).
6. **Chạy thực tế trên 3 file MP3 do người dùng tải lên:**
   - Phân tích 3 file MP3 thật → thu được hồ sơ tổng hợp: `D Minor | 86.1 BPM | intimate | balanced`.
   - Xuất thành công: `balada_bolero_moi.mid` (`22,107` bytes), `balada_bolero_moi.mp3` (`5,920,435` bytes), `balada_bolero_moi_blueprint.md` (52 ô nhịp `D Minor`).

### Quyết định kỹ thuật đã chốt & Phương án đã loại bỏ
- **Đã chốt:** Tự viết bộ xuất MIDI Type 1 bằng Python thuần + bộ tổng hợp DSP bằng `scipy.signal.lfilter` (Karplus-Strong cho Guitar/Requinto, hài âm cho Piano/Bass/Strings, bộ lọc băng thông cho Bongó/Maracas/Cross-stick) để tránh lỗi thiếu `mido`/`fluidsynth`.
- **Đã loại bỏ trên máy cũ:** Cài đặt mô hình sinh giọng hát AI cục bộ (ACE-Step / DiffRhythm / YuE) trên máy cũ vì GPU chỉ có **NVIDIA GeForce GT 730 (1 GB VRAM)**. **Lưu ý:** Phương án này **CÓ THỂ MỞ LẠI** trên máy mới nếu máy mới có GPU đủ VRAM (8–16+ GB).

---

## 4. TRẠNG THÁI HIỆN TẠI

- **Giai đoạn hiện tại:** Đã hoàn thiện 100% hạ tầng kiến thức, 6 Skill sáng tác/prompt và Skill xuất nhạc nền không lời từ MP3 (`balada-bolero-from-mp3`). **Đang chuyển sang giai đoạn nâng cấp cốt lõi: tích hợp khả năng TẠO TRỰC TIẾP GIỌNG HÁT AI (AI Singing Vocal)** vào quy trình tạo nhạc từ MP3.
- **Phần đã hoàn thiện (ĐÃ XÁC NHẬN):**
  - 6 Skill `balada-bolero-*` (lời, hòa âm, phối khí, nhịp điệu, thanh nhạc, đóng gói prompt QA).
  - Skill `balada-bolero-from-mp3` (phân tích MP3 → xuất `.mid` + `.mp3` không lời + `_blueprint.md`).
- **Phần chưa hoàn thiện / Đang dừng lại (ĐANG THỰC HIỆN):**
  - Chưa có module tự động sinh **lời bài hát + giọng ca sĩ AI** trực tiếp ra file `.mp3` hoàn chỉnh.
  - Cuộc hội thoại dừng ngay sau khi phát hiện máy cũ chỉ có GT 730 (1 GB VRAM) và người dùng quyết định chuyển sang phiên/máy mới có cấu hình đủ mạnh.
- **Việc cần làm NGAY TIẾP THEO ở phiên mới:**
  1. Kiểm tra phần cứng máy mới (GPU/VRAM, ổ cứng trống, Python/CUDA/PyTorch).
  2. Chốt engine sinh nhạc có giọng hát AI phù hợp với máy mới (ví dụ: mô hình cục bộ như **ACE-Step**, **YuE**, **DiffRhythm**, hoặc **HeartMuLa** nếu có GPU RTX ≥ 8–16 GB VRAM; hoặc kết nối **API/Cloud** nếu người dùng chọn).
  3. Tích hợp bước **tự động viết lời + sinh giọng hát AI** trực tiếp vào Skill `balada-bolero-from-mp3` (kết hợp đầu ra phân tích `profile.json` + quy chuẩn của 6 Skill `balada-bolero-*`).

---

## 5. CHI TIẾT SKILL / PLUGIN

### A. Danh sách 6 Skill nền tảng (SOP-01 → SOP-06)

1. **`balada-bolero-lyric-structure`**
   - *Mục đích:* Thiết kế cấu trúc lai Bolero A–B × Balada (Intro, Verse 1–2, Pre-Chorus, Chorus, Requinto Interlude, Final Chorus, Outro) và viết ca từ thi ca Tây Ban Nha / Việt.
   - *Quy tắc bắt buộc:* Ngôi xưng trực tiếp `Tôi – Em` (`Yo – Tú`), không dùng từ lóng, chừa khoảng nghỉ 2–4 phách cuối mỗi 2 câu ở Verse cho Requinto/Piano, bắt buộc đổi sắc thái tâm lý (*subtexto*) khi điệp khúc lặp lại.
2. **`balada-bolero-harmony`**
   - *Mục đích:* Lập bản đồ hợp âm 52 ô nhịp theo màu sắc *Bolero-Filin* × *Balada Romántica*.
   - *Công thức cốt lõi:*
     - Vòng gốc: `I–vi–ii–V`, `I–iii–vi–V`, `i–iv–V7–i`, `Imaj7–ii7–iii7–biii7–ii7–V7–IV–V–I`.
     - Thủ pháp bắt buộc: nâng cấp hợp âm 4–5 nốt (`maj7/9`, `m7/9`, `sus4`), đổi hợp âm mỗi 2 phách (*ritmo armónico*), `dim7` bắc cầu (`Imaj9–#Idim7–ii7` hoặc `I/3rd–bIIIdim7–ii7`), vay mượn điệu thức Aeolian (`ivm7–bVII9 → iii7`), giải quyết át kép (`V9sus4 → V7(b9,13)`), *Line Cliché* bass đi xuống ở Verse 2 (`I → Imaj7/7th → vi7 → I/5th`), nội suy át (*interpolaciones*).
3. **`balada-bolero-arrangement`**
   - *Mục đích:* Phân vai nhạc cụ không chồng chéo dải tần.
   - *Quy tắc bắt buộc:*
     - Guitar Nylon: Balada arpeggio (`p-i-m-a-m-i` ở Verse, `[p+m]-i-a-m-i-a-m` ở Chorus) và Bolero Arpeggio (`p-i-m-a-p-[ima]-p(phụ)-[ima]`).
     - Requinto (cao hơn guitar 1 quãng 4): Chỉ chơi Intro, Interlude và khoảng nghỉ cuối câu hát (quãng 3/6 song song, chập 2 dây kiểu *Los Panchos*, chạy dây buông kiểu *Gilberto Puente*, bồi âm phím 12).
     - Piano: Tay trái `1–5–8` (bỏ quãng 3) ở Balada; `Gốc (trắng) – Bậc 5 (2 đen)` + tay phải đánh phách nghịch (*contratiempo*) ở Bolero; *text painting* chỉ lấp khoảng nghỉ; nốt giai điệu nằm trên cùng thế đảo.
4. **`balada-bolero-rhythm-section`**
   - *Mục đích:* Khóa groove `4/4` ở `72–86 BPM`.
   - *Công thức cốt lõi:*
     - Bass: Palm Mute giả lập contrabass; Verse 1 đánh nốt trắng (`Gốc – Bậc 5`); Verse 2 & Chorus đánh chuẩn Bolero `Đen chấm dôi – Đen chấm dôi – Móc đơn`, thêm *ghost note* và câu nối bán cung `I → V`.
     - Bộ gõ Latin: Bongó **Martillo de Bolero** (có *repique* giữa phách 1–2, *redoble obligado* cuối Pre-Chorus), Maracas 8 móc đơn (Phải–Trái), Güiro `1 dài + 2 ngắn`.
     - Drum Kit (chỉ vào từ Pre-Chorus/Chorus): Hi-hat 8 móc đơn nhẹ, Snare `cross-stick` phách 2 & 4, Kick đảo phách `1, 2&, 3&`.
5. **`balada-bolero-vocal-direction`**
   - *Mục đích:* Chỉ đạo kỹ thuật thanh nhạc & gắn vocal cues cho giọng hát AI.
   - *Quy tắc bắt buộc:* Đặt âm thanh ấm (*paladar blando* nâng nhẹ), chuẩn bán cung (*semitones*), *glissando/legato*, *vibrato* có chủ đích cuối câu ngân, *rubato*, tương phản động học (Verse thì thầm/breathy → Chorus giọng ngực đầy). 4 hình mẫu: **Javier Solís** (mượt như nhung), **José José** (tương phản pianissimo–forte cực đoan + vibrato cực nhanh), **Luis Miguel** (năng động + vibrato kép/tiến triển), **Đương đại** (Lafourcade/Mon Laferte — thả lỏng khẩu hình, giữ cột hơi).
6. **`balada-bolero-ai-prompt-qa`**
   - *Mục đích:* Đóng gói Style Prompt (150–200 ký tự tiếng Anh), Exclude Prompt, Lyrics + Meta-Tags và QA 5 tiêu chí.
   - *Style Prompt mẫu chuẩn đã thống nhất:*
     ```text
     Romantic Latin Ballad, Classic Bolero-Filin, 78 BPM, 4/4, nylon acoustic guitar arpeggio, requinto guitar fills, warm grand piano, upright bass, soft bongo martillo, subtle maracas, expressive male baritone, lush strings
     ```
   - *Exclude / Negative Prompt chuẩn:*
     ```text
     reggaeton, trap, EDM, fast salsa, heavy rock drums, distorted guitar, auto-tune, harsh synth
     ```

### B. Skill điều phối từ MP3: `balada-bolero-from-mp3`
- **YAML Frontmatter chuẩn:**
  ```yaml
  ---
  name: balada-bolero-from-mp3
  description: >-
    Phân tích 1 hoặc nhiều file MP3 tham chiếu (tempo, giọng, sắc thái, âm sắc) ngay
    trên máy và tự động sáng tác một bản nhạc không lời Balada Romántica × Bolero Romántico
    mới hoàn toàn, xuất trực tiếp file MIDI đa track (.mid), file MP3 320kbps (.mp3)
    và bản đồ hợp âm (_blueprint.md). Sử dụng khi người dùng gửi file MP3 mẫu và muốn
    tạo trực tiếp ra bản phối nhạc mới trên máy (không cần API ngoài).
  ---
  ```
- **Cách gọi CLI hiện tại:**
  1. `python ./scripts/analyze_mp3.py --inputs "<file1.mp3>" "<file2.mp3>" --out "<out_dir>/profile.json"`
     - Chuẩn hóa BPM về dải `66–96 BPM` bằng octave folding; nhận diện Key/Mode bằng Krumhansl-Schmuckler `chroma_cqt`; phân loại `intimate` (< 3.5) / `dramatic` (>= 3.5) theo `RMS p90/p10`.
  2. `python ./scripts/compose_and_render.py --profile "<out_dir>/profile.json" --out-dir "<out_dir>" --name "<ten_bai>" --seed 2026 [--key D --mode Major|Minor --bpm 78 --soundfont path.sf2]`
     - Xuất 3 tệp: `<name>.mid`, `<name>.mp3`, `<name>_blueprint.md`.
- **Hạn chế còn tồn tại & Hướng nâng cấp bắt buộc ở phiên mới:**
  - **Hạn chế 1:** Chỉ xuất nhạc cụ không lời (DSP/MIDI), **chưa sinh được giọng hát AI**.
  - **Hạn chế 2:** Chất lượng âm thanh DSP nội bộ chỉ ở mức demo (có thể nâng cấp bằng SoundFont `.sf2` + FluidSynth hoặc thay thế hoàn toàn bằng mô hình sinh nhạc+giọng hát AI cục bộ như **ACE-Step / YuE / DiffRhythm** trên máy mới).
  - **Hạn chế 3:** Chưa tự động gọi quy trình viết lời (`balada-bolero-lyric-structure` + `balada-bolero-vocal-direction`) để cấp lyrics + tags trực tiếp cho mô hình sinh giọng hát AI.

---

## 6. LỖI, VẤN ĐỀ VÀ KINH NGHIỆM

1. **Giới hạn phần cứng máy cũ (CHƯA GIẢI QUYẾT — Lý do chuyển phiên):**
   - GPU `NVIDIA GeForce GT 730 (1 GB VRAM)` không thể chạy bất kỳ mô hình sinh giọng hát AI cục bộ nào (cần ≥ 8–16 GB VRAM).
2. **Lỗi escape dấu nháy kép trong Windows PowerShell 5.1 (ĐÃ KHẮC PHỤC):**
   - Chạy `python -c "..."` có chuỗi phức tạp bị lỗi cú pháp PowerShell. *Kinh nghiệm:* Luôn dùng PowerShell single-quoted here-string `@' ... '@ | python -` hoặc chạy file `.py` trực tiếp.
3. **Trùng lặp dòng trong phụ đề `.vtt` của YouTube (ĐÃ KHẮC PHỤC):**
   - Auto-caption YouTube lặp dòng qua các cue gối nhau và có thẻ `<00:00:...>`. Cần lọc thẻ và khử trùng lặp dòng liền kề.
4. **Rate-limit YouTube 429 khi tải `.info.json` (ĐÃ XỬ LÝ):**
   - Khi tải song song bằng `yt-dlp`, phải giới hạn `max_workers <= 4` và thêm `--sleep-requests 1`. Video `#14` (`E6IyPTrWPfs`) không có phụ đề nên không suy diễn nội dung.
5. **Tốc độ tổng hợp âm thanh Karplus-Strong trong Python (ĐÃ TỐI ƯU):**
   - Dùng vòng lặp Python từng sample rất chậm; chuyển sang `scipy.signal.lfilter` chạy ở tầng C giúp render bản nhạc 52 ô nhịp (~2 phút 40 giây, stereo 44.1 kHz) trong ~37–40 giây trên CPU.

---

## 7. NHỮNG ĐIỀU ĐÃ THỐNG NHẤT VÀ QUY TẮC LÀM VIỆC

- **Ngôn ngữ giao tiếp:** Tiếng Việt rõ ràng, súc tích, thực tế (giữ nguyên thuật ngữ âm nhạc chuyên môn và các thẻ Prompt tiếng Anh cho AI tạo nhạc).
- **Kỳ vọng của người dùng (ĐÃ XÁC NHẬN):**
  - Ưu tiên giải pháp **tạo trực tiếp ra sản phẩm chạy được**, không chỉ dừng ở lý thuyết hay chỉ trả về văn bản lời bài hát.
  - Mục tiêu cuối cùng là **gửi 1 hoặc nhiều file MP3 mẫu → AI tạo trực tiếp ra 1 bản nhạc mới hoàn toàn CÓ GIỌNG HÁT AI**.
  - Mong muốn đóng gói mọi quy trình thành **Skill tái sử dụng** đúng chuẩn Antigravity.
- **Quy tắc kỹ thuật bắt buộc:**
  - Không bịa nguồn, không sao chép giai điệu cũ từ MP3 mẫu.
  - Không tự ý quay lại phương án "chỉ xuất MIDI/nhạc không lời" như kết quả cuối cùng, vì người dùng đã xác nhận rõ là muốn **tạo trực tiếp giọng hát AI**.
  - Kiểm tra cấu hình máy mới trước khi chọn và cài mô hình AI cục bộ.

---

## 8. DANH SÁCH CÔNG VIỆC CÒN LẠI (THEO THỨ TỰ ƯU TIÊN)

1. **[ƯU TIÊN 1 — LÀM NGAY]** Kiểm tra cấu hình máy mới (GPU/VRAM, CUDA, dung lượng ổ cứng, đường dẫn `~/.gemini/config/skills/` xem 7 Skill đã được copy sang máy mới chưa).
2. **[ƯU TIÊN 2 — LÀM NGAY]** Chọn và cài đặt engine sinh bài hát **có giọng hát AI** phù hợp với máy mới:
   - *Nếu GPU ≥ 8–16 GB VRAM (RTX):* Cài đặt mô hình mã nguồn mở chạy cục bộ hỗ trợ **Lyrics + Style Prompt + Audio Reference** (như **ACE-Step**, **DiffRhythm**, **YuE**, hoặc **HeartMuLa**).
   - *Nếu người dùng muốn dùng Cloud API:* Tích hợp API Key vào script.
3. **[ƯU TIÊN 3 — ĐANG DANG DỞ]** Nâng cấp Skill `balada-bolero-from-mp3` thành phiên bản v2 (hỗ trợ Vocal):
   - Pipeline mới: `MP3 mẫu → analyze_mp3.py (profile.json) → Tự động viết lời + Meta-Tags (theo balada-bolero-lyric-structure & vocal-direction) → Gọi engine sinh nhạc có giọng hát AI → Xuất thẳng file .mp3 hoàn chỉnh có ca sĩ hát (+ tùy chọn .mid & _blueprint.md)`.
4. **[ƯU TIÊN 4 — KIỂM THỬ]** Chạy thử nghiệm end-to-end với 3 file MP3 mẫu của người dùng (hoặc file MP3 mới người dùng cung cấp) và kiểm duyệt chất lượng theo 5 tiêu chí QA trong `balada-bolero-ai-prompt-qa`.
5. **[CÂU HỎI CÒN BỎ NGỎ — CHƯA XÁC ĐỊNH]**
   - Cấu hình GPU/VRAM chính xác của máy mới là gì?
   - Người dùng muốn giọng hát AI hát **tiếng Tây Ban Nha**, **tiếng Việt**, hay **tùy chọn theo từng bài**?
   - Người dùng có mang 7 thư mục Skill cũ và 3 file MP3 mẫu sang máy mới chưa?

---

## 9. TÀI LIỆU VÀ DỮ LIỆU QUAN TRỌNG

> **Lưu ý quan trọng:** Phiên mới trên máy mới **KHÔNG tự động truy cập được** các file cục bộ dưới đây trừ khi người dùng sao chép sang máy mới hoặc tải lại.

### Các tệp đã tạo ở phiên cũ (bản mới nhất)
- **Thư mục 7 Skill toàn cục:** `C:\Users\HUNG MUOT\.gemini\config\skills\balada-bolero-*` (gồm 7 thư mục: `lyric-structure`, `harmony`, `arrangement`, `rhythm-section`, `vocal-direction`, `ai-prompt-qa`, `from-mp3`).
- **Tài liệu tri thức & SOP (trong artifact phiên cũ):**
  - `balada_bolero_knowledge_base.md` (tổng hợp từ 29/30 phụ đề YouTube).
  - `balada_bolero_ai_workflows.md` (6 quy trình SOP-01 → SOP-06).
- **Kết quả chạy thử trên 3 file MP3 mẫu của người dùng (tại `C:\Users\HUNG MUOT\.gemini\antigravity\scratch\balada_bolero_output\`):**
  - `profile.json`:
    - File 1 (`59.8s`): `D Major`, `92.3 BPM` (raw `184.6`), `warm`, `intimate` — Trío Bolero-Ranchero, Requinto quãng 3/6 song song, song ca nam (*"No hay día como aquel día..."*).
    - File 2 (`~3:07`): `D Minor`, `71.8 BPM` (raw `143.6`), `balanced`, `intimate` — Balada Romántica (*"Cuando la noche te pese en el alma..."*), nylon guitar + strings + brass + giọng nam trung.
    - File 3 (`~5:55`): `D Minor`, `86.1 BPM`, `balanced`, `dramatic` (`dynamic_ratio 3.51`) — Balada × Bolero kịch tính (*"Bendita sea la mujer..."*), nylon guitar solo + dàn dây + trống đầy + giọng nam nội lực.
    - **Consensus:** `D Minor | 86.1 BPM | intimate | balanced | Balada Romántica × Bolero-Filin`.
  - `balada_bolero_moi.mid` (`22,107` bytes), `balada_bolero_moi.mp3` (`5,920,435` bytes), `balada_bolero_moi_blueprint.md` (52 ô nhịp `D Minor`: Intro `Dm9|Gm7|Em7b5|A9sus4–A7(b9)`, Verse 1 `Dm9|Gm7|A7(b9)|Dm7|Bbmaj7|C9|Em7b5|A7(b9)`, Verse 2 có bass đi xuống `Dm7|Dm7/C|Bbmaj7|A7(b9)|Gm9|Em7b5|A9sus4|A7(b9)`, Pre-Chorus `Gm7|C9|Fmaj7|A9sus4`, Chorus `Dm9|Gm7|C9|Fmaj7|Bbmaj7|Em7b5|A7(b9)|Dm9`, Outro `Gm7|Em7b5|A7(b9)|Dm9`).

### Dữ liệu phiên mới cần người dùng cung cấp lại (nếu đổi sang máy mới)
1. Sao chép thư mục 7 Skill `C:\Users\HUNG MUOT\.gemini\config\skills\balada-bolero-*` sang máy mới (hoặc yêu cầu AI phiên mới tái tạo lại dựa trên Mục 5 của tài liệu này).
2. Tải lại 3 file MP3 mẫu (hoặc các file MP3 mẫu mới).
3. Cho biết ngôn ngữ lời hát mong muốn (Tây Ban Nha / Việt) cho bản nhạc có giọng hát AI.

---

## 10. HƯỚNG DẪN TIẾP QUẢN CHO AI Ở PHIÊN MỚI

1. **Bối cảnh cần nắm chắc:** Người dùng đã hoàn tất khâu nghiên cứu âm nhạc học (30 video YouTube), đóng gói 6 Skill chuyên môn `balada-bolero-*` và 1 Skill `balada-bolero-from-mp3` chạy cục bộ (mới dừng ở mức xuất nhạc không lời MIDI + DSP MP3). Người dùng chuyển sang máy mới **vì mục tiêu duy nhất là có đủ cấu hình để AI tạo trực tiếp ra bản nhạc Balada–Bolero mới CÓ GIỌNG HÁT AI từ file MP3 mẫu**.
2. **Việc phải kiểm tra đầu tiên trước khi làm bất kỳ thay đổi nào:**
   - Kiểm tra hệ điều hành, GPU/VRAM (`nvidia-smi`), CUDA/PyTorch, ổ cứng trống và Python/FFmpeg trên máy mới.
   - Kiểm tra xem 7 Skill `balada-bolero-*` đã có trong `~/.gemini/config/skills/` trên máy mới chưa; nếu chưa có thì hỏi người dùng đã copy sang chưa hoặc đề xuất tái tạo nhanh.
3. **Quyết định & nguyên tắc phải giữ nguyên:**
   - Giữ trọn hệ thống quy chuẩn hòa âm (*Bolero-Filin*, `dim7`, `ivm–bVII9`, `9sus4→7b9`), phối khí (Guitar/Requinto/Piano/Bongó *Martillo* `72–86 BPM`), và thanh nhạc (4 hình mẫu Solís/José José/Luis Miguel/đương đại) đã nêu ở Mục 5.
   - Không sao chép giai điệu hay lời từ file MP3 mẫu.
4. **Những việc TUYỆT ĐỐI KHÔNG làm lại hoặc làm sai:**
   - Không mất thời gian nghiên cứu lại 30 video YouTube từ đầu.
   - Không đề xuất lại giải pháp chỉ xuất MIDI/DSP không lời làm đích cuối cùng.
   - Không cài đặt mô hình nặng mà chưa kiểm tra VRAM thực tế của máy mới.

---

## ĐIỂM TIẾP TỤC CHÍNH XÁC

- **Trạng thái cuối cùng:** Đã hoàn thiện 7 Skill (6 Skill quy chuẩn Balada–Bolero + 1 Skill `balada-bolero-from-mp3` tạo nhạc nền không lời từ MP3) và đã chạy thử thành công trên 3 file MP3 mẫu của người dùng (`D Minor`, `86.1 BPM`). Quá trình nâng cấp lên **tạo trực tiếp giọng hát AI cục bộ** bị chặn do máy cũ chỉ có `NVIDIA GeForce GT 730 (1 GB VRAM)`.
- **Hành động tiếp theo chính xác:** Trên máy mới, chạy kiểm tra cấu hình GPU/VRAM & trạng thái thư mục `~/.gemini/config/skills/`, sau đó chọn và tích hợp mô hình sinh nhạc có giọng hát AI phù hợp (ưu tiên chạy cục bộ như **ACE-Step / DiffRhythm / YuE** nếu đủ VRAM) vào Skill `balada-bolero-from-mp3` để xuất thẳng file `.mp3` hoàn chỉnh có giọng hát AI từ MP3 mẫu.

---

## LỆNH KHỞI ĐỘNG PHIÊN MỚI

*(Sao chép đoạn dưới đây kèm toàn bộ tài liệu bàn giao ở trên và dán vào phiên làm việc mới)*

```text
Tôi đang tiếp tục một dự án từ phiên làm việc trước trên máy mới có cấu hình cao hơn. Hãy đọc kỹ toàn bộ TÀI LIỆU BÀN GIAO DỰ ÁN bên dưới, không nghiên cứu lại từ đầu và không hỏi lại những quyết định đã chốt.

Sau khi đọc xong, hãy thực hiện ngay 3 việc theo đúng thứ tự:
1. Tóm tắt ngắn gọn (tối đa 5 dòng) những gì bạn đã nắm được và xác nhận mục tiêu hiện tại của tôi (nâng cấp Skill `balada-bolero-from-mp3` để tạo trực tiếp bản nhạc Balada Romántica × Bolero Romántico mới CÓ GIỌNG HÁT AI từ file MP3 mẫu).
2. Kiểm tra ngay cấu hình máy mới này (GPU, VRAM, dung lượng ổ cứng trống, Python/PyTorch/CUDA, FFmpeg) và kiểm tra xem thư mục `~/.gemini/config/skills/` đã có các Skill `balada-bolero-*` chưa.
3. Dựa trên cấu hình thực tế vừa đo được, đề xuất phương án tối ưu nhất để cài đặt và tích hợp mô hình sinh nhạc có giọng hát AI (ưu tiên chạy cục bộ nếu đủ VRAM) vào Skill `balada-bolero-from-mp3`, rồi chờ tôi xác nhận để triển khai ngay.
```
