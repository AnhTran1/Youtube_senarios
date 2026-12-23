# Đăng video: chọn giờ và cài kênh để có view ngoại

Đọc khi điền phần "Khi đăng" của kịch bản, khi người dùng hỏi đăng giờ nào, hoặc muốn kênh có người xem ở nước khác.

Tài liệu YouTube dẫn trong file này được đọc ngày 23/12/2026. Tên mục trong YouTube Studio có thể hơi khác tùy phiên bản.

## 1. Giờ đăng quan trọng tới đâu

Nói đúng mức này với người dùng, đừng hứa "giờ vàng":

- **YouTube:** chưa thấy giờ đăng ảnh hưởng tới lượng xem lâu dài. Đăng lúc khán giả đang hoạt động có thể giúp lượt xem ban đầu. Công chiếu và phát trực tiếp thì giờ giấc mới thật sự quan trọng ([nguồn](https://support.google.com/youtube/answer/141805?hl=en)).
- **vidIQ**, 40,2 triệu video dài ở Mỹ: sau 30 ngày, giờ tốt nhất và giờ tệ nhất chỉ chênh vài phần trăm. Chủ nhật nhỉnh hơn mức thường của kênh 3,5%, thứ Tư kém 2,2%. So khung giờ hợp với khung giờ không hợp của từng kênh thì chênh nhiều hơn: khoảng 15% với how-to, 24% với giải trí, 32% với tin tức ([nguồn](https://vidiq.com/blog/post/best-time-publish-video-youtube/)).
- **Buffer**, 1,8 triệu video: video dài hợp buổi sáng, nhất là 10 giờ Chủ nhật. Shorts hợp buổi tối, nhất là chiều tối thứ Sáu. Họ đo bằng tương tác chứ không phải view, và không nói số liệu ở nước nào ([nguồn](https://buffer.com/resources/best-time-to-post-on-youtube/)).

Vì vậy xếp thứ tự ưu tiên: **kịp trend trước, đúng giờ sau.** Trend chỉ nóng vài ngày. Video đã xong mà phải chờ quá 12 giờ mới tới khung đẹp thì đăng luôn. Mốc 12 giờ là quy ước của skill này, không phải số của YouTube. Video không theo trend thì cứ chờ khung đẹp.

## 2. Chọn giờ

**Kênh đã có người xem:** theo số liệu của chính kênh. YouTube Studio → **Số liệu phân tích** → **Đối tượng người xem** → **Thời điểm khán giả xem YouTube** ([hướng dẫn](https://support.google.com/youtube/answer/9314416?hl=vi)). Tìm cột đậm nhất rồi đăng sớm hơn khoảng 2 giờ, để video kịp xử lý xong. Nhờ người dùng gửi ảnh chụp, và đọc dòng ghi múi giờ ngay trên báo cáo trước khi đổi giờ. Báo cáo gộp mọi người xem của kênh, nên kênh đang toàn người Việt thì nó chỉ ra giờ của người Việt, chưa dùng được cho khán giả ngoại.

**Kênh mới, hoặc mới nhắm sang nước khác:** dùng khung khởi đầu dưới đây, theo giờ của người xem.

| | Thứ Hai đến thứ Sáu | Thứ Bảy, Chủ nhật |
|---|---|---|
| Video dài | 14 đến 16 giờ | 9 đến 11 giờ |
| Shorts | 18 đến 20 giờ, thứ Sáu 16 đến 19 giờ | 18 đến 20 giờ |

Ngày thường lấy theo gợi ý của vidIQ cho khán giả Mỹ, cuối tuần và Shorts lấy theo Buffer. Hai bên không khớp nhau về ngày thường (Buffer nghiêng về buổi sáng), và chưa có số liệu riêng cho nước nào ngoài Mỹ, nên coi đây là chỗ bắt đầu thử, không phải đáp án.

Đừng tự nhẩm múi giờ, rất dễ sai ngày và sai giờ mùa hè. Chạy:

```bash
python3 scripts/gio_dang.py US GB --xong "2026-12-25 20:00" --han 2026-12-27
```

Nước đầu tiên là nước chính. `--xong` là lúc video sẵn sàng, `--han` là hạn đăng đã tính ở bước 2 của SKILL.md, cả hai theo giờ Việt Nam. Thêm `--loai shorts` cho Shorts. Người xem là người Việt thì dùng `VN`. Mỗi video chỉ đăng được một giờ, nên nhắm nhiều nước thì chọn theo nước chiếm nhiều thời gian xem nhất.

Khung giờ của Mỹ hay rơi vào nửa đêm ở Việt Nam. Người dùng không cần thức: tải lên trước, bấm **Lên lịch**, chọn ngày, giờ và múi giờ ([hướng dẫn](https://support.google.com/youtube/answer/1270709?hl=vi)). Tải lên sớm vài giờ để YouTube xử lý xong bản nét cao.

Giữ một khung khoảng 8 đến 10 video rồi hãy so, vì đổi giờ liên tục thì không biết video hơn nhau do giờ hay do ý tưởng. Đăng dày hơn cũng không tự kéo view lên: YouTube không thấy liên hệ giữa khoảng cách các lần đăng với mức tăng view ([nguồn](https://support.google.com/youtube/answer/141805?hl=en)).

## 3. Một kênh hay tách kênh

YouTube khuyên: cùng một nhóm người xem thì để chung kênh, khác nhóm thì tách kênh ([nguồn](https://blog.youtube/creator-and-artist-stories/renes-top-five-on-youtube-may-30-2024-edition/)).

| Video của người dùng | Nên làm |
|---|---|
| Ít lời, nhìn là hiểu: nấu ăn, làm đồ, dọn nhà, thú cưng | Giữ một kênh. Dịch tiêu đề, mô tả, phụ đề. Đây là đường ít tốn công nhất |
| Nói tiếng Việt, nhưng chủ đề thì nước nào cũng quan tâm | Giữ một kênh. Thêm bản tiếng Anh cho cùng video đó |
| Làm riêng cho người nước khác, chủ đề khác hẳn kênh đang có | Mở kênh riêng, nói tiếng của họ ngay từ đầu |

Đừng đăng lại cùng một video lên nhiều kênh. YouTube kể việc liên tục đăng cùng một nội dung trên một hoặc nhiều kênh vào nhóm hành vi có thể khiến kênh bị hạn chế tính năng ([nguồn](https://support.google.com/youtube/answer/9891124?hl=vi)). Một video gắn nhiều bản âm thanh làm được việc đó mà không cần kênh thứ hai.

**Mở kênh mới cho khán giả quốc tế thì nên nói tiếng Anh.** Từ tiếng Anh, YouTube tự lồng được sang 20 thứ tiếng như Tây Ban Nha, Hindi, Nhật, Hàn. Từ tiếng Việt thì chỉ sang được tiếng Anh ([bảng ngôn ngữ](https://support.google.com/youtube/answer/15569972?hl=en)).

## 4. Cài kênh, làm một lần

Người dùng tự làm trong YouTube Studio trên máy tính. Bước nào cần số điện thoại, giấy tờ tùy thân hay thông tin thuế thì chỉ hướng dẫn, không nhận và không nhập hộ.

1. **Mở khóa tính năng.** Cài đặt → Kênh → Điều kiện sử dụng tính năng. Xác minh số điện thoại thì có hình thu nhỏ tùy chỉnh và video trên 15 phút. Bản âm thanh nhiều thứ tiếng, thử nghiệm A/B, chương và ghim bình luận cần bậc nâng cao, có được nhờ kênh hoạt động tốt một thời gian, hoặc xác minh bằng giấy tờ hay video ([bảng tính năng](https://support.google.com/youtube/answer/9890437?hl=en), [cách làm](https://support.google.com/youtube/answer/9891124?hl=vi)). Làm bước này trước, vì các bước sau dựa vào nó.
2. **Quốc gia cư trú: để đúng nơi đang sống.** Đổi sang Mỹ không giúp gì, YouTube nói thẳng là cài đặt vị trí không được dùng để đề xuất video ([nguồn](https://support.google.com/youtube/answer/141805?hl=en)). Mục này còn quyết định kênh có đủ điều kiện kiếm tiền không ([nguồn](https://support.google.com/youtube/answer/2976814?hl=en)). Việt Nam nằm trong [danh sách được kiếm tiền](https://support.google.com/youtube/answer/7101720?hl=vi), nên không có lý do gì để khai khác đi.
3. **Ngôn ngữ mặc định.** Cài đặt → Chế độ mặc định cho video tải lên → Cài đặt nâng cao → chọn ngôn ngữ video đúng với tiếng nói trong video. YouTube lấy ngôn ngữ này làm gốc để dịch phụ đề ([nguồn](https://support.google.com/youtube/answer/6304325?hl=vi)), khai sai thì bản dịch hỏng theo. Cài đặt này chỉ áp dụng khi tải lên bằng trình duyệt, tải từ điện thoại thì phải tự chọn ([nguồn](https://support.google.com/youtube/answer/2660027?hl=vi)).
4. **Lồng tiếng tự động.** Cài đặt → Kênh → Cài đặt nâng cao → đánh dấu **Cho phép lồng tiếng tự động** và **Kiểm tra thủ công bản lồng tiếng trước khi xuất bản** ([hướng dẫn](https://support.google.com/youtube/answer/15569972?hl=vi)). Nghe thử rồi mới cho đăng, vì tên món, tên riêng tiếng Việt dễ bị dịch sai. YouTube nói có bản lồng tiếng không làm giảm khả năng được tìm thấy của video ([nguồn](https://blog.youtube/creator-and-artist-stories/youtube-auto-dubbing-explained/)).
5. **Tên và mô tả kênh bản tiếng Anh.** Tùy chỉnh → Hồ sơ → Thêm ngôn ngữ ([hướng dẫn](https://support.google.com/youtube/answer/2657964?hl=vi)). Viết một câu nói rõ kênh làm gì, cho ai. Tên kênh nên dễ đọc với người không biết tiếng Việt.
6. **Danh sách phát theo thứ tiếng,** nếu một kênh có video nói nhiều thứ tiếng, để người xem không lạc ([nguồn](https://support.google.com/youtube/answer/6070467?hl=en)).

**Không cần làm:** mua "kênh Mỹ", dùng VPN hay SIM nước ngoài. Tài liệu YouTube đã đọc không có chỗ nào nói chúng giúp video tới được người xem ở nước đó. YouTube nhìn vào thứ người ta xem và ngôn ngữ của những video họ hay xem ([nguồn](https://support.google.com/youtube/answer/16533387?hl=en)), nên thứ kéo được khán giả ngoại là chủ đề, tiếng nói, tiêu đề và hình thu nhỏ.

**Khi đã bật kiếm tiền:** người xem ở Mỹ kéo theo thuế Mỹ. Mọi kênh kiếm tiền, ở nước nào cũng vậy, phải nộp thông tin thuế trong AdSense dành cho YouTube, hạn 10/12 mỗi năm. Tài khoản cá nhân không nộp thì có thể bị khấu trừ 24% tổng thu nhập toàn cầu. Có nộp thì khấu trừ 0 đến 30%, chỉ trên phần thu từ người xem ở Mỹ, tùy nước đó có hiệp định thuế với Mỹ không ([nguồn](https://support.google.com/youtube/answer/10391362?hl=en)). [Danh sách hiệp định của Sở Thuế vụ Mỹ](https://www.irs.gov/businesses/international-businesses/united-states-income-tax-treaties-a-to-z) xem ngày 23/12/2026 không có Việt Nam, nên hãy tính trước mức 30%. Trường hợp cụ thể thì khuyên họ hỏi người làm thuế.

## 5. Làm cho từng video

**Từ lúc viết và quay:**

- Để hình tự kể. Chữ tiếng Việt in cứng trên hình thì người ngoại không đọc được, nên dùng ít chữ, dùng số và ký hiệu.
- Nói rõ, không chồng tiếng, không quá nhanh. YouTube bỏ qua không lồng tiếng khi lời gốc quá nhanh, khi video chỉ có nhạc hoặc rất ít lời. YouTube không nói rõ nhanh cỡ nào là quá, nên Shorts đọc trên 260 tiếng mỗi phút thì phải kiểm tra lại sau khi đăng.
- Ghi cả hai đơn vị đo nếu nhắm người Mỹ.

**Lúc đăng:**

1. **Tiêu đề và mô tả bản dịch.** Phụ đề → chọn video → Thêm ngôn ngữ → Tiêu đề và nội dung mô tả ([hướng dẫn](https://support.google.com/youtube/answer/6289575?hl=vi)). Người xem tìm bằng tiếng của họ sẽ thấy bản này, nên viết lại theo cách người ở đó gõ tìm, đừng dịch từng chữ. Lấy chữ từ các tiêu đề bản xứ đã thu ở bước 2 của SKILL.md.
2. **Phụ đề** tiếng gốc và tiếng của nước đang nhắm.
3. **Hình thu nhỏ theo ngôn ngữ,** chỉ có ở video dài: Ngôn ngữ → chọn ngôn ngữ → Hình thu nhỏ → Thêm.
4. **Bản âm thanh.** Tự thu rồi tải lên ở Ngôn ngữ → Thêm ngôn ngữ → Bản lồng tiếng. Đã có bản tự động của thứ tiếng đó thì phải xóa trước. YouTube khuyên tập trung một, hai thứ tiếng và làm cho thật nhiều video. Các kênh có tải bản âm thanh lên thì hơn 25% thời gian xem đến từ thứ tiếng khác tiếng gốc ([nguồn](https://support.google.com/youtube/answer/13338784?hl=en)).
5. **Lên lịch** theo mục 2.

## 6. Xem có tác dụng không

Sau khoảng 28 ngày, mở **Đối tượng người xem**, xem **Các khu vực địa lý hàng đầu** và **Các ngôn ngữ phụ đề hàng đầu**. Kênh có nhiều bản âm thanh thì xem thêm thời gian xem theo ngôn ngữ âm thanh.

- Nước đứng đầu khác với nước đang nhắm: nghiêng theo nước thật, đổi giờ đăng và thứ tiếng dịch theo nước đó.
- Có người xem ngoại nhưng xem rất ngắn: xem lại hai chỗ, tiêu đề dịch có hứa khác với video không, và họ có theo được lời không. Sửa xong rồi mới làm thêm thứ tiếng.
- Gần như không có người xem ngoại: đổi chủ đề trước, đừng đổi cài đặt. Chọn ý đã nổ ở chính nước đó (`khu-vuc.md`, mục 3 và 7).

## 7. Mẫu phần "Khi đăng"

```markdown
## Khi đăng
- **Giờ đăng:** 02:00 thứ Bảy 26/12, giờ Việt Nam (14:00 thứ Sáu ở New York). Hạn cuối 27/12, dựng xong muộn thì đăng luôn.
- **Ngôn ngữ video:** Tiếng Việt.
- **Tiêu đề, mô tả bản tiếng Anh:** ... (kèm nghĩa tiếng Việt)
- **Hình thu nhỏ bản tiếng Anh:** ...
- **Phụ đề, bản âm thanh:** ...
```

Chỉ ghi các dòng ngôn ngữ khi người dùng muốn có người xem ở nước khác. Video cho người Việt thì chỉ cần dòng giờ đăng.
