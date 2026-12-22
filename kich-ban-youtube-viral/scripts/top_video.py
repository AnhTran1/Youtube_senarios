#!/usr/bin/env python3
"""Lấy và chấm điểm video top view YouTube, Việt Nam lẫn nước ngoài.

  tinh  Chấm điểm file CSV ghi lại khi xem YouTube bằng trình duyệt (không cần khóa API)
  tim   Tự tìm qua YouTube Data API v3 (cần biến môi trường YOUTUBE_API_KEY)

Ví dụ:
  python3 top_video.py tinh du-lieu.csv
  python3 top_video.py tim "VN=mùa đông ngày xưa" "US=winter 100 years ago" --ngay 30 --ra du-lieu.csv

Chỉ dùng thư viện chuẩn, Python 3.8 trở lên.
"""
import argparse
import csv
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from statistics import median

API = "https://youtube.googleapis.com/youtube/v3/"
COT = ["thi_truong", "tieu_de", "kenh", "view", "sub", "view_thuong_kenh",
       "ngay_dang", "thoi_luong", "like", "binh_luan", "url"]
SHORTS_TOI_DA = 180  # giây

# Từ ngày này YouTube đếm view ngay khi video bắt đầu phát, kể cả tự phát, cho mọi định dạng.
# View của video đăng trước và sau mốc này không so ngang được.
DOI_CACH_DEM = date(2026, 8, 27)

SAN_VIEW = 10_000  # kênh 60 đăng ký được 1.700 view có view/sub rất đẹp, nhưng chưa chứng minh được gì
IT_NHAT = 5        # ít hơn chừng này video thì thứ hạng không nói lên điều gì

NGON_NGU = {"VN": "vi", "US": "en", "GB": "en", "AU": "en", "CA": "en", "IN": "hi", "JP": "ja",
            "KR": "ko", "TW": "zh-Hant", "TH": "th", "ID": "id", "PH": "en", "BR": "pt",
            "MX": "es", "ES": "es", "FR": "fr", "DE": "de", "RU": "ru"}


# ---------- Đọc số liệu chép từ giao diện YouTube (tiếng Việt hoặc tiếng Anh) ----------

HE_SO = {"k": 1e3, "n": 1e3, "nghìn": 1e3, "ngàn": 1e3,
         "m": 1e6, "tr": 1e6, "triệu": 1e6,
         "b": 1e9, "t": 1e9, "tỷ": 1e9, "tỉ": 1e9}


def doc_so(s):
    """'1.2M', '1,2 Tr lượt xem', '648 N', '1.328.949 views' -> số. Không đọc được -> None."""
    m = re.search(r"(\d+(?:[.,\s]\d+)*)\s*([^\W\d_]*)", str(s or "").lower())
    if not m:
        return None
    so, he_so = m.group(1), HE_SO.get(m.group(2))
    if he_so is None and re.fullmatch(r"\d{1,3}(?:[.,\s]\d{3})+", so):
        return float(re.sub(r"\D", "", so))  # dấu chấm/phẩy ngăn hàng nghìn
    so = re.sub(r"\s", "", so).replace(",", ".")
    dau, _, cuoi = so.rpartition(".")
    return float((dau.replace(".", "") + "." if dau else "") + cuoi) * (he_so or 1)


DON_VI_NGAY = {"d": 1, "day": 1, "days": 1, "ngày": 1,
               "w": 7, "wk": 7, "week": 7, "weeks": 7, "tuần": 7,
               "mo": 30.4, "month": 30.4, "months": 30.4, "tháng": 30.4,
               "y": 365, "yr": 365, "year": 365, "years": 365, "năm": 365}
THANG = {t: i for i, t in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}


def doc_ngay(s, hom_nay):
    """Ngày đăng -> (date, có phải ước lượng không). Nhận '2026-12-08', '08/12/2026',
    'Dec 8, 2026', '8 thg 12, 2026', '3w ago', '3 tuần trước'."""
    s = str(s or "").strip().lower()
    try:
        if m := re.match(r"(\d{4})-(\d\d?)-(\d\d?)", s):
            return date(*map(int, m.groups())), False
        if m := re.search(r"(\d\d?)\s*(?:/|thg|tháng)\s*(\d\d?)\s*[/,]?\s*(\d{4})", s):
            return date(int(m[3]), int(m[2]), int(m[1])), False
        if (m := re.search(r"([a-z]{3})[a-z]*\.? (\d\d?),? (\d{4})", s)) and m[1] in THANG:
            return date(int(m[3]), THANG[m[1]], int(m[2])), False
    except ValueError:
        return None, False
    if m := re.search(r"(\d+)\s*([^\W\d_]+)", s):
        # YouTube làm tròn xuống ("3 tuần" là 21 đến 27 ngày) nên cộng nửa đơn vị cho sát hơn.
        don_vi = DON_VI_NGAY.get(m[2], 0)
        return hom_nay - timedelta(days=(int(m[1]) + 0.5) * don_vi), True
    return None, False


