#!/usr/bin/env python3
"""Tìm video đang nhiều view trên YouTube và xem trend còn kịp làm không, Việt Nam lẫn nước ngoài.

  tim    Liệt kê video theo từ khóa, nước và ngày đăng, qua YouTube Data API v3 (cần khóa API)
  trend  Đọc CSV ghi lại từ trang YouTube, cho biết trend đang lên, bền hay đang nguội, nên đăng trước ngày nào
  tinh   Đọc CSV đó rồi chấm điểm từng video để chọn video mẫu
  khoa   Lưu khóa API vào máy. Người dùng tự chạy trong Terminal, đừng dán khóa vào khung chat

Ví dụ:
  python3 top_video.py tim "VN=cách làm" "Hàn Quốc=만드는 법"
  python3 top_video.py tim "VN=muối dưa cải" "KR=김치 담그는 법" --ngay 31
  python3 top_video.py tim "VN=mâm cỗ tết" --tu 2026-01-10 --den 2026-02-25
  python3 top_video.py trend video.csv
  python3 top_video.py tinh video.csv kenh.csv

Quy định của YouTube API cấm tạo chỉ số mới từ số liệu lấy qua API và cấm giữ số liệu đó quá 30 ngày. Vì vậy tim chỉ in
nguyên số YouTube trả về, không chấm điểm, không lưu ra file. Đừng đưa kết quả của tim vào trend hay tinh.

Chỉ dùng thư viện chuẩn, Python 3.8 trở lên.
"""
import argparse
import csv
import getpass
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
TEP_KHOA = os.path.expanduser("~/.youtube_api_key")
COT = ["tu_khoa", "thi_truong", "y_tuong", "tieu_de", "kenh", "nuoc_kenh", "view", "sub", "view_thuong_kenh",
       "ngay_dang", "thoi_luong", "like", "binh_luan", "url"]
SHORTS_TOI_DA = 180  # giây

# Từ ngày này YouTube đếm view ngay khi video bắt đầu phát, kể cả tự phát, cho mọi định dạng.
# View của video đăng trước và sau mốc này không so ngang được.
DOI_CACH_DEM = date(2026, 8, 27)

SAN_VIEW = 10_000  # kênh 60 đăng ký được 1.700 view có view/sub rất đẹp, nhưng chưa chứng minh được gì
IT_NHAT = 5        # ít hơn chừng này video thì thứ hạng không nói lên điều gì
DONG_KENH = 8      # từ chừng này kênh cùng nổ trong 3 ngày thì phải xem có đúng là cùng một chuyện không
MOI, TUAN, CU = 3, 7, 31  # so 3 ngày qua với 4 đến 31 ngày trước. Trend nổ từ tuần trước thì lúc người dùng quay xong đã nguội
HAN_DAI, HAN_SHORTS = 3, 2  # số ngày để kịp đăng khi trend đang lên

# Mã nước: các tên gọi (tên đầu để in ra, tên sau là cách trang kênh YouTube ghi), và tiếng ưu tiên khi tìm qua API.
NUOC = {"VN": ("Việt Nam|Vietnam", "vi"), "US": ("Mỹ|Hoa Kỳ|United States", "en"), "GB": ("Anh|Vương quốc Anh|United Kingdom", "en"),
        "AU": ("Úc|Australia", "en"), "CA": ("Canada", "en"), "SG": ("Singapore", "en"), "PH": ("Philippines", "en"),
        "KR": ("Hàn Quốc|Hàn|South Korea", "ko"), "JP": ("Nhật Bản|Nhật|Japan", "ja"), "TW": ("Đài Loan|Taiwan", "zh-Hant"),
        "HK": ("Hồng Kông|Hong Kong", "zh-Hant"), "TH": ("Thái Lan|Thái|Thailand", "th"), "ID": ("Indonesia", "id"), "MY": ("Malaysia", "ms"),
        "KH": ("Campuchia|Cambodia", "km"), "LA": ("Lào|Laos", "lo"), "IN": ("Ấn Độ|India", "hi"), "PK": ("Pakistan", "ur"),
        "BD": ("Bangladesh", "bn"), "BR": ("Brazil", "pt"), "MX": ("Mexico", "es"), "ES": ("Tây Ban Nha|Spain", "es"),
        "FR": ("Pháp|France", "fr"), "DE": ("Đức|Germany", "de"), "IT": ("Ý|Italy", "it"), "RU": ("Nga|Russia", "ru"),
        "TR": ("Thổ Nhĩ Kỳ|Türkiye|Turkey", "tr"), "SA": ("Ả Rập Xê-út|Saudi Arabia", "ar"), "EG": ("Ai Cập|Egypt", "ar")}
