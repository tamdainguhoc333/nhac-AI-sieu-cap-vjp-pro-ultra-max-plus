---
name: balada-bolero-ai-prompt-qa
description: >-
  Đóng gói toàn bộ thông số từ lời, hòa âm, phối khí, nhịp điệu và thanh nhạc
  thành bộ Prompt hoàn chỉnh (Style Prompt, Negative Prompt, Lyrics + Meta-Tags)
  cho Suno hoặc Udio, kèm quy trình kiểm duyệt QA 5 tiêu chí và sửa lỗi. Sử dụng
  ở bước cuối cùng để xuất bản nhạc AI hoàn chỉnh.
---

# Balada-Bolero AI Prompt Packager & QA

## Mục tiêu
Hợp nhất đầu ra từ 5 kỹ năng trước (`lyric-structure`, `harmony`, `arrangement`, `rhythm-section`, `vocal-direction`) thành bộ **Prompt chuẩn xác** chạy trực tiếp trên **Suno / Udio**, kèm vòng lặp kiểm duyệt và sửa lỗi âm thanh.

## Dữ liệu cần cung cấp
- **Cấu trúc & Ca từ** (`balada-bolero-lyric-structure`).
- **Giọng & Màu hòa âm** (`balada-bolero-harmony`).
- **Thẻ Nhạc cụ** (`balada-bolero-arrangement`) và **Thẻ Nhịp điệu** (`balada-bolero-rhythm-section`).
- **Kịch bản Vocal Cues** (`balada-bolero-vocal-direction`).

## Quy trình thực hiện
1. **Biên soạn Style Prompt (150–200 ký tự, tiếng Anh):**
   `[Thể loại chính], [Thể loại giao thoa], [Tempo & Nhịp], [Nhạc cụ hòa âm], [Nhóm nhịp], [Chất giọng & Diễn cảm]`
2. **Biên soạn Negative / Exclude Prompt:** Chặn yếu tố phá vỡ chất lãng mạn cổ điển (`reggaeton, trap, EDM, fast salsa, heavy rock drums, distorted guitar, auto-tune, harsh synth`).
3. **Ghép Lyrics + Meta-Tags hoàn chỉnh:** Gộp chỉ dẫn nhạc cụ, nhịp điệu và thanh nhạc vào cặp ngoặc vuông `[...]` ngay đầu mỗi phân đoạn. *(Nếu dùng lời Việt, vẫn giữ Style Prompt và Meta-Tags bằng tiếng Anh).*
4. **Chạy vòng lặp Kiểm duyệt QA (5 tiêu chí):** Nghe thử bản AI tạo ra, đối chiếu [ai-prompt-qa-rubric.md](./references/ai-prompt-qa-rubric.md) và chỉnh sửa prompt nếu cần tái tạo.
5. Xem gói Prompt mẫu hoàn chỉnh tại [suno-udio-ready-package.md](./examples/suno-udio-ready-package.md).

## Tiêu chuẩn đầu ra & Kiểm tra
- [ ] Style Prompt ngắn gọn, giàu tín hiệu (không viết thành đoạn văn dài).
- [ ] Có đủ cả 3 khối: `Style Prompt`, `Negative/Exclude Prompt`, và `Lyrics + Meta-Tags`.
- [ ] Đạt ít nhất 4/5 tiêu chí trong bảng QA (Tempo, Hòa âm, Khoảng thở nhạc cụ, Bộ gõ/Bass, Sắc thái giọng hát).