def doc_giay(s):
    """'12:23', '1:08:35', 'PT12M23S', '743' -> số giây."""
    s = str(s or "").strip()
    if m := re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s):
        n, g, p, gy = (int(x or 0) for x in m.groups())
        return ((n * 24 + g) * 60 + p) * 60 + gy
    if re.fullmatch(r"\d+(?::\d\d){0,2}", s):
        tong = 0
        for phan in s.split(":"):
            tong = tong * 60 + int(phan)
        return tong
    return None


# ---------- Chấm điểm ----------

def bach_phan_vi(gia_tri, tat_ca):
    return 100 * sum(x <= gia_tri for x in tat_ca) / len(tat_ca)


def cham_diem(videos, hom_nay, san=SAN_VIEW):
    """Thêm view/ngày, view/sub, độ vượt kênh, tỉ lệ like, điểm 0-100 và cảnh báo cho từng video.

    Chấm riêng trong từng thị trường, vì Mỹ hay Ấn Độ đông người xem hơn Việt Nam nhiều lần.
    Video dưới sàn view, hoặc nhóm quá ít video, thì điểm là None và xếp theo view/ngày.
    Độ vượt kênh chỉ để xác nhận, không cộng vào điểm, vì thường chỉ tra được cho vài video đầu bảng.
    """
    nhom = {}
    for v in videos:
        ngay, uoc = doc_ngay(v.get("ngay_dang"), hom_nay)
        view, sub, thuong, like = (doc_so(v.get(c)) for c in ("view", "sub", "view_thuong_kenh", "like"))
        v["_view"], v["_sub"], v["_giay"], v["_ngay"], v["_uoc"] = view, sub, doc_giay(v.get("thoi_luong")), ngay, uoc
        v["_tuoi"] = max(1, (hom_nay - ngay).days) if ngay else None
        v["_view_ngay"] = view / v["_tuoi"] if view and v["_tuoi"] else None
        v["_view_sub"] = view / sub if view and sub else None
        v["_vuot_kenh"] = view / thuong if view and thuong else None
        v["_like"] = 100 * like / view if view and like else None
        if view:
            nhom.setdefault((v.get("thi_truong") or "VN").strip().upper(), []).append(v)

    for ds in nhom.values():
        du = [v for v in ds if v["_view"] >= san] or ds
        cac_view_ngay = [v["_view_ngay"] for v in du if v["_view_ngay"]]
        cac_view_sub = [v["_view_sub"] for v in du if v["_view_sub"]]
        cac_like = [v["_like"] for v in du if v["_like"]]
        for v in ds:
            it_view = du is not ds and v["_view"] < san
            diem = []
            if len(du) >= IT_NHAT and not it_view:
                diem = [bach_phan_vi(v[c], ca) for c, ca in (("_view_ngay", cac_view_ngay), ("_view_sub", cac_view_sub)) if v[c]]
            v["_diem"] = round(sum(diem) / len(diem)) if diem else None
            ghi = ["ít view, chưa kết luận được"] if it_view else []
            if v["_like"] and len(cac_like) >= 5 and v["_like"] < median(cac_like) / 3:
                ghi.append("like quá thấp, có thể do quảng cáo")
            if v["_sub"] and v["_sub"] >= 1e6:
                ghi.append("kênh lớn, sẵn fan")
            if v["_ngay"] and v["_ngay"] < DOI_CACH_DEM:
                ghi.append("đăng trước khi đổi cách đếm view")
            if v["_sub"] is None:
                ghi.append("thiếu số đăng ký")
            v["_ghi"] = "; ".join(ghi)
        ds.sort(key=lambda v: (v["_view"] >= san, v["_diem"] or 0, v["_view_ngay"] or 0), reverse=True)
    return nhom


# ---------- In kết quả ----------

def gon(n):
    if n is None:
        return "?"
    for nguong, chu in ((1e9, " tỷ"), (1e6, " tr"), (1e3, "k")):
        if n >= nguong:
            return f"{n / nguong:.1f}".rstrip("0").rstrip(".").replace(".", ",") + chu
    return f"{n:.0f}" if n >= 10 or n == int(n) else f"{n:.1f}".replace(".", ",")