MA_NUOC = {ten.casefold(): ma for ma, (cac_ten, _) in NUOC.items() for ten in cac_ten.split("|")}


def ma_nuoc(s):
    """'Hàn Quốc', 'South Korea', 'kr' -> 'KR'. Nước chưa có trong bảng thì giữ nguyên chữ."""
    s = str(s or "").strip()
    return MA_NUOC.get(s.casefold(), s.upper() if len(s) == 2 else s)


def ten_nuoc(ma):
    return NUOC[ma][0].split("|")[0] if ma in NUOC else ma or "chưa rõ nước"


# ---------- Đọc số liệu chép từ giao diện YouTube (tiếng Việt hoặc tiếng Anh) ----------

HE_SO = {"k": 1e3, "n": 1e3, "nghìn": 1e3, "ngàn": 1e3, "thousand": 1e3,
         "m": 1e6, "tr": 1e6, "triệu": 1e6, "million": 1e6,
         "b": 1e9, "t": 1e9, "tỷ": 1e9, "tỉ": 1e9, "billion": 1e9}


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
            nhom.setdefault(v["thi_truong"], []).append(v)

    for thi_truong, ds in nhom.items():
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
            if v["nuoc_kenh"] not in ("", thi_truong):
                ghi.append(f"kênh khai ở {ten_nuoc(v['nuoc_kenh'])}")
            if v["_ngay"] and v["_ngay"] < DOI_CACH_DEM:
                ghi.append("đăng trước khi đổi cách đếm view")
            if v["_sub"] is None:
                ghi.append("thiếu số đăng ký")
            v["_ghi"] = "; ".join(ghi)
        ds.sort(key=lambda v: (v["_view"] >= san, v["_diem"] or 0, v["_view_ngay"] or 0), reverse=True)
    return nhom


# ---------- Khu vực ----------

def gan_nuoc(v):
    """Thống nhất mã nước. Video tìm thấy bằng từ khóa của nhiều nước thì xếp vào đúng nước của kênh."""
    v["nuoc_kenh"] = ma_nuoc(v.get("nuoc_kenh"))
    cac_vung = [vung for vung, _ in v["_tu_khoa"]]
    v["thi_truong"] = v["nuoc_kenh"] if v["nuoc_kenh"] in cac_vung else ma_nuoc(v.get("thi_truong")) or "VN"


def chi_dung_nuoc(videos):
    """Bỏ video của kênh khai ở nước khác. Kênh chưa rõ nước thì giữ lại và nói ra, vì nhiều kênh không khai."""
    giu, bo = [], {}
    for v in videos:
        if v["nuoc_kenh"] in ("", v["thi_truong"]):
            if v["nuoc_kenh"]:
                v["_tu_khoa"] = {k: 1 for k in v["_tu_khoa"] if k[0] == v["nuoc_kenh"]}
            giu.append(v)
        else:
            bo[v["nuoc_kenh"]] = bo.get(v["nuoc_kenh"], 0) + 1
    chua_ro = sum(not v["nuoc_kenh"] for v in giu)
    print(f"Chỉ tính kênh đúng nước: bỏ {sum(bo.values())} video" + (f" ({dem_nuoc(bo)})" if bo else "") +
          f", giữ {len(giu)} video" + (f", trong đó {chua_ro} video chưa rõ nước của kênh" if chua_ro else "") + ".\n")
    return giu


def dem_nuoc(so):
    return ", ".join(f"{ten_nuoc(n)} {x}" for n, x in sorted(so.items(), key=lambda nx: (nx[0] == "", -nx[1])))


# ---------- Trend còn kịp làm không ----------

