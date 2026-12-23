# Lấy số liệu từ YouTube Studio

Cuối năm 2026 YouTube đổi tên trang **Analytics** thành **Insights** trên máy tính ([hướng dẫn](https://support.google.com/youtube/answer/9717005?hl=en)). Giao diện có thể hiện một trong hai tên, tiếng Việt là "Số liệu phân tích" hoặc "Thông tin chi tiết".

## Mục lục
1. Chọn đường lấy số
2. Xem Studio trong trình duyệt
3. File xuất từ Studio
4. Ảnh chụp và số gõ tay
5. Các cột của bảng
6. Đường giữ chân

## 1. Chọn đường lấy số

| Đang có | Dùng | Hợp với |
|---|---|---|
| Trình duyệt đã đăng nhập kênh | Mục 2 | Vài chục video trở xuống |
| Người dùng chịu bấm xuất file | Mục 3 | Nhiều video, số đầy đủ nhất |
| Chỉ có ảnh hay vài con số | Mục 4 | Hỏi nhanh |

Trang công khai của kênh chỉ cho view, like, bình luận. Cần các số đó thì đọc ở trang `youtube.com/@<kênh>/videos`, đừng mở từng video: video tự chạy là YouTube tính thêm một view, làm bẩn số của kênh đang nhỏ. Thiếu hiển thị, CTR và giữ chân thì không chẩn đoán được khâu nào yếu, nên nói rõ điều đó thay vì suy đoán từ view.

Không dùng API YouTube để nuôi các phép tính ở đây: [quy định của YouTube API](https://developers.google.com/youtube/terms/developer-policies) hạn chế việc tạo chỉ số mới từ dữ liệu lấy qua API. Cũng không viết mã tự tải trang hàng loạt; cả kênh chỉ cần hai trang, thêm vài trang của video cần xem kỹ.

## 2. Xem Studio trong trình duyệt

1. Mở `https://studio.youtube.com`. Ra trang đăng nhập thì để người dùng tự đăng nhập, không nhập mật khẩu hộ.
2. **Kiểm tra tên kênh** ở góc trên bên trái. Sai kênh thì nhờ người dùng chuyển, hoặc mở thẳng `https://studio.youtube.com/channel/<mã kênh>`.
3. Mở địa chỉ bảng dưới đây, đợi khoảng 7 giây cho trang tải xong, rồi chạy cả nội dung file `scripts/doc_studio.js` bằng công cụ chạy JavaScript của trình duyệt. File này chỉ đọc trang đang mở và trả về bảng CSV đúng cột.
4. Mở `https://studio.youtube.com/channel/<mã kênh>/videos/short`, chạy lại file đó để lấy ngày đăng, điền vào cột `ngay_dang`. Video dài thì thay `short` bằng `upload`. Bỏ video chưa công khai.
5. Lưu thành `so-lieu/<kênh>/<ngày>.csv`. So tổng view trong bảng với dòng Total trên màn hình để chắc không sót video.

**Địa chỉ ra cả bảng trong một lần** (thay hai chỗ `<mã kênh>`):

```
https://studio.youtube.com/channel/<mã kênh>/analytics/hub_content/explore?entity_type=CHANNEL&entity_id=<mã kênh>&time_period=lifetime&explore_type=TABLE_AND_CHART&metrics_computation_type=DELTA&metric=EXTERNAL_VIEWS&granularity=DAY&t_metrics=EXTERNAL_VIEWS&t_metrics=ENGAGED_VIEWS&t_metrics=EXTERNAL_WATCH_TIME&t_metrics=AVERAGE_WATCH_TIME&t_metrics=AVERAGE_WATCH_PERCENTAGE&t_metrics=SHORTS_FEED_IMPRESSIONS_VTR&t_metrics=SUBSCRIBERS_NET_CHANGE&t_metrics=RATINGS_LIKES&t_metrics=COMMENTS&t_metrics=VIDEO_THUMBNAIL_IMPRESSIONS&t_metrics=VIDEO_THUMBNAIL_IMPRESSIONS_VTR&dimension=VIDEO&o_column=EXTERNAL_VIEWS&o_direction=ANALYTICS_ORDER_DIRECTION_DESC
```

**Một video:** `https://studio.youtube.com/video/<mã video>/analytics/tab-overview/period-lifetime`. Trang này có nguồn xem, tỉ lệ ở lại, nước xem và đường giữ chân. Chạy `doc_studio.js` ở đây thì ra đường giữ chân, lưu thành CSV rồi đưa cho lệnh `giu`.

**Tách theo nước**, việc nên làm trước khi kết luận về hook: dùng địa chỉ trên nhưng đổi `channel/<mã kênh>/analytics/hub_content` thành `video/<mã video>/analytics/hub_overview`, `entity_type=VIDEO`, `entity_id=<mã video>`, `dimension=COUNTRY`, và chỉ giữ ba cột `EXTERNAL_VIEWS`, `ENGAGED_VIEWS`, `SHORTS_FEED_IMPRESSIONS_VTR`. Để nguyên phần kênh và chỉ đổi `dimension` thì ra bảng theo nước của cả kênh.

Các địa chỉ này kiểm ngày 23/12/2026 và không nằm trong tài liệu chính thức. Không mở được thì đi bằng menu: **Insights / Analytics → Advanced mode → Breakdown: Content → Lifetime**. Studio chốt số chậm khoảng hai ngày, nên bảng này thấp hơn số hiện theo thời gian thực; ghi rõ số chốt tới ngày nào (dòng ngày ở góc trên của trang).

Chọn Lifetime cho mọi lần đo, vì lệnh `so` lấy số mới trừ số cũ. Hai lần đo khác kiểu khoảng ngày thì phép trừ vô nghĩa.

## 3. File xuất từ Studio

Nhờ người dùng làm trên máy tính: **Insights → Advanced Mode → Breakdown: Content → Lifetime → thêm cột → Export current view** (Xuất chế độ xem hiện tại) → CSV. Thường ra một file zip có ba file, bảng cần dùng là `Table data.csv`. Mỗi lần xuất tối đa 500 dòng.

```bash
python3 scripts/do_kenh.py nhap ~/Downloads/<file>.zip -o so-lieu/<kenh>/<ngày>.csv --ngay <ngày xuất>
```

Lệnh `nhap` nhận tiêu đề cột tiếng Anh lẫn tiếng Việt, bỏ dòng Total, rồi in cột nào nhận được, cột nào thiếu, cột nào không dùng. **Đọc ba dòng đó**: tên cột của YouTube hay đổi, cột quan trọng rơi vào "không dùng" thì sửa tên cột trong file rồi chạy lại. Shorts phải tự ghi `shorts` vào cột `loai`, vì file xuất không phân biệt.

Tự bấm xuất file trên máy người dùng là tải file về: hỏi trước.

## 4. Ảnh chụp và số gõ tay

Chép vào bảng, ô nào không thấy thì để trống. Hỏi thêm đúng những số còn thiếu mà có thể đổi kết luận, theo thứ tự: lượt hiển thị, CTR, xem trung bình, còn xem ở 0:30. Đừng gửi cả danh sách dài.

Ảnh chụp hay làm tròn ("1,2 N"): vẫn dùng được, nhưng nói rõ là số tròn.

## 5. Các cột của bảng

| Cột | Tên trong Studio | Cách ghi |
|---|---|---|
| `video_id` | Content | mã 11 ký tự trong link |
| `tieu_de` | Video title | |
| `loai` | | `dai`, `shorts` hoặc `live`; để trống là `dai` |
| `ngay_dang` | Video publish time | 2026-12-23 |
| `do_dai` | Duration | 7:32 hoặc số giây |
| `hien_thi` | Thumbnail impressions | |
| `ctr` | Thumbnail impressions click-through rate | theo phần trăm: 1.7 là 1,7% |
| `view` | Views | |
| `view_that` | Engaged views | lượt ở lại xem quá vài giây đầu |
| `gio_xem` | Watch time (hours) | |
| `xem_tb` | Average view duration | 2:56 |
| `ty_le_xem` | Average percentage viewed | theo phần trăm |
| `giu_30s` | dòng "still watching at 0:30" ở thẻ giữ chân | theo phần trăm |
| `o_lai` | Stayed to watch (chỉ Shorts) | theo phần trăm |
| `dang_ky` | Subscribers | số tăng trừ số mất, có thể âm |
| `like`, `binh_luan` | Likes, Comments | |
| `ngay_lay` | | ngày đọc số |

## 6. Đường giữ chân

Nằm ở Overview hoặc Engagement của từng video. YouTube cần 1 đến 2 ngày để xử lý, và chỉ đánh dấu các khoảnh khắc nổi bật khi video dài ít nhất 60 giây và có ít nhất 100 view ([nguồn](https://support.google.com/youtube/answer/9314415?hl=en)).

Nếu trong Studio thấy số lớn hơn 100% ở đầu Shorts thì đó là người xem lại vòng hai, không phải lỗi.

Từ ngày 25/11/2026 có giữ chân theo từng giây; khoảng ngày bắt đầu sớm hơn thì chỉ thấy bản thô.

Ghi thành CSV hai cột, cột đầu là giây, phút:giây, hoặc phần trăm video (tiêu đề cột phải có dấu `%`):

```csv
Lúc,Còn xem (%)
0:00,100
0:15,71
0:30,58
```

Trong trình duyệt thì `doc_studio.js` đọc được khoảng 100 điểm. Không dùng được thì rê chuột trên biểu đồ mà đọc, cách nhau 10 đến 15 giây, dày hơn ở 30 giây đầu. Công cụ cần ít nhất 5 điểm, và chỗ tụt chỉ chính xác bằng khoảng cách giữa hai điểm.

Video từ 3 phút trở xuống thì lệnh `giu` tự đọc kiểu Shorts: chia đoạn và tính bao nhiêu phần người đang xem bỏ đi. Kiểu này cần điểm dày, tối đa 2 giây một điểm.

**File `timeline.json` cho `--moc`**, nếu công cụ dựng phim của bạn xuất được giờ từng cảnh và từng chữ (tính bằng giây). `id` viết dạng `phần/cảnh`, phần đứng trước dấu `/` được dùng làm tên chương:

```json
{"shots": [{"start": 0, "id": "mo-dau/canh-1"}, {"start": 6.5, "id": "phan-1/canh-2"}],
 "lines": [{"words": [[0.2, "Chữ"], [0.5, "đầu"], [0.8, "tiên"]]}]}
```

Không có thì dùng `--chuong` với file chữ, mỗi dòng một chương như trong mô tả video: `0:00 Mở đầu`.
