---
name: kich-ban-youtube-viral
description: >-
  Viết kịch bản YouTube (video dài và Shorts) dễ viral, dễ lên xu hướng, dựa trên số liệu video top view thật ở Việt Nam và nước ngoài. Tìm video đang nổ trong ngách, giải mã vì sao nhiều view, đối chiếu Việt với ngoại để tìm ý tưởng nước ngoài đã nổ mà Việt Nam chưa ai làm, rồi giao tiêu đề, thumbnail và kịch bản quay được ngay. Dùng mỗi khi người dùng muốn viết hoặc sửa kịch bản, hook, tiêu đề, ý tưởng cho YouTube hay Shorts; muốn video viral, trending, triệu view, lên đề xuất; muốn phân tích top view hay kênh đối thủ để làm theo; muốn Việt hóa video nước ngoài; kể cả khi chỉ nói "làm video về...", "content YouTube", "YouTube script", "viral video idea". Không dùng để dựng, cắt ghép video, thiết kế ảnh hay đọc số liệu nội bộ của kênh.
compatibility: Cần Python 3.8 trở lên để chạy công cụ trong scripts. Tốt nhất khi có trình duyệt hoặc tìm kiếm web.
---

# Kịch bản YouTube dễ viral

Mục tiêu là một kịch bản cầm lên quay hoặc thu âm được ngay, dựng trên bằng chứng từ những video đang nhiều view chứ không theo cảm tính.

