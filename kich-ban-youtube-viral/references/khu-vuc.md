# Làm theo khu vực

Đọc khi người dùng nêu tên một nước, một nhóm nước hay một vùng miền Việt Nam.

## 1. Chốt hai điều: tìm ý ở đâu, ai sẽ xem

Đây là hai chuyện khác nhau. Lẫn lộn thì viết ra kịch bản tiếng Nhật cho một kênh Việt.

| Người dùng nói | Tìm ý ở | Người xem và lời đọc |
|---|---|---|
| "Trend Hàn Quốc tuần này", "top view Mỹ" | Nước đó | Người Việt, tiếng Việt |
| "Viết cho người Mỹ xem", "kênh tiếng Anh" | Nước đó trước, rồi tới chuyện Việt Nam mà họ sẽ tò mò | Nước đó, bằng tiếng của họ (mục 7) |
| "Cho người miền Tây", "kênh Hà Nội" | Việt Nam, ưu tiên chuyện của vùng đó | Vùng đó, đúng từ và giọng của vùng (mục 6) |
| "Đông Nam Á", "châu Âu" | Hai, ba nước trong nhóm (mục 5) | Người Việt, tiếng Việt |

Nói lửng ("làm theo thị trường Nhật") thì hiểu là tìm ý ở Nhật cho người Việt xem, và ghi giả định đó trong bản giao. Người dùng đã nêu khu vực thì chỉ tìm ở đó và ở nơi có người xem, không tự thêm nước khác.

