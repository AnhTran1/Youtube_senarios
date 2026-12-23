---
name: kich-ban-youtube-viral
description: >-
  Viết kịch bản YouTube (video dài và Shorts) dễ viral, dễ lên xu hướng, dựa trên số liệu video top view thật ở Việt Nam và nước ngoài. Tìm video đang nổ trong ngách, giải mã vì sao nhiều view, đối chiếu Việt với ngoại để tìm ý tưởng nước ngoài đã nổ mà Việt Nam chưa ai làm, rồi giao tiêu đề, thumbnail và kịch bản quay được ngay. Làm được theo khu vực: một nước (Hàn, Nhật, Mỹ), một nhóm nước (Đông Nam Á) hay một vùng miền Việt Nam. Dùng mỗi khi người dùng muốn viết hoặc sửa kịch bản, hook, tiêu đề, ý tưởng cho YouTube hay Shorts; muốn video viral, trending, triệu view, lên đề xuất; hỏi tuần này ở Việt Nam hay ở nước nào đó đang trend gì, trend này còn kịp làm không; hỏi đăng giờ nào, cài kênh sao để có view ngoại; muốn phân tích top view hay kênh đối thủ để làm theo; muốn Việt hóa video nước ngoài; kể cả khi chỉ nói "làm video về...", "content YouTube", "YouTube script", "viral video idea". Không dùng để dựng, cắt ghép video, thiết kế ảnh hay đọc số liệu nội bộ của kênh.
compatibility: Cần Python 3.8 trở lên để chạy công cụ trong scripts. Tốt nhất khi có công cụ trình duyệt hoặc khóa YouTube API (miễn phí).
---

# Kịch bản YouTube dễ viral

Mục tiêu là một kịch bản cầm lên quay hoặc thu âm được ngay, dựng trên bằng chứng từ những video đang nhiều view chứ không theo cảm tính.

