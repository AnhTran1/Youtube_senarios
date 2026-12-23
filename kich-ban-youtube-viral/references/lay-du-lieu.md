# Lấy và đọc dữ liệu top view

## Mục lục
1. Chọn nguồn số liệu
2. Chọn từ khóa, thị trường, khoảng thời gian
3. Đón trend sớm
4. Xem trên trang YouTube
5. YouTube Data API
6. YouTube Studio, ảnh chụp và link người dùng gửi
7. Xếp loại trend và chấm điểm
8. Bẫy khi đọc số view
9. Giải mã một video mẫu

## 1. Chọn nguồn số liệu

| Đang có | Dùng để | Đọc mục |
|---|---|---|
| Công cụ trình duyệt và tìm kiếm web | Tìm các kênh trong ngách, mở trang từng kênh xem video nào đang vượt trội. Không cần khóa | 4 |
| Khóa YouTube API (biến `YOUTUBE_API_KEY`, hoặc đã lưu bằng lệnh `khoa`) | Liệt kê nhanh video theo từ khóa, nước và ngày đăng. Hợp nhất khi xem nhiều nước hoặc xem đều đặn | 5 |
| Người dùng có kênh YouTube | Mục Nghiên cứu trong YouTube Studio: công cụ của chính YouTube, có sẵn điểm đột phá của từng video | 6 |
| Không có gì ở trên | Nhờ người dùng gửi 5 đến 10 link hoặc ảnh chụp | 6 |

Các nguồn bổ sung cho nhau, có gì dùng nấy. Chưa có khóa thì đừng dừng công việc để đòi, chỉ gợi ý lấy khóa khi người dùng muốn xem trend đều đặn.

**Giữ đúng luật của YouTube,** vì kênh và khóa API đều đứng tên người dùng:

