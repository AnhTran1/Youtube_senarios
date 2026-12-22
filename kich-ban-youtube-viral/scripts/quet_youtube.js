// Quét video đang lên trên YouTube, không cần khóa API.
// Mở https://www.youtube.com (giao diện tiếng Anh), sửa 4 dòng cài đặt, chạy cả file trong trang.
// Lưu phần "csv" của kết quả ra file rồi chấm điểm: python3 scripts/top_video.py tinh du-lieu.csv
// Shorts: từ khóa nên cụ thể, 3 đến 5 chữ. Quá ngắn ("vì sao") thì YouTube trả về trang trống. Dùng được cả hashtag.
(async () => {
  const TU_KHOA = { VN: ["mẹo nhà bếp", "#meovat"], US: ["easy kitchen hacks at home"] };
  const LOAI = "dai";      // "dai" hoặc "shorts"
  const SO_NGAY = 7;       // 1, 7 hoặc 30
  const MOI_NUOC = 12;     // số video nhiều view nhất lấy chi tiết cho mỗi nước

  const SHORTS = LOAI === "shorts";
  const sp = SHORTS ? { 1: "EgQIAhAJ", 7: "EgQIAxAJ", 30: "EgQIBBAJ" }[SO_NGAY]
                    : { 1: "CAMSBAgCEAE%3D", 7: "CAMSBAgDEAE%3D", 30: "CAMSBAgEEAE%3D" }[SO_NGAY];
  const so = s => { const m = s.replace(/,/g, "").match(/([\d.]+)\s*(thousand|million|billion|[KMB])?/); return m ? Math.round(m[1] * ({ thousand: 1e3, K: 1e3, million: 1e6, M: 1e6, billion: 1e9, B: 1e9 }[m[2]] || 1)) : 0; };
  const lay = async u => { for (let i = 0; i < 2; i++) try { return await (await fetch(u)).text(); } catch { } return ""; };
  const tim = (h, r) => h.match(r)?.[1] || "";
  const chu = (h, r) => { try { return JSON.parse(`"${tim(h, r)}"`); } catch { return tim(h, r); } };

  const nho = {};  // mỗi kênh chỉ mở một lần
  const kenh = duong => nho[duong] ||= lay(duong + (SHORTS ? "/shorts" : "/videos")).then(h => {
    const v = [...h.matchAll(SHORTS ? /"([\d.,]+[KMB]?) views?"/g : /"accessibilityLabel":"([\d.,]+(?: \w+)?) views?"/g)].map(m => so(m[1])).sort((a, b) => a - b);
    const sub = tim(h, /"accessibilityLabel":"([\d.,]+(?: \w+)?) subscribers?/);
    return { sub: sub && so(sub), giua: v.length >= 5 ? v[v.length >> 1] : "" };
  });

  const dong = [], dem = [];
  for (const [nuoc, cac_tu] of Object.entries(TU_KHOA)) {
    const ds = new Map(), the = new Set();  // trang hashtag trộn cả video cũ nên phải mở từng cái để xem ngày
    for (const q of cac_tu) {
      const la_the = SHORTS && q[0] === "#";
      const h = await lay(la_the ? `/hashtag/${encodeURIComponent(q.slice(1))}/shorts` : `/results?search_query=${encodeURIComponent(q)}&sp=${sp}`);
      const mau = SHORTS ? /"accessibilityText":"(?:[^"\\]|\\.)*?, ([\d.,]+(?: \w+)?) views?(?:, [^"]*?)? - play Short"[\s\S]{0,900}?"videoId":"([\w-]{11})"/g
                         : /"videoRenderer":\{"videoId":"([\w-]{11})"[\s\S]*?"viewCountText":\{"simpleText":"([\d,]+) views"/g;
      const truoc = ds.size;
      for (const m of h.matchAll(mau)) {
        const [id, view] = SHORTS ? [m[2], so(m[1])] : [m[1], so(m[2])];
        if (la_the && !ds.has(id) && view >= 1e4) the.add(id);
        ds.set(id, view);
      }
      dem.push(`${nuoc} "${q}": ${ds.size - truoc}`);
    }
    const ids = [...ds].filter(x => !the.has(x[0])).sort((a, b) => b[1] - a[1]).slice(0, MOI_NUOC).map(x => x[0]).concat(...the);
    await Promise.all(Array.from({ length: 6 }, async () => {
      for (let id; (id = ids.shift());) {
        const duong = (SHORTS ? "/shorts/" : "/watch?v=") + id, h = await lay(duong);
        const ngay = new Date(tim(h, /"publishDate":"([^"]+)"/)), giay = +tim(h, /"lengthSeconds":"(\d+)"/);
        if (!((Date.now() - ngay) / 864e5 <= SO_NGAY + 1) || /"isLiveContent":true/.test(h) || (!SHORTS && giay <= 180)) continue;
        const chu_kenh = tim(h, /"ownerProfileUrl":"https?:\/\/www\.youtube\.com([^"]+)"/), k = chu_kenh ? await kenh(chu_kenh) : { sub: "", giua: "" };
        dong.push([nuoc, chu(h, /"videoDetails":\{"videoId":"[^"]+","title":"((?:[^"\\]|\\.)*)"/), chu(h, /"ownerChannelName":"((?:[^"\\]|\\.)*)"/),
          tim(h, /"viewCount":"(\d+)"/), k.sub, k.giua, ngay.toLocaleDateString("sv"), `${Math.floor(giay / 60)}:${String(giay % 60).padStart(2, "0")}`,
          tim(h, /"likeCount":"?(\d+)/), "", "https://www.youtube.com" + duong]);
      }
    }));
  }
  return { tim_thay: dem, csv: ["thi_truong,tieu_de,kenh,view,sub,view_thuong_kenh,ngay_dang,thoi_luong,like,binh_luan,url",
    ...dong.map(d => d.map(x => /[",\n]/.test(x) ? `"${String(x).replace(/"/g, '""')}"` : x).join(","))].join("\n") };
})()