YouTube cho biết hệ thống đề xuất nhìn ba nhóm tín hiệu: người ta có chọn xem không, có xem tiếp không, xem xong có hài lòng không ([nguồn](https://support.google.com/youtube/answer/16559650)). Ý tưởng, tiêu đề, thumbnail lo điều thứ nhất. Mở đầu và nhịp kể lo điều thứ hai. Lời giải thật và thông tin đúng lo điều thứ ba. Kịch bản hay đến mấy cũng không ai bảo đảm được viral, nên hãy nói "tăng cơ hội" và đưa bằng chứng thay vì hứa.

Đường dẫn `scripts/` và `references/` tính từ thư mục của skill này.

## Quy trình

### 1. Chốt đề bài

Cần biết: chủ đề hoặc ngách, video dài hay Shorts, thời lượng, hình thức (lộ mặt, lồng tiếng, vlog), giọng của kênh. Có link kênh hoặc kịch bản cũ thì đọc để bắt chước giọng.

**Khu vực:** người dùng nêu một nước, một nhóm nước hay một vùng miền thì đọc `references/khu-vuc.md` trước khi đi tiếp, và tách hai chuyện: tìm ý ở đâu, ai sẽ xem. "Trend Hàn Quốc" là tìm ý ở Hàn cho người Việt xem, trừ khi họ nói khác.

Thiếu gì thì tự chọn mặc định và ghi rõ giả định trong bản giao. Chỉ hỏi khi không biết cả chủ đề lẫn ngách. Mặc định: tiếng Việt cho người Việt xem, tìm ý ở Việt Nam, Mỹ và một nước gần Việt Nam, video dài 8 đến 10 phút (từ 8 phút mới bật được quảng cáo giữa video), Shorts 30 đến 45 giây.

### 2. Lấy top view Việt Nam và nước ngoài

Đọc `references/lay-du-lieu.md` rồi chọn nguồn theo thứ đang có: trang kênh mở bằng trình duyệt, khóa YouTube API, YouTube Studio của người dùng, hoặc link và ảnh họ gửi. Trang tìm kiếm của YouTube thì soạn đường dẫn cho người dùng bấm mở, vì YouTube không cho công cụ tự động vào trang đó.

**Chọn ý chỉ dựa trên video đăng trong 3 ngày gần nhất,** cả video dài lẫn Shorts. Trend đã nổ cả tuần thì lúc người dùng quay và dựng xong là nguội. Video cũ hơn chỉ dùng cho hai việc: đối chiếu xem trend đang lên hay đang nguội, và học cách kể. Dùng tới thì ghi rõ tuổi của nó. Người dùng nói "tuần này" theo kiểu chung chung thì vẫn lấy 3 ngày, nêu hẳn khoảng khác ("30 ngày") thì theo họ.

Đi từ rộng đến hẹp: xem các kênh trong ngách hoặc vài từ khóa rộng để thấy ý, rồi từ khóa sát từng ý để kiểm tra. Một ý đáng tin khi có ít nhất hai kênh khác nhau cùng nổ trong 3 ngày qua, ở một nước hay ở hai nước. Mỗi video cần có link, view, ngày đăng, nên có số đăng ký. Ba ngày thì ít video, không đủ để thấy công thức của ngách, nên khi giải mã ở bước 3 cứ lấy thêm video cũ hơn. Không ý nào đủ hai kênh thì nói thẳng là chưa thấy trend rõ, đưa ý mới có một kênh kèm lời cảnh báo, đừng lấy trend tuần trước ra thế chỗ.

Số liệu đọc từ trang YouTube, từ Studio hay người dùng gửi thì gom vào một file CSV rồi chạy:

```bash
python3 scripts/top_video.py trend du-lieu.csv
python3 scripts/top_video.py tinh du-lieu.csv
```

`trend` so 3 ngày qua với bốn tuần trước đó để biết từng ý đang lên, bền hay đang nguội, nên đăng trước ngày nào, và cùng một ý thì đang nổ ở nước nào. `tinh` chấm điểm từng video để chọn video mẫu.

Có khóa API thì `python3 scripts/top_video.py tim "VN=..." "KR=..." --ngay 31` liệt kê riêng video của 3 ngày qua và của bốn tuần trước đó. Quy định của YouTube cấm tạo chỉ số mới từ số liệu API, nên đọc danh sách rồi tự xếp loại theo bảng ở mục 7 của `references/lay-du-lieu.md`, đừng đưa nó vào hai lệnh trên.

Không lấy được số liệu thì nói thẳng và ghi "chưa kiểm chứng" ở chỗ tương ứng. Không bịa view, link hay tên kênh: người dùng sẽ bỏ công quay dựa trên những con số này.

### 3. Giải mã video mẫu

Chọn 3 đến 5 video mẫu. Ưu tiên kênh nhỏ mà view lớn, vì khi đó view đến từ ý tưởng và cách kể chứ không phải từ fan sẵn có. Loại những video có like và bình luận thấp hẳn so với cả nhóm. Mở từng video và điền bảng giải mã ở mục 9 của `references/lay-du-lieu.md`.

Công thức của ngách là điều lặp lại ở ít nhất ba video thuộc các kênh khác nhau. Điều chỉ thấy ở một video thì ghi là giả thuyết.

### 4. Đối chiếu Việt với ngoại

Với mỗi dạng đang nổ ở nước ngoài, tìm lại bằng ba cách nói tiếng Việt: câu hỏi trong tiêu đề, cách người Việt hay gọi chuyện đó, và tên đồ vật cụ thể. Lần này tìm không lọc, vì bộ lọc của YouTube hay báo trống dù vẫn có video. Tìm một cách cũng rất dễ kết luận sai: cùng ý "mùa đông không có chăn", tìm "100 năm trước người Việt sống thế nào" không thấy ai làm, tìm "mùa rét ngày xưa ổ rơm" thì ra cả chục kênh.

Có khóa API thì tìm bằng `tim ... --tu 2010-01-01`. Không có thì soạn đường dẫn cho người dùng bấm mở, gom một lần cho các ý sáng nhất. Tìm web giới hạn trong youtube.com chỉ xác nhận được là đã có người làm, không xác nhận được là chưa ai làm. Rồi xếp vào bảng:

| Nước ngoài | Việt Nam | Nên làm |
|---|---|---|
| Nhiều kênh cùng nổ | Chưa thấy | Cơ hội tốt nhất, Việt hóa sớm |
| Nhiều kênh cùng nổ | Gần đây vắng, nhưng mấy năm trước từng có video rất nhiều view | Đáng làm, vì người Việt từng quan tâm. Làm lại y như cũ dễ ế, nên mang góc kể mới của nước ngoài về |
| Nhiều kênh cùng nổ | Nhiều kênh đã thử, đều ít view | Mở hai ba video xem vì sao. Kênh mới, kể dàn trải, tiêu đề liệt kê: còn khe, nhưng phải đổi góc. Kênh vốn đông mà riêng dạng này ế: bỏ |
| Nhiều kênh cùng nổ | Đã có kênh Việt nổ | Dạng đã kiểm chứng, cần góc mới |
| Chưa thấy | Đang nổ | Chuyện riêng của người Việt, đào sâu hơn |
| Chỉ một kênh lớn nổ | Chưa thấy | Rủi ro, có thể nhờ fan |

Người xem ở nước khác thì cột "Việt Nam" đổi thành nước của họ.

"Chưa thấy trong các tìm kiếm đã làm" khác với "chưa ai làm". Viết đúng mức đó, kèm từ khóa đã tìm và ngày tìm.

### 5. Chọn ý tưởng và đóng gói trước khi viết

Nghĩ năm ý tưởng. Mỗi ý là một dạng đã chứng minh cộng với một chủ đề hoặc góc nhìn mới. Chấm 0 đến 2 cho từng mục:

- **Bằng chứng:** dạng này nổ ở mấy kênh khác nhau?
- **Độ rộng:** người ngoài ngách có quan tâm không? "Vì sao cà phê đắt thế" rộng hơn "phân tích thị trường cà phê".
- **Tò mò:** nói được câu hỏi trong một câu không, đáp án có bất ngờ không?
- **Đúng lúc:** lúc người dùng đăng thì trend còn không? Lấy loại đã xếp ở bước 2: đang lên 2 điểm, bền hoặc chưa rõ 1 điểm, đang nguội 0 điểm. Có mùa, lễ sắp tới thì cộng 1, tối đa vẫn là 2.
- **Làm được:** người dùng có hình, tư liệu, trải nghiệm để làm không, và có kịp quay dựng trong 2 đến 3 ngày không? Trend đang lên mà phải chuẩn bị cả tuần thì cho 0 điểm, hoặc thu nhỏ lại: một bối cảnh, ít cảnh quay, lồng tiếng.

Trước khi viết, kiểm tra đúng ý cao điểm nhất thêm một lần bằng tiếng Việt, không lọc gì, theo cách ở bước 4. Ý dễ nghĩ ra thường đã có cả chục kênh nhỏ làm trong vài tuần gần đây, mỗi video chỉ một hai nghìn view. Gặp cảnh đó thì đổi ý, hoặc đổi hẳn công thức kể.

Viết luôn ý còn đứng vững, các ý khác để cuối file kèm lý do bỏ. Chỉ dừng lại hỏi khi người dùng muốn tự chọn.

Viết ba tiêu đề khác góc nhau, mỗi tiêu đề kèm một thumbnail. YouTube cho thử tối đa ba phương án và chọn theo thời gian xem, các phương án na ná nhau thì khó ra kết quả. Shorts chưa có tính năng này: chọn một tiêu đề, và thay thumbnail bằng khung hình đầu tiên.

Rồi điền câu này: "Người xem bấm vào để biết ___, và video trả lời ở phút ___." Không điền được thì sửa tiêu đề. Hứa mà không trả thì người xem thoát, và tiêu đề cố ý đánh lừa còn vi phạm chính sách của YouTube.

### 6. Tra sự thật

Mỗi số liệu, mốc thời gian, trích dẫn, khẳng định khoa học cần một nguồn đã mở ra đọc. Không xác minh được thì bỏ, hoặc nói ngay trong lời đọc rằng đó là lời kể dân gian hay giả thuyết. Với sức khỏe, tiền bạc, pháp luật, chỉ dùng nguồn chính thống.

Trải nghiệm, doanh thu, lời của nhân vật ngoài đời thì chỉ người dùng biết. Để chỗ trống `[ĐIỀN 10s: gợi ý cần kể gì]`, đừng nghĩ hộ.

### 7. Viết

Đọc `references/ky-thuat-viet.md`, rồi viết theo mẫu file bên dưới. Dàn ý lấy từ những gì vừa giải mã, không lấy từ một khuôn cố định: YouTube không cho kiếm tiền với kênh mà video nào cũng như đúc từ một khuôn. Mỗi kịch bản cần ít nhất một thứ chỉ kênh này có, như một trải nghiệm, một thử nghiệm nhỏ quay ở nhà, số liệu tự gom hay một góc nhìn riêng.

Học khung và nhịp của video mẫu, không chép hay dịch lời của họ. Viết cho người xem ở một vùng hay một nước cụ thể thì theo thêm mục 6, 7 của `references/khu-vuc.md`: từ ngữ, món ăn, mùa, đơn vị đo đều đổi theo người xem.

### 8. Đo và sửa

```bash
python3 scripts/do_kich_ban.py kich-ban.md --muc-tieu 8:00 --ghi-moc
```

Công cụ tính thời lượng từng phần, ghi mốc thời gian vào tiêu đề, in ra đúng những gì người xem nghe trong 15 giây đầu, và chỉ ra quãng phẳng, câu dài, văn máy, tiêu đề quá dài. Shorts thì ghi mục tiêu kiểu `--muc-tieu 0:35`, công cụ tự tính theo nhịp nói nhanh của Shorts. Video kể chuyện dùng thêm `--nguong 150`. Kịch bản tiếng Anh dùng `--ngon-ngu en`. Sửa rồi chạy lại cho tới khi đạt thời lượng. Cảnh báo chỉ là gợi ý, bỏ qua được nếu có lý do.

Sau đó đọc lại từ đầu với tư cách người xem khó tính. Cuối mỗi đoạn tự hỏi: thoát ở đây thì có tiếc gì không? Không tiếc thì đoạn đó cần một câu hỏi treo, hoặc cần cắt.

### 9. Giao

Điền phần Khi đăng theo `references/dang-video.md`: giờ đăng cụ thể theo giờ Việt Nam, và nếu người dùng muốn có người xem ở nước khác thì thêm tiêu đề, mô tả bản dịch và các mục cần chọn khi tải lên. Giờ đăng lấy từ công cụ, tính theo nước của người xem:

```bash
python3 scripts/gio_dang.py VN
```

Thêm `--xong` (lúc video sẵn sàng) và `--han` (hạn đăng ở bước 2) để công cụ chỉ chọn khung còn kịp trend.

Lưu file `kich-ban-<ten-ngan>.md` ở chỗ người dùng mở được. Trong khung chat chỉ nêu: ý tưởng đã chọn và bằng chứng mạnh nhất, giờ đăng và hạn cuối, ba tiêu đề, câu mở đầu, những chỗ người dùng phải tự bổ sung. Không dán lại cả kịch bản. Người dùng cần bản chỉ có lời để thu âm hay đưa vào giọng máy thì chạy thêm `--loi-doc loi-doc.txt`.

## Mẫu file giao

```markdown
# Tiêu đề đã chọn

## Vì sao chọn ý này
Ba đến năm dòng: ý tưởng, bằng chứng mạnh nhất, trend thuộc loại nào và nên đăng trước ngày nào, khoảng trống Việt với ngoại, giả định đã đặt.

## Bằng chứng top view
| Video | Kênh (đăng ký) | View | Ngày đăng | Học được gì |
|---|---|---|---|---|
Kèm vài dòng đối chiếu Việt với ngoại, từ khóa đã tìm, ngày lấy số liệu.

## Tiêu đề và thumbnail
| Tiêu đề | Thumbnail (hình, chữ) | Đánh vào |
|---|---|---|

## Kịch bản
### Tên phần
> Hình: ... Chữ: "..." Âm thanh: ...

Lời đọc.

## Khi đăng
Giờ đăng theo giờ Việt Nam và hạn cuối, mô tả, chương, bình luận ghim, ý Shorts cắt ra, video nên làm tiếp. Có nhắm khán giả ngoại thì thêm các dòng ở mục 7 của `references/dang-video.md`.

## Nguồn và việc cần làm trước khi quay
Nguồn của từng số liệu, chỗ cần điền, hình cần chuẩn bị và quyền sử dụng.

## Ý tưởng khác
```

Trong phần Kịch bản, công cụ đo hiểu các quy ước sau:

- Dòng thường là lời đọc.
- Dòng bắt đầu bằng `>` là hình, chữ trên màn hình, âm thanh. Không tính giờ.
- `> [không lời 5s] ...` là đoạn chỉ có hình, cộng 5 giây.
- `[ĐIỀN 10s: ...]` là chỗ người làm video tự kể, cộng 10 giây.
- Không cần tự ghi mốc thời gian, `--ghi-moc` sẽ điền.

## Khi người dùng chỉ cần một phần

**"Tuần này đang trend gì?", "nên làm video gì?"** Làm bước 2 và 4, thêm các nguồn đón trend sớm ở mục 3 của `references/lay-du-lieu.md`, chưa viết kịch bản. Giao bảng 5 đến 10 ý ngay trong khung chat, ý nên làm nhất ở trên cùng:

| Ý tưởng | Bằng chứng (link, view, tuổi) | Loại, hạn đăng | Việt Nam đã có chưa | Tiêu đề gợi ý |
|---|---|---|---|---|

Hỏi theo khu vực ("tuần này ở Hàn Quốc đang trend gì?") thì làm y như vậy với khu vực đó, thêm cột **Nổ ở đâu** và nghĩa tiếng Việt của tiêu đề gốc. Ý đang nguội thì không đưa vào bảng, chỉ nhắc tên ở dưới để người dùng khỏi mất công. Cuối cùng mời họ chọn một ý để viết kịch bản.

**"Trend này còn kịp làm không?"** Xem đúng từ khóa đó trong 3 ngày qua và bốn tuần trước đó, xếp loại, rồi trả lời loại, hạn đăng và bằng chứng.

**"Đăng giờ nào?", "cài kênh sao để có view ngoại?"** Đọc `references/dang-video.md`. Hỏi giờ thì trả lời một giờ cụ thể theo giờ Việt Nam kèm giờ ở nước người xem, và nói thật rằng giờ đăng chỉ giúp lúc đầu. Hỏi cài kênh thì nêu nên giữ một kênh hay tách, rồi các bước theo thứ tự ở mục 4, chỉ những bước họ chưa làm. Chưa biết nhắm nước nào thì lấy Mỹ và ghi rõ đó là giả định.

**Theo dõi một nhóm kênh:** mở trang từng kênh, chạy đoạn C của `scripts/doc_trang.js`, báo video nào đang vượt mức thường ngày mấy lần và học được gì.

Chỉ cần tiêu đề, hook hay phân tích đối thủ thì làm đúng phần đó, vẫn dựa trên số liệu ở bước 2 và 3. Sửa kịch bản có sẵn thì đo trước bằng `do_kich_ban.py`, sửa 30 giây đầu và các quãng phẳng trước, giữ giọng của họ.

## Giữ kênh an toàn

- Hình, tiếng hay nhạc tạo bằng AI mà trông như thật thì người đăng phải chọn "Yes" ở mục "AI use" lúc tải lên. YouTube nói việc khai báo không làm giảm lượt phân phối hay quyền kiếm tiền. Nhắc điều này trong phần Khi đăng nếu kịch bản gợi ý dùng AI.
- Không bịa lời hay việc làm của người có thật, không dựng tin giả để gây sốc. Kể án mạng, tai nạn, bệnh tật thì tôn trọng nạn nhân.
- Nhạc, phim, ảnh của người khác cần có quyền sử dụng. Người dùng hỏi nhạc nền hay hiệu ứng cho kịch bản mà máy có skill `free-music-finder` thì dùng skill đó, tìm theo các dòng "Âm thanh" trong kịch bản.
