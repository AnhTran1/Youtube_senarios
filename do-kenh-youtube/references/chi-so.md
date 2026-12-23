# Chỉ số: nghĩa, mốc so và bẫy

Định nghĩa lấy từ trang trợ giúp của YouTube, đọc ngày 23/12/2026: [nội dung](https://support.google.com/youtube/answer/12220281?hl=en), [CTR](https://support.google.com/youtube/answer/7628154?hl=en), [giữ chân](https://support.google.com/youtube/answer/9314415?hl=en), [hỏi đáp về hiệu quả](https://support.google.com/youtube/answer/141805?hl=en). YouTube đã đổi cách đếm hai lần trong năm 2026, nên nếu số trông lạ thì mở lại các trang này.

## Số gốc

| Chỉ số | Nghĩa | Bẫy |
|---|---|---|
| Hiển thị | Số lần ảnh bìa hiện ra trước người xem trên YouTube | Không tính link ngoài, màn hình cuối. View có thể nhiều hơn hiển thị |
| CTR | Trong số lần hiện ra đó, bao nhiêu lần có người vào xem | Lấy view chia hiển thị sẽ ra số khác. Lên Trang chủ nhiều thì CTR tự giảm, đó là chuyện bình thường |
| View | Đếm ngay khi video bắt đầu chạy, cộng cả người xem chung trên TV | Cao hơn trước đây dù sức hút như cũ. Đừng so view video mới với video đăng trước tháng 8/2026 |
| View thật (engaged views) | Số lượt ở lại qua vài giây đầu, không tính xem chung | Dùng làm mẫu số cho mọi tỉ lệ. Là lượt, không phải số người |
| Xem trung bình | Tính trên view thật | Nhân với view sẽ ra giờ xem quá cao |
| Đăng ký | Tăng trừ mất | Có thể âm |

## Số công cụ tính thêm

- **Khoảng thật của CTR** (Wilson, 95%): vùng mà CTR thật có thể nằm. Càng nhiều lượt hiển thị thì càng hẹp. Kết quả chỉ ghi THẤP hay CAO khi cả khoảng nằm về một phía của mốc.
- **Phút xem trên 1.000 lượt hiển thị** = CTR × xem trung bình. Gộp sức hút của bìa và sức giữ của phim, nên dùng để so các video cùng loại. Bìa câu bấm mà phim không giữ được người sẽ lộ ra ở đây. A/B Testing của YouTube cũng chọn bản thắng theo thời gian xem chứ không theo CTR.
- **So trung vị view/ngày**: video này gấp mấy lần video thường của kênh. Chỉ hiện khi có từ 5 video cùng loại. Video cũ bị thiệt vì view/ngày giảm dần, nên chỉ so các video tuổi gần nhau.
- **Mức mất người bình thường**: tốc độ rơi trung bình từ sau 30 giây tới gần cuối. Chỗ tụt là chỗ rơi nhanh hơn mức đó. Video nào cũng mất người dần, đó không phải lỗi.

## Mốc so sánh

Ưu tiên theo thứ tự này:

1. **Chính video đó lần đo trước**, khi vừa sửa một thứ.
2. **Trung vị của kênh**, cùng loại và dài ngắn tương đương, khi có từ 5 video.
3. **Vạch giữ chân thường thấy trong Studio**: YouTube so với 10 video gần nhất cùng độ dài của kênh.
4. **Khoảng YouTube công bố**: một nửa số kênh và video có CTR từ 2% đến 10%; video dưới 100 view hoặc kênh mới còn dao động rộng hơn.

Các mốc kiểu "giữ chân phải trên 50%", "CTR tốt là 6%" trên blog không có nguồn từ YouTube. Người dùng hỏi thì nói vậy, đừng dùng chúng để chấm.

YouTube nói thời gian xem tuyệt đối quan trọng hơn với video dài, phần trăm xem quan trọng hơn với video ngắn. Phim 8 phút xem được 3 phút thì đọc số phút trước, số phần trăm sau.

## Bao nhiêu số thì đủ

| Muốn kết luận về | Cần cỡ |
|---|---|
| CTR, sai số khoảng 1 điểm phần trăm | 800 đến 1.500 lượt hiển thị nếu CTR 2 đến 4%, tới 3.500 nếu CTR gần 10% |
| Giữ chân | 100 lượt xem trở lên |
| Tỉ lệ đăng ký | vài trăm lượt xem thật, vì cứ 1.000 lượt thường chỉ có vài người đăng ký |
| So video với nhau | 5 video cùng loại trở lên |
| Đổi bìa có tác dụng không | ít nhất 5 lượt bấm mỗi bên, và `p` dưới 0,05 |

Bảng này là phép tính thống kê thường, không phải quy định của YouTube, trừ mốc 100 lượt xem.

## Đọc đường giữ chân của Shorts

Với Shorts, YouTube tính thời lượng xem trung bình trên lượt xem thật, tức là chỉ những người đã qua vài giây đầu ([nguồn](https://support.google.com/youtube/answer/9313698?hl=en)). Trên các Shorts đã đo, dài ngắn khác nhau, đường này đều gần như phẳng tới khoảng giây thứ 4 rồi mới rơi, nên đoạn phẳng đó nhiều khả năng do cách đếm (suy ra từ số, YouTube không ghi rõ). Đừng đọc giây thứ 4 thành "hook hết tác dụng ở đây".

- **Cảnh mở đầu** đo bằng tỉ lệ ở lại xem.
- **Phần thân** đo bằng tỉ lệ người bỏ đi từ giây 4 đến giây 10. Mất từ một phần ba đến một nửa là chuyện thường gặp, nên so với các Shorts khác của chính kênh.

Hai số này tách nhau, nên một video có thể thử cả hook mới lẫn phần thân mới mà vẫn biết cái nào có tác dụng.

## Bẫy: một nước kéo tụt cả con số

Tỉ lệ ở lại xem khác nhau rất nhiều theo nước. Có kênh mà một nước chỉ giữ được bằng nửa các nước khác. Shorts nào được đẩy gần hết cho nước đó thì trông như hỏng hook, còn Shorts kế bên được đẩy khắp nơi thì trông như thành công. So hai video mà không tách nước là so hai nhóm khán giả, không phải so hai cái hook.

Trước khi nói hook yếu, mở bảng theo nước của video đó. Một nước chiếm trên khoảng 30% view thì tính phần còn lại:

`ở lại ngoài nước đó = (view × tỉ lệ chung − view nước đó × tỉ lệ nước đó) / (view − view nước đó)`

Phần còn lại dưới 100 view thì chưa kết luận gì về hook. Không thấy nước nào trong bảng nghĩa là quá ít người xem để YouTube hiện ra, không phải bằng 0.

## Bật kiếm tiền

1.000 đăng ký **và** 4.000 giờ xem hợp lệ trong 12 tháng, hoặc 10 triệu lượt xem Shorts hợp lệ trong 90 ngày. Giờ xem Shorts trong luồng Shorts không tính vào 4.000 giờ ([nguồn](https://support.google.com/youtube/answer/72851?hl=en)). Số "hợp lệ" thấp hơn số trong Analytics: xem ở mục Earn (Kiếm tiền). Điều kiện hay thay đổi, mở lại trang nguồn trước khi trả lời câu "bao giờ bật được".