- YouTube không cho công cụ tự động vào trang tìm kiếm `/results` ([robots.txt](https://www.youtube.com/robots.txt)), và [Điều khoản](https://www.youtube.com/t/terms) cấm truy cập bằng robot hay trình cào dữ liệu khi chưa được phép. Vì vậy trợ lý không tự mở trang tìm kiếm mà để người dùng bấm mở, và không viết mã tải trang ở chế độ nền. Trang kênh, trang video thì mở từng trang khi cần, chỉ đọc, dưới khoảng 20 trang mỗi lần. Người dùng muốn xem đều đặn mỗi tuần thì khuyên chuyển sang khóa API, vì đó là đường chính thức.
- [Quy định của YouTube API](https://developers.google.com/youtube/terms/developer-policies) cấm tạo chỉ số mới từ số liệu lấy qua API và cấm giữ số liệu đó quá 30 ngày. Vì vậy lệnh `tim` chỉ in số gốc. Đừng đưa các số này vào `trend` hay `tinh`, cũng đừng tự tính view/ngày từ chúng: đọc danh sách rồi nhận định theo bảng ở mục 7.

## 2. Chọn từ khóa, thị trường, khoảng thời gian

- **Đi từ rộng đến hẹp.** Từ khóa rộng ("cách làm", "mẹo hay") để thấy ý, nhưng kết quả lẫn cả game, làm móng, phim bộ nên không kết luận được gì từ đó. Thấy ý hay thì tìm lại bằng từ khóa sát ý ấy rồi mới xếp loại trend. Ví dụ ngày 22/12/2026: "cách làm" cho thấy một video muối dưa được 206 nghìn view sau 6 ngày, tìm tiếp "muối dưa cải" thì cả sáu kênh từng nổ đều đã đăng từ 6 ngày trở lên, 3 ngày qua không có ai. Nhìn số view thì tưởng đang nóng, thật ra trend này đang nguội.
- **Trộn hai loại cụm,** 2 đến 3 cụm cho mỗi thị trường: cụm chỉ ngách ("lịch sử việt nam") cho biết đối thủ, cụm chỉ dạng video ("vì sao", "thử thách 24h", "100 năm trước") lộ ra công thức đang nổ.
- **Kiểm tra Việt Nam đã ai làm chưa thì tìm không lọc:** bỏ `sp` khỏi đường dẫn và đặt `SAN = 0` ở đoạn A, hoặc dùng `tim ... --tu 2010-01-01` nếu có khóa. Tìm thêm tên đồ vật cụ thể ("ổ rơm", "đắp chiếu"). Bộ lọc kèm cụm dài dễ báo trống nhầm: ngày 22/12/2026, "cách bóc đậu nhanh bằng vòng tay" kèm lọc nhiều người xem ra trang trống, bỏ lọc thì ra cả loạt video bóc đậu.
- **Muốn xem nước nào thì gõ tiếng nước đó,** bằng từ người bản xứ dùng, đừng dịch từng chữ. "Mẹo tiết kiệm lương 10 triệu" thành "how to save money low income", không phải "tips saving salary 10 million". Cụm từ sẵn cho từng nước và cách lọc theo nước của kênh nằm trong `khu-vuc.md`.
- **Chọn nước nào:** người dùng đã nêu nước hay vùng thì chỉ theo khu vực đó, đọc `khu-vuc.md`. Không nêu thì luôn có Mỹ (US), thêm một nước gần Việt Nam về khí hậu, món ăn hay nếp sống: Ấn Độ, Thái Lan, Indonesia, Hàn Quốc, Nhật Bản, Đài Loan. Ý tưởng từ các nước này thường Việt hóa dễ hơn ý tưởng Mỹ.
- **Khoảng thời gian:** 3 ngày. Người dùng còn phải quay và dựng, nên trend đã nổ cả tuần thì lúc họ đăng thường đã nguội. Trong 3 ngày có dưới 5 video trên 10 nghìn view thì làm theo thứ tự: đổi từ khóa, thêm nước khác, rồi hạ sàn xuống `--san-view 3000`, vì video mới chưa kịp gom view. Vẫn ít thì nới ra 7 ngày là tối đa, và nói rõ là đã nới. Video cũ hơn chỉ dùng để học cách kể.

## 3. Đón trend sớm

Đợi trend đông ở Việt Nam rồi mới làm thì dễ muộn. Các nguồn này cho thấy ý từ trước đó:

| Nguồn | Cách xem | Dùng để |
|---|---|---|
| Kênh cùng ngách, trong nước và nước ngoài | Mở trang 5 đến 8 kênh, chạy đoạn C (mục 4) | Thấy video đang vượt mức thường ngày của chính kênh đó. Một ý vượt trội ở hai kênh trở lên là dấu hiệu rất mạnh |
| Nước ngoài 3 ngày qua | Từ khóa nước ngoài, trang lọc tuần này, chỉ lấy video từ 3 ngày trở lại | Tìm dạng nhiều kênh ở đó cùng nổ mà Việt Nam chưa thấy |
| Cùng mùa năm ngoái | Ví dụ quanh Tết 2026 (17/2): thêm `after:2026-01-10 before:2026-02-25` vào từ khóa, mã `CAMSAhAB`; có khóa thì `tim ... --tu 2026-01-10 --den 2026-02-25` | Trước Tết, Trung thu, mùa thi: ý nào từng nổ, và nổ khi đăng trước lễ bao nhiêu ngày |
| Gợi ý ở ô tìm kiếm | Nhờ người dùng gõ "cách làm " có dấu cách ở cuối, không bấm tìm, rồi chụp danh sách hiện ra | Biết người ta đang gõ gì |
| Google Trends | Xem ngay dưới | Biết chuyện nào còn nóng, chuyện nào đã tắt |

Hai trang Google Trends sau không cần đăng nhập (thử ngày 22/12/2026):

- **Đang thịnh hành:** `https://trends.google.com/trending?geo=VN&hours=48&hl=vi` (48 giờ qua; `hours=24` là một ngày). "Đang hoạt động" là còn nóng, "Kéo dài X giờ" là đã tắt. Phần lớn là tin tức, thể thao, người nổi tiếng. Lọc theo chủ đề bằng nút "Tất cả danh mục" (thêm `&category=5` là đồ ăn), chờ khoảng 6 giây cho bảng đổi, và chỉ tính những dòng đang hiện. Mục đồ ăn thường chỉ có vài dòng, chủ yếu là tin giá cả.
- **Tìm kiếm trên YouTube:** `https://trends.google.com/trends/explore?date=now%207-d&geo=VN&gprop=youtube&q=TỪ+KHÓA&hl=vi`, xem các cụm từ "Gia tăng". Trang này cũng không cho công cụ tự động vào ([robots.txt](https://trends.google.com/robots.txt)), nên đưa đường dẫn để người dùng tự mở rồi gửi ảnh chụp. Google báo sắp đóng trang, không mở được thì bỏ qua.

## 4. Xem trên trang YouTube

**Trang kênh và trang video: trợ lý tự mở.** Đây là cách tìm ý theo ngách, theo nước, theo vùng mà không cần tới trang tìm kiếm:

1. Tìm kênh bằng tìm kiếm web, giới hạn trong `youtube.com` nếu công cụ cho phép, bằng tiếng của nơi cần xem: `살림 요리 채널`, `kênh nấu ăn miền Tây Cà Mau Sóc Trăng`. Kết quả có sẵn đường dẫn kênh.
2. Mở `https://www.youtube.com/@kenh/videos` (hoặc `/shorts`) của 5 đến 8 kênh, chờ khoảng 3 giây, rồi chạy **đoạn C** của `scripts/doc_trang.js` bằng công cụ chạy JavaScript của trình duyệt. Đoạn này cho số đăng ký, mức view thường ngày, các video đăng trong 3 ngày qua gấp mấy lần mức thường, rồi vài video cũ hơn để đối chiếu, và báo luôn nếu kênh đã ngừng đăng. Video mới một ngày mà đã vượt mức thường là dấu hiệu mạnh, vì nó chưa gom đủ view.
3. Ý nào cùng vượt trội ở hai kênh trở lên trong 3 ngày qua thì đem kiểm tra kỹ. Mới một kênh thì tìm thêm kênh khác xem có ai làm cùng ý không. Ví dụ ngày 22/12/2026 ở Hàn Quốc, chuyện sắp tủ lạnh sau khi đi Costco được [104 nghìn view sau một ngày](https://youtu.be/9kZpSNSF9lQ) ở kênh 살림맨 (thường 47 nghìn) và 1,1 triệu view sau một tháng ở kênh [꿀주부](https://www.youtube.com/@Honeyjubu/videos) (thường 696 nghìn).
4. Mở 3 đến 5 video định học theo (`https://youtu.be/MÃ`) và chạy **đoạn D**: có like, ngày đăng chính xác, tiêu đề gốc, tên kênh.

Muốn biết kênh ở nước nào thì mở `/@kenh/about` rồi chạy lại đoạn C.

**Trang tìm kiếm: người dùng bấm mở.** Cần tới khi muốn biết bao nhiêu kênh cùng làm một ý, hoặc Việt Nam đã ai làm chưa:

1. Soạn sẵn 3 đến 6 đường dẫn dạng `https://www.youtube.com/results?search_query=TỪ+KHÓA&sp=MÃ`, cái cần nhất ở trên, và nói một câu vì sao cần họ bấm giúp.
2. Trang mở ở nơi trợ lý xem được (khung trình duyệt của Claude, Claude in Chrome) thì chạy **đoạn A** cho video dài, **đoạn B** cho Shorts, ngay trên trang đang mở. Từ khóa tiếng nước ngoài thì sửa `NUOC` ở đầu đoạn. Muốn so cùng một ý giữa các nước thì đặt `Y` là tên ý. Kết quả là CSV, dán nguyên vào một file, các lần sau dán nối tiếp xuống dưới.
3. Trang mở ở chỗ khác thì nhờ họ chụp màn hình, hoặc chọn hết chữ trên trang, chép rồi dán vào khung chat, và ghi CSV theo mẫu ở mục 7.
4. YouTube không có bộ lọc 3 ngày. Dùng trang lọc theo tuần: đoạn A và B giữ lại mọi video của 3 ngày qua và đếm riêng. Có thêm trang lọc theo tháng của cùng từ khóa thì mới biết trend đang lên hay đang nguội. Trang theo tuần có trên 20 video thì mở thêm trang hôm nay, vì video mới dễ bị video cũ nhiều view hơn đẩy xuống.

| Muốn lấy (đã thử ngày 22/12/2026) | `sp` |
|---|---|
| Video dài, tuần này, nhiều người xem | `CAMSBAgDEAE%3D` |
| Video dài, tháng này, nhiều người xem | `CAMSBAgEEAE%3D` |
| Video dài, hôm nay, nhiều người xem | `CAMSBAgCEAE%3D` |
| Video dài, năm nay, nhiều người xem | `CAMSBAgFEAE%3D` |
| Video dài, mọi thời gian, nhiều người xem | `CAMSAhAB` |
| Shorts, hôm nay | `EgQIAhAJ` |
| Shorts, tuần này | `EgQIAxAJ` |
| Shorts, tháng này | `EgQIBBAJ` |

YouTube có thể đổi mã. Trang không lọc đúng thì bấm nút Filters (Bộ lọc) và chọn tay.

Những điều dễ vấp:
- **Shorts cho ít kết quả.** Mỗi từ khóa lọc theo tuần chỉ ra khoảng 5 đến 25 Shorts, từ khóa quá ngắn ("vì sao") thì ra trang trống. Dùng 4 đến 6 từ khóa cụ thể, mỗi cụm 3 đến 5 chữ. Shorts không lọc theo "nhiều người xem" kèm thời gian được, nên cứ lấy hết rồi để công cụ xếp theo view.
- **Tiêu đề bị dịch.** Trang tìm kiếm, và đôi khi cả trang kênh, tự dịch tiêu đề sang ngôn ngữ giao diện. Đoạn D cho tiêu đề gốc, chỉ phân tích cách đặt tiêu đề từ bản gốc.
- "Popularity" (Mức độ phổ biến) không xếp đúng theo số view. Đoạn A đã tự xếp lại.
- **Trang trống chưa chắc là không có video.** Đọc lý do đoạn A, B in ra, thử lại không lọc và thử cách gọi khác rồi mới kết luận.
- **Bản chép lời:** bấm "...more" dưới video rồi "Show transcript" (Hiện bản chép lời). Shorts không có nút này: bấm dấu ba chấm, bật Captions (Phụ đề) rồi xem hết một lượt và ghi lại. Video tiếng nước ngoài thì chọn dịch tự động sang tiếng Việt hoặc tiếng Anh, và nhớ đổi lại phụ đề gốc trước khi đếm tốc độ nói.

Chỉ đọc trang. Không đăng nhập, không like, không bình luận hộ người dùng. Không chạy được JavaScript thì đọc chữ trên trang và ghi tay.

## 5. YouTube Data API

```bash
python3 scripts/top_video.py tim "VN=cách làm" "Hàn Quốc=만드는 법"
python3 scripts/top_video.py tim "VN=muối dưa cải" "KR=김치 담그는 법" --ngay 31
python3 scripts/top_video.py tim "VN=mâm cỗ tết" --tu 2026-01-10 --den 2026-02-25
```

- Lệnh đầu tìm rộng trong 3 ngày. Lệnh hai kiểm tra một ý: từ 4 ngày trở lên, công cụ tách riêng 3 ngày qua với quãng trước để thấy trend còn nóng không. Lệnh ba xem cùng mùa năm ngoái.
- `--loai dai` (mặc định) bỏ video từ 3 phút trở xuống, `--loai shorts` chỉ lấy video từ 3 phút trở xuống. `--san-view 0` hiện cả video ít view.
- `--dung-nuoc` bỏ video của kênh khai ở nước khác, cần nhất với từ khóa tiếng Anh.
- Miễn phí 100 lượt tìm mỗi ngày. Mỗi từ khóa tốn 2 lượt, xem từ 4 ngày trở lên thì tốn 4. Shorts tốn một nửa.
- File kịch bản để lâu hơn 30 ngày thì xóa các con số lấy qua API, chỉ giữ link.
- Danh sách "mostPopular" của API từ 7/2025 chỉ còn nhạc, phim, game nên không dùng để tìm xu hướng cho các ngách khác.

**Người dùng tự lấy khóa,** bốn bước, theo đúng thứ tự:

1. [Tạo dự án](https://console.cloud.google.com/projectcreate) trên Google Cloud, đặt tên gì cũng được.
2. Mở [YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com), kiểm tra đang chọn đúng dự án rồi bấm **Enable** (Bật).
3. Vào [Credentials](https://console.cloud.google.com/apis/credentials) (Thông tin xác thực), bấm **Create credentials** → **API key**. Ở phần giới hạn API, chọn YouTube Data API v3 rồi bấm **Create**.
4. Chạy lệnh dưới trong Terminal và dán khóa vào đó. Đừng nhận khóa qua khung chat, vì khóa sẽ nằm lại trong lịch sử trò chuyện.

```bash
python3 scripts/top_video.py khoa
```

## 6. YouTube Studio, ảnh chụp và link người dùng gửi

**Mục Nghiên cứu trong YouTube Studio** là công cụ chính thức và miễn phí cho chủ kênh, tìm được video vượt trội của cả kênh khác ([hướng dẫn](https://support.google.com/youtube/answer/17232321?hl=vi)). Nhờ người dùng làm trên máy tính: YouTube Studio → **Thông tin chi tiết** (Insights) → **Nghiên cứu** (Research), gõ chủ đề, lọc theo **Ngày tải lên** và **Điểm đột phá** (Outlier Score, video gấp mấy lần mức trung bình của kênh), rồi gửi ảnh chụp. Kênh chưa có mục này thì vào **Số liệu phân tích** → [**Xu hướng**](https://support.google.com/youtube/answer/11962757?hl=vi) (Trends). Trang này nằm trong tài khoản của họ, nên chỉ tự mở khi họ đồng ý.

**Link, ảnh chụp, chữ chép từ trang:** ghi vào CSV như thường, chỗ nào thiếu thì để trống.

**Tìm kiếm web** hợp để tìm tên kênh, tên video, bài báo nói về video đang nổ. Số view trong đó thường cũ hoặc thiếu, không dùng để xếp hạng. Giới hạn trong `youtube.com` thì trả lời được một nửa câu hỏi "Việt Nam đã ai làm chưa": thấy video cùng ý thì chắc chắn là đã có người làm, không thấy thì chưa nói lên điều gì. Ngày 22/12/2026, tìm web "mùa rét ngày xưa ổ rơm không có chăn bông" chỉ ra một Shorts tiếng Việt, lại nói về thời nhà Thanh, trong khi tìm trên YouTube ra cả chục kênh Việt.

## 7. Xếp loại trend và chấm điểm

Số liệu lấy từ trang YouTube, từ Studio hay người dùng gửi thì gom vào một file CSV. Đoạn A đến D tự ra đúng dạng, ghi tay thì theo mẫu:

```csv
tu_khoa,thi_truong,y_tuong,tieu_de,kenh,nuoc_kenh,view,sub,view_thuong_kenh,ngay_dang,thoi_luong,like,binh_luan,url
muối dưa cải,VN,,"Tiêu đề, có dấu phẩy thì đặt trong ngoặc kép",Tên kênh,,1.2M,8.58K,,3w ago,12:23,1743,45,https://youtu.be/...
```

- Bắt buộc: `tieu_de`, `view`, `ngay_dang`. Muốn xếp loại trend thì cần thêm `tu_khoa`. `thi_truong` là nước của từ khóa, bỏ trống thì hiểu là VN. `nuoc_kenh` là nước kênh tự khai. `y_tuong` là tên ý, giống nhau ở các dòng của nhiều nước khi muốn so.
- Chép nguyên số như trên màn hình, tiếng Anh hay tiếng Việt đều được: `1.2M`, `1,2 Tr`, `648 N`, `1.328.949`; `3w ago`, `3 tuần trước`, `15 thg 11, 2026`.
- Một file chứa được nhiều kết quả dán nối tiếp, cả bảng video lẫn bảng kênh. Video trùng nhau được gộp lại.

**Trend còn kịp làm không?**

```bash
python3 scripts/top_video.py trend du-lieu.csv
```

Thêm `--loai shorts` nếu là Shorts. Công cụ so 3 ngày qua với 4 đến 31 ngày trước, đếm số kênh có video từ 10 nghìn view, và nếu có cột `y_tuong` thì so luôn giữa các nước. Số liệu lấy qua API thì đọc danh sách `tim ... --ngay 31` rồi tự xếp theo đúng bảng này:

| Loại | Dấu hiệu | Nên làm |
|---|---|---|
| Đang lên | Từ 2 kênh cùng nổ trong 3 ngày qua, và ý này mới xuất hiện trong tuần hoặc 3 ngày qua mạnh hẳn lên. Ý mới có trong hai tuần thì cần từ 3 kênh | Tốt nhất. Đăng Shorts trong 2 ngày, video dài trong 3 ngày |
| Bền | Nổ rải đều mấy tuần liền, 3 ngày qua vẫn có | Không gấp, nhưng đã nhiều người làm nên cần góc riêng |
| Đang nguội | Trước đó nổ, 3 ngày qua không còn ai, hoặc ít kênh hẳn đi và không video nào vượt được mức cũ. View cũ lớn đến mấy cũng vậy | Bỏ, hoặc chỉ mượn cách kể cho chủ đề khác |
| Chưa rõ | Mới một kênh nổ | Tìm thêm cách gọi khác rồi xem lại |
| Chưa thấy nổ | Không kênh nào đạt 10 nghìn view | Tìm lại không lọc, bằng vài cách gọi khác, rồi mới kết luận |

Tự xếp thêm loại **tin nóng**: trend gắn với một tin, một người, một trận đấu. Đăng được trong 1 đến 2 ngày thì làm, không thì bỏ. Trước khi tin kết luận, đọc các tiêu đề xem có thật là cùng một ý không, bỏ những dòng lạc đề rồi chạy lại. Đây là phán đoán từ số liệu lúc quét, không phải dự báo chắc chắn.

**Video nào đáng học?**

```bash
python3 scripts/top_video.py tinh du-lieu.csv
```

Công cụ in bảng cho từng thị trường, kèm so sánh độ dài video và dạng tiêu đề giữa nhóm đầu bảng với cả nhóm. Video dưới 10 nghìn view không được chấm điểm, vì view/sub của kênh vài chục đăng ký chỉ là may rủi (đổi mức này bằng `--san-view`). Thị trường có dưới 5 video đủ view thì chỉ xếp theo view/ngày. Nhìn cột "Vượt kênh" trước, nhất là với Shorts: cùng một kênh mà vượt mức thường ngày nhiều lần thì công lớn là của ý tưởng. Điểm chỉ để lọc bớt, việc chọn video mẫu vẫn cần đọc tiêu đề và mở video ra xem.

## 8. Bẫy khi đọc số view

- **Tổng view lớn không có nghĩa là đang nổ.** 1,2 triệu view trong 10 tháng là 4 nghìn view mỗi ngày. 460 nghìn view trong 10 ngày là 46 nghìn mỗi ngày.
- **Kênh lớn kéo view nhờ fan.** Kênh 10 triệu đăng ký đạt 3 triệu view chưa nói lên điều gì về ý tưởng. Kênh 3 nghìn đăng ký đạt 2 triệu view thì có.
- **Từ 27/08/2026 view được đếm ngay khi video bắt đầu phát, kể cả tự phát trên trang chủ.** Từ 16/11/2026 còn cộng thêm người xem chung trên TV. View của video mới vì thế cao hơn video cũ cùng sức hút. Chỉ so các video đăng gần nhau.
- **View quảng cáo cũng nằm trong số view công khai.** Video có like và bình luận thấp hẳn so với cả nhóm có thể đã chạy quảng cáo. Mẫu đo tháng 12/2026: like trên view từ 0,13% đến 0,77% ở 10 video Việt, từ 0,30% đến 1,15% ở 5 video nước ngoài. Hãy so với nhóm vừa lấy, đừng dùng mốc 3 đến 5% của các bài viết cũ.
- **Tin nóng, bóng đá, phim mới, ca nhạc** nổ nhờ sự kiện. Chỉ học cách mở đầu, đừng chép chủ đề khi sự kiện đã qua.
- **Cùng một dạng nhưng kết quả lệch nhau rất xa.** Tháng 12/2026 ở Ấn Độ, dạng "bóc 10 kg đậu bằng 2 chiếc vòng tay" có kênh được 822 nghìn view sau 2 ngày, có kênh dùng tiêu đề gần y hệt chỉ được 15 nghìn. Dạng đã chứng minh giúp tăng cơ hội chứ không bảo đảm, và người làm sớm trong một ngôn ngữ có lợi thế lớn.

## 9. Giải mã một video mẫu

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
