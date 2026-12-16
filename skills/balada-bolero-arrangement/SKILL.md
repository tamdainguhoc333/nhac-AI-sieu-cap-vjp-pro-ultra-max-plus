---
name: balada-bolero-arrangement
description: >-
  Phối khí nhạc cụ hòa âm và giai điệu (Guitar Nylon, Requinto, Piano, Strings)
  cho phong cách Balada Romántica × Bolero Romántico. Sử dụng khi cần phân vai
  nhạc cụ theo từng phân đoạn, tránh chồng chéo dải tần, hoặc tạo từ khóa phối khí
  cho AI tạo nhạc (Suno, Udio, DAW).
---

# Balada-Bolero Instrument Arrangement Blueprint

## Mục tiêu
Phân công ranh giới tần số, dải âm và thời điểm vào/ra cho **Guitar đệm, Requinto và Piano** để không bị chồng chéo dải trung-trầm, tạo nên bản sắc âm thanh lai Balada–Bolero sang trọng.

## Dữ liệu cần cung cấp
- **Bản đồ hợp âm** (từ `balada-bolero-harmony`) và **Khoảng nghỉ ca từ** (từ `balada-bolero-lyric-structure`).
- **Nhạc cụ chủ đạo:** `Guitar-led` (Trío cổ điển) hoặc `Piano-led` (Balada kiểu Luis Miguel).

## Quy trình thực hiện
1. **Phân vai Guitar Nylon:**
   - *Intro & Verse:* Rải arpeggio Balada mẫu 2 (`p–i–m–a–m–i`) hoặc Bolero Arpeggio (`p–i–m–a–p–[ima]–p(phụ)–[ima]`) ở vùng lỗ thoát âm.
   - *Chuyển hợp âm:* Thêm câu nối bass (*bajeos*) trên dây 5–6.
   - *Chorus:* Chuyển sang mẫu arpeggio kịch tính (`[p+m]–i–a–m–i–a–m`) hoặc quạt Bolero êm.
2. **Phân vai Requinto (cao hơn Guitar 1 quãng 4):**
   - *Thời điểm xuất hiện:* Chỉ chơi ở `[Intro]`, `[Requinto Interlude]`, và **khoảng nghỉ 2–4 phách cuối câu hát**. Tắt/lùi nền khi ca sĩ đang hát.
   - *Kỹ thuật đặc trưng:* Câu chạy dây buông tốc độ mượt, chập 2 dây song song quãng 3/quãng 6, luyến ngón (`ligados`), kết bằng bồi âm phím 12 (`armónico`).
3. **Phân vai Piano:**
   - *Tay trái:* Đoạn Balada giữ khung `1–5–8` (bỏ quãng 3); đoạn Bolero rõ nhịp đánh `Gốc (trắng) – Bậc 5 (2 đen)`.
   - *Tay phải:* Nhấn hợp âm đảo gần nhất ở **phách nghịch (contratiempo)**, hoặc dùng *nốt trục* / arpeggio `4/4`.
   - *Điền khoảng trống:* Chỉ chèn *text painting* ở khoảng nghỉ ca sĩ; giữ nốt giai điệu nằm ở **nốt cao nhất** của thế đảo khi solo.
4. Tham khảo chi tiết tại [instrument-roles-techniques.md](./references/instrument-roles-techniques.md) và xem mẫu tại [arrangement-blueprint-example.md](./examples/arrangement-blueprint-example.md).

## Tiêu chuẩn đầu ra & Kiểm tra
- [ ] Guitar và Piano không cùng rải arpeggio dày đặc cùng lúc.
- [ ] Requinto chỉ lấp khoảng nghỉ, không đè lên lời hát chính.
- [ ] Có sự tăng dần độ dày dàn nhạc từ Verse (tối giản) → Chorus (mở rộng + Strings).
