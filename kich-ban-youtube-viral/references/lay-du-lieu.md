# Lấy và đọc dữ liệu top view

## Mục lục
1. Chọn đường lấy dữ liệu
2. Chọn từ khóa, thị trường, khoảng thời gian
3. Đường A: trình duyệt
4. Đường B: YouTube Data API
5. Đường C và D: tìm kiếm web, người dùng gửi
6. Ghi CSV và chấm điểm
7. Bẫy khi đọc số view
8. Giải mã một video mẫu

## 1. Chọn đường lấy dữ liệu

| Đang có | Dùng | Độ tin cậy |
|---|---|---|
| Biến môi trường `YOUTUBE_API_KEY` | Đường B: `top_video.py tim`, nhanh và đủ số liệu nhất | Cao |
| Công cụ trình duyệt | Đường A: xem trang tìm kiếm YouTube, ghi CSV | Cao |
| Chỉ có tìm kiếm web | Đường C: tìm tên video và kênh, số view thường cũ hoặc thiếu | Thấp, phải nói rõ |
| Không có gì ở trên | Đường D: nhờ người dùng gửi 5 đến 10 link hoặc ảnh chụp màn hình | Tùy dữ liệu |

Khóa API giúp nhanh hơn nhưng không bắt buộc. Đừng dừng công việc để đòi khóa.

## 2. Chọn từ khóa, thị trường, khoảng thời gian

- **Từ khóa:** 2 đến 3 cụm cho mỗi thị trường. Trộn cụm chỉ ngách ("lịch sử việt nam") với cụm chỉ dạng video ("vì sao", "thử thách 24h", "100 năm trước"). Cụm chỉ dạng thường lộ ra công thức đang nổ, cụm chỉ ngách cho biết đối thủ. Khi kiểm tra ở Việt Nam đã ai làm chưa, tìm thêm tên đồ vật cụ thể ("ổ rơm", "đắp chiếu").
- **Nước ngoài:** tìm bằng từ người bản xứ dùng, đừng dịch từng chữ. "Mẹo tiết kiệm lương 10 triệu" thành "how to save money low income", không phải "tips saving salary 10 million".
- **Chọn nước nào:** luôn có Mỹ (US), thêm một nước gần Việt Nam về khí hậu, món ăn hay nếp sống: Ấn Độ, Thái Lan, Indonesia, Hàn Quốc, Nhật Bản, Đài Loan. Ý tưởng từ các nước này thường Việt hóa dễ hơn ý tưởng Mỹ.
- **Khoảng thời gian:** bắt đầu từ 7 ngày. Người dùng còn phải quay và dựng, video đã nổ từ ba bốn tuần trước thì lúc họ đăng thường đã nguội. Cần bám tin nóng thì xem thêm 1 ngày. Tuần đó có dưới 5 video trên 10 nghìn view thì đổi từ khóa trước, vẫn ít mới nới ra 30 ngày và nói rõ là đã nới. Video 12 tháng chỉ dùng để học cách kể.

**Trend này còn kịp làm không?** Với mỗi ý sáng giá, quét lại cùng từ khóa với 30 ngày rồi so với 7 ngày:

| Thấy gì | Loại | Nên làm |
|---|---|---|
| Gắn với một tin, một người, một sự kiện | Tin nóng | Đăng được trong 1 đến 2 ngày thì làm, không thì bỏ |
| Tuần này từ 2 kênh trở lên cùng nổ, trước đó chưa thấy | Đang lên | Tốt nhất. Shorts đăng trong 2 đến 3 ngày, video dài trong 1 tuần |
| Nổ rải rác suốt 30 ngày và tuần này vẫn có video mới nổ | Bền | Cứ làm kỹ, cần góc riêng |
| Nổ cách đây 2 đến 4 tuần, video tuần này đều yếu | Đang nguội | Bỏ, hoặc chỉ mượn cách kể cho chủ đề khác |

Đây là phán đoán từ số liệu lúc quét, không phải dự báo chắc chắn. Ghi loại và hạn nên đăng vào bản giao.

## 3. Đường A: trình duyệt

**Nhanh nhất:** công cụ trình duyệt chạy được JavaScript thì mở `https://www.youtube.com`, sửa bốn dòng cài đặt đầu file `scripts/quet_youtube.js` (từ khóa từng nước, video dài hay Shorts, số ngày, số video) rồi chạy cả file trong trang. Khoảng 10 giây sau có CSV đủ view, số đăng ký, like, ngày đăng và mức view thường ngày của kênh. Tối đa 4 từ khóa mỗi lần để khỏi quá giờ. `tim_thay` ghi số video của từng từ khóa, từ nào ra 0 thì đổi cách nói. Lưu phần `csv` ra file rồi làm tiếp mục 6.

