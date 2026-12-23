---
name: direct-story-audio
description: >-
  Lồng tiếng và dựng âm thanh cho video kể chuyện, YouTube và Shorts: tách kịch bản thành từng cụm lời, chọn và ghép giọng đọc tiếng Việt, canh khoảng nghỉ, trộn giọng với nhạc và hiệu ứng, ghép tiếng vào video, đo độ lớn, so hai bản, ghi nhớ gu âm thanh. Dùng khi người dùng muốn lồng tiếng, đọc kịch bản thành giọng, voiceover, voice AI, TTS, thu âm lời kể, trộn nhạc nền dưới lời, dựng hoặc sửa âm thanh, xem lại tiếng của video; khi họ góp ý như "giọng đều quá", "nhạc lấn lời", "nghỉ lâu quá", "tiếng nhỏ quá"; khi họ muốn nhớ hoặc đổi gu âm thanh. Không dùng để viết kịch bản (kich-ban-youtube-viral) hay tìm và tải nhạc, hiệu ứng (free-music-finder).
compatibility: Cần ffmpeg và Python 3.9 trở lên để ghép, trộn, đo. Không có thì vẫn lập được kế hoạch âm thanh.
---

# Lồng tiếng và dựng âm thanh

Kết quả cần có là một bản tiếng nghe rõ lời, đúng nhịp câu chuyện, mà người dùng đã nghe và chọn. Trả lời bằng ngôn ngữ của người dùng, giữ ngôn ngữ lời kể theo kịch bản.

Đường dẫn `scripts/` và `references/` tính từ thư mục của skill này.

## Ai nghe, ai đo

Claude không nghe được âm thanh. Vì vậy chia việc rõ ràng:

- **Claude đo:** thời lượng, độ lớn, đỉnh, khoảng lặng, mốc thời gian, bằng `scripts/am_thanh.py`. Chỉ báo số đã đo.
- **Người dùng nghe:** giọng có tự nhiên không, đọc đúng tên riêng không, nhạc hợp không, chỗ nối có gợn không. Gửi file cho họ, chỉ đúng giây cần nghe và hỏi một câu cụ thể.

Đừng viết "giọng nghe ấm", "nhạc rất hợp" như thể đã nghe. Điều suy ra từ kịch bản, phụ đề hay số đo thì nói là suy ra.

## Phần nào giao cho skill khác

| Việc | Ai làm |
|---|---|
| Viết hoặc sửa kịch bản | `kich-ban-youtube-viral`. Máy không có skill đó thì viết lời theo yêu cầu, mỗi ý một đoạn |
| Tìm, kiểm tra giấy phép, tải nhạc và hiệu ứng, soạn dòng ghi nguồn | `free-music-finder`. Không có thì chỉ người dùng vào Thư viện âm thanh trong YouTube Studio |
| Chọn chỗ đặt nhạc, chỗ im, hiệu ứng nào ở giây nào, trộn | Skill này |

## Quy trình

### 1. Xác định việc cần làm

Phân biệt ba việc: lập kế hoạch, nhận xét bản có sẵn, dựng file. Xem đã có gì trong tay (kịch bản, file giọng, video, nhạc) trước khi hỏi. Đọc sổ góp ý một lần ở đầu cuộc trò chuyện theo `references/feedback.md`, để khỏi lặp lại điều người dùng từng chê. Người dùng chỉ góp ý hay nhờ ghi nhớ thì xử lý luôn, không cần dựng lại.

### 2. Tách lời

```bash
python3 scripts/am_thanh.py tach kich-ban.md --ra am-thanh --muc-tieu 0:35
```

Lệnh hiểu file của skill kịch bản: dòng thường là lời, dòng `>` là chỉ dẫn hình và âm thanh, `[không lời 2s]` là quãng không có lời, `[ĐIỀN 10s: ...]` là chỗ người dùng tự kể. Kết quả là `am-thanh/cum.csv`, mỗi dòng một cụm lời. Mở ra và sửa:

- **Cột `doc`** là chữ đưa cho giọng máy. Sửa ở đây những chỗ dễ đọc sai: tên riêng, chữ viết tắt, số, từ nước ngoài ("AI" thành "ây ai"). Không để lẫn chỉ dẫn vào cột này. Cột `loi` giữ nguyên để làm phụ đề.
- **Cột `nghi_sau`** là số giây nghỉ sau cụm đó.

Khoảng nghỉ để bắt đầu thử:

| | Giữa hai ý | Trước lời giải, tiết lộ |
|---|---|---|
| Shorts | 0,1 giây | 0,3 giây |
| Video dài | 0,2 đến 0,4 giây | 0,5 đến 0,9 giây |

Shorts nghỉ ngắn hơn hẳn, vì Shorts Việt nhiều view nói khoảng 265 tiếng mỗi phút tính cả quãng nghỉ. Lấy mức nghỉ của video dài cho một Shorts 32 giây thì video dài thêm khoảng 3 đến 5 giây. Chỉ chừa một, hai chỗ nghỉ rõ ở điều bất ngờ nhất: chỗ nào cũng nghỉ thì không chỗ nào đáng chờ.

### 3. Có giọng đọc

Đọc `references/giong-doc.md` để chọn cách và biết giọng nào được dùng cho video kiếm tiền. Người dùng tự thu là tốt nhất khi họ chịu thu. File từng cụm đặt vào `am-thanh/giong/`, tên theo cột `ma`: `001.wav`, `002.mp3`.

Chưa có giọng mà cần canh giờ trước, trên máy Mac:

```bash
python3 scripts/am_thanh.py doc am-thanh
```

Bản nháp này không được dùng để đăng.

