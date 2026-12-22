# Skill viết kịch bản YouTube dựa trên video top view

Skill dành cho Claude. Bạn đưa chủ đề, Claude tìm các video đang lên trong 7 ngày gần nhất ở Việt Nam và nước ngoài, phân tích vì sao chúng nổ, rồi viết kịch bản video dài hoặc Shorts để bạn quay.

Skill giúp tăng cơ hội, không bảo đảm video sẽ viral.

## Bạn nhận được gì

Một file kịch bản gồm:

- Lý do chọn ý tưởng, kèm bảng video top view có link và số view
- Trend còn kịp làm không và nên đăng trước ngày nào
- Tiêu đề và thumbnail: 3 phương án cho video dài; Shorts thì chọn 1 tiêu đề và khung hình đầu
- Lời đọc, gợi ý hình ảnh, mốc thời gian từng phần
- Bình luận ghim, mô tả, nguồn của các số liệu
- Các ý tưởng khác để làm sau

## Cài đặt

### Claude Code

Chạy lần lượt trong Terminal (macOS, Linux):

```bash
git clone https://github.com/AnhTran1/Youtube_senarios.git
```

```bash
mkdir -p ~/.claude/skills && cp -R Youtube_senarios/kich-ban-youtube-viral ~/.claude/skills/
```

Mở phiên Claude Code mới để dùng.

### Claude trên web hoặc máy tính

1. Bấm **Code → Download ZIP** ở đầu trang này rồi giải nén.
2. Nén riêng thư mục `kich-ban-youtube-viral` thành file `.zip`. Đừng tải lên file ZIP của cả repo.
3. Trong Claude, mở phần quản lý Skills ở cài đặt và tải file `.zip` đó lên. Tên và vị trí mục này có thể khác nhau tùy phiên bản và gói tài khoản.

## Cách dùng

Cứ nhắn bình thường, Claude sẽ tự dùng skill. Trong Claude Code có thể gọi thẳng bằng `/kich-ban-youtube-viral`.

| Bạn muốn | Nhắn thử |
|---|---|
| Kịch bản video dài | Viết kịch bản YouTube 8 phút về đời sống người Việt ngày xưa, kênh lồng tiếng, giọng kể chậm |
| Kịch bản Shorts | Viết kịch bản Shorts 35 giây về mẹo nhà bếp dịp Tết |
| Trend trong tuần | Tuần này video nào đang lên về nấu ăn, Việt Nam và nước ngoài? |
| Ý tưởng | Tìm 5 ý tưởng đang nổ ở nước ngoài mà Việt Nam ít người làm, ngách nuôi mèo |
| Tiêu đề | Viết 3 tiêu đề và thumbnail cho video về cà phê vỉa hè |
| Sửa kịch bản | Sửa 30 giây đầu của kịch bản này cho cuốn hơn: (dán kịch bản) |

Kết quả sát hơn nếu bạn cho biết thêm: chủ đề, video dài hay Shorts, thời lượng, lộ mặt hay lồng tiếng, và link kênh của bạn. Không ghi gì thêm thì mặc định là video dài 8 đến 10 phút, xét video đăng trong 7 ngày. Muốn khoảng khác thì nói thẳng, ví dụ "hôm nay" hoặc "30 ngày".

### Trước khi quay

- Điền các chỗ `[ĐIỀN ...]`. Đó là trải nghiệm riêng mà chỉ bạn biết.
- Đọc lại phần nguồn. Kịch bản có thử nghiệm thì làm thật trước, kết quả khác thì sửa lời.
- Dùng hình hoặc giọng AI trông như thật thì khai báo ở mục "AI use" khi tải video lên.

## Lấy số liệu từ đâu

Claude cần trình duyệt hoặc tìm kiếm web để xem YouTube. Tìm kiếm web thường cho số view cũ, nên trình duyệt tốt hơn. Nếu không có cả hai, bạn gửi 5 đến 10 link hoặc ảnh chụp màn hình.

