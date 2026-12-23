---
name: do-kenh-youtube
description: >-
  Đo và phân tích số liệu kênh YouTube của chính người dùng (một video hoặc cả kênh), chỉ ra khâu yếu và đề ra chiến lược cải thiện. Đọc số từ YouTube Studio, file xuất, ảnh chụp hoặc số người dùng gõ vào; tính CTR kèm sai số, giữ chân, phút xem trên 1.000 lượt hiển thị, tỉ lệ đăng ký, tiến độ bật kiếm tiền; tìm đúng giây và đúng câu làm người xem bỏ đi; so trước và sau khi đổi tiêu đề, thumbnail, hook. Dùng mỗi khi người dùng hỏi về hiệu quả kênh hay video của họ: "video này sao rồi", "kênh thế nào", "sao ít view", "CTR 2% có thấp không", "đo video này", "phân tích số liệu", "nên cải thiện gì", "đổi thumbnail có ăn thua không", "chiến lược cho kênh", "bao giờ bật được kiếm tiền", "YouTube analytics", hoặc gửi ảnh chụp Studio, kể cả khi họ không nói chữ "số liệu". Không dùng để tìm trend, phân tích kênh đối thủ hay viết kịch bản (kich-ban-youtube-viral), cũng không dùng để dựng video.
compatibility: Python 3.9 trở lên. Tốt nhất khi có công cụ trình duyệt và người dùng đã đăng nhập YouTube Studio.
---

# Đo kênh YouTube

Mục tiêu: người dùng đọc xong biết **khâu nào đang yếu, vì sao tin là nó yếu, và việc kế tiếp phải làm là gì**. Một báo cáo đầy số mà không dẫn tới việc cần làm thì chưa xong.

Kênh nhỏ có một cái bẫy lớn: số ít nên nhảy lung tung. Video có 200 lượt hiển thị và CTR 1,5% nghĩa là 3 người bấm; CTR thật có thể ở bất cứ đâu từ 0,5% đến 4,3%. Đổi thumbnail vì con số đó là đổi theo may rủi. Vì vậy công cụ luôn kèm khoảng sai số, và "chưa đủ số để kết luận" là một câu trả lời đúng, miễn là nói rõ cần thêm bao nhiêu và trong lúc chờ thì làm gì.

Đường dẫn `scripts/`, `references/` tính từ thư mục của skill này.

## Quy trình

### 1. Xác định cần đo gì

| Người dùng muốn | Làm |
|---|---|
| Xem một video | Lệnh `video`, và `giu` nếu có đường giữ chân |
| Xem cả kênh | Lệnh `kenh`, rồi `video` cho video tốt nhất và video kém nhất |
| Biết thay đổi có tác dụng không | Lệnh `so` hai lần đo, hoặc `ctr` khi chỉ có hai con số |
| Hỏi nhanh một con số | Trả lời thẳng, vẫn tính sai số bằng `ctr`, không cần báo cáo dài |

Không rõ thì đo cả kênh. Một tài khoản có thể có nhiều kênh: xác nhận đúng tên kênh trước khi lấy số.

### 2. Lấy số

Đọc `references/lay-so-lieu.md`. Có ba đường: xem Studio trong trình duyệt, file người dùng xuất từ Studio, hoặc ảnh chụp và số họ gõ. Trong trình duyệt thì `scripts/doc_studio.js` đọc cả bảng một lần, khỏi chép tay. Có gì dùng nấy, ô nào không có thì để trống. Không đoán số để lấp chỗ trống, vì một con số bịa làm hỏng cả kết luận phía sau.

Lưu mỗi lần đo thành một file `so-lieu/<ten-kenh>/<ngày>.csv` trong thư mục dự án. Mỗi video một dòng, số cộng dồn từ lúc đăng. Giữ lại file cũ: đó là thứ duy nhất cho biết lần sửa trước có tác dụng không.

### 3. Tính

```bash
D=<thư mục skill>/scripts/do_kenh.py
python3 $D mau so-lieu/kenh/2026-12-23.csv                       # tạo bảng trống
python3 $D nhap <file Studio .csv hoặc .zip> -o so-lieu/kenh/2026-12-23.csv --ngay 2026-12-23
python3 $D kenh so-lieu/kenh/2026-12-23.csv --tong-dang-ky 12    # cả kênh
python3 $D video so-lieu/kenh/2026-12-23.csv --chon <mã video hoặc vài chữ trong tiêu đề>
python3 $D giu giu-chan.csv --dai 7:32 --moc <phim>/timeline.json   # chỗ người xem bỏ đi, kèm câu đang đọc
python3 $D so so-lieu/kenh/2026-12-23.csv so-lieu/kenh/2026-12-30.csv
python3 $D ctr 200 1.5 900 3.4                                   # hai CTR khác nhau thật không
```

