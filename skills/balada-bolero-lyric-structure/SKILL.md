---
name: balada-bolero-lyric-structure
description: >-
  Thiết kế ý tưởng, cấu trúc bài hát và viết ca từ lai Balada Romántica × Bolero Romántico
  cho nhạc AI (Suno, Udio, LLM). Sử dụng khi người dùng yêu cầu sáng tác lời bài hát,
  chia bố cục Verse/Pre-Chorus/Chorus kết hợp cấu trúc nhị phân A-B của Bolero,
  hoặc chuẩn hóa thẻ cấu trúc ca từ lãng mạn Tây Ban Nha / Việt.
---

# Balada-Bolero Lyric & Structure Designer

## Mục tiêu
Xây dựng khung cấu trúc lai giữa **Bolero Romántico** (tự sự nhị phân A–B) và **Balada Romántica** (đẩy cao trào qua Pre-Chorus và Chorus), kèm ca từ thi ca lãng mạn có khoảng nghỉ cho nhạc cụ lót câu.

## Dữ liệu cần cung cấp
- **Chủ đề & bối cảnh cảm xúc:** (ví dụ: *nhớ người yêu trong chiều mưa*, *tự sự chia ly*, *lời tỏ tình*).
- **Ngôi xưng & đối tượng:** Trực tiếp `Tôi – Em / Anh` (`Yo – Tú`).
- **Ngôn ngữ ca từ:** Tiếng Tây Ban Nha hoặc Tiếng Việt.
- **Thời lượng mục tiêu:** 3:00 – 4:15 phút (8–10 phân đoạn).

## Quy trình thực hiện
1. **Khóa cấu trúc 8–9 phần chuẩn:**
   `[Intro]` → `[Verse 1]` → `[Verse 2]` → `[Pre-Chorus]` → `[Chorus]` → `[Requinto Interlude]` → `[Bridge / Solo]` → `[Final Chorus]` → `[Outro]`.
2. **Thiết lập văn phong thi ca:** Dùng ẩn dụ thiên nhiên/thời gian (mưa, đêm, ánh trăng, mùa thu); tuyệt đối tránh từ lóng đường phố (*lenguaje coloquial*).
3. **Phân bổ độ dài câu hát & khoảng thở:**
   - *Verse 1 & 2:* Câu ngắn–vừa (6–9 âm tiết), chừa **khoảng nghỉ 2–4 phách** cuối mỗi 2 câu cho Guitar/Requinto/Piano lấp câu lót.
   - *Pre-Chorus:* Câu dồn nhanh hơn, mở hướng câu hỏi hoặc dằn vặt.
   - *Chorus:* Câu mở rộng, có ít nhất 1 nốt ngân dài ở cao trào.
4. **Áp dụng quy tắc đổi sắc thái khi lặp:** Nếu câu điệp khúc lặp lại 2 lần liên tiếp, gắn ghi chú thay đổi tâm lý (*subtexto*) khác nhau cho từng lần.
5. Tham khảo chi tiết tại [lyric-structure-guide.md](./references/lyric-structure-guide.md) và xem mẫu tại [lluvia-en-tu-ausencia-lyrics.md](./examples/lluvia-en-tu-ausencia-lyrics.md).

## Tiêu chuẩn đầu ra & Kiểm tra
- [ ] Có đủ thẻ cấu trúc `[...]` chuẩn xác, sẵn sàng chuyển sang `balada-bolero-harmony` và `balada-bolero-ai-prompt-qa`.
- [ ] Mỗi đoạn Verse có tối thiểu 1 khoảng nghỉ cuối câu cho nhạc cụ.
- [ ] Thống nhất một chủ đề, ngôi xưng trực tiếp `Tôi – Em` xuyên suốt.
- [ ] Câu lặp ở Chorus có chỉ dẫn phân tách sắc thái cảm xúc.