def xep_loai(moi, trong_tuan, xa, cu, dinh_moi=0, dinh_cu=0, bi_cat=False, gia=None):
    """Loại trend, từ số kênh có video nổ trong 3 ngày qua (moi), 4 đến 7 ngày trước (trong_tuan), 8 đến 31 ngày
    trước (xa), cả quãng 4 đến 31 ngày trước (cu), và view của video cao nhất 3 ngày qua so với quãng đó.

    So bằng tổng view chứ không bằng view/ngày: video mới chưa kịp gom đủ view, nên đã vượt video cũ thì chắc là đang lên.
    gia: số kênh có video nổ từ hơn hai tuần trước. Không có thì trend còn non, đông kênh vẫn là đang nóng.
    bi_cat: quãng cũ có quá nhiều video nên danh sách bị cắt bớt, số kênh hai bên không so được với nhau."""
    giu_nguyen = cu * MOI / (CU - MOI)  # trend giữ nguyên sức thì 3 ngày qua phải có chừng này kênh
    if moi >= 2 and dinh_moi >= 2 * dinh_cu or moi >= 3 and moi >= 2 * giu_nguyen and not bi_cat:
        return "Đang lên"
    if moi >= 2 and xa <= 1 or moi >= 3 and (xa if gia is None else gia) <= 1:  # mới nhú trong tuần, hoặc trong hai tuần mà vẫn đông kênh
        return "Đang lên" if moi >= trong_tuan / 2 else "Đang nguội"
    if cu >= 2:
        yeu = moi < giu_nguyen / 2 and dinh_moi <= dinh_cu  # ít kênh hẳn đi, và không ai vượt được mức cũ
        return "Đang nguội" if yeu or (moi <= giu_nguyen and dinh_moi < dinh_cu / 10) else "Bền"
    return "Chưa rõ" if moi or cu else "Chưa thấy nổ"


MANH = ["Đang lên", "Bền", "Đang nguội", "Chưa rõ", "Chưa thấy nổ"]


def nen_lam(loai, hom_nay, la_shorts):
    han = (hom_nay + timedelta(days=HAN_SHORTS if la_shorts else HAN_DAI)).strftime("%d/%m")
    return {"Đang lên": f"Làm ngay, đăng trước {han}",
            "Bền": "Không gấp, cần góc riêng",
            "Đang nguội": "Bỏ, hoặc chỉ mượn cách kể",
            "Chưa rõ": "Mới một kênh, tìm thêm cách gọi khác rồi xem lại",
            "Chưa thấy nổ": "Tìm lại không lọc, bằng vài cách gọi khác, rồi mới kết luận"}[loai]