Video dựng bằng công cụ có xuất `timeline.json` ghi giờ từng cảnh, từng chữ thì truyền vào `--moc` (định dạng ở mục 6 của `references/lay-so-lieu.md`). Video khác thì dùng `--chuong <file có danh sách chương>`.

Đọc hết phần "Lưu ý về số liệu" ở cuối kết quả. Có cảnh báo chép nhầm cột thì sửa bảng rồi tính lại, đừng đi tiếp.

Định nghĩa từng chỉ số, mốc so sánh và các bẫy: `references/chi-so.md`.

### 4. Tìm nguyên nhân, không dừng ở con số

Số liệu chỉ ra chỗ hỏng, còn vì sao hỏng thì phải mở video ra xem:

- **CTR thấp thật:** mở thumbnail ở cỡ điện thoại và đọc lại tiêu đề. Người lạ nhìn nửa giây có hiểu không, có gì để tò mò không?
- **Shorts có tỉ lệ ở lại thấp:** xem bảng theo nước trước (mục "Bẫy" trong `references/chi-so.md`). Chỉ khi các nước khác cũng thấp mới xem lại cảnh mở đầu.
- **30 giây đầu mất nhiều người:** đọc lại lời mở đầu cạnh tiêu đề. Câu đầu có trả lời đúng lời hứa của tiêu đề và ảnh bìa không?
- **Tụt giữa phim:** lấy câu và cảnh mà lệnh `giu` in ra, xem khung hình ở đúng giây đó (`ffmpeg -ss 2:22 -i phim.mp4 -frames:v 1 anh.png`).
- **Mọi khâu ổn mà ít hiển thị:** vấn đề nằm ở đề tài hoặc video còn quá mới.

Tách rõ điều đo được với điều mình đoán. "Mất 8 điểm ở 2:20" là đo được. "Vì cảnh này lặp lại ý cũ" là phỏng đoán, phải nói là phỏng đoán.

### 5. Đề ra chiến lược

Đọc `references/chien-luoc.md`: bảng khâu yếu và cách sửa, việc nào sửa được trên video đã đăng, chiến lược theo số video kênh đang có.

Chọn **một việc chính**, tối đa ba việc. Mỗi việc ghi đủ: làm gì, vì con số nào, số nào phải đổi, bao giờ đo lại. Người làm kênh một mình không làm nổi mười việc, và sửa nhiều thứ cùng lúc thì không biết cái nào có tác dụng.

### 6. Ghi nhật ký để lần sau đối chiếu

Ghi việc đã chốt vào `so-lieu/<ten-kenh>/nhat-ky.md`, mỗi việc một dòng: ngày, video, đổi gì, vì sao, mong số nào đổi, ngày đo lại, kết quả (để trống). Lần đo sau **mở nhật ký trước tiên**, điền kết quả của các việc đã đến hạn, rồi mới đề xuất việc mới. Bỏ bước này thì mỗi lần đo đều bắt đầu lại từ số không.

## Mẫu báo cáo

Trả lời ngay trong khung chat, bằng tiếng Việt thường ngày. Gọi tên chỉ số kèm nghĩa ở lần đầu, ví dụ "CTR (tỉ lệ người thấy ảnh bìa rồi bấm vào)".

```markdown
**Kết luận:** một hoặc hai câu: kênh hay video đang ở đâu, khâu yếu nhất là gì, chắc đến mức nào.

| Khâu | Số | Nhận định |
(chỉ những khâu có số, 3 đến 5 dòng)

**Vì sao:** điều thấy được khi mở video, thumbnail, câu ở đúng giây đó.

**Việc nên làm**
1. Việc chính: làm gì, vì số nào, đo lại ngày nào, thế nào là thành công.
2. (nếu có)

**Chưa kết luận được:** số nào còn ít, cần thêm bao nhiêu.
```

Người dùng muốn bản đẹp để lưu hoặc gửi đi thì mới làm thành trang hay file riêng.

## Giới hạn cần giữ

- **Chỉ đọc.** Đổi tiêu đề, thumbnail, ẩn hay đăng video đều phải có người dùng bảo rõ, từng lần một.
- **Không hứa view.** Nói "tăng cơ hội" và đưa ra con số sẽ kiểm.
- **Không khuyên mua view, đổi sub chéo, hay tự xem video của mình nhiều lần.** YouTube lọc các lượt đó, và nó làm hỏng tín hiệu về người xem thật.
- Doanh thu và số liệu người xem là chuyện riêng: chỉ ghi vào thư mục dự án, không đưa vào tìm kiếm web hay trang công khai.