Dùng dịch vụ giọng AI thì đọc thử một cụm khó nhất, cho người dùng nghe và duyệt giọng, rồi mới đọc cả bài: mỗi lần đọc đều tốn lượt của họ. Đọc theo từng cụm cảm xúc, giữ một giọng từ đầu tới cuối.

### 4. Ghép và canh giờ

```bash
python3 scripts/am_thanh.py ghep am-thanh --muc-tieu 0:35
```

Lệnh cắt khoảng lặng thừa, kéo các cụm về cùng độ lớn, chèn khoảng nghỉ, rồi ghi `giong.wav` và `moc.csv` với mốc thời gian thật. Lệch mục tiêu thì nó nói cần đọc nhanh hơn bao nhiêu hoặc cắt mấy tiếng. Chốt giọng xong rồi mới khóa hình theo `moc.csv`, vì mốc trong kịch bản chỉ là dự tính.

Người dùng thu một file liền cả bài thì bỏ qua bước này, đưa thẳng file đó vào bước 6.

### 5. Chọn chỗ cho nhạc và hiệu ứng

Lấy gợi ý từ cột `chi_dan` trong `cum.csv`. Ghi thành bảng trước khi trộn:

| Mốc | Lời | Nhạc | Hiệu ứng | Để làm gì |
|---|---|---|---|---|

- **Nhạc:** không lời, thưa nốt. Nhịp đều cho đoạn điều tra, âm trầm kéo dài cho bất an, tắt hẳn ngay trước thông tin quan trọng nhất.
- **Hiệu ứng:** mỗi điểm nhấn một tiếng nổi bật, khớp với hành động trên hình. Đừng cắt cảnh nào cũng có tiếng "vút".
- **Tiếng thật của cảnh quay** (dao chạm bánh, dầu sôi) thường đáng giá hơn hiệu ứng tải về. Có thì giữ.
- **Kể chuyện bí ẩn:** mở bằng chi tiết lạ, kể bối cảnh bình thản, dồn nhịp ở biến cố, chừa chỗ cho phát hiện, kết ngắn. Lời kể dân gian phải nghe ra là lời kể, đừng dùng nhạc để biến nó thành sự thật.

### 6. Trộn

```bash
python3 scripts/am_thanh.py tron am-thanh --nhac nhac.mp3 --im 13.2-15.2 --hieu-ung "whoosh.mp3@7.2:-3" --ra ban-1.wav
```

- Lúc có lời, nhạc nhỏ hơn giọng 20 dB, mức mà W3C khuyên để người nghe kém vẫn tách được lời ([nguồn](https://www.w3.org/WAI/WCAG22/Techniques/general/G56.html)). Quãng trống từ 0,6 giây trở lên thì nhạc nhô thêm 5 dB, nhịp thở thì giữ nguyên. Đổi bằng `--cach`.
- `--im` tắt hẳn nhạc trong một khoảng. `--hieu-ung` ghi `file@giây`, thêm `:-3` để nhỏ đi 3 dB. Cả hai dùng nhiều lần được.
- `--video quay.mp4 --ra ban-1.mp4` ghép tiếng vào video, hình giữ nguyên. Thêm `--tieng-goc 15` để giữ tiếng thật của cảnh quay, nhỏ hơn giọng 15 dB.
- Lệnh không ghi đè. Mỗi lần sửa là một bản mới: `ban-2`, `ban-3`.

Bản xuất ra nhắm −14 LUFS, đỉnh dưới −1 dBTP. Đó là mốc làm việc của skill, đừng nói là quy định của YouTube.

Chỉ có một file đã trộn sẵn mà nhạc lấn lời thì đừng hạ cả bản, vì giọng cũng nhỏ theo. Xin file giọng riêng hoặc bản dựng gốc. Không có thì nói rõ giới hạn.

### 7. Đo, rồi để người dùng nghe

```bash
python3 scripts/am_thanh.py do ban-1.wav
python3 scripts/am_thanh.py so ban-1.wav ban-2.wav --tu 0:05 --den 0:12 --ra nghe-thu
```

`so` cắt cùng một đoạn ở hai bản và chỉnh cho to bằng nhau, vì bản nào to hơn cũng dễ nghe thành hay hơn. Mỗi lần so chỉ đổi một thứ. Góp ý còn mơ hồ ("nghe chưa đã") thì làm hai bản ngắn khác nhau đúng một điểm cho họ chọn.

Khi giao, nêu: file, đã đổi gì, hai ba mốc nên nghe và nghe để kiểm tra điều gì, phần nào chưa kiểm tra được. Nhờ họ nghe một lần bằng loa điện thoại, vì nhiều người xem nghe bằng loa đó.

### 8. Ghi lại góp ý

Làm theo `references/feedback.md`. Báo ngắn: đã đổi gì, đã nhớ gì, áp dụng cho video này hay cả kênh. Đừng nói là đã huấn luyện lại mô hình.

## Khi chỉ nhận xét, không dựng

Chạy `do` nếu có file. Trả lời bằng danh sách theo thứ tự nên sửa trước: mốc, số đo hoặc điều người dùng đã nghe thấy, ảnh hưởng tới người xem, cách sửa. Chỉ có kịch bản thì ghi rõ mọi mốc là dự tính.

## Giữ kênh an toàn

- **Không nhái giọng người khác** khi chưa có sự đồng ý của họ, kể cả người nổi tiếng hay người đã mất. Không để giọng AI của người có thật nói điều họ chưa từng nói.
- Khai báo giọng AI lúc nào, xem mục 4 của `references/giong-doc.md`.
- Nhạc cần ghi nguồn thì dán dòng ghi nguồn vào mô tả video trước khi đăng.
