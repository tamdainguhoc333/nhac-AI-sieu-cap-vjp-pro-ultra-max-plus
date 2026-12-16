# Quy trình Tạo nhạc Balada Romántica × Bolero Romántico bằng AI (SOP-01 → SOP-06)

Tài liệu này chuyển hóa toàn bộ hệ thống kiến thức trong [balada_bolero_knowledge_base.md](file:///C:/Users/HUNG%20MUOT/.gemini/antigravity/brain/06c174de-846f-4476-8945-bd1eff22c1fd/balada_bolero_knowledge_base.md) thành **6 Quy trình Vận hành Chuẩn (SOP)** để bạn hoặc AI (LLM viết lời/hòa âm, Suno/Udio tạo audio, hoặc DAW/MIDI sản xuất) thực thi chính xác từ ý tưởng đến bản nhạc hoàn chỉnh.

```mermaid
flowchart LR
    A["SOP-01: Ý tưởng, Cấu trúc & Ca từ"] --> B["SOP-02: Khung Hòa âm & Rearmonización"]
    B --> C["SOP-03: Phối khí Guitar, Requinto & Piano"]
    B --> D["SOP-04: Nhóm Nhịp Bass, Bộ gõ & Trống"]
    A --> E["SOP-05: Chỉ đạo Thanh nhạc & Diễn cảm"]
    C --> F["SOP-06: Đóng gói Prompt AI & Kiểm duyệt QA"]
    D --> F
    E --> F
```

---

## SOP-01: Thiết kế Ý tưởng, Cấu trúc Bài hát & Viết Ca từ

### 1. Mục tiêu
Xây dựng khung cấu trúc lai giữa **Bolero Romántico** (tự sự nhị phân A–B) và **Balada Romántica** (đẩy cao trào qua Pre-Chorus và Chorus), kèm ca từ mang ngôn ngữ thi ca lãng mạn để làm xương sống cho toàn bộ bản nhạc AI.

### 2. Dữ liệu cần cung cấp
- **Chủ đề & bối cảnh cảm xúc:** (ví dụ: *nhớ người yêu trong chiều mưa*, *tự sự chia ly*, *lời tỏ tình*).
- **Ngôi xưng & đối tượng:** Trực tiếp `Tôi – Em / Anh` (`Yo – Tú`), không kể chuyện ở ngôi thứ ba `[#6]`.
- **Ngôn ngữ ca từ:** Tiếng Tây Ban Nha (chuẩn nguyên bản) hoặc Tiếng Việt (giữ vần điệu và độ mở nguyên âm).
- **Thời lượng mục tiêu:** 3:00 – 4:15 phút (tương đương 8–10 đoạn cấu trúc).

### 3. Các bước thực hiện
1. **Khóa cấu trúc 8 phần chuẩn:** Sắp xếp theo trình tự:
   `[Intro]` → `[Verse 1]` → `[Verse 2]` → `[Pre-Chorus]` → `[Chorus]` → `[Requinto Interlude]` → `[Bridge / Solo]` → `[Final Chorus]` → `[Outro]` `[#2, #4, #6]`.
2. **Thiết lập văn phong ca từ:** Dùng hình ảnh ẩn dụ thiên nhiên/thời gian (mưa, đêm, ánh trăng, mùa thu, thời gian); tuyệt đối tránh từ lóng đường phố (*lenguaje coloquial*) `[#6]`.
3. **Phân bổ độ dài câu hát:**
   - *Verse 1 & 2:* Câu ngắn–vừa (6–9 âm tiết), giữ nhịp thở tự sự để chừa **khoảng nghỉ 2–4 phách** cuối mỗi 2 câu cho Guitar/Requinto/Piano lấp câu lót `[#15, #16]`.
   - *Pre-Chorus:* Câu dồn nhanh hơn, mở hướng câu hỏi hoặc sự dằn vặt cảm xúc.
   - *Chorus:* Câu mở rộng, có ít nhất 1 nốt ngân dài ở cao trào để phô diễn vibrato và dàn dây `[#2, #22]`.
4. **Áp dụng quy tắc chống lặp nhàm chán:** Nếu câu điệp khúc lặp lại 2 lần liên tiếp, gắn ghi chú thay đổi sắc thái tâm lý (*subtexto*) khác nhau cho từng lần (ví dụ: lần 1 *tiếc nuối thầm thì*, lần 2 *khẩn thiết bùng nổ*) `[#24]`.

### 4. Tiêu chuẩn đầu ra
- Có đủ các thẻ cấu trúc `[...]` rõ ràng, sẵn sàng đưa vào AI tạo nhạc.
- Mỗi đoạn Verse có tối thiểu 1 khoảng nghỉ rõ ràng cuối câu; không có câu hát quá dài gây hụt hơi cho AI Vocal.
- Ngôn ngữ thống nhất một chủ đề và một ngôi xưng xuyên suốt.

### 5. Ví dụ thực tế để AI áp dụng
> **Đầu vào mẫu:** Chủ đề *Nỗi nhớ người yêu dưới cơn mưa* | Ngôi xưng *Tôi – Em* | Ngôn ngữ *Tây Ban Nha (kèm nghĩa Việt)* | Tên bài: *"Lluvia en Tu Ausencia"* (*Cơn Mưa Vắng Em*).

```text
[Intro] (4 bars - Instrumental)

[Verse 1]
Esta tarde volvió a llover sin ti,        (Chiều nay trời lại đổ mưa vắng em)
las calles guardan ecos de tu voz.       (Phố dài còn giữ tiếng vang giọng em)
(Rest - 2 beats for Requinto fill)

[Verse 2]
En mi ventana el tiempo se detuvo,       (Bên khung cửa thời gian như ngừng lại)
y cada gota pronuncia tu adiós.          (Từng giọt mưa khẽ gọi lời chia ly)

[Pre-Chorus]
Ya no sé si esperar tu regreso,          (Chẳng biết nên đợi ngày em trở về)
o aprender a vivir en silencio.          (Hay tập sống giữa lặng im này)

[Chorus]
Llueve en mi alma cuando no estás,       (Mưa rơi trong hồn khi em vắng xa - *Sắc thái: da diết*)
tu recuerdo me abraza y se va.           (Ký ức ôm lấy anh rồi lại tan đi)
Llueve en mi alma... ¡no te puedo olvidar! (Mưa rơi trong hồn... không thể quên em! - *Sắc thái: bùng nổ*)

[Requinto Interlude] (8 bars)

[Final Chorus]
Llueve en mi alma cuando no estás...     (Ngân dài cuối câu, rubato kết bài)

[Outro] (4 bars - Fade with harmonic & strings)
```

---

## SOP-02: Xây dựng Khung Hòa âm & Rearmonización

### 1. Mục tiêu
Tạo bản đồ hợp âm theo ô nhịp có chiều sâu **Bolero-Filin** kết hợp sự mượt mà của **Balada Romántica**, loại bỏ cảm giác đơn điệu của hợp âm ba nốt cơ bản.

### 2. Dữ liệu cần cung cấp
- **Giọng (Key) & Điệu tính:** (ví dụ: `D Major` cho cảm giác ấm áp, hoặc `A Minor` cho cảm giác bi kịch).
- **Cấu trúc bài hát từ SOP-01:** Số ô nhịp của từng đoạn (`Verse`, `Pre-Chorus`, `Chorus`).
- **Mức độ phức tạp hòa âm:** `Cổ điển` (dùng vòng chuẩn) hoặc `Filin/Jazz-Latin` (dùng hợp âm mở rộng + biến âm).

### 3. Các bước thực hiện
1. **Chọn khung xương vòng hòa âm gốc:**
   - *Giọng Trưởng:* Dùng `I – vi – ii – V` (tự sự cổ điển) hoặc `I – iii – vi – V` (hoài niệm) `[#3]`.
   - *Giọng Thứ:* Dùng `i – iv – V7 – i` `[#3]`.
2. **Nâng cấp hợp âm ba nốt lên hợp âm 4–5 nốt:** Chuyển `I` → `Imaj7` hoặc `Imaj9`; `ii` → `ii7` hoặc `ii9`; `IV` → `IVmaj7` hoặc `IVadd9`; thêm `sus4` trước khi giải quyết `V7` `[#5, #17]`.
3. **Tăng nhịp độ hòa âm (Ritmo armónico):** Thay vì giữ 1 hợp âm suốt 4 phách (nốt tròn), chia thành **2 phách/hợp âm (nốt trắng)** ở các đoạn chuyển tiếp để tạo dòng chảy `[#17]`.
4. **Chèn 4 thủ pháp Bolero-Filin (chỉ áp dụng ở điểm nối quan trọng, không lạm dụng):**
   - *Hợp âm giảm bắc cầu (`dim7`):* Chèn vào giữa 2 hợp âm cách nhau 1 cung (ví dụ `Imaj9 – #Idim7 – ii7` hoặc đi xuống `I/3rd – bIIIdim7 – ii7`) `[#1]`.
   - *Át phụ (`V7/ii`, `V7/V`):* Chèn `ii – V` nhỏ hướng tới bậc `ii` hoặc bậc `V` `[#1, #17]`.
   - *Vay mượn điệu thức (Intercambio modal):* Thay thế `V7` ở đoạn lặng bằng `ivm7 – bVII9` rồi kết lửng về `iii7` `[#1]`.
   - *Giải quyết át kép (`V9sus4 → V7(b9, 13)`):* Chia ô nhịp `V7` làm 2 nửa: nửa đầu đánh `9sus4`, nửa sau hạ 2–3 bè trên xuống nửa cung thành `7(b9, 13)` trước khi về `I` `[#1]`.
5. **Tạo đường bass đi xuống (Line Cliché) cho Verse 2:** Giữ nguyên chủ âm nhưng hạ dần nốt bass theo nửa cung (`I – Imaj7/7th – vi7 – I/5th`) để làm mới đoạn lặp lại `[#2, #4]`.

### 4. Tiêu chuẩn đầu ra
- Không còn hợp âm ba nốt thô ở các điểm nghỉ/kết câu.
- Có ít nhất 2 thủ pháp chuyển tiếp mượt mà (`dim7` bắc cầu, `ii–V` phụ, hoặc bass đi xuống).
- Toàn bộ hợp âm khớp với cao độ giai điệu chính `[#17]`.

### 5. Ví dụ thực tế để AI áp dụng
> **Đầu vào mẫu:** Giọng `D Major` | Cấu trúc từ SOP-01 | Mức độ `Bolero-Filin × Balada`.

| Đoạn | Tiến trình Hợp âm (mỗi ô nhịp `4/4`) | Thủ pháp Hòa âm Áp dụng |
| :--- | :--- | :--- |
| **Intro (4 ô)** | `Dmaj9` \| `D#dim7` \| `Em9` \| `A9sus4 – A7(b9,13)` | `dim7` bắc cầu `[#1]` + giải quyết át kép `[#1]` |
| **Verse 1 (8 ô)** | `Dmaj9` \| `Bm7` \| `Em7` \| `A7` \| `Dmaj7` \| `Gm7 – C9` \| `F#m7` \| `B7(b9)` | Vay mượn `ivm–bVII9 → iii` + át phụ `V7/ii` `[#1]` |
| **Verse 2 (8 ô)** | `Dmaj7` \| `Dmaj7/C#` \| `Bm7` \| `D/A` \| `Gmaj7` \| `F#m7 – B7` \| `Em9` \| `A9sus4 – A7` | Đường bass đi xuống (*Line Cliché*) `[#2]` |
| **Pre-Chorus (4 ô)** | `Gmaj7` \| `F#m7` \| `Em7` \| `A9sus4` | Treo hòa âm ở `V9sus4` đẩy cao trào `[#2, #5]` |
| **Chorus (8 ô)** | `Dmaj9` \| `F#m7` \| `Bm7` \| `Am7 – D7(b9)` \| `Gmaj7` \| `Em7` \| `A7(b9,13)` \| `Dmaj9` | Vòng hoài niệm mở rộng + `ii–V/IV` `[#3, #17]` |
| **Outro (4 ô)** | `Gm7 – C9` \| `F#m7 – B7(b9)` \| `Em9 – A7(b9)` \| `Dmaj9` | Chuỗi `ii–V` liên hoàn kết êm `[#1, #17]` |

---

## SOP-03: Phối khí Nhạc cụ Hòa âm & Giai điệu (Guitar, Requinto & Piano)

### 1. Mục tiêu
Phân công ranh giới tần số, dải âm và thời điểm vào/ra cho **Guitar đệm, Requinto và Piano** để không bị chồng chéo dải trung-trầm, đồng thời tạo ra bản sắc âm thanh lai Balada–Bolero.

### 2. Dữ liệu cần cung cấp
- **Khung hợp âm từ SOP-02** và **Cấu trúc khoảng nghỉ từ SOP-01**.
- **Nhạc cụ chủ đạo:** Chọn `Guitar-led` (thiên về Trío cổ điển) hoặc `Piano-led` (thiên về Balada kiểu Luis Miguel).

### 3. Các bước thực hiện
1. **Phân vai Guitar Nylon:**
   - *Intro & Verse:* Đánh kiểu arpeggio Balada mẫu 2 (`p – i – m – a – m – i`) hoặc mẫu Bolero Arpeggio (`p – i – m – a – p – [ima] – p(phụ) – [ima]`) ở vùng lỗ thoát âm để tiếng ấm `[#7, #8, #11]`.
   - *Chuyển hợp âm:* Thêm câu nối bass (*bajeos*) trên dây 5–6 bằng nốt lướt bán cung/nguyên cung `[#7]`.
   - *Chorus:* Chuyển sang mẫu arpeggio kịch tính (`[p+m] – i – a – m – i – a – m`) hoặc quạt Bolero nhẹ nhàng `[#7, #11]`.
2. **Phân vai Requinto (Giọng cao hơn Guitar 1 quãng 4):**
   - *Chỉ hoạt động ở:* `[Intro]`, `[Requinto Interlude]`, và **khoảng nghỉ 2–4 phách cuối câu hát** `[#13, #15]`. Tuyệt đối tắt hoặc chơi rất nhỏ khi ca sĩ đang hát câu chính.
   - *Kỹ thuật bắt buộc:* Dùng câu chạy dây buông tốc độ mượt (kiểu Gilberto Puente), chập 2 dây song song quãng 3/quãng 6 (kiểu Los Panchos), luyến ngón (`ligados`), và kết bằng bồi âm phím 12 (`armónico`) `[#13, #15]`.
3. **Phân vai Piano:**
   - *Tay trái:* Trong đoạn Balada giữ khung `1 – 5 – 8` (bỏ quãng 3 để tránh đục tiếng) `[#4]`; trong đoạn Bolero rõ nhịp có thể chuyển sang đánh `Gốc (trắng) – Bậc 5 (2 nốt đen)` `[#18]`.
   - *Tay phải:* Đánh hợp âm đảo gần nhất ở **phách nghịch (contratiempo)** sau tiếng bass `[#18]`, hoặc dùng mẫu *nốt trục* / arpeggio `4/4` `[#19, #20]`.
   - *Điền khoảng trống:* Chỉ dùng *text painting* (rải nhanh hoặc câu đối đáp) vào khoảng nghỉ ca sĩ; giữ nốt giai điệu nằm ở **nốt cao nhất** của thế đảo khi đánh solo `[#16, #21]`.

### 4. Tiêu chuẩn đầu ra
- Guitar và Piano không cùng rải arpeggio dày đặc một lúc (nếu Piano rải rộng thì Guitar giữ chập nhẹ/bass và ngược lại).
- Requinto không đè lên lời hát chính.
- Có sự tương phản rõ rệt về độ dày dàn nhạc giữa `Verse` (tối giản) và `Chorus` (mở rộng thêm dây/strings nhẹ).

### 5. Ví dụ thực tế để AI áp dụng
> **Đầu vào mẫu:** Khung hòa âm `D Major` từ SOP-02 | Hướng phối `Piano-led kết hợp Requinto cổ điển`.

| Phân đoạn | Guitar Nylon | Requinto | Piano |
| :--- | :--- | :--- | :--- |
| **Intro** | Pedal bass trên dây D, rải chậm `[#12]` | Chơi giai điệu chủ đề quãng 3 song song `[#15]` | Rải hợp âm `Dmaj9` giữ ngân bằng pedal `[#4]` |
| **Verse 1–2** | Giữ arpeggio Balada mẫu 2 (`p-i-m-a-m-i`) `[#11]` | Im lặng; chỉ chèn câu lót dây buông ở cuối câu 2 `[#13]` | Tay trái `1-5-8`, tay phải nhấn nhẹ phách nghịch `[#4, #18]` |
| **Pre-Chorus** | Tăng lực, thêm nốt nối bass lên `A9sus4` `[#7]` | Câu lướt bán cung dẫn vào điệp khúc `[#13]` | Đánh mẫu *Nốt trục* (`1 & 2 & 3 & 4 &`) đẩy nhịp `[#19]` |
| **Chorus** | Chuyển mẫu Bolero Arpeggio đầy đặn `[#8]` | Đối đáp ngắn ở cuối câu 2 và câu 3 `[#15]` | Mở rộng quãng 8 tay trái, tay phải rải arpeggio kịch tính + strings đệm |

**Từ khóa nhạc cụ cho AI Prompt:**
`nylon acoustic guitar arpeggio, warm requinto guitar fills in vocal rests, expressive grand piano with open voicings, subtle orchestral strings in chorus`

---

## SOP-04: Thiết kế Khung Nhịp (Bass, Bộ gõ Latin & Drum Kit)

### 1. Mục tiêu
Khóa vững nhịp độ `4/4` (72–86 BPM) với sự kết hợp giữa **độ đong đưa của Bolero** (Bass + Bongó *Martillo* + Maracas) và **độ dày hiện đại của Balada** (Drum Kit dùng *cross-stick*).

### 2. Dữ liệu cần cung cấp
- **Tempo chính xác:** Khuyến nghị `74 – 82 BPM` (chuẩn Bolero-Balada).
- **Cấp độ bộ gõ:** `Mộc (Acoustic Trío)` (chỉ Bass + Bongó + Maracas) hoặc `Hiện đại (Full Band)` (thêm Drum Kit ở Chorus).

### 3. Các bước thực hiện
1. **Thiết lập Bass (Contrabass hoặc Bass điện Palm Mute):**
   - Áp dụng âm sắc ấm, gảy gần ngựa đàn bằng ngón cái kèm *Palm Mute* nhẹ `[#26]`.
   - *Verse:* Dùng mẫu 1 (`Gốc trắng – Bậc 5 trắng`) hoặc mẫu 3 chuẩn Bolero (`Đen chấm dôi – Đen chấm dôi – Móc đơn`) `[#26]`.
   - *Chuyển đoạn:* Thêm nốt câm (*ghost note*) ở cuối ô nhịp để nâng đỡ Bongó, và dùng câu nối bán cung từ bậc `I` sang `V` (`1 – 7 – 6 – 5` hoặc `1 – 4 – #4 – 5`) `[#26, #27]`.
2. **Thiết lập Bộ gõ Latin (Bongó, Maracas, Güiro):**
   - *Bongó:* Chạy mẫu **Martillo de Bolero** (tương tự Son nhưng chậm hơn, có tiếng vê nhẹ *repique* giữa phách 1 và 2). Tại phách 4 cuối đoạn Pre-Chorus hoặc Bridge, đánh câu báo *redoble obligado* để mở sang Chorus `[#28, #29]`.
   - *Maracas & Güiro:* Maracas đánh đều 2 móc đơn mỗi phách (phải mạnh – trái nghịch); Güiro đánh 1 nét dài + 2 nét ngắn làm lớp nền mỏng `[#29]`.
3. **Thiết lập Drum Kit (chỉ vào từ Pre-Chorus/Chorus đối với bản Full Band):**
   - Giữ *Ostinato* tay: Hi-hat đánh đều `1 & 2 & 3 & 4 &` (mức âm lượng nhỏ), Snare đánh kỹ thuật **cross-stick** (gõ vành trống) ở phách `2` và `4` `[#30]`.
   - Kick (trống cái): Ở Verse nghỉ; ở Chorus dùng biến thể đảo phách nhẹ (`1, 2&, 3&` hoặc `1, 2, 3&, 4`) để không nặng nề như nhạc Rock `[#30]`.

### 4. Tiêu chuẩn đầu ra
- Tempo ổn định trong dải 72–86 BPM, không bị AI đẩy nhanh thành nhịp Salsa hay Cha-cha-cha.
- Không sử dụng tiếng trống điện tử 808, snare dội vang kiểu Pop/Rock thập niên 80 quá gắt, hay nhịp Reggaeton.

### 5. Ví dụ thực tế để AI áp dụng
> **Đầu vào mẫu:** Tempo `78 BPM`, `4/4` | Chế độ `Full Band tinh tế`.

| Phân đoạn | Bass | Bongó & Maracas | Drum Kit |
| :--- | :--- | :--- | :--- |
| **Verse 1** | Palm mute `Gốc (trắng) – Bậc 5 (trắng)` `[#26]` | Chỉ có Maracas lắc nhẹ 8 móc đơn `[#29]` | Nghỉ |
| **Verse 2** | Mẫu Bolero `Đen chấm dôi – Đen chấm dôi – Móc đơn` `[#26]` | Vào Bongó *Martillo* với *repique* phách 1–2 `[#28]` | Nghỉ |
| **Pre-Chorus** | Thêm câu nối bán cung dẫn về `A9sus4` `[#27]` | Bongó đánh *redoble obligado* ở ô nhịp cuối `[#28]` | Vào nhẹ Hi-hat 8ths + `cross-stick` phách 2–4 `[#30]` |
| **Chorus** | Mở rộng quãng 8 + *ghost note* cuối ô nhịp `[#26]` | Duy trì *Martillo* + Güiro `1 dài 2 ngắn` `[#29]` | Kick đảo phách `1, 2&, 3&` + `cross-stick` `[#30]` |

**Từ khóa nhịp điệu cho AI Prompt:**
`78 BPM, 4/4, warm upright bass palm mute, soft bongo martillo rhythm, gentle maracas, delicate cross-stick snare in chorus, subtle brushed drums`

---

## SOP-05: Chỉ đạo Thanh nhạc & Diễn cảm cho AI Vocal

### 1. Mục tiêu
Điều khiển AI tạo ra giọng hát giàu nội lực và cảm xúc đúng chuẩn Balada–Bolero (tránh giọng hát phẳng, thiếu hơi thở, hoặc lạm dụng auto-tune kiểu Pop hiện đại).

### 2. Dữ liệu cần cung cấp
- **Chất giọng mục tiêu:** `Nam trung ấm (Baritone)` / `Nam cao kịch tính (Tenor)` / `Nữ trầm nồng nàn (Alto/Mezzo)`.
- **Hình mẫu thanh nhạc (chọn 1 trong 4):**
  1. *Javier Solís:* Nhung lụa, chuyển giọng ngực–óc–hơi liền mạch, điềm tĩnh `[#25]`.
  2. *José José:* Hơi dài, tương phản cực đoan từ thì thầm (*pianissimo*) sang bùng nổ, vibrato nhanh `[#25]`.
  3. *Luis Miguel:* Năng động, hào hoa, dùng *vibrato kép / tiến triển* và giọng pha đầy đặn `[#25]`.
  4. *Đương đại (Lafourcade / Mon Laferte):* Thả lỏng khẩu hình, hơi thở rõ, giọng pha tự sự `[#23]`.

### 3. Các bước thực hiện
1. **Thiết lập vị trí âm thanh (Placement):** Yêu cầu chất giọng ấm, tròn, cộng hưởng sâu (*warm, rounded resonance, soft palate lifted*) `[#22, #23]`.
2. **Phân tầng sắc thái (Dynamics Mapping) theo từng đoạn:**
   - *Verse 1:* Hát nhỏ, gần micro, pha hơi (*intimate, breathy voice, gentle vocal fry*) `[#24]`.
   - *Verse 2 / Pre-Chorus:* Chuyển sang giọng pha rõ nét hơn (*clearer mixed voice, building tension*) `[#23, #24]`.
   - *Chorus:* Mở toàn bộ giọng ngực (*full chest voice, dramatic projection*), nhấn mạnh vào các từ khóa cảm xúc `[#22, #25]`.
3. **Gắn chỉ dẫn kỹ thuật luyến láy:**
   - Yêu cầu xử lý chuẩn **bán cung** (*precise semitones*), dùng **glissando** trượt mượt ở các quãng nhảy rộng, và đặt **vibrato có kiểm soát** ở cuối câu ngân dài `[#22, #25]`.
   - Cho phép **rubato** (kéo giãn nhịp nhẹ) ở câu mở đầu và câu kết để tăng tính tự sự `[#22]`.

### 4. Tiêu chuẩn đầu ra
- Mỗi đoạn lời bài hát đều có thẻ chỉ dẫn sắc thái `[Segment - Vocal Cue]`.
- Có sự tương phản rõ ràng giữa Verse (nhỏ, thì thầm) và Chorus (đầy đặn, kịch tính).
- Giọng hát giữ được độ mượt tự nhiên, không bị giật cục hay méo tiếng kỹ thuật số.

### 5. Ví dụ thực tế để AI áp dụng
> **Đầu vào mẫu:** Giọng `Nam trung ấm (Baritone)` | Hình mẫu `Luis Miguel kết hợp sắc thái thì thầm của José José` `[#25]`.

```text
[Verse 1 - intimate, soft breathy baritone, close-mic, rubato phrasing]
Esta tarde volvió a llover sin ti,
las calles guardan ecos de tu voz.

[Pre-Chorus - building intensity, warm mixed voice, gentle semitone slide]
Ya no sé si esperar tu regreso,
o aprender a vivir en silencio.

[Chorus - full chest voice, passionate, dramatic dynamics, controlled vibrato on sustain]
Llueve en mi alma cuando no estás,
tu recuerdo me abraza y se va.
(Belting with progressive vibrato) Llueve en mi alma... ¡no te puedo olvidar!

[Outro - fading to velvet pianissimo, airy head voice]
Cuando no estás...
```

---

## SOP-06: Đóng gói Prompt Tạo nhạc AI Hoàn chỉnh & Vòng lặp Kiểm duyệt QA

### 1. Mục tiêu
Hợp nhất đầu ra của SOP-01 đến SOP-05 thành bộ **Prompt hoàn chỉnh** (Style Prompt, Negative Prompt, Lyrics + Meta-Tags) để chạy trực tiếp trên **Suno / Udio**, kèm quy trình kiểm tra chất lượng (QA) và sửa lỗi nếu bản tạo đầu chưa đạt.

### 2. Dữ liệu cần cung cấp
- Toàn bộ đầu ra từ **SOP-01** (Lời + Cấu trúc), **SOP-02** (Giọng/Màu hòa âm), **SOP-03** (Nhạc cụ), **SOP-04** (Tempo/Nhịp), **SOP-05** (Chỉ đạo giọng hát).

### 3. Các bước thực hiện
1. **Biên soạn Style Prompt (giới hạn 150–200 ký tự, tiếng Anh để AI hiểu chính xác nhất):**
   - Công thức: `[Thể loại chính], [Thể loại giao thoa], [Tempo & Nhịp], [Nhạc cụ hòa âm], [Nhóm nhịp], [Chất giọng & Diễn cảm]`.
2. **Biên soạn Negative / Exclude Prompt:** Chặn các yếu tố phá vỡ chất lãng mạn cổ điển: `reggaeton, trap, EDM, fast salsa, distorted electric guitar, heavy rock drums, auto-tune, robotic vocals, lo-fi`.
3. **Ghép Lyrics + Meta-Tags hoàn chỉnh:** Đưa toàn bộ lời từ SOP-01 kết hợp ghi chú nhạc cụ (SOP-03, SOP-04) và chỉ đạo giọng hát (SOP-05) vào trong dấu ngoặc vuông `[...]`.
   - *Lưu ý nếu tạo nhạc lời Việt:* Giữ nguyên **Style Prompt** và **Meta-Tags bằng tiếng Anh**, chỉ thay phần lời hát bên dưới bằng tiếng Việt có dấu chuẩn xác.
4. **Chạy vòng lặp Kiểm duyệt QA (5 tiêu chí):** Nghe thử bản AI xuất ra và đối chiếu bảng sửa lỗi bên dưới.

### 4. Tiêu chuẩn đầu ra (Bảng QA & Cách sửa lỗi AI)
| Tiêu chí Kiểm tra | Đạt chuẩn khi... | Cách sửa Prompt nếu AI làm sai |
| :--- | :--- | :--- |
| **1. Tempo & Nhịp điệu** | Chậm rãi (72–86 BPM), nghe rõ độ lơi `4/4` của Bolero | Thêm `slow tempo 76 BPM, laid-back groove`, đưa `fast, upbeat, dance` vào Negative Prompt. |
| **2. Màu sắc Hòa âm** | Có hợp âm màu `maj7/9`, chuyển đoạn mượt mà | Thêm `jazz-inflected bolero-filin harmony, lush extended chords, warm acoustic voicings`. |
| **3. Nhạc cụ & Khoảng thở** | Guitar/Piano không đè nhau, Requinto chỉ lót ở chỗ nghỉ | Rút gọn mô tả trong Verse: `[Verse 1 - sparse nylon guitar only, no drums]`. |
| **4. Bộ gõ & Bass** | Có tiếng Bongó *Martillo* nhẹ và Bass ấm, trống không quá ồn | Thêm `soft bongo martillo, subtle maracas, warm upright bass` và chặn `heavy drums, loud snare`. |
| **5. Thanh nhạc** | Verse nhỏ ấm, Chorus bung lực, có vibrato tự nhiên | Chèn chỉ dẫn trực tiếp ngay trước dòng hát: `(soft whisper)` hoặc `(powerful chest voice, vibrato)`. |

### 5. Ví dụ thực tế để AI áp dụng (Copy-Paste chạy trực tiếp trên Suno / Udio)

**Style Prompt:**
> `Romantic Latin Ballad, Classic Bolero-Filin, 78 BPM, 4/4, nylon acoustic guitar arpeggio, requinto guitar fills, warm grand piano, upright bass, soft bongo martillo, subtle maracas, expressive male baritone, lush strings`

**Exclude / Negative Prompt:**
> `reggaeton, trap, EDM, fast salsa, heavy rock drums, distorted guitar, auto-tune, harsh synth`

**Lyrics & Meta-Tags hoàn chỉnh:**
```text
[Intro - 78 BPM, warm nylon guitar pedal bass, soft requinto melody in thirds, sustained piano Dmaj9]

[Verse 1 - intimate, soft breathy male baritone, nylon guitar arpeggio, upright bass, gentle maracas]
Esta tarde volvió a llover sin ti,
las calles guardan ecos de tu voz.
[Requinto harmonic fill]

[Verse 2 - warm piano 1-5-8 left hand, soft bongo martillo enters, descending bassline]
En mi ventana el tiempo se detuvo,
y cada gota pronuncia tu adiós.

[Pre-Chorus - building emotional tension, mixed voice, subtle cross-stick snare, strings swell]
Ya no sé si esperar tu regreso,
o aprender a vivir en silencio.

[Chorus - full passionate chest voice, rich bolero-filin chords, lush strings, controlled vibrato]
Llueve en mi alma cuando no estás,
tu recuerdo me abraza y se va.
Llueve en mi alma... ¡no te puedo olvidar!

[Requinto Interlude - expressive melodic solo with parallel sixths and open-string runs]

[Final Chorus - dramatic climax, progressive vibrato, full acoustic ensemble]
Llueve en mi alma cuando no estás,
tu recuerdo me abraza y se va.
Llueve en mi alma... ¡no te puedo olvidar!

[Outro - rubato, fading to velvet pianissimo vocal, nylon guitar harmonic, warm strings resolve]
Cuando no estás...
```
