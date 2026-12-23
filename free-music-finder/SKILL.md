---
name: free-music-finder
description: Tìm, nghe thử và tải nhạc nền (epic, love, buồn, vui, kinh dị, chill, cinematic...) cùng hiệu ứng âm thanh (whoosh, vỗ tay, nổ, click...) miễn phí, được phép dùng thương mại cho video YouTube bật kiếm tiền, kèm credit và hồ sơ giấy phép. Dùng skill này bất cứ khi nào người dùng cần nhạc nền, nhạc không bản quyền, nhạc intro, sound effect, SFX cho video, Shorts, TikTok, Reels, podcast hay quảng cáo; khi họ hỏi một nguồn nhạc có dùng kiếm tiền được không; hoặc khi video bị claim Content ID vì nhạc. Find free royalty-free background music and sound effects for monetized YouTube videos, with license checks and attribution text. Không dùng để tải nhạc của ca sĩ hay bài hát thương mại.
---

# Tìm nhạc miễn phí cho video kiếm tiền

Người dùng cần nhạc hợp cảnh quay mà không mất doanh thu vì bản quyền. "Miễn phí" chưa đủ: nhiều nhạc miễn phí cấm thương mại, hoặc cho phép nhưng thiếu credit là bị claim. Vì vậy mọi bài lấy qua skill này đều là CC0 hoặc CC BY, được kiểm tra lại ở trang gốc ngay trước khi tải, và có credit kèm theo.

Script: `scripts/music_finder.py` trong thư mục skill này (Python 3.9+, không cần cài gì thêm). Trả lời bằng ngôn ngữ người dùng đang dùng.

## Quy trình

### 1. Hiểu video cần gì

Đổi mô tả của người dùng thành thể loại, giới hạn độ dài và danh sách hiệu ứng. Nếu họ đã nói nội dung video thì tự chọn, đừng hỏi lại. Video có lời thoại hoặc thuyết minh thì thêm `--no-vocals`, vì giọng hát sẽ lấn lời nói.

Thể loại có sẵn: epic, love, sad, happy, inspirational, chill, ambient, horror, suspense, mystery, action, funny, corporate, cinematic, jazz, electronic, rock, hiphop, acoustic, classical, asian, world, holiday, game, sting (nhạc hiệu vài giây cho intro, logo). Script hiểu cả tên tiếng Việt như "tình yêu", "kinh dị".

### 2. Tìm

```bash
python3 <skill>/scripts/music_finder.py search --mood epic,love --sfx "whoosh,crowd cheer" --no-vocals --limit 6 --out nhac-youtube
```

- `--query "piano"`: từ khoá tiếng Anh, dùng riêng hoặc kết hợp `--mood`.
- `--min-sec`, `--max-sec`, `--bpm 90-120`: lọc nhạc. Bài của Scott Buckley không có sẵn thời lượng nên bị loại khi lọc độ dài.
- `--sfx`: từ khoá tiếng Anh, ngắn và cụ thể. `--sfx-max-sec 5` cho âm thanh chuyển cảnh; bỏ đi khi cần âm nền dài như mưa, sóng biển.

**Hiệu ứng chỉ có 10 lượt tìm mới mỗi ngày** (giới hạn của Openverse cho khách). Từ đã tìm được lưu 30 ngày và không tốn lượt. Vì vậy hãy chọn từ khoá tốt nhất ngay từ đầu, đừng thử nhiều từ đồng nghĩa. Nhạc nền không bị giới hạn này.

Gợi ý từ khoá: chuyển cảnh `whoosh`; nhấn mạnh `cinematic boom`; tăng căng thẳng `riser`; hiện chữ `pop`; thông báo `notification bell`; đúng, sai `correct answer`, `wrong buzzer`; tiền `cash register`; hài `cartoon boing`, `record scratch`; đám đông `applause`, `crowd laugh`; thiên nhiên `rain`, `thunder`, `ocean waves`, `forest birds`; hành động `explosion`, `sword clash`, `footsteps`; công nghệ `keyboard typing`, `glitch`, `camera shutter`.

### 3. Để người dùng nghe và chọn

Script tạo trang HTML có nút nghe từng bài. Bạn không nghe được nhạc, nên hãy đưa trang này cho người dùng thay vì khẳng định bài nào hay. Mở bằng trình duyệt thật của họ (`open <file>.html` trên macOS, `start` trên Windows, `xdg-open` trên Linux): khung xem trước trong ứng dụng Claude chặn mạng nên bấm nghe sẽ không có tiếng. Có thể gợi ý 2, 3 bài kèm lý do dựa trên mô tả của tác giả. Người dùng tích chọn rồi chép câu "Tải các bài số ..." gửi lại.

Không tải khi người dùng chưa chọn, trừ khi họ đã nhờ bạn tự chọn và tải luôn.

### 4. Tải

```bash
python3 <skill>/scripts/music_finder.py download --from nhac-youtube/search-....json --pick 1,4,7 --out nhac-youtube
```

Script đọc lại trang gốc và từ chối bài nào giấy phép đã đổi hoặc không còn thấy. Nếu bị từ chối, chọn bài khác; đừng tải bằng cách khác, vì khi đó không còn gì chứng minh quyền sử dụng.

Kết quả trong thư mục: các file nhạc, `licenses.csv` (nguồn, giấy phép, giờ kiểm tra, mã SHA-256) và `CREDITS.txt`. Nhắc người dùng giữ `licenses.csv`, đây là bằng chứng khi khiếu nại claim.

### 5. Đưa credit cho từng video

```bash
python3 <skill>/scripts/music_finder.py credits --out nhac-youtube --files "epic - ....mp3,sfx-whoosh - ....mp3" --edited
```

Đưa nguyên văn kết quả để người dùng dán vào **mô tả video, trước khi đăng công khai**. Credit là điều kiện của CC BY, và một số tác giả dùng hệ thống quét mô tả: thiếu credit là tự động bị claim. Bỏ `--edited` nếu dùng nguyên bài không cắt.

## Nói đúng mức độ an toàn

- Đừng hứa "100% không bị claim". Có giấy phép nghĩa là người dùng **có quyền** dùng và có bằng chứng để khiếu nại, còn Content ID vẫn có thể quét nhầm.
- Muốn mức an toàn cao nhất, giới thiệu Thư viện âm thanh trong YouTube Studio (studio.youtube.com, mục Audio Library): YouTube cam kết nhạc ở đó không bị claim qua Content ID. Skill không tải tự động được vì cần đăng nhập.
- Video chỉ gồm nhạc ghép lại thì dễ bị từ chối kiếm tiền vì nội dung lặp lại, dù giấy phép hợp lệ.

Đọc `references/licenses.md` khi người dùng hỏi về một nguồn khác (Pixabay, Mixkit, NCS, Jamendo, BBC...), khi bị claim, hoặc khi script không tìm được bài phù hợp.
