# Bộ skill làm video YouTube

Bốn skill dành cho Claude, cài và dùng độc lập, cần cái nào lấy cái đó. Cài đủ thì đi được từ ý tưởng, kịch bản, giọng đọc, nhạc tới đo kết quả sau khi đăng.

| Skill | Dùng để |
|---|---|
| [kich-ban-youtube-viral](#skill-1-viết-kịch-bản-dựa-trên-video-top-view) | Tìm trend và viết kịch bản |
| [free-music-finder](#skill-2-tìm-nhạc-nền-và-hiệu-ứng-miễn-phí) | Tìm nhạc nền và hiệu ứng âm thanh miễn phí, dùng được cho video kiếm tiền |
| [do-kenh-youtube](#skill-3-đo-kênh-và-tìm-khâu-yếu) | Đo số liệu một video hoặc cả kênh của bạn, chỉ ra khâu yếu và việc nên làm |
| [direct-story-audio](#skill-4-lồng-tiếng-và-dựng-âm-thanh) | Lồng tiếng: ghép giọng đọc, canh khoảng nghỉ, trộn nhạc và hiệu ứng, ghép vào video |

## Skill 1: Viết kịch bản dựa trên video top view

Bạn đưa chủ đề, Claude tìm các video đang lên trong 3 ngày gần nhất ở Việt Nam và nước ngoài, hoặc ở đúng khu vực bạn chọn, phân tích vì sao chúng nổ, rồi viết kịch bản video dài hoặc Shorts để bạn quay.

Skill giúp tăng cơ hội, không bảo đảm video sẽ viral.

## Bạn nhận được gì

Một file kịch bản gồm:

- Lý do chọn ý tưởng, kèm bảng video top view có link và số view
- Trend đang lên, bền hay đang nguội, và nên đăng trước ngày nào
- Tiêu đề và thumbnail: 3 phương án cho video dài; Shorts thì chọn 1 tiêu đề và khung hình đầu
- Lời đọc, gợi ý hình ảnh, mốc thời gian từng phần
- Giờ đăng cụ thể theo giờ Việt Nam, bình luận ghim, mô tả, nguồn của các số liệu
- Tiêu đề và mô tả bản dịch, nếu bạn muốn có người xem ở nước khác
- Các ý tưởng khác để làm sau

## Cài đặt

Các lệnh dưới đây cài skill viết kịch bản. Skill tìm nhạc có [lệnh cài riêng](#cài-skill-tìm-nhạc), skill đo kênh [cũng vậy](#cài-skill-đo-kênh), skill lồng tiếng [cũng thế](#cài-skill-lồng-tiếng).

### Claude Code

Chạy lần lượt trong Terminal (macOS, Linux):

```bash
git clone https://github.com/AnhTran1/Youtube_senarios.git
```

```bash
mkdir -p ~/.claude/skills && cp -R Youtube_senarios/kich-ban-youtube-viral ~/.claude/skills/
```

Mở phiên Claude Code mới để dùng.

**Cập nhật lên bản mới:** đứng ở nơi chứa thư mục `Youtube_senarios` rồi chạy lệnh dưới. Lệnh này xóa bản skill cũ trên máy, bạn đã tự sửa gì trong đó thì sao lưu trước.

```bash
git -C Youtube_senarios pull && rm -rf ~/.claude/skills/kich-ban-youtube-viral && cp -R Youtube_senarios/kich-ban-youtube-viral ~/.claude/skills/
```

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
| Trend mới nhất | Mấy hôm nay how to, mẹo vặt đang trend gì, Việt Nam và nước ngoài? |
| Trend ở một nước | Mấy hôm nay ở Hàn Quốc đang trend gì về nấu ăn, dọn nhà? |
| Trend một nhóm nước | Đông Nam Á mấy hôm nay có dạng Shorts nào nổ mà Việt Nam chưa làm? |
| Viết cho một vùng miền | Viết kịch bản 8 phút về món Tết miền Tây, dùng từ miền Tây |
| Kiểm tra một trend | Muối dưa cải 1 ngày còn kịp làm không? |
| Ý tưởng | Tìm 5 ý tưởng đang nổ ở nước ngoài mà Việt Nam ít người làm, ngách nuôi mèo |
| Theo dõi đối thủ | Tuần này 5 kênh này có video nào vượt trội: (dán link kênh) |
| Tiêu đề | Viết 3 tiêu đề và thumbnail cho video về cà phê vỉa hè |
| Giờ đăng | Video dài cho người Mỹ xem, tối mai 8 giờ dựng xong thì nên đăng lúc nào? |
| Cài kênh cho view ngoại | Kênh mình nấu ăn, nói tiếng Việt, cài đặt sao để có thêm người nước ngoài xem? |
| Sửa kịch bản | Sửa 30 giây đầu của kịch bản này cho cuốn hơn: (dán kịch bản) |

Kết quả sát hơn nếu bạn cho biết thêm: chủ đề, video dài hay Shorts, thời lượng, lộ mặt hay lồng tiếng, và link kênh của bạn. Không ghi gì thêm thì mặc định là video dài 8 đến 10 phút, chọn ý từ video đăng trong 3 ngày qua. Trend nổ từ tuần trước bị xếp là đang nguội dù nhiều view. Muốn khoảng khác thì nói thẳng, ví dụ "hôm nay" hoặc "30 ngày".

### Khi bạn chọn khu vực

- Nói "trend Hàn Quốc" thì Claude tìm ý ở Hàn rồi viết tiếng Việt cho người Việt xem. Muốn viết cho người ở nước khác xem thì nói rõ, ví dụ "viết tiếng Anh cho người Mỹ xem".
- Nêu vùng miền Việt Nam thì Claude tìm các kênh của vùng đó, dùng đúng từ địa phương, món ăn và mùa ở đó.
- YouTube không công khai view đến từ nước nào. Claude dựa vào tiếng nói trong video và nước mà kênh tự khai, nên kết quả là "video tiếng Hàn đang nổ", không phải "người Hàn đang xem gì".

### Khi bạn muốn có view ngoại

- **Giờ đăng:** Claude tính sẵn theo giờ Việt Nam. Khung giờ của Mỹ hay rơi vào nửa đêm, bạn tải lên trước rồi dùng nút **Lên lịch**. YouTube [chưa thấy giờ đăng ảnh hưởng tới lượng xem lâu dài](https://support.google.com/youtube/answer/141805?hl=en), nên kịp trend quan trọng hơn đúng giờ.
- **Quốc gia của kênh:** cứ để đúng nơi bạn sống. YouTube nói [không dùng cài đặt vị trí để đề xuất video](https://support.google.com/youtube/answer/141805?hl=en), nên đổi sang Mỹ không kéo thêm người Mỹ.
- **Việc đáng làm:** dịch tiêu đề và mô tả, thêm phụ đề, thêm bản âm thanh tiếng Anh cho cùng một video. Các bước nằm trong [dang-video.md](kich-ban-youtube-viral/references/dang-video.md).
- Bạn tự bấm trong YouTube Studio. Đừng gửi giấy tờ tùy thân, mật khẩu hay thông tin thuế vào khung chat.

### Trước khi quay

- Điền các chỗ `[ĐIỀN ...]`. Đó là trải nghiệm riêng mà chỉ bạn biết.
- Đọc lại phần nguồn. Kịch bản có thử nghiệm thì làm thật trước, kết quả khác thì sửa lời.
- Dùng hình hoặc giọng AI trông như thật thì khai báo ở mục "AI use" khi tải video lên.

## Lấy số liệu từ đâu

Có một trong các nguồn sau là đủ, có nhiều thì càng chắc:

| Nguồn | Hợp khi | Bạn cần làm |
|---|---|---|
| **Trang kênh YouTube** | Xem nhanh một ngách, một nước, một vùng | Dùng Claude có trình duyệt, như ứng dụng trên máy tính hoặc Claude in Chrome. Claude tìm các kênh rồi mở từng trang xem video nào vượt mức thường ngày. Cần tới trang tìm kiếm thì Claude gửi đường dẫn để bạn bấm mở |
| **Khóa YouTube API** | Xem trend đều đặn, nhiều nước | Lấy khóa miễn phí một lần, theo các bước bên dưới |
| **YouTube Studio** | Bạn có kênh | Mở [mục Nghiên cứu](https://support.google.com/youtube/answer/17232321?hl=vi) trên máy tính, lọc theo Ngày tải lên và Điểm đột phá, gửi ảnh chụp cho Claude |

Không có nguồn nào thì gửi Claude 5 đến 10 link video.

YouTube có vài giới hạn mà skill phải theo. Trang tìm kiếm [không cho công cụ tự động vào](https://www.youtube.com/robots.txt) nên để bạn tự bấm mở. Trang kênh thì Claude chỉ mở từng trang khi cần, không quét hàng loạt. Số liệu lấy qua API chỉ được [xem nguyên số và giữ tối đa 30 ngày](https://developers.google.com/youtube/terms/developer-policies), nên công cụ không chấm điểm chúng. Xem trend đều đặn thì nên lấy khóa API, vì đó là đường chính thức.

**Lấy khóa YouTube API:**

1. [Tạo dự án](https://console.cloud.google.com/projectcreate) trên Google Cloud, đặt tên gì cũng được.
2. Mở [YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com), kiểm tra đang chọn đúng dự án rồi bấm **Enable** (Bật).
3. Vào [Credentials](https://console.cloud.google.com/apis/credentials) (Thông tin xác thực), bấm **Create credentials** → **API key**. Ở phần giới hạn API, chọn YouTube Data API v3 rồi bấm **Create**.
4. Trong thư mục `kich-ban-youtube-viral`, chạy lệnh dưới rồi dán khóa vào. Khóa được kiểm tra và lưu trên máy bạn.

```bash
python3 scripts/top_video.py khoa
```

Đừng dán khóa vào khung chat hay đưa lên GitHub. Miễn phí 100 lượt tìm mỗi ngày: tìm trong 3 ngày tốn 2 lượt mỗi từ khóa, xem thêm bốn tuần trước đó tốn 4 lượt, Shorts tốn một nửa. Phần API mới được thử với dữ liệu giả lập, chưa thử với khóa thật.

## Tự chạy công cụ

Claude tự chạy các công cụ này, bạn chỉ cần khi muốn dùng riêng. Yêu cầu Python 3.8 trở lên, không phải cài thêm thư viện. Chạy các lệnh sau trong thư mục `kich-ban-youtube-viral`.

### Tìm trend

Có khóa API thì liệt kê video theo từ khóa và nước. Lệnh đầu tìm trong 3 ngày, lệnh sau xem thêm bốn tuần trước đó để biết trend còn nóng không:

```bash
python3 scripts/top_video.py tim "VN=mẹo nhà bếp" "Hàn Quốc=살림 꿀팁"
```

```bash
python3 scripts/top_video.py tim "VN=muối dưa cải" "KR=김치 담그는 법" --ngay 31
```

| Thêm vào lệnh | Để làm gì |
|---|---|
| `--loai shorts` | Tìm Shorts, mặc định là video dài |
| `--ngay 1` | Đổi số ngày |
| `--tu 2026-01-10 --den 2026-02-25` | Xem cùng mùa năm ngoái có gì nổ |
| `--dung-nuoc` | Bỏ kênh khai ở nước khác, hợp với từ khóa tiếng Anh |

Số liệu bạn tự ghi từ trang YouTube hay YouTube Studio thì lưu vào file CSV. `trend` cho biết từng ý đang lên, bền hay đang nguội, `tinh` chấm điểm từng video:

```bash
python3 scripts/top_video.py trend du-lieu.csv
```

```bash
python3 scripts/top_video.py tinh du-lieu.csv
```

```csv
tu_khoa,thi_truong,tieu_de,kenh,view,sub,ngay_dang,url
muối dưa cải,VN,"Tiêu đề video",Tên kênh,1.2M,8.58K,3 ngày trước,https://www.youtube.com/watch?v=...
```

Cần ít nhất 5 video trên 10 nghìn view cho mỗi nước thì `tinh` mới chấm điểm.

### Chọn giờ đăng

Đổi khung giờ nên đăng ở nước của người xem sang giờ Việt Nam, có tính giờ mùa hè. Nước đầu tiên là nước chính:

```bash
python3 scripts/gio_dang.py US GB --xong "2026-12-25 20:00" --han 2026-12-27
```

`--xong` là lúc dựng xong, `--han` là ngày cuối nên đăng, cả hai theo giờ Việt Nam và bỏ trống được. Thêm `--loai shorts` cho Shorts. Đây là mốc khởi đầu cho kênh mới. Kênh đã có người xem thì theo báo cáo [Thời điểm khán giả xem YouTube](https://support.google.com/youtube/answer/9314416?hl=vi) của chính kênh.

### Đo thời lượng kịch bản

Tìm luôn chỗ dễ mất người xem, câu dài và tiêu đề quá dài:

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

## Skill 2: Tìm nhạc nền và hiệu ứng miễn phí

Bạn tả video, Claude chọn thể loại và tạo trang nghe thử. Bạn tích bài ưng ý, Claude kiểm tra lại giấy phép ở trang gốc rồi tải về, kèm credit để dán vào mô tả video.

- **Nhạc nền:** hơn 1.900 bài, 25 thể loại như epic, love, buồn, vui, kinh dị, chill, trinh thám, cinematic
- **Hiệu ứng:** whoosh, vỗ tay, tiếng bước chân, mưa, boom... từ Freesound
- **Giấy phép:** chỉ lấy CC0 và CC BY, là hai loại cho dùng thương mại

### Cài skill tìm nhạc

Đã tải repo về bằng lệnh `git clone` ở trên thì chạy tiếp:

```bash
mkdir -p ~/.claude/skills && cp -R Youtube_senarios/free-music-finder ~/.claude/skills/
```

**Cập nhật lên bản mới** (xóa bản cũ trên máy):

```bash
git -C Youtube_senarios pull && rm -rf ~/.claude/skills/free-music-finder && cp -R Youtube_senarios/free-music-finder ~/.claude/skills/
```

Dùng Claude trên web hoặc máy tính thì nén riêng thư mục `free-music-finder` rồi tải lên như skill kia. Skill cần Python 3.9 trở lên và cần mạng để tìm nhạc.

### Nhắn thử

| Bạn muốn | Nhắn thử |
|---|---|
| Nhạc nền | Tìm nhạc epic không lời cho video du lịch 3 phút |
| Nhạc và hiệu ứng | Phim ngắn trinh thám 10 giây thì dùng nhạc và hiệu ứng gì? |
| Nhạc cho kịch bản có sẵn | Tìm nhạc cho kịch bản này: (dán kịch bản) |
| Hỏi giấy phép | Nhạc trên Pixabay có dùng cho video kiếm tiền được không? |

### Cần biết

- Bài ghi CC BY **phải ghi credit** trong mô tả video, tức là ghi tên tác giả và nguồn nhạc. Skill soạn sẵn trong `CREDITS.txt`.
- Có giấy phép thì vẫn có thể bị YouTube quét nhầm. Giữ file `licenses.csv` để khiếu nại.
- Hiệu ứng chỉ tìm được khoảng 10 từ khóa mới mỗi ngày. Nhạc nền không bị giới hạn này.
- Mở trang nghe thử bằng trình duyệt thật, vì khung xem trong ứng dụng Claude chặn âm thanh.

## Skill 3: Đo kênh và tìm khâu yếu

Claude đọc số liệu từ YouTube Studio của bạn, tính xem người xem rơi ở khâu nào, rồi đề xuất tối đa ba việc nên làm, kèm ngày đo lại. Đo được một video hoặc cả kênh, video dài hoặc Shorts.

- **Có sai số:** video 200 lượt hiển thị, CTR 1,5% nghĩa là 3 người bấm, CTR thật có thể từ 0,5% đến 4,3%. Số còn ít thì Claude nói là chưa kết luận được.
- **Chỉ ra đúng chỗ:** giây nào mất nhiều người, lúc đó đang chiếu cảnh gì, nếu bạn có danh sách chương.
- **Tách theo nước:** Shorts bị vuốt qua nhiều có khi do được đẩy cho một nước ít hợp, không phải do cảnh mở đầu dở.
- **Có nhật ký:** lần sau đo lại để biết thay đổi trước có tác dụng không.

### Cài skill đo kênh

Đã tải repo về bằng lệnh `git clone` ở trên thì chạy tiếp:

```bash
mkdir -p ~/.claude/skills && cp -R Youtube_senarios/do-kenh-youtube ~/.claude/skills/
```

**Cập nhật lên bản mới** (xóa bản cũ trên máy):

```bash
git -C Youtube_senarios pull && rm -rf ~/.claude/skills/do-kenh-youtube && cp -R Youtube_senarios/do-kenh-youtube ~/.claude/skills/
```

Dùng Claude trên web hoặc máy tính thì nén riêng thư mục `do-kenh-youtube` rồi tải lên như các skill kia. Skill cần Python 3.9 trở lên, không phải cài thêm thư viện.

### Đưa số liệu cho Claude

| Cách | Bạn cần làm |
|---|---|
| **Claude tự đọc Studio** | Dùng Claude có trình duyệt và tự đăng nhập YouTube Studio trong đó. Một tài khoản có nhiều kênh thì nói rõ đo kênh nào |
| **File xuất** | Trong Studio, mở Advanced mode, chọn Breakdown là Content, khoảng ngày Lifetime, rồi xuất CSV và gửi file |
| **Ảnh chụp hoặc gõ số** | Gửi ảnh trang số liệu, hoặc gõ vài con số bạn có |

### Nhắn thử đo kênh

| Bạn muốn | Nhắn thử |
|---|---|
| Đo cả kênh | Đo kênh của tôi, xem khâu nào đang yếu |
| Đo một video | Video này sao rồi, nên cải thiện gì? (dán link) |
| Xem thay đổi có tác dụng không | Tôi đổi thumbnail hôm thứ Hai, có ăn thua không? |
| Hỏi nhanh | CTR 2% trên 300 lượt hiển thị có thấp không? |

### Cần biết khi đo kênh

- Claude chỉ đọc Studio. Đổi tiêu đề, thumbnail hay đăng video đều phải chờ bạn bảo.
- Số liệu lưu trong thư mục `so-lieu` ở dự án của bạn. Đừng đưa thư mục đó lên repo công khai.
- Studio chốt số chậm khoảng hai ngày. Nên đợi video được một tuần rồi hãy kết luận.
- Phần đọc Studio đã chạy trên một kênh thật chủ yếu làm Shorts, giao diện tiếng Anh. Phần nhận file xuất mới thử với dữ liệu giả lập.

## Skill 4: Lồng tiếng và dựng âm thanh

Bạn đưa kịch bản, Claude tách thành từng cụm lời, canh khoảng nghỉ theo video dài hoặc Shorts, ghép các file giọng, trộn với nhạc và hiệu ứng, rồi ghép vào video. Đọc được ngay kịch bản do skill 1 viết.

- **Giọng tiếng Việt:** có bảng so sánh tự thu, ElevenLabs, Google và các dịch vụ trong nước, ghi rõ giọng nào được dùng cho video kiếm tiền
- **Nghe rõ lời:** nhạc tự nhỏ đi khi có lời, nhô lên ở quãng trống, tắt hẳn ở chỗ bạn muốn im
- **Hai bản để chọn:** cắt cùng một đoạn, chỉnh cho to bằng nhau để bạn nghe và chọn
- **Nhớ góp ý:** bạn chê "nhạc lấn lời" một lần, lần sau Claude tránh

### Cài skill lồng tiếng

Đã tải repo về bằng lệnh `git clone` ở trên thì chạy tiếp:

```bash
mkdir -p ~/.claude/skills && cp -R Youtube_senarios/direct-story-audio ~/.claude/skills/
```

**Cập nhật lên bản mới** (xóa bản cũ trên máy, sổ góp ý vẫn còn):

```bash
git -C Youtube_senarios pull && rm -rf ~/.claude/skills/direct-story-audio && cp -R Youtube_senarios/direct-story-audio ~/.claude/skills/
```

Skill cần Python 3.9 trở lên và ffmpeg. Máy Mac có Homebrew thì cài ffmpeg bằng lệnh:

```bash
brew install ffmpeg
```

Dùng Claude trên web hoặc máy tính thì nén riêng thư mục `direct-story-audio` rồi tải lên như các skill kia.

### Nhắn thử lồng tiếng

| Bạn muốn | Nhắn thử |
|---|---|
| Canh giờ trước khi thu | Đọc nháp kịch bản này xem có vừa 35 giây không |
| Ghép giọng đã thu | Mình thu xong từng câu rồi, ghép lại và trộn với bài nhạc này |
| Ghép vào video | Lồng tiếng vào video này, giữ tiếng dao cắt bánh |
| Sửa bản có sẵn | Nhạc lấn lời quá, làm hai bản cho mình chọn |
| Chọn giọng | Kênh mình kiếm tiền, nên dùng giọng AI tiếng Việt nào? |

### Cần biết khi lồng tiếng

- Claude không nghe được. Claude đo độ lớn, thời lượng, khoảng lặng; bạn là người nghe và chốt.
- Giọng đọc nháp của máy Mac chỉ để canh giờ, giấy phép không cho dùng trong video đăng lên.
- Skill không nhái giọng người khác khi chưa có sự đồng ý của họ.
- Góp ý được lưu ở `~/.story-audio/feedback.json` trên máy bạn. Dùng Claude trên web thì cuối buổi Claude gửi bạn file đó để giữ.
- Mới thử với giọng máy và nhạc tự tạo, chưa thử trên một video thật đã đăng.

## Trong repo có gì

### kich-ban-youtube-viral

| File | Nội dung |
|---|---|
| [SKILL.md](kich-ban-youtube-viral/SKILL.md) | Quy trình Claude làm theo |
| [ky-thuat-viet.md](kich-ban-youtube-viral/references/ky-thuat-viet.md) | Cách viết mở đầu, giữ nhịp, công thức Shorts |
| [lay-du-lieu.md](kich-ban-youtube-viral/references/lay-du-lieu.md) | Cách lấy và đọc số liệu top view |
| [khu-vuc.md](kich-ban-youtube-viral/references/khu-vuc.md) | Làm theo nước, nhóm nước, vùng miền Việt Nam |
| [dang-video.md](kich-ban-youtube-viral/references/dang-video.md) | Chọn giờ đăng, cài kênh để có view ngoại |
| [top_video.py](kich-ban-youtube-viral/scripts/top_video.py) | Liệt kê video theo nước, xếp loại trend, chấm điểm |
| [doc_trang.js](kich-ban-youtube-viral/scripts/doc_trang.js) | Đọc số liệu trên trang YouTube đang mở |
| [gio_dang.py](kich-ban-youtube-viral/scripts/gio_dang.py) | Đổi giờ đăng sang giờ Việt Nam |
| [do_kich_ban.py](kich-ban-youtube-viral/scripts/do_kich_ban.py) | Đo thời lượng, soát kịch bản |

### free-music-finder

| File | Nội dung |
|---|---|
| [SKILL.md](free-music-finder/SKILL.md) | Quy trình Claude làm theo |
| [licenses.md](free-music-finder/references/licenses.md) | Giấy phép từng nguồn nhạc, cách xử lý khi bị claim |
| [music_finder.py](free-music-finder/scripts/music_finder.py) | Tìm, tạo trang nghe thử, tải và soạn credit |

### do-kenh-youtube

| File | Nội dung |
|---|---|
| [SKILL.md](do-kenh-youtube/SKILL.md) | Quy trình Claude làm theo |
| [lay-so-lieu.md](do-kenh-youtube/references/lay-so-lieu.md) | Cách lấy số từ Studio, file xuất, ảnh chụp |
| [chi-so.md](do-kenh-youtube/references/chi-so.md) | Nghĩa từng chỉ số, bao nhiêu số thì đủ kết luận |
| [chien-luoc.md](do-kenh-youtube/references/chien-luoc.md) | Từ khâu yếu tới việc cần làm |
| [do_kenh.py](do-kenh-youtube/scripts/do_kenh.py) | Tính cả kênh, từng video, giữ chân, so hai lần đo |
| [doc_studio.js](do-kenh-youtube/scripts/doc_studio.js) | Đọc bảng số trên trang Studio đang mở |

### direct-story-audio

| File | Nội dung |
|---|---|
| [SKILL.md](direct-story-audio/SKILL.md) | Quy trình Claude làm theo |
| [giong-doc.md](direct-story-audio/references/giong-doc.md) | Chọn giọng tiếng Việt, tự thu bằng điện thoại, quy định về giọng AI |
| [feedback.md](direct-story-audio/references/feedback.md) | Cách ghi và dùng lại góp ý của bạn |
| [am_thanh.py](direct-story-audio/scripts/am_thanh.py) | Tách lời, ghép giọng, trộn, đo, so hai bản |

Số liệu và quy định YouTube trong skill được kiểm tra tháng 12/2026 và có thể thay đổi.
