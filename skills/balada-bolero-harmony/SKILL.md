---
name: balada-bolero-harmony
description: >-
  Xây dựng bản đồ hợp âm theo ô nhịp và hòa âm lại (reharmonización) phong cách
  Bolero-Filin kết hợp Balada Romántica. Sử dụng khi người dùng cần lập tiến trình
  hợp âm cho bài hát mới, nâng cấp hợp âm ba nốt lên hợp âm màu 7/9/sus4, hoặc
  chèn át phụ, hợp âm giảm bắc cầu (dim7) và vay mượn điệu thức.
---

# Balada-Bolero Harmony & Reharmonization

## Mục tiêu
Tạo bản đồ hợp âm theo ô nhịp có chiều sâu **Bolero-Filin** kết hợp sự mượt mà của **Balada Romántica**, loại bỏ sự đơn điệu của hợp âm ba nốt cơ bản.

## Dữ liệu cần cung cấp
- **Giọng (Key) & Điệu tính:** (ví dụ: `D Major` ấm áp, hoặc `A Minor` bi kịch).
- **Cấu trúc bài hát:** Danh sách các phân đoạn và số ô nhịp (từ `balada-bolero-lyric-structure`).
- **Mức độ hòa âm:** `Cổ điển` (vòng chuẩn) hoặc `Filin/Jazz-Latin` (hợp âm mở rộng + biến âm).

## Quy trình thực hiện
1. **Chọn vòng hòa âm gốc:**
   - *Giọng Trưởng:* `I – vi – ii – V` (tự sự cổ điển) hoặc `I – iii – vi – V` (hoài niệm).
   - *Giọng Thứ:* `i – iv – V7 – i`.
2. **Nâng cấp hợp âm ba nốt:** Chuyển `I` → `Imaj7`/`Imaj9`, `ii` → `ii7`/`ii9`, `IV` → `IVmaj7`/`IVadd9`, thêm `sus4` trước khi giải quyết `V7`.
3. **Tăng nhịp độ hòa âm (*Ritmo armónico*):** Chia thời lượng từ nốt tròn (4 phách) sang **nốt trắng (2 phách/hợp âm)** ở các đoạn chuyển tiếp để tạo dòng chảy.
4. **Chèn 4 thủ pháp Bolero-Filin vào điểm nối quan trọng:**
   - *Hợp âm giảm bắc cầu (`dim7`):* Nối 2 hợp âm cách nhau 1 cung (`Imaj9 – #Idim7 – ii7` hoặc đi xuống `I/3rd – bIIIdim7 – ii7`).
   - *Át phụ (`V7/ii`, `V7/V`):* Chèn `ii – V` nhỏ hướng tới bậc `ii` hoặc bậc `V`.
   - *Vay mượn điệu thức (*Intercambio modal*):* Thay `V7` ở đoạn lặng bằng `ivm7 – bVII9` rồi kết lửng về `iii7`.
   - *Giải quyết át kép (`V9sus4 → V7(b9,13)`):* Nửa đầu ô nhịp đánh `9sus4`, nửa sau hạ 2–3 bè trên xuống nửa cung trước khi về `I`.
5. **Tạo đường bass đi xuống (*Line Cliché*) cho Verse 2:** Giữ nguyên chủ âm nhưng hạ dần nốt bass theo nửa cung (`I – Imaj7/7th – vi7 – I/5th`).
6. Tra cứu công thức chi tiết tại [harmony-formulas.md](./references/harmony-formulas.md) và xem bảng mẫu tại [d-major-chord-map.md](./examples/d-major-chord-map.md).

## Tiêu chuẩn đầu ra & Kiểm tra
- [ ] Không còn hợp âm ba nốt thô ở các điểm nghỉ/kết câu.
- [ ] Có tối thiểu 2 thủ pháp chuyển tiếp mượt mà (`dim7` bắc cầu, `ii–V` phụ, hoặc bass đi xuống).
- [ ] Toàn bộ hợp âm phù hợp với cao độ giai điệu chính của từng đoạn.