def dong_ho(giay):
    if giay is None:
        return "?"
    g, p, s = giay // 3600, giay % 3600 // 60, giay % 60
    return f"{g}:{p:02d}:{s:02d}" if g else f"{p}:{s:02d}"


CAU_HOI = re.compile(r"\?|vì sao|tại sao|thế nào|là gì|bao nhiêu|\b(?:why|how|what)\b", re.I)


def mo_ta(ds):
    tieu_de = [v.get("tieu_de") or "" for v in ds]
    giay = [v["_giay"] for v in ds if v["_giay"]]
    cau_hoi = sum(bool(CAU_HOI.search(t)) for t in tieu_de) / len(ds)
    con_so = sum(any(c.isdigit() for c in t) for t in tieu_de) / len(ds)
    return (f"dài {dong_ho(int(median(giay))) if giay else '?'}, "
            f"tiêu đề {median(len(t) for t in tieu_de):.0f} ký tự, "
            f"{cau_hoi:.0%} dạng câu hỏi, {con_so:.0%} có con số")


def in_bang(nhom, so_dong, san=SAN_VIEW):
    for thi_truong, ds in nhom.items():
        ten = "Việt Nam" if thi_truong == "VN" else f"nước ngoài: {thi_truong}"
        print(f"\n## Top {ten} ({len(ds)} video)\n")
        print("| Điểm | Video | Kênh (đăng ký) | View | Tuổi | View/ngày | View/sub | Vượt kênh | Like | Dài | Lưu ý |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        for v in ds[:so_dong]:
            ten_video = (v.get("tieu_de") or "?").replace("|", "/").replace("[", "(").replace("]", ")")
            link = f"[{ten_video}]({v['url']})" if v.get("url") else ten_video
            tuoi = f"{'~' if v['_uoc'] else ''}{v['_tuoi']} ngày" if v["_tuoi"] else "?"
            view_sub, vuot = (f"{gon(v[c])}x" if v[c] else "?" for c in ("_view_sub", "_vuot_kenh"))
            like = f"{v['_like']:.2f}%".replace(".", ",") if v["_like"] else "?"
            print(f"| {'–' if v['_diem'] is None else v['_diem']} | {link} | {v.get('kenh') or '?'} ({gon(v['_sub'])}) | {gon(v['_view'])} | {tuoi} "
                  f"| {gon(v['_view_ngay'])} | {view_sub} | {vuot} | {like} | {dong_ho(v['_giay'])} | {v['_ghi']} |")
        if len(ds) > so_dong:
            print(f"\nCòn {len(ds) - so_dong} video điểm thấp hơn không in ra (dùng --top để xem thêm).")
        if all(v["_view"] < san for v in ds):
            print(f"\nChưa video nào đạt {gon(san)} view. Nới khoảng thời gian hoặc đổi từ khóa trước khi rút ra kết luận.")
        elif all(v["_diem"] is None for v in ds):
            print("\nQuá ít video nên không chấm điểm, bảng xếp theo view/ngày. Tìm thêm từ khóa nếu cần so sánh.")
        if len(ds) >= 10:
            print(f"\n- Trung vị của 1/3 video đầu bảng: {mo_ta(ds[:max(3, len(ds) // 3)])}")
            print(f"- Trung vị của cả nhóm: {mo_ta(ds)}")
    print(f"\nĐiểm = trung bình thứ hạng về view/ngày và view/sub trong từng thị trường, chỉ chấm video từ {gon(san)} view. "
          "Vượt kênh = view chia mức view thường ngày của kênh, là dấu hiệu chắc nhất cho thấy ý tưởng tự nó nổ.")


# ---------- Đọc, ghi CSV ----------

def doc_csv(duong_dan):
    with open(duong_dan, encoding="utf-8-sig", newline="") as f:
        dong_dau = f.readline()
        f.seek(0)
        ngan = max(",;\t|", key=dong_dau.count)
        ds = [{(k or "").strip(): (x or "").strip() if isinstance(x, str) else x for k, x in d.items()}
              for d in csv.DictReader(f, delimiter=ngan, skipinitialspace=True)]
    cot = set(ds[0]) if ds else set()
    if thieu := {"tieu_de", "view", "ngay_dang"} - cot:
        sys.exit(f"File thiếu cột bắt buộc: {', '.join(sorted(thieu))}. Các cột dùng được: {', '.join(COT)}")
    if lech := [i for i, d in enumerate(ds, 2) if "" in d or None in d.values()]:
        sys.exit(f"Dòng {', '.join(map(str, lech[:5]))} có số cột lệch với dòng tiêu đề. "
                 "Tiêu đề video có dấu phẩy thì phải đặt trong ngoặc kép.")
    if hong := [d["tieu_de"][:40] for d in ds if doc_so(d["view"]) is None]:
        print(f"Bỏ qua {len(hong)} dòng không đọc được số view: {'; '.join(hong[:5])}", file=sys.stderr)
    return ds


def ghi_csv(duong_dan, videos):
    with open(duong_dan, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, COT, extrasaction="ignore")
        w.writeheader()
        w.writerows(videos)


# ---------- YouTube Data API ----------

LOI = {"quotaExceeded": "Hết hạn mức trong ngày. Hạn mức được cấp lại lúc nửa đêm giờ Thái Bình Dương (14 hoặc 15 giờ Việt Nam).",
       "rateLimitExceeded": "Hết hạn mức hoặc gọi quá nhanh. Thử lại sau.",
       "accessNotConfigured": "Dự án Google Cloud chưa bật 'YouTube Data API v3'.",
       "SERVICE_DISABLED": "Dự án Google Cloud chưa bật 'YouTube Data API v3'.",
       "API_KEY_INVALID": "Khóa API không đúng. Kiểm tra lại biến môi trường YOUTUBE_API_KEY.",
       "keyInvalid": "Khóa API không đúng. Kiểm tra lại biến môi trường YOUTUBE_API_KEY."}


def chung_chi():
    ngu_canh = ssl.create_default_context()
    # Python cài từ python.org trên macOS thường thiếu chứng chỉ gốc, nên mượn bộ sẵn có của hệ điều hành.
    if not ngu_canh.cert_store_stats()["x509_ca"] and os.path.exists("/etc/ssl/cert.pem"):
        ngu_canh.load_verify_locations("/etc/ssl/cert.pem")
    return ngu_canh


def goi(tai_nguyen, **tham_so):
    url = f"{API}{tai_nguyen}?{urllib.parse.urlencode(tham_so)}"
    # Gửi khóa trong header để khóa không lọt vào URL, nhật ký hay thông báo lỗi.
    yeu_cau = urllib.request.Request(url, headers={"X-Goog-Api-Key": os.environ["YOUTUBE_API_KEY"]})
    try:
        with urllib.request.urlopen(yeu_cau, timeout=30, context=chung_chi()) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        noi_dung = e.read().decode("utf-8", "replace")
        giai_thich = next((cau for ma, cau in LOI.items() if ma in noi_dung), None)
        if e.code == 404 and tai_nguyen == "playlistItems":
            return {"items": []}  # kênh không công khai danh sách tải lên
        sys.exit(f"YouTube API báo lỗi {e.code}. {giai_thich or noi_dung[:300]}")
    except urllib.error.URLError as e:
        sys.exit(f"Không kết nối được YouTube API: {e.reason}. Chuyển sang cách xem bằng trình duyệt.")


def theo_lo(tai_nguyen, part, ids):
    ids = list(dict.fromkeys(ids))
    for i in range(0, len(ids), 50):
        yield from goi(tai_nguyen, part=part, id=",".join(ids[i:i + 50]), maxResults=50).get("items", [])


def view_thuong_cua_kenh(danh_sach_tai_len, bo_qua, la_shorts):
    """Trung vị view của các video cùng loại (dài hoặc Shorts) gần đây trên kênh."""
    muc = goi("playlistItems", part="contentDetails", playlistId=danh_sach_tai_len, maxResults=50).get("items", [])
    ids = [m["contentDetails"]["videoId"] for m in muc]
    view = [int(x["statistics"].get("viewCount", 0)) for x in theo_lo("videos", "statistics,contentDetails", ids)
            if x["id"] != bo_qua and (doc_giay(x["contentDetails"].get("duration")) <= SHORTS_TOI_DA) == la_shorts]
    return median(view) if len(view) >= 3 else None


def tim(ts, hom_nay):
    if not os.environ.get("YOUTUBE_API_KEY"):
        sys.exit("Chưa có YOUTUBE_API_KEY nên không dùng được lệnh 'tim'. Hãy xem YouTube bằng trình duyệt, "
                 "ghi vào CSV rồi chạy lệnh 'tinh'. Cách lấy khóa miễn phí nằm trong references/lay-du-lieu.md.")
    tu_ngay = (datetime.now(timezone.utc) - timedelta(days=ts.ngay)).strftime("%Y-%m-%dT%H:%M:%SZ")
    do_dai = {"dai": ["medium", "long"], "shorts": ["short"], "tatca": ["any"]}[ts.loai]
    thi_truong_cua, luot = {}, 0
    for tu_khoa in ts.tu_khoa:
        vung, dau, q = tu_khoa.partition("=")
        if not dau or not re.fullmatch(r"[A-Za-z]{2}", vung):
            vung, q = "VN", tu_khoa
        vung = vung.upper()
        for d in do_dai:
            tham_so = dict(part="snippet", type="video", order="viewCount", q=q, publishedAfter=tu_ngay,
                           regionCode=vung, maxResults=50, videoDuration=d)
            if vung in NGON_NGU:
                tham_so["relevanceLanguage"] = NGON_NGU[vung]
            luot += 1
            for m in goi("search", **tham_so).get("items", []):
                thi_truong_cua.setdefault(m["id"]["videoId"], vung)

    chi_tiet = [x for x in theo_lo("videos", "snippet,contentDetails,statistics", thi_truong_cua)
                if x["snippet"].get("liveBroadcastContent", "none") == "none"]
    kenh = {k["id"]: k for k in theo_lo("channels", "statistics,contentDetails",
                                        [x["snippet"]["channelId"] for x in chi_tiet])}
    videos = []
    for x in chi_tiet:
        giay = doc_giay(x["contentDetails"].get("duration")) or 0
        if (ts.loai == "shorts" and giay > SHORTS_TOI_DA) or (ts.loai == "dai" and giay <= SHORTS_TOI_DA):
            continue
        tk, k = x["statistics"], kenh.get(x["snippet"]["channelId"], {})
        videos.append({
            "thi_truong": thi_truong_cua[x["id"]], "tieu_de": x["snippet"]["title"],
            "kenh": x["snippet"]["channelTitle"], "view": tk.get("viewCount", ""),
            "sub": "" if k.get("statistics", {}).get("hiddenSubscriberCount") else k.get("statistics", {}).get("subscriberCount", ""),
            "view_thuong_kenh": "", "ngay_dang": x["snippet"]["publishedAt"][:10], "thoi_luong": dong_ho(giay),
            "like": tk.get("likeCount", ""), "binh_luan": tk.get("commentCount", ""),
            "url": f"https://www.youtube.com/watch?v={x['id']}", "_id": x["id"], "_shorts": giay <= SHORTS_TOI_DA,
            "_tai_len": k.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")})

    # Chỉ tra mức view thường ngày cho các video đứng đầu, đủ để phân biệt "ý tưởng nổ" với "kênh vốn đông".
    for ds in cham_diem(videos, hom_nay, ts.san_view).values():
        for v in ds[:ts.so_kenh]:
            if v["_tai_len"]:
                v["view_thuong_kenh"] = view_thuong_cua_kenh(v["_tai_len"], v["_id"], v["_shorts"]) or ""
    print(f"Đã dùng {luot} trong 100 lượt tìm miễn phí mỗi ngày.", file=sys.stderr)
    return videos


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    lenh = p.add_subparsers(dest="lenh", required=True)
    a = lenh.add_parser("tinh", help="chấm điểm file CSV ghi tay")
    a.add_argument("file")
    b = lenh.add_parser("tim", help="tìm qua YouTube Data API")
    b.add_argument("tu_khoa", nargs="+", help='dạng "VN=từ khóa" hoặc "US=keyword"; không ghi mã nước thì hiểu là VN')
    b.add_argument("--ngay", type=int, default=30, help="chỉ lấy video đăng trong N ngày gần đây (mặc định 30)")
    b.add_argument("--loai", choices=["dai", "shorts", "tatca"], default="dai")
    b.add_argument("--so-kenh", type=int, default=12, help="số video đầu bảng mỗi thị trường cần tra mức view thường ngày của kênh")
    b.add_argument("--ra", help="lưu dữ liệu ra file CSV")
    for x in (a, b):
        x.add_argument("--top", type=int, default=15, help="số dòng in ra cho mỗi thị trường")
        x.add_argument("--san-view", type=int, default=SAN_VIEW, help=f"không chấm điểm video dưới mức view này (mặc định {SAN_VIEW})")
    ts = p.parse_args()

    hom_nay = date.today()
    videos = doc_csv(ts.file) if ts.lenh == "tinh" else tim(ts, hom_nay)
    nhom = cham_diem(videos, hom_nay, ts.san_view)
    if not nhom:
        sys.exit("Không có video nào để chấm. Thử từ khóa rộng hơn hoặc khoảng thời gian dài hơn.")
    if ts.lenh == "tim" and ts.ra:
        ghi_csv(ts.ra, videos)
    in_bang(nhom, ts.top, ts.san_view)


if __name__ == "__main__":
    main()