def in_trend(videos, da_tim, hom_nay, la_shorts, san):
    """da_tim: {(mã nước, từ khóa): tên ý} của mọi từ khóa đã tìm, kể cả từ khóa không ra video nào."""
    if not da_tim:
        sys.exit("Không có cột tu_khoa nên không biết video nào thuộc ý nào. Thêm cột tu_khoa vào CSV rồi chạy lại.")
    cham_diem(videos, hom_nay, san)
    print(f"## Trend còn kịp làm không? (tính đến {hom_nay:%d/%m/%Y})\n")
    print(f"| Từ khóa | {MOI} ngày qua | {MOI + 1} đến {CU} ngày trước | Loại | Nên làm |\n|---|---|---|---|---|")
    mau, thieu_cu, thieu_kenh, dong_kenh, lech_nuoc, theo_y = [], False, False, [], [], {}
    ten_kenh = lambda v: v.get("kenh") or v.get("url") or id(v)
    dem_kenh = lambda nhom: len({ten_kenh(v) for v in nhom})
    for (vung, tu), y in da_tim.items():
        ds, o = [v for v in videos if (vung, tu) in v["_tu_khoa"]], []
        for dau, cuoi in ((0, MOI), (MOI, CU)):
            no = sorted((v for v in ds if v["_tuoi"] and dau < v["_tuoi"] <= cuoi and (v["_view"] or 0) >= san), key=lambda v: -v["_view"])
            kenh = dem_kenh(no)
            thieu_kenh |= any(not v.get("kenh") for v in no)
            o.append((kenh, f"{len(no)} video nổ của {kenh} kênh, cao nhất {gon(no[0]['_view'])} view sau {no[0]['_tuoi']} ngày" if no else "0 video nổ", no))
        thieu_cu |= bool(ds) and not any(v["_tuoi"] and v["_tuoi"] > MOI for v in ds)
        no_cu = o[1][2]
        loai = xep_loai(o[0][0], dem_kenh(v for v in no_cu if v["_tuoi"] <= TUAN), dem_kenh(v for v in no_cu if v["_tuoi"] > TUAN),
                        o[1][0], *(no[0]["_view"] if no else 0 for _, _, no in o), len(no_cu) >= 8,
                        dem_kenh(v for v in no_cu if v["_tuoi"] > 2 * TUAN))
        print(f"| {ten_nuoc(vung)}: {tu} | {o[0][1]} | {o[1][1]} | **{loai}** | {nen_lam(loai, hom_nay, la_shorts)} |")
        if o[0][0] >= DONG_KENH:
            dong_kenh.append(tu)
        nuoc = {ten_kenh(v): v["nuoc_kenh"] for v in o[0][2]}
        nuoc = {n: list(nuoc.values()).count(n) for n in nuoc.values()}
        if sum(x for n, x in nuoc.items() if n not in ("", vung)) > nuoc.get(vung, 0):
            lech_nuoc.append(f"{ten_nuoc(vung)}: {tu} ({dem_nuoc(nuoc)})")
        if y:  # một nước có nhiều cách gọi cùng một ý thì lấy cách gọi nổ mạnh nhất
            noi = theo_y.setdefault(y, {})
            noi[vung] = min(loai, noi.get(vung, loai), key=MANH.index)
        mau += [(tu, v) for v in (o[0][2][:3] or o[1][2][:2])]
    if any(len(noi) > 1 for noi in theo_y.values()):
        print("\nCùng một ý, so giữa các nước:")
    for y, noi in theo_y.items():
        if len(noi) > 1:
            cho = {loai: [ten_nuoc(n) for n in noi if noi[n] == loai] for loai in MANH if loai in noi.values()}
            print(f"- {y}: " + "; ".join(f"{loai.lower()} ở {', '.join(ds)}" for loai, ds in cho.items()) + "." +
                  (f" Có thể còn trống ở {', '.join(cho['Chưa thấy nổ'])}."
                   if "Chưa thấy nổ" in cho and {"Đang lên", "Bền"} & cho.keys() else ""))
    if mau:
        print("\nVideo nên mở xem:")
        for tu, v in mau:
            print(f"- {tu}: {lien_ket(v)}, {v.get('kenh') or 'chưa rõ kênh'}, {gon(v['_view'])} view sau {v['_tuoi']} ngày")
    if lech_nuoc:
        print(f"\nKênh nổ {MOI} ngày qua phần lớn khai ở nước khác: {'; '.join(lech_nuoc)}. "
              "Cần đúng nước thì chạy lại với --dung-nuoc, hoặc tìm bằng thứ tiếng chỉ nước đó dùng.")
    if thieu_kenh:
        print("\nCó video chưa rõ kênh (trang tìm kiếm Shorts không ghi tên kênh), mỗi video như vậy được tính là một kênh. "
              "Mở các video đứng đầu xem có phải của cùng một kênh không rồi mới kết luận.")
    if dong_kenh:
        print(f"\n{MOI} ngày qua có từ {DONG_KENH} kênh trở lên cùng nổ với: {', '.join(dong_kenh)}. Các tiêu đề nói cùng một chuyện thì đúng là trend lớn. "
              "Mỗi video một chuyện thì từ khóa còn rộng, kết luận trên chưa dùng được, hãy thử từ khóa sát ý định làm.")
    if thieu_cu:
        print(f"\nCó từ khóa chưa có video nào cũ hơn {MOI} ngày. Nếu chưa xem trang lọc theo tháng thì chưa kết luận được là đang lên.")
    print(f"\nNổ = từ {gon(san)} view. Trend gắn với một tin, một người hay một trận đấu là tin nóng: chỉ làm khi đăng được trong 1 đến 2 ngày. "
          "Đây là phán đoán từ số liệu lúc quét, không phải dự báo chắc chắn.")


# ---------- In kết quả ----------

def gon(n):
    if n is None:
        return "?"
    for nguong, chu in ((1e9, " tỷ"), (1e6, " tr"), (1e3, "k")):
        if n >= nguong:
            return f"{n / nguong:.1f}".rstrip("0").rstrip(".").replace(".", ",") + chu
    return f"{n:.0f}" if n >= 10 or n == int(n) else f"{n:.1f}".replace(".", ",")


