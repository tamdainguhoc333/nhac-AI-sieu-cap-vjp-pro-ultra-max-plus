# Ví dụ Quy trình Chạy thực tế

## Tình huống
Người dùng gửi 2 file MP3 mẫu: `ref_bolero.mp3` và `ref_balada.mp3`, muốn tạo một bản phối mới hoàn toàn lưu tại `C:\MusicOut\` với tên `dem_mua_bolero`.

## Lệnh thực thi từng bước

### Bước 1: Phân tích 2 file MP3 mẫu
```bash
python "C:\Users\HUNG MUOT\.gemini\config\skills\balada-bolero-from-mp3\scripts\analyze_mp3.py" ^
  --inputs "C:\MusicIn\ref_bolero.mp3" "C:\MusicIn\ref_balada.mp3" ^
  --out "C:\MusicOut\profile.json"
```
**Kết quả mẫu:**
`Consensus -> Key: D Major | BPM: 78.0 | Intensity: dramatic | Timbre: warm`

### Bước 2: Sáng tác bản nhạc mới và xuất MIDI + MP3
```bash
python "C:\Users\HUNG MUOT\.gemini\config\skills\balada-bolero-from-mp3\scripts\compose_and_render.py" ^
  --profile "C:\MusicOut\profile.json" ^
  --out-dir "C:\MusicOut" ^
  --name "dem_mua_bolero" ^
  --seed 2026
```

### Đầu ra thu được
- `C:\MusicOut\dem_mua_bolero.mid` — File MIDI 6 track chuẩn Type 1.
- `C:\MusicOut\dem_mua_bolero.mp3` — File MP3 stereo 320 kbps (~2 phút 40 giây).
- `C:\MusicOut\dem_mua_bolero_blueprint.md` — Bảng hợp âm 52 ô nhịp chi tiết.