Kết quả theo từ khóa có thể lẫn video nước khác (tìm "kitchen hacks" ra cả tiếng Nga, tiếng Hindi). Xem tiêu đề rồi sửa cột `thi_truong` hoặc bỏ dòng đó.

**Làm tay** khi không chạy được đoạn mã: mở `https://www.youtube.com/results?search_query=TỪ+KHÓA&sp=MÃ`. Các mã dưới đây đã thử chạy ngày 22/12/2026:

| Muốn lấy | `sp` |
|---|---|
| Video, tuần này, nhiều người xem | `CAMSBAgDEAE%3D` |
| Video, tháng này, nhiều người xem | `CAMSBAgEEAE%3D` |
| Video, năm nay, nhiều người xem | `CAMSBAgFEAE%3D` |
| Video, mọi thời gian, nhiều người xem | `CAMSAhAB` |
| Video, hôm nay, nhiều người xem | `CAMSBAgCEAE%3D` |
| Shorts, tuần này | `EgQIAxAJ` |
| Shorts, tháng này | `EgQIBBAJ` |
| Shorts, năm nay | `EgQIBRAJ` |

YouTube có thể đổi mã. Nếu trang không lọc đúng, bấm nút Filters (Bộ lọc) và chọn tay.

Những điều dễ vấp:
- Danh sách tải chậm vài giây. Thấy trống thì chờ rồi đọc lại, đừng kết luận là không có video.
- "Popularity" không xếp đúng theo số view. Ghi hết trang đầu rồi để công cụ xếp.
- **Shorts:** từ khóa quá ngắn ("vì sao", "kitchen hacks") kèm lọc thời gian thì ra trang trống, từ khóa cụ thể 3 đến 5 chữ thì ra đủ. Trang hashtag (`https://www.youtube.com/hashtag/TÊN/shorts`, viết liền không dấu) có nhiều Shorts nổ nhưng trộn cả video từ mấy năm trước, nên phải xem ngày đăng từng cái. Công cụ quét ở trên đã lo cả hai việc này.
- YouTube tự dịch một số tiêu đề sang ngôn ngữ giao diện. Mở video để lấy tiêu đề gốc trước khi phân tích cách đặt tiêu đề.
- Trang tìm kiếm không có số đăng ký và like. Mở trang của 8 đến 10 video đứng đầu mỗi thị trường để ghi thêm hai số đó, ngày đăng chính xác và số bình luận.
- Với 2 đến 3 ứng viên sáng giá nhất, mở tab Videos của kênh, lấy mức view ở giữa của khoảng 10 video gần đây rồi ghi vào cột `view_thuong_kenh`.
- Bản chép lời: bấm "...more" dưới video rồi "Show transcript" (Hiện bản chép lời). Shorts không có nút này: bấm dấu ba chấm, bật Captions (Phụ đề) rồi xem hết một lượt và ghi lại. Video tiếng nước ngoài thì chọn dịch tự động sang tiếng Việt hoặc tiếng Anh, và nhớ đổi lại phụ đề gốc trước khi đếm tốc độ nói.

Chỉ đọc trang. Không đăng nhập, không like, không bình luận hộ người dùng.

## 4. Đường B: YouTube Data API

```bash
python3 scripts/top_video.py tim "VN=mùa đông ngày xưa" "US=winter 100 years ago" "IN=100 साल पहले" --ngay 7 --loai dai --ra du-lieu.csv
```

- `--loai dai` bỏ video từ 3 phút trở xuống, `--loai shorts` chỉ lấy video từ 3 phút trở xuống.
- Công cụ tự lấy số đăng ký, like và mức view thường ngày của kênh cho các video đầu bảng.
- Hạn mức miễn phí là 100 lượt tìm mỗi ngày. Mỗi từ khóa tốn 2 lượt với video dài, 1 lượt với Shorts.
- Danh sách "mostPopular" của API từ 7/2025 chỉ còn nhạc, phim, game nên không dùng để tìm xu hướng cho các ngách khác.

Người dùng muốn có khóa thì tự làm: vào Google Cloud Console, tạo dự án, bật "YouTube Data API v3", tạo API key, giới hạn khóa chỉ dùng cho API này, rồi đặt vào biến môi trường `YOUTUBE_API_KEY`. Đừng bảo họ dán khóa vào khung chat, vì khóa sẽ nằm lại trong lịch sử trò chuyện.

## 5. Đường C và D: tìm kiếm web, người dùng gửi

- **Tìm kiếm web** hợp để tìm tên video, tên kênh, bài báo nói về video đang nổ. Số view trong kết quả thường cũ. Không xếp hạng dựa trên số đó, và ghi rõ trong bản giao rằng dữ liệu chưa kiểm chứng.
- **Người dùng gửi link, ảnh chụp:** ghi lại vào CSV như thường, chỗ nào thiếu thì để trống.

## 6. Ghi CSV và chấm điểm

