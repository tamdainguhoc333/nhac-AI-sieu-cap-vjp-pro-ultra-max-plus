---
name: balada-bolero-rhythm-section
description: >-
  Thiết kế khung nhịp (Bass, Bongó Martillo de Bolero, Maracas, Güiro và Drum Kit)
  cho nhạc Balada Romántica × Bolero Romántico ở tempo 72-86 BPM (4/4). Sử dụng khi
  cần phân công tiết tấu nhóm nhịp theo từng phân đoạn, chọn mẫu bass/bộ gõ hoặc
  tạo từ khóa nhịp điệu cho AI tạo nhạc.
---

# Balada-Bolero Rhythm Section Designer

## Mục tiêu
Khóa vững nhịp độ `4/4` (72–86 BPM) với sự kết hợp giữa **độ đong đưa của Bolero** (Bass + Bongó *Martillo* + Maracas) và **độ dày hiện đại của Balada** (Drum Kit dùng *cross-stick*).

## Dữ liệu cần cung cấp
- **Tempo chính xác:** Khuyến nghị `74 – 82 BPM`.
- **Cấp độ bộ gõ:** `Mộc (Acoustic Trío)` (Bass + Bongó + Maracas) hoặc `Hiện đại (Full Band)` (thêm Drum Kit ở Chorus).
- **Cấu trúc phân đoạn:** Từ `balada-bolero-lyric-structure`.

## Quy trình thực hiện
1. **Thiết lập Bass (Contrabass hoặc Bass điện Palm Mute):**
   - Âm sắc ấm, gảy gần ngựa đàn bằng ngón cái kèm *Palm Mute*.
   - *Verse 1:* Dùng mẫu 1 (`Gốc trắng – Bậc 5 trắng`).
   - *Verse 2 & Chorus:* Chuyển sang mẫu 3 chuẩn Bolero (`Đen chấm dôi – Đen chấm dôi – Móc đơn`), thêm *ghost note* cuối ô nhịp và câu nối bán cung từ `I → V`.
2. **Thiết lập Bộ gõ Latin (Bongó, Maracas, Güiro):**
   - *Bongó:* Chạy mẫu **Martillo de Bolero** có tiếng vê nhẹ *repique* giữa phách 1 và 2; cuối Pre-Chorus đánh câu báo *redoble obligado* ở phách 4.
   - *Maracas & Güiro:* Maracas đánh 2 móc đơn/phách (phải mạnh – trái nghịch); Güiro đánh 1 nét dài + 2 nét ngắn.
3. **Thiết lập Drum Kit (chỉ vào từ Pre-Chorus/Chorus với bản Full Band):**
   - Giữ *Ostinato* tay: Hi-hat đánh đều `1 & 2 & 3 & 4 &` nhẹ nhàng, Snare đánh **cross-stick** ở phách `2` và `4`.
   - Kick: Ở Verse nghỉ; ở Chorus dùng biến thể đảo phách nhẹ (`1, 2&, 3&` hoặc `1, 2, 3&, 4`).
4. Tham khảo chi tiết tại [rhythm-patterns-catalog.md](./references/rhythm-patterns-catalog.md) và xem bảng mẫu tại [groove-sheet-78bpm.md](./examples/groove-sheet-78bpm.md).

## Tiêu chuẩn đầu ra & Kiểm tra
- [ ] Tempo giữ ổn định 72–86 BPM, không bị AI đẩy nhanh thành Salsa hoặc Cha-cha-cha.
- [ ] Không có tiếng trống điện tử 808, snare dội vang quá gắt, hay nhịp Reggaeton.
- [ ] Có sự chuyển lớp rõ ràng từ Verse (Bongó/Maracas nhẹ) → Chorus (thêm Drum Kit *cross-stick*).
