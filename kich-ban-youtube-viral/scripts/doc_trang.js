// Đọc số liệu có sẵn trên MỘT trang YouTube đang mở. Không tự tải thêm trang nào, không cần đăng nhập.
// Trang tìm kiếm (đoạn A, B) do người dùng tự bấm mở, vì YouTube không cho công cụ tự động vào trang này.
// Mở trang bằng đường dẫn (gõ tìm ngay trong trang thì dữ liệu là của trang cũ), chờ 3 giây, rồi chạy đúng một đoạn A, B, C hoặc D.
// Giao diện tiếng Anh hay tiếng Việt đều được. Kết quả là CSV: dán nguyên, nối tiếp nhau vào một file cho scripts/top_video.py.
// Trong đoạn A và B, sửa NUOC thành nước của từ khóa (VN, KR, TH...). Muốn so cùng một ý giữa các nước thì đặt Y là tên ý, giống nhau ở mọi nước.
// Trang trống thì kết quả nói rõ lý do. "Trang có ..." nghĩa là có thứ khác ngoài video, hoặc YouTube đã đổi cấu trúc: đọc chữ trên trang và ghi tay.

// ===== A. TÌM KIẾM VIDEO DÀI. In 12 video nhiều view nhất từ SAN view trở lên và mọi video 3 ngày qua đạt mức đó, muốn thấy cả video ít view thì đặt SAN = 0 =====
(() => {
  const NUOC = "VN", Y = "", SAN = 1e4;
  const gom = (o, k, r = []) => { for (const x in o) { if (x === k) r.push(o[x]); else if (o[x] && typeof o[x] === "object") gom(o[x], k, r); } return r; };
  const o = x => /[",]/.test(x = String(x ?? "").trim()) ? `"${x.replace(/"/g, '""')}"` : x, tu = new URLSearchParams(location.search).get("search_query");
  const ds = gom(ytInitialData, "videoRenderer").filter(v => v.lengthText).map(v => ({ ...v, n: +(v.viewCountText?.simpleText || "").replace(/\D/g, ""), k: v.ownerText?.runs?.[0] })).sort((a, b) => b.n - a.n);
  if (!ds.length) { const la = gom(ytInitialData, "itemSectionRenderer").flatMap(m => m.contents || []).map(c => Object.keys(c)[0]).filter(k => !/^(ad|background)/.test(k)); return `# "${tu}": không có video. ${la.length ? "Trang có " + la : "YouTube không có kết quả, thử lại bỏ sp\ntu_khoa,thi_truong,y_tuong\n" + [tu, NUOC, Y].map(o)}`; }
  const moi = s => /\d\s*(giây|phút|giờ|(s|sec|seconds?|m|min|minutes?|h|hr|hours?)\b)|\b[1-3]\s*(ngày|(d|days?)\b)/.test(s || "");  // đăng trong 3 ngày qua
  const chon = ds.filter((v, i) => i < 3 || v.n >= SAN && (i < 12 || moi(v.publishedTimeText?.simpleText))), kenh = new Set(chon.map(v => v.k?.navigationEndpoint?.browseEndpoint?.canonicalBaseUrl).filter(Boolean));
  return [`# "${tu}": ${ds.length} video, ${ds.filter(v => v.n >= SAN).length} video từ ${SAN} view, ${ds.filter(v => v.n >= SAN && moi(v.publishedTimeText?.simpleText)).length} trong 3 ngày qua. Kênh: ${[...kenh].slice(0, 6).join(" ")}`, "url,tu_khoa,thi_truong,y_tuong,tieu_de,kenh,view,ngay_dang,thoi_luong",
    ...chon.map(v => [v.videoId, tu, NUOC, Y, gom(v.title, "text").join(""), v.k?.text, v.n, v.publishedTimeText?.simpleText, v.lengthText.simpleText].map(o).join(","))].join("\n");
})()

// ===== B. TÌM KIẾM SHORTS. Trang này không ghi tên kênh, mở từng Short đáng chú ý rồi chạy đoạn D =====
(() => {
  const NUOC = "VN", Y = "", SAN = 1e4;
  const gom = (o, k, r = []) => { for (const x in o) { if (x === k) r.push(o[x]); else if (o[x] && typeof o[x] === "object") gom(o[x], k, r); } return r; };
  const so = s => { const m = /([\d.,]+)\s*(K|N|M|Tr|B|T)?(?!\p{L})/iu.exec(s || ""); return !m ? 0 : m[2] ? Math.round(parseFloat(m[1].replace(",", ".")) * { k: 1e3, n: 1e3, m: 1e6, tr: 1e6, b: 1e9, t: 1e9 }[m[2].toLowerCase()]) : +m[1].replace(/\D/g, ""); };
  const o = x => /[",]/.test(x = String(x ?? "").trim()) ? `"${x.replace(/"/g, '""')}"` : x, tu = new URLSearchParams(location.search).get("search_query");
  const ds = gom(ytInitialData, "shortsLockupViewModel").map(s => { const [v, t] = gom(s.overlayMetadata?.secondRow, "content").join("").split("·"); return [gom(s.onTap, "videoId")[0], tu, NUOC, Y, s.overlayMetadata?.primaryText?.content, so(v), t]; }).sort((a, b) => b[5] - a[5]);
  if (!ds.length) { const la = gom(ytInitialData, "itemSectionRenderer").flatMap(m => m.contents || []).map(c => Object.keys(c)[0]).filter(k => !/^(ad|background)/.test(k)); return `# "${tu}": không có video. ${la.length ? "Trang có " + la : "YouTube không có kết quả, thử lại bỏ sp\ntu_khoa,thi_truong,y_tuong\n" + [tu, NUOC, Y].map(o)}`; }
  const moi = s => /\d\s*(giây|phút|giờ|(s|sec|seconds?|m|min|minutes?|h|hr|hours?)\b)|\b[1-3]\s*(ngày|(d|days?)\b)/.test(s || "");  // đăng trong 3 ngày qua
  return [`# "${tu}": ${ds.length} Shorts, ${ds.filter(d => d[5] >= SAN).length} Shorts từ ${SAN} view, ${ds.filter(d => d[5] >= SAN && moi(d[6])).length} trong 3 ngày qua`, "url,tu_khoa,thi_truong,y_tuong,tieu_de,view,ngay_dang",
    ...ds.filter((d, i) => i < 3 || d[5] >= SAN && (i < 12 || moi(d[6]))).map(d => d.map(o).join(","))].join("\n");
})()

// ===== C. TRANG KÊNH. /@kenh/videos hoặc /shorts: số đăng ký, mức view thường ngày, video đăng 3 ngày qua, rồi video nhiều view nhất từ đó về trước trong tháng. /@kenh/about: nước của kênh =====
(() => {
  const gom = (o, k, r = []) => { for (const x in o) { if (x === k) r.push(o[x]); else if (o[x] && typeof o[x] === "object") gom(o[x], k, r); } return r; };
  const so = s => { const m = /([\d.,]+)\s*(K|N|M|Tr|B|T)?(?!\p{L})/iu.exec(s || ""); return !m ? 0 : m[2] ? Math.round(parseFloat(m[1].replace(",", ".")) * { k: 1e3, n: 1e3, m: 1e6, tr: 1e6, b: 1e9, t: 1e9 }[m[2].toLowerCase()]) : +m[1].replace(/\D/g, ""); };
  const ten = `"${(gom(ytInitialData, "channelMetadataRenderer")[0]?.title || "").replace(/"/g, '""')}"`, rut = s => (s || "").split(/\s(?=\p{L}{4})/u)[0], gt = gom(ytInitialData, "aboutChannelViewModel")[0];
  if (gt) return `kenh,sub,nuoc_kenh\n${ten},"${rut(gt.subscriberCountText)}","${gt.country || ""}"${gt.country ? "" : "\n# Kênh này không khai nước"}`;
  const phan = x => gom(x, "metadataParts").flat().map(p => (p.text?.content || "").slice(0, p.text?.attachmentRuns?.[0]?.startIndex || undefined));
  const ds = [...gom(ytInitialData, "lockupViewModel").map(v => { const p = phan(v.metadata); return [so(p[0]), p[1] || "", v.metadata?.lockupMetadataViewModel?.title?.content, v.contentId]; }),
    ...gom(ytInitialData, "shortsLockupViewModel").map(s => [so(phan(s.overlayMetadata)[0]), "", s.overlayMetadata?.primaryText?.content, gom(s.onTap, "videoId")[0]])];
  if (!ds.length) return "# không đọc được trang kênh";
  const ngay = s => { const m = /(\d+)\s*(\p{L}+)/u.exec(s); return m ? m[1] * (/^(mo|th)/.test(m[2]) ? 30 : /^(y|nă)/.test(m[2]) ? 365 : /^(w|tu)/.test(m[2]) ? 7 : /^(d|ng)/.test(m[2]) ? 1 : 0) : NaN; };
  // Video chưa đủ hai ngày tuổi còn đang gom view, tính vào thì mức thường ngày bị kéo thấp. Trang Shorts không ghi ngày.
  const cu = ds.filter(d => !(ngay(d[1]) < 2)), giua = (cu.length > 4 ? cu : ds).map(d => d[0]).sort((a, b) => a - b), thuong = giua[giua.length >> 1], sub = phan(gom(ytInitialData, "pageHeaderViewModel")[0]?.metadata).find(t => /^[\d.,]+/.test(t));
  const lay = (tu, den, n) => ds.filter(d => d[1] && ngay(d[1]) >= tu && ngay(d[1]) <= den).sort((a, b) => b[0] - a[0]).slice(0, n), nong = lay(0, 3, 5), cuHon = lay(4, 31, 3), moi = ds.find(d => d[1])?.[1];
  const in_ = d => `# Gấp ${(d[0] / (thuong || 1)).toFixed(1)} lần mức thường: ${d[0]} view${d[1] && ", " + d[1]}, ${d[2]}, https://youtu.be/${d[3]}`;
  return ["kenh,sub,view_thuong_kenh", `${ten},"${rut(sub)}",${thuong}`,
    ...!moi ? ["# Trang Shorts không ghi ngày, mở Short rồi chạy đoạn D để biết. Nhiều view nhất trong 15 Shorts mới nhất:", ...ds.slice(0, 15).sort((a, b) => b[0] - a[0]).slice(0, 5).map(in_)]
      : !nong.length && !cuHon.length ? [`# Video mới nhất: ${moi}. Tháng qua kênh không đăng gì, bỏ qua kênh này.`]
      : [nong.length ? "# 3 ngày qua:" : `# 3 ngày qua kênh không đăng gì, video mới nhất: ${moi}.`, ...nong.map(in_), ...cuHon.length ? ["# Cũ hơn, trong tháng, chỉ để đối chiếu:", ...cuHon.map(in_)] : []]].join("\n");
})()

// ===== D. TRANG MỘT VIDEO HOẶC SHORT (mở https://youtu.be/MÃ): thêm like, ngày đăng, tiêu đề gốc. Tự tắt tiếng và dừng video =====
(() => {
  document.querySelectorAll("video").forEach(v => { v.muted = true; v.pause(); });
  const m = window.ytInitialPlayerResponse?.microformat?.playerMicroformatRenderer, o = x => /[",]/.test(x = String(x ?? "")) ? `"${x.replace(/"/g, '""')}"` : x;
  return m ? `# Trang kênh: ${m.ownerProfileUrl.split(".com")[1]}\nurl,tieu_de,kenh,view,ngay_dang,thoi_luong,like\n` + [m.externalVideoId, ytInitialPlayerResponse.videoDetails.title, m.ownerChannelName, m.viewCount, m.publishDate.slice(0, 10), m.lengthSeconds, m.likeCount].map(o).join(",") : "# không đọc được trang video";
})()