```csv
thi_truong,tieu_de,kenh,view,sub,view_thuong_kenh,ngay_dang,thoi_luong,like,binh_luan,url
VN,"Tiêu đề, có dấu phẩy thì đặt trong ngoặc kép",Tên kênh,1.2M,8.58K,,3w ago,12:23,1743,45,https://www.youtube.com/watch?v=...
```

- Bắt buộc: `tieu_de`, `view`, `ngay_dang`. Nên có thêm `sub`, `like`, `thoi_luong`, `url`. `thi_truong` là mã nước hai chữ, bỏ trống thì hiểu là VN.
- Chép nguyên số như trên màn hình, tiếng Anh hay tiếng Việt đều được: `1.2M`, `1,2 Tr`, `648 N`, `1.328.949`; `3w ago`, `3 tuần trước`, `15 thg 11, 2026`.

```bash
python3 scripts/top_video.py tinh du-lieu.csv
```

Công cụ in bảng cho từng thị trường, kèm so sánh độ dài video và dạng tiêu đề giữa nhóm đầu bảng với cả nhóm. Video dưới 10 nghìn view không được chấm điểm, vì view/sub của kênh vài chục đăng ký chỉ là may rủi (đổi mức này bằng `--san-view`). Thị trường có dưới 5 video đủ view thì chỉ xếp theo view/ngày. Với Shorts, nhìn cột "Vượt kênh" trước: cùng một kênh mà vượt mức thường ngày cả trăm lần thì công lớn là của ý tưởng. Điểm chỉ để lọc bớt, việc chọn video mẫu vẫn cần đọc tiêu đề và mở video ra xem.

## 7. Bẫy khi đọc số view

- **Tổng view lớn không có nghĩa là đang nổ.** 1,2 triệu view trong 10 tháng là 4 nghìn view mỗi ngày. 460 nghìn view trong 10 ngày là 46 nghìn mỗi ngày.
- **Kênh lớn kéo view nhờ fan.** Kênh 10 triệu đăng ký đạt 3 triệu view chưa nói lên điều gì về ý tưởng. Kênh 3 nghìn đăng ký đạt 2 triệu view thì có.
- **Từ 27/08/2026 view được đếm ngay khi video bắt đầu phát, kể cả tự phát trên trang chủ.** Từ 16/11/2026 còn cộng thêm người xem chung trên TV. View của video mới vì thế cao hơn video cũ cùng sức hút. Chỉ so các video đăng gần nhau.
- **View quảng cáo cũng nằm trong số view công khai.** Video có like và bình luận thấp hẳn so với cả nhóm có thể đã chạy quảng cáo. Mẫu đo tháng 12/2026: like trên view từ 0,13% đến 0,77% ở 10 video Việt, từ 0,30% đến 1,15% ở 5 video nước ngoài. Hãy so với nhóm vừa lấy, đừng dùng mốc 3 đến 5% của các bài viết cũ.
- **Tin nóng, bóng đá, phim mới, ca nhạc** nổ nhờ sự kiện. Chỉ học cách mở đầu, đừng chép chủ đề khi sự kiện đã qua.
- **Cùng một dạng nhưng kết quả lệch nhau rất xa.** Tháng 12/2026, dạng "100 năm trước không có chăn thì ngủ mùa đông thế nào" ở Ấn Độ có kênh đạt 6,6 triệu view sau ba tuần, có kênh đăng cùng khoảng thời gian với tiêu đề gần giống chỉ được 17 nghìn. Dạng đã chứng minh giúp tăng cơ hội chứ không bảo đảm, và người làm sớm trong một ngôn ngữ có lợi thế lớn.

## 8. Giải mã một video mẫu

Đọc bản chép lời, danh sách chương và bình luận nhiều like, rồi điền:

| Cần biết | Cách tìm |
|---|---|
| Lời hứa | Tiêu đề và thumbnail khiến người ta tin sẽ biết được điều gì? |
| Lý do bấm | Nghịch lý, bí ẩn, liên quan tới chính mình, sợ thiệt, ngưỡng mộ, hay hoài niệm? |
| Mở đầu | Câu đầu tiên là cảnh, con số, câu hỏi hay luật chơi? Lời hứa được nhắc lại ở giây thứ mấy? |
| Câu hỏi treo | Câu nào mở ra mà chưa trả lời? Được trả lời ở phút nào? |
| Thứ tự tiết lộ | Đáp án một phần, phản biện, đáp án đầy đủ nằm ở đâu theo phần trăm thời lượng? |
| Cách kết | Dừng ngay sau lời giải hay kéo dài? Mời bình luận bằng câu hỏi nào? |
| Khoảng trống | Bình luận hỏi thêm, cãi, đính chính hay kể chuyện gì mà video bỏ qua? |

Ghi bằng lời của mình. Bản chép lời là tác phẩm của người khác: học khung và nhịp, không chép câu chữ.