YouTube cho biết hệ thống đề xuất nhìn ba nhóm tín hiệu: người ta có chọn xem không, có xem tiếp không, xem xong có hài lòng không ([nguồn](https://support.google.com/youtube/answer/16559650)). Ý tưởng, tiêu đề, thumbnail lo điều thứ nhất. Mở đầu và nhịp kể lo điều thứ hai. Lời giải thật và thông tin đúng lo điều thứ ba. Kịch bản hay đến mấy cũng không ai bảo đảm được viral, nên hãy nói "tăng cơ hội" và đưa bằng chứng thay vì hứa.

Đường dẫn `scripts/` và `references/` tính từ thư mục của skill này.

## Quy trình

### 1. Chốt đề bài

Cần biết: chủ đề hoặc ngách, video dài hay Shorts, thời lượng, hình thức (lộ mặt, lồng tiếng, vlog), giọng của kênh. Có link kênh hoặc kịch bản cũ thì đọc để bắt chước giọng.

Thiếu gì thì tự chọn mặc định và ghi rõ giả định trong bản giao. Chỉ hỏi khi không biết cả chủ đề lẫn ngách. Mặc định: tiếng Việt, video dài 8 đến 10 phút (từ 8 phút mới bật được quảng cáo giữa video), Shorts 30 đến 45 giây.

### 2. Lấy top view Việt Nam và nước ngoài

Đọc `references/lay-du-lieu.md` và đi theo đường hợp với công cụ đang có. Mặc định chỉ xét video đăng trong 7 ngày gần nhất, vì trend cũ hơn thường đã nguội lúc người dùng quay xong. Người dùng nói khoảng khác thì theo họ. Cần khoảng 10 video trở lên cho Việt Nam và 10 video trở lên cho nước ngoài, mỗi video có link, view, ngày đăng, số đăng ký. Ghi vào CSV rồi chấm điểm:

```bash
python3 scripts/top_video.py tinh du-lieu.csv
```

Không lấy được số liệu thì nói thẳng và ghi "chưa kiểm chứng" ở chỗ tương ứng. Không bịa view, link hay tên kênh: người dùng sẽ bỏ công quay dựa trên những con số này.

### 3. Giải mã video mẫu

Chọn 3 đến 5 video mẫu. Ưu tiên kênh nhỏ mà view lớn, vì khi đó view đến từ ý tưởng và cách kể chứ không phải từ fan sẵn có. Loại những video có like và bình luận thấp hẳn so với cả nhóm. Mở từng video và điền bảng giải mã ở mục 8 của `references/lay-du-lieu.md`.

Công thức của ngách là điều lặp lại ở ít nhất ba video thuộc các kênh khác nhau. Điều chỉ thấy ở một video thì ghi là giả thuyết.

### 4. Đối chiếu Việt với ngoại

Với mỗi dạng đang nổ ở nước ngoài, tìm lại bằng ba cách nói tiếng Việt: câu hỏi trong tiêu đề, cách người Việt hay gọi chuyện đó, và tên đồ vật cụ thể. Tìm một cách rất dễ kết luận sai: cùng ý "mùa đông không có chăn", tìm "100 năm trước người Việt sống thế nào" không thấy ai làm, tìm "mùa rét ngày xưa ổ rơm" thì ra cả chục kênh. Rồi xếp vào bảng:

| Nước ngoài | Việt Nam | Nên làm |
|---|---|---|
| Nhiều kênh cùng nổ | Chưa thấy | Cơ hội tốt nhất, Việt hóa sớm |
| Nhiều kênh cùng nổ | Nhiều kênh đã thử, đều ít view | Mở hai ba video xem vì sao. Kênh mới, kể dàn trải, tiêu đề liệt kê: còn khe, nhưng phải đổi góc. Kênh vốn đông mà riêng dạng này ế: bỏ |
| Nhiều kênh cùng nổ | Đã có kênh Việt nổ | Dạng đã kiểm chứng, cần góc mới |
| Chưa thấy | Đang nổ | Chuyện riêng của người Việt, đào sâu hơn |
| Chỉ một kênh lớn nổ | Chưa thấy | Rủi ro, có thể nhờ fan |

"Chưa thấy trong các tìm kiếm đã làm" khác với "chưa ai làm". Viết đúng mức đó, kèm từ khóa đã tìm và ngày tìm.

### 5. Chọn ý tưởng và đóng gói trước khi viết

Nghĩ năm ý tưởng. Mỗi ý là một dạng đã chứng minh cộng với một chủ đề hoặc góc nhìn mới. Chấm 0 đến 2 cho từng mục:

- **Bằng chứng:** dạng này nổ ở mấy kênh khác nhau?
- **Độ rộng:** người ngoài ngách có quan tâm không? "Vì sao cà phê đắt thế" rộng hơn "phân tích thị trường cà phê".
- **Tò mò:** nói được câu hỏi trong một câu không, đáp án có bất ngờ không?
- **Đúng lúc:** lúc người dùng đăng thì trend còn không? Xếp loại tin nóng, đang lên, bền hay đang nguội theo mục 2 của `references/lay-du-lieu.md`. Đang nguội thì 0 điểm. Có mùa, lễ sắp tới thì cộng.
- **Làm được:** người dùng có hình, tư liệu, trải nghiệm để làm không?

Trước khi viết, tìm đúng ý cao điểm nhất thêm một lần bằng tiếng Việt, không lọc gì. Ý dễ nghĩ ra thường đã có cả chục kênh nhỏ làm trong vài tuần gần đây, mỗi video chỉ một hai nghìn view. Gặp cảnh đó thì đổi ý, hoặc đổi hẳn công thức kể.

Viết luôn ý còn đứng vững, các ý khác để cuối file kèm lý do bỏ. Chỉ dừng lại hỏi khi người dùng muốn tự chọn.

Viết ba tiêu đề khác góc nhau, mỗi tiêu đề kèm một thumbnail. YouTube cho thử tối đa ba phương án và chọn theo thời gian xem, các phương án na ná nhau thì khó ra kết quả. Shorts chưa có tính năng này: chọn một tiêu đề, và thay thumbnail bằng khung hình đầu tiên.

Rồi điền câu này: "Người xem bấm vào để biết ___, và video trả lời ở phút ___." Không điền được thì sửa tiêu đề. Hứa mà không trả thì người xem thoát, và tiêu đề cố ý đánh lừa còn vi phạm chính sách của YouTube.

### 6. Tra sự thật

Mỗi số liệu, mốc thời gian, trích dẫn, khẳng định khoa học cần một nguồn đã mở ra đọc. Không xác minh được thì bỏ, hoặc nói ngay trong lời đọc rằng đó là lời kể dân gian hay giả thuyết. Với sức khỏe, tiền bạc, pháp luật, chỉ dùng nguồn chính thống.

Trải nghiệm, doanh thu, lời của nhân vật ngoài đời thì chỉ người dùng biết. Để chỗ trống `[ĐIỀN 10s: gợi ý cần kể gì]`, đừng nghĩ hộ.

### 7. Viết

Đọc `references/ky-thuat-viet.md`, rồi viết theo mẫu file bên dưới. Dàn ý lấy từ những gì vừa giải mã, không lấy từ một khuôn cố định: YouTube không cho kiếm tiền với kênh mà video nào cũng như đúc từ một khuôn. Mỗi kịch bản cần ít nhất một thứ chỉ kênh này có, như một trải nghiệm, một thử nghiệm nhỏ quay ở nhà, số liệu tự gom hay một góc nhìn riêng.

Học khung và nhịp của video mẫu, không chép hay dịch lời của họ.

### 8. Đo và sửa

```bash
python3 scripts/do_kich_ban.py kich-ban.md --muc-tieu 8:00 --ghi-moc
```

Công cụ tính thời lượng từng phần, ghi mốc thời gian vào tiêu đề, in ra đúng những gì người xem nghe trong 15 giây đầu, và chỉ ra quãng phẳng, câu dài, văn máy. Shorts thì ghi mục tiêu kiểu `--muc-tieu 0:35`, công cụ tự tính theo nhịp nói nhanh của Shorts. Video kể chuyện dùng thêm `--nguong 150`. Kịch bản tiếng Anh dùng `--ngon-ngu en`. Sửa rồi chạy lại cho tới khi đạt thời lượng. Cảnh báo chỉ là gợi ý, bỏ qua được nếu có lý do.

Sau đó đọc lại từ đầu với tư cách người xem khó tính. Cuối mỗi đoạn tự hỏi: thoát ở đây thì có tiếc gì không? Không tiếc thì đoạn đó cần một câu hỏi treo, hoặc cần cắt.

### 9. Giao

Lưu file `kich-ban-<ten-ngan>.md` ở chỗ người dùng mở được. Trong khung chat chỉ nêu: ý tưởng đã chọn và bằng chứng mạnh nhất, hạn nên đăng, ba tiêu đề, câu mở đầu, những chỗ người dùng phải tự bổ sung. Không dán lại cả kịch bản. Người dùng cần bản chỉ có lời để thu âm hay đưa vào giọng máy thì chạy thêm `--loi-doc loi-doc.txt`.

## Mẫu file giao

```markdown
# Tiêu đề đã chọn

## Vì sao chọn ý này
Ba đến năm dòng: ý tưởng, bằng chứng mạnh nhất, trend thuộc loại nào và nên đăng trước ngày nào, khoảng trống Việt với ngoại, giả định đã đặt.

## Bằng chứng top view
| Video | Kênh (đăng ký) | View, tuổi | View/ngày | Học được gì |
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
Mô tả, chương, bình luận ghim, ý Shorts cắt ra, video nên làm tiếp.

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

Chỉ cần tiêu đề, hook, danh sách ý tưởng hay phân tích đối thủ thì làm đúng phần đó, vẫn dựa trên số liệu ở bước 2 và 3. Sửa kịch bản có sẵn thì đo trước bằng `do_kich_ban.py`, sửa 30 giây đầu và các quãng phẳng trước, giữ giọng của họ.

## Giữ kênh an toàn

- Hình, tiếng hay nhạc tạo bằng AI mà trông như thật thì người đăng phải chọn "Yes" ở mục "AI use" lúc tải lên. YouTube nói việc khai báo không làm giảm lượt phân phối hay quyền kiếm tiền. Nhắc điều này trong phần Khi đăng nếu kịch bản gợi ý dùng AI.
- Không bịa lời hay việc làm của người có thật, không dựng tin giả để gây sốc. Kể án mạng, tai nạn, bệnh tật thì tôn trọng nạn nhân.
- Nhạc, phim, ảnh của người khác cần có quyền sử dụng.