Kênh đã chạy một thời gian thì người xem thật có thể khác với hình dung. Nhờ người dùng mở YouTube Studio → **Số liệu phân tích** → **Đối tượng người xem**, xem mục **Các khu vực địa lý hàng đầu** ([hướng dẫn](https://support.google.com/youtube/answer/9314416?hl=vi)).

## 2. YouTube lọc theo khu vực được tới đâu

Không nơi nào công khai view của một video đến từ nước nào. Chỉ biết được hai thứ, xếp theo độ hữu ích:

1. **Tiếng nói.** Đề xuất của YouTube có xét ngôn ngữ của những video người ta hay xem ([nguồn](https://support.google.com/youtube/answer/16533387?hl=en)). Tìm bằng tiếng Hàn thì gần như chỉ ra kênh Hàn, nên với những thứ tiếng chỉ một nước dùng thì gõ đúng tiếng là đủ.
2. **Nước mà kênh tự khai.** Cần tới khi nhiều nước chung một thứ tiếng: Anh, Tây Ban Nha, Bồ Đào Nha, Ả Rập, Trung. Kênh có thể bỏ trống hoặc khai sai, nên đây là dấu hiệu tốt chứ không phải bằng chứng chắc chắn.

Cách lấy nước của kênh:

- **Có khóa API:** lệnh `tim` in sẵn cột "Nước kênh khai".
- **Trình duyệt:** mở `https://www.youtube.com/@kenh/about` rồi chạy đoạn C trong `scripts/doc_trang.js`. Chỉ cần làm cho vài kênh định dùng làm bằng chứng.

Thêm `--dung-nuoc` vào `tim`, `trend` hay `tinh` để bỏ hết video của kênh khai ở nước khác. Kênh chưa rõ nước vẫn được giữ.

Những thứ trông như bộ lọc nước mà không phải: `gl=` và `hl=` trong đường dẫn không đổi được kết quả; `regionCode` của API chỉ có nghĩa là video [xem được ở nước đó](https://developers.google.com/youtube/data/reference/rest/v3/search/list); mục Nghiên cứu trong YouTube Studio không có bộ lọc nước.

## 3. Tìm trend ở một nước

1. **Xem các kênh ở đó.** Tìm web bằng tiếng nước đó để lấy tên kênh trong ngách, mở trang 5 đến 8 kênh và chạy đoạn C (mục 4 của `lay-du-lieu.md`). Có khóa API thì tìm thẳng bằng cụm từ ở mục 4 bên dưới. Ghi nghĩa tiếng Việt cho từng ý đáng chú ý.
2. **Lọc ý mang về được.** Bỏ những ý gắn với một ngày lễ vừa qua, một người nổi tiếng hay món đồ Việt Nam không có. Ngày 22/12/2026, tìm "cách làm" bằng tiếng Hàn thì đứng đầu là cháo đậu đỏ ngày Đông chí, mà Đông chí đúng là hôm đó: thấy được thì đã muộn.
3. **Kiểm tra bằng từ khóa sát ý,** lấy chữ từ chính tiêu đề bản xứ vừa thấy, đừng tự dịch từ tiếng Việt. Cần cả tuần này lẫn ba tuần trước đó.
4. **Tìm cùng ý đó ở nơi có người xem,** bằng hai, ba cách gọi. Mùa nào thức nấy thì xem cả dịp này năm ngoái.
5. **So các nước.** Số liệu đọc từ trang YouTube thì đặt `Y` cùng một tên ý cho mọi nước trong đoạn A, B của `scripts/doc_trang.js`: lệnh `trend` sẽ in thêm một dòng cho biết ý đó đang lên, bền, hay chưa thấy nổ ở từng nơi. Số liệu từ API thì đọc hai danh sách cạnh nhau.

Có khóa API thì bước 3 đến 5 gộp vào một lệnh, mỗi từ khóa tốn 4 lượt tìm:

```bash
python3 scripts/top_video.py tim "Nhật=たくあん 作り方" "VN=cách làm củ cải muối" "VN=củ cải ngâm nước mắm" --ngay 31
```

Không có khóa thì bước 3 và 4 cần trang tìm kiếm: soạn đường dẫn cho người dùng bấm mở, mỗi ý khoảng bốn trang (tuần và tháng ở nước đó, tháng và không lọc ở Việt Nam). Chỉ nhờ cho một, hai ý sáng nhất.

Hai ví dụ thật, ngày 22/12/2026:

- **Hai nơi cùng nổ, tìm chỗ khác nhau.** Ở Nhật, [một video củ cải muối](https://youtu.be/-csQ5feWGNY) hứa "bạn sẽ không bao giờ mua món này ở siêu thị nữa" và được 1,3 triệu view sau 6 ngày. Ở Việt Nam, ba kênh cũng nổ trong tuần với món ngâm, món muối, cao nhất là [củ cải ngâm nước mắm](https://youtu.be/C04xJIsijqY) 75 nghìn view. Vậy đây không phải khoảng trống. Lời hứa "đừng mua nữa", "khỏi phơi nắng" thì tiêu đề Việt cũng đã dùng. Thứ chưa thấy ở các tiêu đề Việt là kiểu làm gọn của hai kênh Nhật khác, [cho củ cải vào túi là xong](https://youtu.be/GfVezWbHRDo): video cao hơn được 327 nghìn view sau hai tuần.
- **Nơi kia nổ, ở nhà vắng.** Ở Hàn Quốc, [video chia nhỏ đồ mua nhiều để trữ tủ lạnh](https://youtu.be/9kZpSNSF9lQ) được 104 nghìn view sau một ngày, kênh bình thường 47 nghìn. Kênh [꿀주부](https://www.youtube.com/@Honeyjubu/videos) cũng có một video sắp tủ lạnh sau khi đi Costco được 1,1 triệu sau một tháng, bình thường 696 nghìn. Tìm "cách bảo quản thực phẩm trong tủ lạnh" thì cả tháng không có video Việt nào cùng ý vượt 10 nghìn, trong khi 4 năm trước [một video bảo quản thịt](https://youtu.be/IgKBvHpWhSQ) từng được 1,2 triệu. Đừng vội mừng: một kênh Việt năm ngoái được [218 nghìn view](https://youtu.be/AjQz7Wg66eE) với cách cấp đông thịt cá, ba tuần trước [làm tiếp](https://youtu.be/lZv7C5QN7CI) chỉ được 2 nghìn. Vậy người Việt có quan tâm, nhưng kể lại kiểu cũ thì dễ ế. Phải mang góc kể của Hàn về, như chia nhỏ đồ sắm Tết trong một buổi.

**Google Trends theo nước:** đổi mã nước trong `https://trends.google.com/trending?geo=KR&hours=168&hl=vi`, chờ khoảng 6 giây cho bảng hiện đủ. Phần lớn là tin tức và người nổi tiếng.

## 4. Bảng nước và cụm từ bản xứ

Các nước ghi "đã thử" là đã tìm thật trên YouTube ngày 22/12/2026. Còn lại là cách nói phổ biến, thấy kết quả lạc đề thì lấy từ trong tiêu đề bản xứ mà thay.

| Nước, mã | "Cách làm" | "Mẹo" | Lưu ý |
|---|---|---|---|
| Nhật Bản, JP | 作り方 | 裏ワザ, 節約 | Đã thử: rất nhiều món ăn, view cao, tiêu đề hứa mạnh |
| Hàn Quốc, KR | 만드는 법 | 꿀팁, 살림 꿀팁 | Đã thử: nhiều món ăn. 살림 là việc nhà, cụm này hẹp nên ít kết quả |
| Đài Loan, TW | 做法, 教學 | 妙招, 小技巧 | Chữ phồn thể. Cũng ăn Tết Nguyên đán |
| Thái Lan, TH | วิธีทำ, สูตร | เคล็ดลับ | Đã thử: วิธีทำ lẫn nhiều game, tin tức, nên ghép tên món hay đồ vật. สูตร là công thức món ăn |
| Indonesia, ID | cara membuat, cara bikin | tips, trik | Đã thử: nhiều món ăn, bánh, làm video bằng AI |
| Malaysia, MY | cara buat, resepi | petua, tips | Tiếng rất gần tiếng Indonesia, nên xem nước của kênh |
| Philippines, PH | paano gumawa, how to | diskarte, tips | Trộn tiếng Tagalog với tiếng Anh |
| Ấn Độ, IN | tên việc + का तरीका, kaise banaye | jugaad, tips | Đã thử का तरीका: một ý nổ thì cả chục kênh làm theo trong vài ngày |
| Mỹ US, Anh GB, Úc AU, Canada CA | how to, DIY | hacks, tips | Tiếng Anh lẫn rất nhiều kênh Ấn Độ, nên dùng `--dung-nuoc` |
| Brazil, BR | como fazer | dicas, truques | |
| Mexico MX, Tây Ban Nha ES | cómo hacer | trucos | Chung tiếng với nhiều nước, nên xem nước của kênh |
| Pháp, FR | comment faire | astuces | |
| Đức, DE | selber machen, Anleitung | Tipps, Tricks | |
| Nga, RU | как сделать | лайфхаки | |
| Thổ Nhĩ Kỳ, TR | nasıl yapılır | pratik bilgiler | |
| Ả Rập Xê-út SA, Ai Cập EG | طريقة عمل | حيل | Chung tiếng với nhiều nước |

Nước không có trong bảng thì vẫn làm được: dùng mã hai chữ của nước đó và tự tìm cách người ở đó nói "cách làm".

**Trung Quốc:** đại lục không vào được YouTube từ năm 2009 ([nguồn](https://en.wikipedia.org/wiki/Censorship_of_YouTube)), nên top view tiếng Trung trên YouTube không cho biết đại lục đang chuộng gì. Nói rõ điều này với người dùng, rồi tìm ở Đài Loan (TW) và Hồng Kông (HK).

## 5. Nhóm nước

| Người dùng nói | Chọn |
|---|---|
| Đông Nam Á | Indonesia, Thái Lan, Philippines |
| Đông Á, châu Á | Nhật Bản, Hàn Quốc, Đài Loan |
| Nam Á | Ấn Độ, Pakistan, Bangladesh |
| Âu Mỹ, phương Tây | Mỹ, Anh, Đức |
| Mỹ Latinh | Brazil, Mexico |
| Trung Đông | Ả Rập Xê-út, Ai Cập, Thổ Nhĩ Kỳ |
| Người Việt ở nước ngoài | Tìm tiếng Việt kèm tên nước ("đi chợ ở Nhật"), rồi xem nước của kênh |

Bằng trình duyệt thì tối đa ba nước mỗi lần, mỗi nước 4 đến 5 kênh, để không vượt quá khoảng 20 trang. Ý nổ ở hai nước trở lên đáng tin hơn hẳn ý chỉ nổ ở một nước.

## 6. Vùng miền trong Việt Nam

YouTube không có bộ lọc tỉnh thành và không cho biết kênh ở tỉnh nào. Dùng các dấu hiệu sau:

- **Kênh của vùng.** Tìm web `kênh nấu ăn miền Tây Cà Mau Sóc Trăng` (giới hạn trong `youtube.com`) ra ngay cả loạt kênh mang tên quê, như Cô Ba Sóc Trăng, Cô Tư Miền Tây. Mở trang từng kênh và chạy đoạn C. Ngày 22/12/2026, Cô Ba Sóc Trăng thường được khoảng 1 nghìn view, riêng [mẹo luộc rau xanh mướt](https://youtu.be/fvJ5shBAnQs) được 13 nghìn sau 6 ngày, gấp gần 12 lần. Kênh vùng thường nhỏ, nên nhìn số lần vượt mức thường, và chạy `trend` thì hạ sàn, ví dụ `--san-view 3000`.
- **Tên nơi chốn kèm chủ đề:** "miền tây", "chợ nổi", "đà lạt", "sóc trăng".
- **Từ của vùng.** Tìm bằng đúng từ người ở đó dùng, vì mỗi từ ra một nhóm video khác nhau.
- **Google Trends theo tỉnh:** `https://trends.google.com/trending?geo=VN-SG&hours=168&hl=vi`. TP.HCM là `VN-SG`, Hà Nội `VN-HN`, Đà Nẵng `VN-DN`, Cần Thơ `VN-CT`. Tỉnh khác thì bấm nút chọn nơi, Google vẫn dùng 63 tỉnh cũ. Trang này cho biết cả vùng đang nói chuyện gì, ít khi ra ý làm video: phần lớn là bóng đá, xổ số, tin tức, và ngoài Hà Nội với TP.HCM thì chỉ có vài chục dòng.
- **Tỉnh nào hay tìm từ nào trên YouTube:** đưa người dùng tự mở `https://trends.google.com/trends/explore?date=today%203-m&geo=VN&gprop=youtube&q=dưa%20cải,dưa%20muối&hl=vi`, thay hai từ cần so, rồi bấm biểu tượng danh sách ở ô "Mức độ quan tâm theo tiểu vùng" và gửi ảnh chụp. Đừng tự mở bằng công cụ, vì Google không cho công cụ tự động vào trang này ([robots.txt](https://trends.google.com/robots.txt)). Con số là tỉ lệ trong tổng lượt tìm của từng tỉnh, không phải số lượt.

Vì sao từ ngữ quan trọng, theo số liệu 90 ngày xem ngày 22/12/2026: "dưa cải" được tìm trên YouTube nhiều nhất ở Hậu Giang, Bạc Liêu, Cà Mau, Kiên Giang, Bến Tre, tức là miền Tây. "Dưa muối" thì ở Đắk Nông, Sóc Trăng, Sơn La, Hà Tĩnh, Nghệ An.

| | Bắc | Trung | Nam, miền Tây |
|---|---|---|---|
| Đồ ăn | lạc, ngô, dứa, lợn, cá quả, giò lụa, nem rán | đậu phụng, bắp, thơm, heo, cá tràu, chả lụa, ram | đậu phộng, bắp, thơm, khóm, heo, cá lóc, chả lụa, chả giò |
| Gia vị, rau | mì chính, xì dầu, rau mùi, hành hoa, mướp đắng | bột ngọt, ngò, hành lá | bột ngọt, nước tương, ngò, hành lá, khổ qua |
| Đồ dùng | bát, thìa, cốc, chăn, màn, ô, tất | chén, muỗng, ly, mền, mùng, dù, vớ | chén, muỗng, ly, mền, mùng, dù, vớ |
| Lời nói | bố mẹ, vâng, thế, làm thế nào | ba mạ, dạ, rứa, mần răng | ba má, tía, dạ, vậy, làm sao |
| Tết | bánh chưng, thịt đông, dưa hành, hoa đào | bánh tét, dưa món, thịt ngâm mắm, hoa mai | bánh tét, thịt kho hột vịt, dưa giá, canh khổ qua, bông mai |
| Mùa, chỉ là khoảng | rét tháng 12 đến 2, nồm ẩm tháng 2 đến 4 | mưa bão tháng 9 đến 11, gió Lào tháng 5 đến 8 | mùa khô tháng 12 đến 4, miền Tây nước nổi tháng 9 đến 11 |

Cột Trung là từ Huế trở vào, còn Thanh Hóa, Nghệ An, Hà Tĩnh gọi tên nhiều món gần với miền Bắc hơn. Trong một miền, mỗi tỉnh lại một khác. Người dùng là người ở đó thì tin họ hơn bảng này.

**Viết cho một vùng:** một bộ từ, một giọng từ đầu tới cuối, giọng máy cũng phải đúng vùng. Lấy cảnh, món, mùa của vùng đó: đừng cho nhân vật miền Tây trùm chăn chống rét. Không nhại giọng, không lấy thói quen của vùng nào ra làm trò cười.

**Viết cho cả nước:** tiêu đề dùng từ của vùng có đông người xem nhất, từ còn lại nói một lần trong lời đọc ("củ lạc, trong Nam gọi là đậu phộng") và ghi thêm trong phần mô tả để ai cũng tìm ra.

## 7. Viết cho người xem ở nước khác

- **Đổi vai bảng đối chiếu** ở bước 4 của SKILL.md: cột "Việt Nam" thành nước của người xem, cột "Nước ngoài" gồm cả Việt Nam. Chuyện Việt Nam đã nổ ở nhà mà họ chưa từng thấy là lợi thế không kênh nào ở đó có.
- **Lời đọc phải bằng tiếng của họ.** Viết thẳng bằng tiếng đó theo cách video top view ở đó nói, đừng viết tiếng Việt rồi dịch. Nhắc người dùng nhờ người bản xứ đọc lại trước khi thu.
- **Lồng tiếng tự động không thay được việc này:** từ tiếng Việt, YouTube chỉ tự lồng sang tiếng Anh ([bảng ngôn ngữ](https://support.google.com/youtube/answer/15569972?hl=en)). Tiếng khác thì tự thu rồi [tải bản âm thanh lên](https://support.google.com/youtube/answer/13338784?hl=vi). Nên dịch cả tiêu đề và mô tả, vì YouTube dùng bản dịch đó khi người ta tìm bằng tiếng của họ.
- **Đổi những thứ quen thuộc:** đơn vị đo (Mỹ dùng inch, pound, độ F), tiền, tên cửa hàng, món ăn. Thứ chỉ Việt Nam có thì giải thích bằng một câu ngay lần đầu nhắc tới.
- **Mùa và lễ theo nước của người xem.** YouTube cũng khuyên nghĩ tới nước họ sống và các dịp lễ lớn ở đó ([nguồn](https://support.google.com/youtube/answer/11914225?hl=en)). Tra ngày lễ của đúng năm đang làm: Tết Nguyên đán, Ramadan, Diwali đổi ngày mỗi năm, và nửa nam bán cầu ngược mùa.
- **Giờ đăng không đáng lo.** YouTube nói chưa thấy giờ đăng ảnh hưởng tới lượng xem lâu dài ([nguồn](https://support.google.com/youtube/answer/16533387?hl=en)). Chỉ cần tính giờ khi công chiếu hay phát trực tiếp.
- **Đo thời lượng:** tiếng Anh dùng `--ngon-ngu en`. Tiếng khác có dấu cách (Hàn, Indonesia, Tây Ban Nha) thì đọc to một đoạn, bấm giờ, rồi thêm `--toc-do` là số từ mỗi phút. Tiếng Nhật, Trung, Thái viết liền nên `do_kich_ban.py` không đo được: đọc to cả bài rồi bấm giờ.

## 8. Giao kết quả

- Thêm cột **Nổ ở đâu** vào bảng ý tưởng, và kèm nghĩa tiếng Việt bên cạnh mọi tiêu đề tiếng nước ngoài.
- Viết đúng mức mình biết: "kênh khai ở Nhật Bản", "video tiếng Nhật", không viết "người Nhật đang xem".
- Ghi nước đã tìm, từ khóa bản xứ kèm nghĩa, và ngày tìm, để lần sau người dùng tự tìm lại được.
