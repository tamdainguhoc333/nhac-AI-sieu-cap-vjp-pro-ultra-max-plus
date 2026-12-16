---
name: balada-bolero-vocal-direction
description: >-
  Chỉ đạo kỹ thuật thanh nhạc và diễn cảm (placement, vibrato, semitones,
  glissando, rubato, dynamics) cho giọng hát AI theo hình mẫu Javier Solís,
  José José, Luis Miguel hoặc Pop-Bolero đương đại. Sử dụng khi cần viết
  vocal cues chi tiết cho từng đoạn lời bài hát trước khi đưa vào Suno hoặc Udio.
---

# Balada-Bolero AI Vocal Director

## Mục tiêu
Điều khiển AI tạo ra giọng hát giàu nội lực, cộng hưởng ấm và chuyển tầng cảm xúc tự nhiên đúng chuẩn Balada–Bolero, tránh giọng hát phẳng hoặc méo tiếng kỹ thuật số.

## Dữ liệu cần cung cấp
- **Chất giọng mục tiêu:** `Baritone` (Nam trung ấm), `Tenor` (Nam cao kịch tính), hoặc `Alto/Mezzo` (Nữ trầm nồng nàn).
- **Hình mẫu thanh nhạc (chọn 1 trong 4):**
  - *Javier Solís:* Mượt như nhung, chuyển giọng ngực–óc–hơi liền mạch, điềm tĩnh.
  - *José José:* Hơi dài, tương phản cực đoan từ thì thầm (*pianissimo*) sang bùng nổ, vibrato cực nhanh.
  - *Luis Miguel:* Năng động, hào hoa, dùng *vibrato kép / tiến triển* và giọng pha đầy đặn.
  - *Đương đại (Lafourcade / Mon Laferte):* Thả lỏng khẩu hình, hơi thở rõ, giọng pha tự sự.
- **Lời bài hát theo phân đoạn:** Từ `balada-bolero-lyric-structure`.

## Quy trình thực hiện
1. **Thiết lập vị trí âm thanh (*Placement*):** Chỉ định chất giọng ấm, tròn, vòm miệng mềm nâng nhẹ (*warm, rounded resonance, soft palate lifted*) hoặc hơi thở gần micro cho bản đương đại.
2. **Phân tầng sắc thái (*Dynamics Mapping*):**
   - *Verse 1:* Nhỏ, gần micro, pha hơi (*intimate, breathy voice, gentle vocal fry*).
   - *Verse 2 / Pre-Chorus:* Giọng pha rõ nét hơn, tăng dần độ căng (*warm mixed voice, building intensity*).
   - *Chorus:* Mở toàn bộ giọng ngực (*full chest voice, dramatic projection*), nhấn mạnh từ khóa cảm xúc.
3. **Gắn chỉ dẫn luyến láy & nhịp:** Yêu cầu chuẩn xác **bán cung** (*precise semitones*), dùng **glissando** mượt ở quãng nhảy rộng, đặt **vibrato có kiểm soát** ở cuối câu ngân dài, và dùng **rubato** ở câu mở/kết.
4. Tham khảo chi tiết tại [vocal-techniques-archetypes.md](./references/vocal-techniques-archetypes.md) và xem kịch bản mẫu tại [vocal-direction-script.md](./examples/vocal-direction-script.md).

## Tiêu chuẩn đầu ra & Kiểm tra
- [ ] Mọi phân đoạn lời đều có thẻ chỉ dẫn `[Segment - Vocal Cue]` bằng tiếng Anh ngắn gọn.
- [ ] Có sự tương phản rõ rệt giữa Verse (thì thầm/tự sự) và Chorus (giọng ngực đầy đặn).
- [ ] Các câu điệp khúc lặp lại có chỉ dẫn tăng cấp hoặc đổi sắc thái.