**Khóa YouTube API (không bắt buộc)** giúp lấy số liệu nhanh hơn:

1. Vào [Google Cloud Console](https://console.cloud.google.com/), tạo dự án và bật **YouTube Data API v3**.
2. Tạo API key, giới hạn khóa chỉ dùng cho API này.
3. Đặt khóa vào biến môi trường `YOUTUBE_API_KEY`.

Đừng dán khóa vào khung chat hay đưa lên GitHub. Phần này mới được thử với dữ liệu giả lập, chưa thử với khóa thật.

## Tự chạy công cụ

Claude tự chạy các công cụ này, bạn chỉ cần khi muốn dùng riêng. Yêu cầu Python 3.8 trở lên, không phải cài thêm thư viện. Chạy các lệnh sau trong thư mục `kich-ban-youtube-viral`.

**Đo thời lượng kịch bản**, tìm chỗ dễ mất người xem:

```bash
python3 scripts/do_kich_ban.py kich-ban.md --muc-tieu 8:00
```

| Thêm vào lệnh | Để làm gì |
|---|---|
| `--muc-tieu 0:35` | Đo theo nhịp nói nhanh của Shorts |
| `--ghi-moc` | Ghi mốc thời gian vào chính file kịch bản |
| `--loi-doc loi-doc.txt` | Xuất riêng lời đọc để thu âm |
| `--toc-do 200` | Đổi tốc độ đọc, tính bằng tiếng mỗi phút |

Công cụ đọc phần `## Kịch bản` trong file:

```markdown
## Kịch bản
### Mở đầu
> Hình: con dao rút ra khỏi bánh, nếp kéo sợi

Cắt bánh chưng bằng dao. Dính.

> [không lời 2s] Hình: sợi lạt cắt qua bánh

[ĐIỀN 10s: kể lần bạn cắt bánh bị dính]
```

**Chấm điểm video top view** từ file CSV tự ghi:

```bash
python3 scripts/top_video.py tinh du-lieu.csv
```

```csv
thi_truong,tieu_de,kenh,view,sub,ngay_dang,url
VN,"Tiêu đề video",Tên kênh,1.2M,8.58K,3 tuần trước,https://www.youtube.com/watch?v=...
```

Cần ít nhất 5 video trên 10 nghìn view cho mỗi nước thì công cụ mới chấm điểm.

**Quét video đang lên trong tuần** (không cần khóa API): mở YouTube bằng giao diện tiếng Anh, sửa từ khóa ở đầu file [quet_youtube.js](kich-ban-youtube-viral/scripts/quet_youtube.js) rồi chạy trong trang. Kết quả là CSV để chấm điểm bằng lệnh ở trên.

**Tự tìm video top view** (cần khóa API):

```bash
python3 scripts/top_video.py tim "VN=mẹo nhà bếp" "US=kitchen hacks" --ngay 7 --loai shorts --ra du-lieu.csv
```

## Trong repo có gì

| File | Nội dung |
|---|---|
| [SKILL.md](kich-ban-youtube-viral/SKILL.md) | Quy trình Claude làm theo |
| [ky-thuat-viet.md](kich-ban-youtube-viral/references/ky-thuat-viet.md) | Cách viết mở đầu, giữ nhịp, công thức Shorts |
| [lay-du-lieu.md](kich-ban-youtube-viral/references/lay-du-lieu.md) | Cách lấy và đọc số liệu top view |
| [do_kich_ban.py](kich-ban-youtube-viral/scripts/do_kich_ban.py) | Đo thời lượng, soát kịch bản |
| [quet_youtube.js](kich-ban-youtube-viral/scripts/quet_youtube.js) | Quét video đang lên ngay trên trang YouTube |
| [top_video.py](kich-ban-youtube-viral/scripts/top_video.py) | Tìm và chấm điểm video |

Số liệu và quy định YouTube trong skill được kiểm tra tháng 12/2026 và có thể thay đổi.