def lien_ket(v):
    ten = (v.get("tieu_de") or "?").replace("|", "/").replace("[", "(").replace("]", ")")
    return f"[{ten}]({v['url']})" if v.get("url") else ten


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
        print(f"\n## Top {ten_nuoc(thi_truong)} ({len(ds)} video)\n")
        print("| Điểm | Video | Kênh (đăng ký) | View | Tuổi | View/ngày | View/sub | Vượt kênh | Like | Dài | Lưu ý |")
        print("|---|---|---|---|---|---|---|---|---|---|---|")
        for v in ds[:so_dong]:
            tuoi = f"{'~' if v['_uoc'] else ''}{v['_tuoi']} ngày" if v["_tuoi"] else "?"
            view_sub, vuot = (f"{gon(v[c])}x" if v[c] else "?" for c in ("_view_sub", "_vuot_kenh"))
            like = f"{v['_like']:.2f}%".replace(".", ",") if v["_like"] else "?"
            print(f"| {'–' if v['_diem'] is None else v['_diem']} | {lien_ket(v)} | {v.get('kenh') or '?'} ({gon(v['_sub'])}) | {gon(v['_view'])} | {tuoi} "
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

def doc_csv(cac_file):
    """Đọc các file CSV rồi gộp lại: bảng video, bảng kênh (không có tieu_de), và từ khóa đã tìm mà không ra gì.
    Trả về danh sách video và {(mã nước, từ khóa): tên ý}."""
    dong = []
    for f in cac_file:
        try:
            dong += doc_file(f)
        except OSError as e:
            sys.exit(f"Không mở được {f}: {e.strerror}")
    return gop(dong)


def doc_file(duong_dan):
    """Đọc một file. Trong file có thể dán nối tiếp nhiều kết quả của doc_trang.js, mỗi kết quả tự có dòng tên cột."""
    with open(duong_dan, encoding="utf-8-sig", newline="") as f:
        dong = [d for d in f if d.strip() and not d.startswith("#")]
    ds, cot, lech = [], None, []
    ngan = max(",;\t|", key=dong[0].count) if dong else ","
    for o in csv.reader(dong, delimiter=ngan, skipinitialspace=True):
        o = [x.strip() for x in o]
        if set(o) <= set(COT) or cot is None:
            cot = o
            if not ({"view", "ngay_dang"} <= set(cot) if "tieu_de" in cot else {"kenh", "tu_khoa"} & set(cot)):
                sys.exit(f"{duong_dan}: file video phải có cột tieu_de, view, ngay_dang; file kênh phải có cột kenh. "
                         f"Các cột dùng được: {', '.join(COT)}")
            continue
        if len(o) != len(cot):
            lech.append(", ".join(o)[:60])
        ds.append(dict(zip(cot, o)))
    if lech:
        sys.exit(f"{duong_dan}: {len(lech)} dòng có số cột lệch với dòng tên cột, ví dụ: {lech[0]}\n"
                 "Tiêu đề video có dấu phẩy thì phải đặt trong ngoặc kép.")
    return ds


def ma_video(link):
    """Mã 11 ký tự của video, từ link đầy đủ hoặc mã trần."""
    m = re.search(r"(?:^|[/=])([\w-]{11})(?=$|[?&#/])", link or "")
    return m[1] if m else None


def gop(dong):
    """Gộp các dòng nói về cùng một video, rồi điền số đăng ký, view thường ngày và nước theo tên kênh."""
    videos, theo_ma, kenh, da_tim = [], {}, {}, {}
    for d in dong:
        khoa = (ma_nuoc(d.get("thi_truong")) or "VN", d["tu_khoa"]) if d.get("tu_khoa") else None
        if khoa:
            da_tim[khoa] = da_tim.get(khoa) or d.get("y_tuong") or ""
        if not d.get("tieu_de"):
            if d.get("kenh"):
                kenh.setdefault(d["kenh"].casefold(), {}).update({c: x for c, x in d.items() if x})
            continue
        ma = ma_video(d.get("url"))
        if ma and len(d["url"]) == 11:
            d["url"] = f"https://youtu.be/{ma}"
        d["_tu_khoa"] = {khoa: 1} if khoa else {}
        cu = theo_ma.setdefault(ma or id(d), d)
        if cu is d:
            videos.append(d)
            continue
        cu["_tu_khoa"].update(d["_tu_khoa"])
        # Dòng có like là đọc từ chính trang video, tiêu đề ở đó là bản gốc chứ không phải bản YouTube tự dịch.
        goc = bool(d.get("like")) and not cu.get("like")
        for c in COT:
            if d.get(c) and (not cu.get(c) or goc and c in ("tieu_de", "kenh", "view", "ngay_dang")):
                cu[c] = d[c]
    for v in videos:
        k = kenh.get((v.get("kenh") or "").casefold(), {})
        for c in ("sub", "view_thuong_kenh", "nuoc_kenh"):
            v[c] = v.get(c) or k.get(c, "")
        gan_nuoc(v)
    if hong := [v["tieu_de"][:40] for v in videos if doc_so(v.get("view")) is None]:
        print(f"Bỏ qua {len(hong)} dòng không đọc được số view: {'; '.join(hong[:5])}", file=sys.stderr)
    return videos, da_tim


# ---------- YouTube Data API ----------

LOI = {"quotaExceeded": "Hết hạn mức trong ngày. Hạn mức được cấp lại lúc nửa đêm giờ Thái Bình Dương (14 hoặc 15 giờ Việt Nam).",
       "rateLimitExceeded": "Hết hạn mức hoặc gọi quá nhanh. Thử lại sau.",
       "accessNotConfigured": "Dự án Google Cloud chưa bật 'YouTube Data API v3'.",
       "SERVICE_DISABLED": "Dự án Google Cloud chưa bật 'YouTube Data API v3'.",
       "API_KEY_INVALID": "Khóa API không đúng. Chạy lại lệnh 'khoa' để lưu khóa khác.",
       "keyInvalid": "Khóa API không đúng. Chạy lại lệnh 'khoa' để lưu khóa khác."}


def chung_chi():
    ngu_canh = ssl.create_default_context()
    # Python cài từ python.org trên macOS thường thiếu chứng chỉ gốc, nên mượn bộ sẵn có của hệ điều hành.
    if not ngu_canh.cert_store_stats()["x509_ca"] and os.path.exists("/etc/ssl/cert.pem"):
        ngu_canh.load_verify_locations("/etc/ssl/cert.pem")
    return ngu_canh


def khoa_api():
    if khoa := os.environ.get("YOUTUBE_API_KEY"):
        return khoa
    try:
        with open(TEP_KHOA, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def luu_khoa():
    if not sys.stdin.isatty():
        sys.exit("Lệnh này để người dùng tự chạy trong Terminal, để khóa không đi qua khung chat.")
    khoa = getpass.getpass("Dán khóa API rồi bấm Enter (chữ dán vào không hiện ra): ").strip()
    os.environ["YOUTUBE_API_KEY"] = khoa
    goi("i18nLanguages", part="snippet")  # gọi thử, khóa sai thì dừng ở đây và báo lý do
    with open(os.open(TEP_KHOA, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        f.write(khoa)
    os.chmod(TEP_KHOA, 0o600)
    print(f"Khóa chạy được. Đã lưu vào {TEP_KHOA}, chỉ tài khoản máy này đọc được. Muốn gỡ thì xóa file đó.")


def goi(tai_nguyen, **tham_so):
    url = f"{API}{tai_nguyen}?{urllib.parse.urlencode(tham_so)}"
    # Gửi khóa trong header để khóa không lọt vào URL, nhật ký hay thông báo lỗi.
    yeu_cau = urllib.request.Request(url, headers={"X-Goog-Api-Key": khoa_api()})
    try:
        with urllib.request.urlopen(yeu_cau, timeout=30, context=chung_chi()) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        noi_dung = e.read().decode("utf-8", "replace")
        giai_thich = next((cau for ma, cau in LOI.items() if ma in noi_dung), None)
        sys.exit(f"YouTube API báo lỗi {e.code}. {giai_thich or noi_dung[:300]}")
    except urllib.error.URLError as e:
        sys.exit(f"Không kết nối được YouTube API: {e.reason}. Lấy số liệu bằng cách khác, xem references/lay-du-lieu.md.")


def theo_lo(tai_nguyen, part, ids):
    ids = list(dict.fromkeys(ids))
    for i in range(0, len(ids), 50):
        yield from goi(tai_nguyen, part=part, id=",".join(ids[i:i + 50]), maxResults=50).get("items", [])


def doc_tu_khoa(cac_tu):
    """["VN=muối dưa", "Hàn Quốc=김치"] -> [("VN", "muối dưa"), ("KR", "김치")]. Không ghi nước thì hiểu là VN."""
    kq = []
    for x in cac_tu:
        vung, _, q = x.partition("=")
        co_nuoc = q.strip() and re.fullmatch(r"[A-Z]{2}", ma_nuoc(vung))
        kq.append((ma_nuoc(vung), q.strip()) if co_nuoc else ("VN", x.strip()))
    return list(dict.fromkeys(kq))


def so_goc(n):
    return "ẩn" if n is None else f"{int(n):,}".replace(",", ".")


def tim(cac_tu, loai, cac_khoang, san, so_dong, dung_nuoc):
    """Tìm từng từ khóa trong từng khoảng ngày (tên, từ, đến) rồi in nguyên số YouTube trả về, view cao ở trên."""
    if not khoa_api():
        sys.exit("Chưa có khóa API. Cách lấy khóa miễn phí và các cách khác nằm trong references/lay-du-lieu.md.")
    thay, luot = {}, 0
    for vung, q in cac_tu:
        for ten, tu, den in cac_khoang:
            for do_dai in {"dai": ["medium", "long"], "shorts": ["short"], "tatca": ["any"]}[loai]:
                tham_so = dict(part="snippet", type="video", order="viewCount", q=q, regionCode=vung, maxResults=50,
                               videoDuration=do_dai, publishedAfter=tu.strftime("%Y-%m-%dT%H:%M:%SZ"))
                if den:
                    tham_so["publishedBefore"] = den.strftime("%Y-%m-%dT%H:%M:%SZ")
                if vung in NUOC:
                    tham_so["relevanceLanguage"] = NUOC[vung][1]
                luot += 1
                for m in goi("search", **tham_so).get("items", []):
                    thay.setdefault(m["id"]["videoId"], set()).add((vung, q, ten))

    videos = [x for x in theo_lo("videos", "snippet,contentDetails,statistics", thay)
              if x["snippet"].get("liveBroadcastContent", "none") == "none"]
    kenh = {k["id"]: k for k in theo_lo("channels", "snippet,statistics", [x["snippet"]["channelId"] for x in videos])}
    bang, bo = {}, 0
    for x in sorted(videos, key=lambda x: -int(x["statistics"].get("viewCount", 0))):
        giay, view = doc_giay(x["contentDetails"].get("duration")) or 0, int(x["statistics"].get("viewCount", 0))
        if (loai == "shorts" and giay > SHORTS_TOI_DA) or (loai == "dai" and giay <= SHORTS_TOI_DA):
            continue
        k = kenh.get(x["snippet"]["channelId"], {})
        tk = k.get("statistics", {})
        nuoc, ngay = k.get("snippet", {}).get("country", ""), date.fromisoformat(x["snippet"]["publishedAt"][:10])
        dong = (f"| {so_goc(view)} | {ngay:%d/%m/%Y} | {lien_ket({'tieu_de': x['snippet']['title'], 'url': 'https://youtu.be/' + x['id']})} "
                f"| {x['snippet']['channelTitle'].replace('|', '/')} ({so_goc(None if tk.get('hiddenSubscriberCount') else tk.get('subscriberCount'))}) "
                f"| {ten_nuoc(nuoc) if nuoc else 'không khai'} | {so_goc(x['statistics'].get('likeCount'))} | {dong_ho(giay)} |")
        for noi in thay[x["id"]]:
            if dung_nuoc and nuoc not in ("", noi[0]):
                bo += 1
            else:
                bang.setdefault(noi, []).append((view, dong))

    for vung, q in cac_tu:
        print(f"## {ten_nuoc(vung)}: {q}\n")
        for ten, *_ in cac_khoang:
            ds = bang.get((vung, q, ten), [])
            no = [d for view, d in ds if view >= san]
            print(f"**{ten}**" + (":" if no else f": chưa thấy video nào từ {so_goc(san)} view" + (", nhiều view nhất là:" if ds else ".")) + "\n")
            if ds:
                print("| View | Ngày đăng | Video | Kênh (đăng ký) | Nước kênh khai | Like | Dài |\n|---|---|---|---|---|---|---|")
                print("\n".join(no[:so_dong] or [d for _, d in ds[:3]]) + "\n")
            if len(no) > so_dong:
                print(f"Còn {len(no) - so_dong} video nữa, dùng --top để xem thêm.\n")
    if bo:
        print(f"Đã bỏ {bo} video của kênh khai ở nước khác.")
    print(f"Nguồn: YouTube Data API, lấy ngày {date.today():%d/%m/%Y}. Chỉ giữ các con số này tối đa 30 ngày.")
    print(f"Đã dùng {luot} trong 100 lượt tìm miễn phí mỗi ngày.", file=sys.stderr)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    lenh = p.add_subparsers(dest="lenh", required=True)
    b = lenh.add_parser("tim", help="liệt kê video qua YouTube Data API")
    b.add_argument("tu_khoa", nargs="+", help='dạng "VN=từ khóa", "US=keyword" hay "Hàn Quốc=..."; không ghi nước thì hiểu là VN')
    b.add_argument("--ngay", type=int, default=MOI, help=f"lấy video đăng trong N ngày gần đây (mặc định {MOI}). Từ {MOI + 1} ngày trở lên thì "
                   f"tách riêng {MOI} ngày qua với quãng trước đó để thấy trend còn nóng không")
    b.add_argument("--tu", type=date.fromisoformat, help="lấy video đăng từ ngày này, dạng 2026-01-10 (thay cho --ngay)")
    b.add_argument("--den", type=date.fromisoformat, help="đến hết ngày này, dùng cùng --tu")
    b.add_argument("--loai", choices=["dai", "shorts", "tatca"], default="dai")
    t = lenh.add_parser("trend", help="trend đang lên, bền hay đang nguội")
    t.add_argument("file", nargs="+", help="các file CSV có cột tu_khoa")
    t.add_argument("--loai", choices=["dai", "shorts"], default="dai")
    a = lenh.add_parser("tinh", help="chấm điểm từng video")
    a.add_argument("file", nargs="+", help="các file CSV")
    for x in (a, b):
        x.add_argument("--top", type=int, default=15, help="số dòng tối đa của mỗi bảng")
    for x in (a, b, t):
        x.add_argument("--san-view", type=int, default=SAN_VIEW, help=f"video dưới mức view này coi như chưa nổ (mặc định {SAN_VIEW})")
        x.add_argument("--dung-nuoc", action="store_true", help="bỏ video của kênh khai ở nước khác với nước của từ khóa")
    lenh.add_parser("khoa", help="lưu khóa API vào máy, người dùng tự chạy trong Terminal")
    ts = p.parse_args()

    hom_nay, bay_gio = date.today(), datetime.now(timezone.utc)
    if ts.lenh == "khoa":
        return luu_khoa()
    if ts.lenh == "tim":
        giua = bay_gio - timedelta(days=MOI)
        if ts.tu:
            khoang = [(f"Từ {ts.tu:%d/%m/%Y}" + (f" đến {ts.den:%d/%m/%Y}" if ts.den else ""), ts.tu, ts.den and ts.den + timedelta(days=1))]
        elif ts.ngay > MOI:
            khoang = [(f"{MOI} ngày qua", giua, None), (f"{MOI + 1} đến {ts.ngay} ngày trước", bay_gio - timedelta(days=ts.ngay), giua)]
        else:
            khoang = [(f"{ts.ngay} ngày qua", bay_gio - timedelta(days=ts.ngay), None)]
        return tim(doc_tu_khoa(ts.tu_khoa), ts.loai, khoang, ts.san_view, ts.top, ts.dung_nuoc)

    if la_tu_khoa := [x for x in ts.file if "=" in x and not os.path.exists(x)]:
        sys.exit(f"Lệnh {ts.lenh} chỉ đọc file CSV. Muốn tìm theo từ khóa thì dùng: tim \"{la_tu_khoa[0]}\" --ngay {CU}")
    videos, da_tim = doc_csv(ts.file)
    if ts.dung_nuoc:
        videos = chi_dung_nuoc(videos)
    if ts.lenh == "trend":
        return in_trend(videos, da_tim, hom_nay, ts.loai == "shorts", ts.san_view)
    nhom = cham_diem(videos, hom_nay, ts.san_view)
    if not nhom:
        sys.exit("Không có video nào để chấm. Thử từ khóa rộng hơn hoặc khoảng thời gian dài hơn.")
    in_bang(nhom, ts.top, ts.san_view)


if __name__ == "__main__":
    main()
