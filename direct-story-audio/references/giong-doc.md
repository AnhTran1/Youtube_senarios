# Chọn giọng đọc

Các nguồn trong file này được đọc ngày 23/12/2026. Giá và điều khoản hay đổi, nên nhắc người dùng xem lại trang của dịch vụ trước khi trả tiền.

## 1. Có những cách nào

| Cách | Tiếng Việt | Dùng cho video kiếm tiền | Hợp khi |
|---|---|---|---|
| **Tự thu** | Có, đúng giọng vùng miền của kênh | Được | Kênh muốn có chất riêng. Điện thoại là đủ |
| **ElevenLabs** | Có, ở các bản v4, v3 và Flash v2.5 ([danh sách](https://elevenlabs.io/docs/overview/models)) | Gói trả tiền: được, trừ tính năng thử nghiệm. Gói miễn phí: không, và phải ghi elevenlabs.io hoặc 11.ai trong tiêu đề ([nguồn](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform)) | Cần cảm xúc, làm đều |
| **Google Cloud Text-to-Speech** | Có, các giọng `vi-VN` loại Chirp 3 HD, Neural2, WaveNet, Standard ([danh sách](https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types)) | Đọc điều khoản Google Cloud trước khi dùng | Cần rẻ. Mỗi tháng miễn phí 1 triệu ký tự với Chirp 3 HD và Neural2, 4 triệu với WaveNet và Standard, nhưng phải bật thanh toán ([giá](https://cloud.google.com/text-to-speech/pricing)) |
| **Vbee, FPT.AI, Viettel AI** | Có, được giới thiệu là đủ giọng Bắc, Trung, Nam | Chưa kiểm chứng. Đọc điều khoản của đúng gói đang dùng | Cần giọng vùng miền |
| **Giọng Linh trên máy Mac** (lệnh `doc`) | Có | **Không.** Apple chỉ cho dùng vào việc cá nhân, phi thương mại ([mục 2F](https://www.apple.com/legal/sla/docs/macOSTahoe.pdf)) | Đọc nháp để canh giờ |
| **Kokoro** | **Không có** trong bản chính thức. Chỉ có Anh, Nhật, Trung, Tây Ban Nha, Pháp, Hindi, Ý, Bồ Đào Nha ([danh sách](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)) | Xem giấy phép của bản đang dùng | Kịch bản tiếng Anh. Bản tiếng Việt do cộng đồng làm, chưa kiểm chứng |

Người dùng chưa chọn thì khuyên tự thu. Họ không muốn thu thì hỏi đang có tài khoản dịch vụ nào. Có công cụ ElevenLabs trong phiên thì dùng được luôn, nhưng nhớ hỏi họ đang ở gói nào nếu video để kiếm tiền.

Khóa API, mật khẩu, thông tin thanh toán của các dịch vụ này: người dùng tự nhập ở trang của dịch vụ, không dán vào khung chat.

## 2. Tự thu bằng điện thoại

1. Ngồi trong phòng có rèm, chăn, tủ quần áo. Phòng trống sẽ vang. Tắt quạt và điều hòa.
2. Để điện thoại cách miệng một gang tay, chếch sang bên để tiếng "ph", "b" không thổi thẳng vào.
3. Thu 5 giây im lặng trước khi đọc, để biết tiếng nền của phòng.
4. Đọc từng cụm theo `cum.csv`, mỗi cụm một file. Đọc sai thì chỉ thu lại cụm đó.
5. Đứng hoặc ngồi thẳng, đọc như đang kể cho một người ngồi đối diện.

Thu xong chạy `ghep`. Công cụ sẽ báo cụm nào quá nhỏ, quá to hay có thể đã vỡ tiếng.

## 3. Để giọng máy bớt đều

- Đọc riêng từng cụm cảm xúc, đừng đưa cả bài một lần.
- Mỗi ý chỉ nhấn một từ. Viết câu ngắn lại thường hiệu quả hơn chỉnh thông số.
- Dấu câu điều khiển nhịp: dấu chấm để dừng, dấu phẩy để lấy hơi. Sửa ở cột `doc`.
- Tên riêng, từ nước ngoài, số năm, chữ viết tắt: viết theo cách đọc, rồi nhờ người dùng nghe lại đúng những chỗ đó.
- Giọng phải đúng vùng miền với từ ngữ trong lời: giọng Bắc mà đọc "mền", "chén" nghe rất lạc.
- Chỉnh nhanh chậm ở dịch vụ giọng đọc. Kéo giãn file sau khi đọc dễ làm méo tiếng.

## 4. Giọng AI và quy định của YouTube

- Nhân bản **giọng của chính mình** để lồng tiếng thì không phải khai báo. Làm cho **người có thật** như đang nói điều họ không nói thì phải khai báo ở mục "AI use" lúc tải lên ([nguồn](https://support.google.com/youtube/answer/14328491?hl=en)). Skill này không làm việc thứ hai khi chưa có sự đồng ý của người đó, dù có khai báo.
- Chưa chắc có phải khai báo không thì đọc trang trên cùng người dùng, đừng đoán.
- YouTube không cho kiếm tiền với kênh có video trông như làm hàng loạt theo một khuôn, xem video nào cũng như nhau ([nguồn](https://support.google.com/youtube/answer/1311392?hl=en)). Dùng giọng AI thì càng cần kịch bản và cảnh quay có phần riêng của kênh.
