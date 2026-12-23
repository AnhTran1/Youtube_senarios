#!/usr/bin/env python3
"""Tính số liệu kênh YouTube của chính chủ kênh. Chỉ dùng thư viện có sẵn, Python 3.9 trở lên.

  do_kenh.py mau  [file.csv]                 in hoặc ghi bảng trống để điền tay
  do_kenh.py nhap <file Studio> -o <bảng>    đổi file xuất từ Studio (.csv, .zip) sang bảng chuẩn
  do_kenh.py kenh <bảng.csv>                 đo cả kênh
  do_kenh.py video <bảng.csv> --chon <mã hoặc vài chữ trong tiêu đề>   đo một video
  do_kenh.py giu  <đường giữ chân.csv> --dai 7:32 [--moc timeline.json]   tìm chỗ người xem bỏ đi
  do_kenh.py so   <bảng cũ.csv> <bảng mới.csv>       số tăng thêm giữa hai lần đo
  do_kenh.py ctr  <hiển thị A> <CTR A> <hiển thị B> <CTR B>   hai CTR khác nhau thật không

Thêm --json vào kenh, video, giu, so để lấy số thô.
"""
import argparse, csv, io, json, math, os, re, statistics, sys, unicodedata, zipfile
from datetime import date, datetime

COT = ["video_id", "tieu_de", "loai", "ngay_dang", "do_dai", "hien_thi", "ctr", "view", "view_that",
       "gio_xem", "xem_tb", "ty_le_xem", "giu_30s", "o_lai", "dang_ky", "like", "binh_luan", "ngay_lay"]

# Mốc YouTube công bố: một nửa số kênh và video có CTR trong khoảng 2% đến 10%
# (support.google.com/youtube/answer/7628154). Các mốc khác so với chính kênh, không lấy từ ngoài.
CTR_THAP, CTR_CAO = 0.02, 0.10
VIEW_TOI_THIEU = 100      # YouTube cũng đòi 100 view mới đánh dấu các khoảnh khắc giữ chân
NGAN = 180                 # giây; từ đây trở xuống đọc đường giữ chân kiểu Shorts
VIDEO_TOI_THIEU = 5       # dưới số này thì trung vị của kênh chưa có nghĩa
Z = 1.96                  # khoảng tin cậy 95%


# ---------- đọc số ----------

def bo_dau(s):
    s = unicodedata.normalize("NFD", (s or "").replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower().strip()


def doc_so(s):
    """'1,234' '1.234' '1,7%' '12.5' '3,4 N' '1.2K' -> số. Ô trống hoặc '-' -> None."""
    if s is None or isinstance(s, (int, float)):
        return s
    t = str(s).strip().replace("\u00a0", " ").replace("−", "-")
    if t in ("", "-", "–", "—", "n/a", "N/A"):
        return None
    m = re.match(r"^([+-]?[\d.,\s]*\d)\s*(%|k|n|m|tr|b|t)?$", t.lower())
    if not m:
        raise ValueError(f"không đọc được số: {s!r}")
    so, duoi = m.group(1).replace(" ", ""), m.group(2)
    if "," in so and "." in so:                       # dấu đứng sau cùng là dấu thập phân
        so = so.replace(",", "") if so.rfind(".") > so.rfind(",") else so.replace(".", "").replace(",", ".")
    elif "," in so or "." in so:
        d = "," if "," in so else "."
        phan = so.lstrip("+-").split(d)
        nghin = all(len(p) == 3 for p in phan[1:]) and 1 <= len(phan[0]) <= 3 and phan[0] != "0"
        if len(phan) > 2 or (nghin and duoi is None):  # 1.234 là một nghìn hai, 1.7 là một phẩy bảy
            so = so.replace(d, "")
        else:
            so = so.replace(d, ".")
    he_so = {"k": 1e3, "n": 1e3, "m": 1e6, "tr": 1e6, "b": 1e9, "t": 1e9}.get(duoi, 1)
    return float(so) * he_so


def doc_thap_phan(s):
    """Cho cột chắc chắn là số lẻ (CTR, %, giờ xem): '1.234' là 1,234 chứ không phải 1234."""
    if s is None or isinstance(s, (int, float)):
        return s
    t = str(s).strip().rstrip("%").strip()
    if t in ("", "-", "–", "—"):
        return None
    if "," in t and "." in t:
        return doc_so(t)
    return float(t.replace(",", "."))


def doc_giay(s):
    """'7:32' '0:07:32' '452' '7m32s' -> giây"""
    if s is None or isinstance(s, (int, float)):
        return s
    t = str(s).strip().lower()
    if t in ("", "-", "–", "—"):
        return None
    if ":" in t:
        g = 0.0
        for p in t.split(":"):
            g = g * 60 + float(p)
        return g
    m = re.match(r"^(?:(\d+)\s*h)?\s*(?:(\d+)\s*(?:m|min|phut|phút|p))?\s*(?:([\d.]+)\s*(?:s|giay|giây)?)?$", t)
    if m and any(m.groups()):
        return int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + float(m.group(3) or 0)
    raise ValueError(f"không đọc được thời lượng: {s!r}")


def doc_ngay(s):
    if not s or str(s).strip() in ("-", ""):
        return None
    t = str(s).strip()
    m = re.match(r"^(\d{1,2})\s*(?:thg|tháng)\s*(\d{1,2}),?\s*(\d{4})$", t.lower())
    if m:
        return date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    for dang in ("%Y-%m-%d", "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(t[:10] if dang == "%Y-%m-%d" else t, dang).date()
        except ValueError:
            pass
    raise ValueError(f"không đọc được ngày: {s!r} (dùng dạng 2026-12-23)")


def phut(g):
    if g is None:
        return "?"
    g = int(round(g))
    return f"{g//3600}:{g//60%60:02d}:{g%60:02d}" if g >= 3600 else f"{g//60}:{g%60:02d}"


def pt(x, le=1):
    return "?" if x is None else f"{x*100:.{le}f}%".replace(".", ",")


def gon(x, le=0):
    if x is None:
        return "?"
    s = f"{x:,.{le}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


# ---------- đổi file xuất từ Studio ----------

# Thứ tự quan trọng: "impressions click-through rate" phải xét trước "impressions".
KHOA = [
    ("ctr", ["click-through", "ty le nhap", "ty le bam"]),
    ("hien_thi", ["impressions", "luot hien thi", "so lan hien thi"]),
    ("ty_le_xem", ["average percentage viewed", "phan tram xem trung binh", "ty le xem trung binh", "phan tram da xem"]),
    ("xem_tb", ["average view duration", "thoi luong xem trung binh", "thoi gian xem trung binh"]),
    ("o_lai", ["stayed to watch", "o lai xem"]),
    ("gio_xem", ["watch time", "watch hours", "thoi gian xem"]),
    ("view_that", ["engaged views", "luot xem co tuong tac", "luot xem thuc su", "luot xem tich cuc"]),
    ("tieu_de", ["video title", "tieu de"]),
    ("ngay_dang", ["publish time", "publish date", "xuat ban", "ngay dang"]),
    ("do_dai", ["duration", "thoi luong"]),
    ("binh_luan", ["comments", "binh luan"]),
    ("like", ["likes", "luot thich"]),
    ("dang_ky", ["subscribers", "nguoi dang ky"]),
    ("view", ["views", "luot xem"]),
    ("video_id", ["content", "noi dung", "video"]),
]
BO = ["revenue", "doanh thu", "rpm", "cpm", "dislike", "khong thich", "likes (vs", "subscribers lost", "gained", "co-view rate",
      "co-viewed", "unique", "duy nhat", "per viewer", "moi nguoi xem", "hour views", "playlist", "end screen", "card", "premium"]


def nhan_cot(ten):
    t = bo_dau(ten)
    if t in COT:
        return t
    if any(b in t for b in BO):
        return None
    for cot, tu in KHOA:
        if any(x in t for x in tu):
            return cot
    return None


def mo_studio(duong):
    """Trả về các dòng của bảng số liệu. File zip của Studio có ba file, bảng nằm ở 'Table data.csv'."""
    if duong.lower().endswith(".zip"):
        with zipfile.ZipFile(duong) as z:
            ten = [n for n in z.namelist() if n.lower().endswith(".csv")]
            chon = [n for n in ten if "table" in n.lower() or "bang" in bo_dau(n)] or ten
            if not chon:
                sys.exit("File zip này không có csv nào bên trong.")
            chu = z.read(chon[0]).decode("utf-8-sig")
    else:
        chu = open(duong, encoding="utf-8-sig", newline="").read()
    return list(csv.reader(io.StringIO(chu)))


def nhap(a):
    dong = mo_studio(a.file)
    if not dong:
        sys.exit("File trống.")
    dau, cot, bo_qua = dong[0], {}, []
    for i, ten in enumerate(dau):
        c = nhan_cot(ten)
        if c and c not in cot.values():
            cot[i] = c
        else:
            bo_qua.append(ten)
    ra, tong = [], None
    for d in dong[1:]:
        if not any(x.strip() for x in d):
            continue
        r = {c: d[i].strip() if i < len(d) else "" for i, c in cot.items()}
        r["ngay_lay"] = a.ngay
        if bo_dau(r.get("video_id")) in ("total", "tong", "tong cong", "tong so"):
            tong = r
            continue
        if r.get("ngay_dang"):
            r["ngay_dang"] = str(doc_ngay(r["ngay_dang"]))
        if r.get("do_dai"):
            r["do_dai"] = phut(doc_giay(r["do_dai"]))
        ra.append(r)
    ghi_bang(a.o, ra)
    print(f"Đã ghi {len(ra)} video vào {a.o}")
    print("Cột nhận được:", ", ".join(cot.values()))
    thieu = [c for c in ("hien_thi", "ctr", "view", "view_that", "gio_xem", "xem_tb", "do_dai", "ngay_dang", "dang_ky") if c not in cot.values()]
    if thieu:
        print("Còn thiếu:", ", ".join(thieu), "(thêm cột ở Studio rồi xuất lại, hoặc điền tay)")
    if bo_qua:
        print("Cột không dùng:", ", ".join(bo_qua))
    if tong:
        print("Dòng tổng của Studio (gồm cả video đã xoá):", {k: v for k, v in tong.items() if v and k not in ("video_id", "ngay_lay")})


def ghi_bang(duong, dong):
    os.makedirs(os.path.dirname(os.path.abspath(duong)), exist_ok=True)
    with open(duong, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COT, extrasaction="ignore", restval="", lineterminator="\n")
        w.writeheader()
        w.writerows(dong)


def mau(a):
    if a.file:
        if os.path.exists(a.file):
            sys.exit(f"{a.file} đã có rồi, không ghi đè.")
        ghi_bang(a.file, [])
        print("Đã tạo", a.file)
    else:
        print(",".join(COT))


# ---------- phép tính ----------

def khoang(k, n):
    """Khoảng tin cậy Wilson 95% cho tỉ lệ k/n. Đúng cả khi số rất nhỏ."""
    if not n:
        return None
    p, m = k / n, 1 + Z * Z / n
    g = (p + Z * Z / (2 * n)) / m
    r = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / m
    return max(0.0, g - r), min(1.0, g + r)


def hai_ti_le(k1, n1, k2, n2):
    """Kiểm định hai tỉ lệ: trả về p-value hai phía."""
    p = (k1 + k2) / (n1 + n2)
    s = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if not s:
        return 1.0
    return math.erfc(abs(k1 / n1 - k2 / n2) / s / math.sqrt(2))


def doc_bang(duong):
    ra = []
    with open(duong, encoding="utf-8-sig", newline="") as f:
        doc = csv.DictReader(l for l in f if not l.startswith("#"))
        la = [c for c in (doc.fieldnames or []) if c not in COT]
        if la or not doc.fieldnames:
            sys.exit(f"Cột lạ trong {duong}: {', '.join(la)}. File xuất thẳng từ Studio thì chạy lệnh nhap trước.")
        for i, d in enumerate(doc, 2):
            try:
                ra.append(tinh(d))
            except ValueError as e:
                sys.exit(f"{duong}, dòng {i}: {e}")
    if not ra:
        sys.exit("Bảng chưa có video nào.")
    return ra


def tinh(d):
    v = {c: (d.get(c) or "").strip() for c in ("video_id", "tieu_de", "loai")}
    for c in ("hien_thi", "view", "view_that", "dang_ky", "like", "binh_luan"):
        v[c] = doc_so(d.get(c))
    for c in ("ctr", "ty_le_xem", "giu_30s", "o_lai"):
        x = doc_thap_phan(d.get(c))
        v[c] = None if x is None else x / 100            # trong bảng luôn ghi theo phần trăm
        if x is not None and (x < 0 or (x > 100 and c in ("ctr", "o_lai"))):
            raise ValueError(f"cột {c} ghi {d.get(c)}, phải nằm trong khoảng 0 đến 100 (1.7 nghĩa là 1,7%)")
    v["gio_xem"] = doc_thap_phan(d.get("gio_xem"))
    v["do_dai"], v["xem_tb"] = doc_giay(d.get("do_dai")), doc_giay(d.get("xem_tb"))
    v["ngay_dang"], v["ngay_lay"] = doc_ngay(d.get("ngay_dang")), doc_ngay(d.get("ngay_lay")) or date.today()
    v["loai"] = bo_dau(v["loai"]) or "dai"
    if v["loai"] in ("short", "shorts", "ngan"):
        v["loai"] = "shorts"
    elif v["loai"] != "live":
        v["loai"] = "dai"
    goc = v["view_that"] or v["view"]                     # mẫu số của mọi tỉ lệ tương tác
    v["mau"] = goc
    v["tuoi"] = max((v["ngay_lay"] - v["ngay_dang"]).days, 0) if v["ngay_dang"] else None
    v["view_ngay"] = v["view"] / max(v["tuoi"], 1) if v["view"] is not None and v["tuoi"] is not None else None
    if v["ty_le_xem"] is None and v["xem_tb"] and v["do_dai"]:
        v["ty_le_xem"] = v["xem_tb"] / v["do_dai"]
    if v["xem_tb"] is None and v["ty_le_xem"] and v["do_dai"]:
        v["xem_tb"] = v["ty_le_xem"] * v["do_dai"]
    v["bam"] = round(v["hien_thi"] * v["ctr"]) if v["hien_thi"] and v["ctr"] is not None else None
    v["ctr_kh"] = khoang(v["bam"], v["hien_thi"]) if v["bam"] is not None else None
    # Phút xem mà 1.000 lượt hiển thị mang về: gộp sức hút của bìa với sức giữ của phim.
    v["phut_1000"] = v["ctr"] * v["xem_tb"] / 60 * 1000 if v["ctr"] is not None and v["xem_tb"] else None
    # Số lần Short hiện ra không có trong bảng; view đếm ngay khi bắt đầu chạy nên dùng làm mẫu số gần đúng.
    v["o_lai_kh"] = khoang(round(v["o_lai"] * v["view"]), v["view"]) if v["o_lai"] is not None and v["view"] else None
    v["view_that_tl"] = v["view_that"] / v["view"] if v["view_that"] and v["view"] else None
    for c in ("dang_ky", "like", "binh_luan"):
        co = goc and v[c] is not None and 0 <= v[c] <= goc
        v[c + "_tl"] = v[c] / goc if co else None
        v[c + "_kh"] = khoang(v[c], goc) if co else None
    return v


def trung_vi(vs, c, tru=None):
    x = [v[c] for v in vs if v.get(c) is not None and v is not tru]
    return (statistics.median(x), len(x)) if x else (None, 0)


def xet_ctr(v):
    """Chỉ gọi là thấp hay cao khi cả khoảng tin cậy nằm về một phía của mốc."""
    if v["ctr_kh"] is None:
        return "thiếu số", ""
    a, b = v["ctr_kh"]
    if b < CTR_THAP:
        return "THẤP", "dưới khoảng phổ biến 2 đến 10%"
    if a > CTR_CAO:
        return "CAO", "trên khoảng phổ biến 2 đến 10%"
    if a >= CTR_THAP and b <= CTR_CAO:
        return "bình thường", "nằm trong khoảng phổ biến 2 đến 10%"
    return "CHƯA RÕ", f"số thật có thể ở bất cứ đâu từ {pt(a)} đến {pt(b)}"


def can_them(v, mong=0.01):
    """Cần tổng bao nhiêu lượt hiển thị để sai số CTR còn cỡ một điểm phần trăm."""
    p = min(max(v["ctr"] or 0.04, 0.02), 0.10)
    return math.ceil(Z * Z * p * (1 - p) / mong ** 2 / 100) * 100


def mat_xich(v, nhom):
    """Đi từ đầu phễu xuống, trả về danh sách (khâu, mức, lời giải thích)."""
    ra, khac = [], [x for x in nhom if x is not v and x["loai"] == v["loai"]]
    du_kenh = len(khac) >= VIDEO_TOI_THIEU
    n = v["mau"] or 0

    if v["loai"] != "shorts":
        if v["hien_thi"] is not None:
            tv, _ = trung_vi(khac, "hien_thi")
            if du_kenh and tv:
                r = v["hien_thi"] / tv
                ra.append(("Hiển thị", "THẤP" if r < .5 else "CAO" if r > 2 else "bình thường", f"{gon(v['hien_thi'])} lượt, bằng {gon(r,1)} lần trung vị kênh"))
            else:
                ra.append(("Hiển thị", "GHI NHẬN", f"{gon(v['hien_thi'])} lượt; kênh chưa đủ {VIDEO_TOI_THIEU} video khác cùng loại để so"))
        m, ly = xet_ctr(v)
        if m == "CHƯA RÕ" and v["hien_thi"] < can_them(v):
            ly += f"; cần cỡ {gon(can_them(v))} lượt hiển thị mới kết luận được"
        ra.append(("Bấm vào (CTR)", m, f"{pt(v['ctr'],2)}, {ly}" if ly else "chưa có số"))
    elif v["o_lai"] is not None:
        tv, _ = trung_vi(khac, "o_lai")
        a, b = v["o_lai_kh"] or (v["o_lai"], v["o_lai"])
        m = "GHI NHẬN" if not (du_kenh and tv) else "THẤP" if b < tv else "CAO" if a > tv else "bình thường"
        ra.append(("Ở lại xem", m, f"{pt(v['o_lai'])} (khoảng thật {pt(a)} đến {pt(b)})" + (f", trung vị kênh {pt(tv)}" if du_kenh and tv else "")))

    for c, ten in (("giu_30s", "Giữ qua 30 giây"), ("ty_le_xem", "Xem được bao nhiêu phần")):
        if v[c] is None or (c == "giu_30s" and v["loai"] == "shorts"):
            continue
        # YouTube cũng chỉ so giữ chân giữa các video dài ngắn gần nhau.
        gan = [x for x in khac if x["do_dai"] and v["do_dai"] and .5 <= x["do_dai"] / v["do_dai"] <= 2]
        tv, co = trung_vi(gan, c)
        if n < VIEW_TOI_THIEU:
            ra.append((ten, "CHƯA RÕ", f"{pt(v[c])}, mới {gon(n)} lượt xem, cần ít nhất {VIEW_TOI_THIEU}"))
        elif co >= VIDEO_TOI_THIEU:
            m = "THẤP" if v[c] < tv * .85 else "CAO" if v[c] > tv * 1.15 else "bình thường"
            ra.append((ten, m, f"{pt(v[c])}, trung vị kênh {pt(tv)}"))
        else:
            ra.append((ten, "GHI NHẬN", f"{pt(v[c])}; kênh chưa đủ video dài tương đương để so, xem thêm vạch giữ chân thường thấy trong Studio"))

    if v["dang_ky_kh"]:
        a, b = v["dang_ky_kh"]
        tv, _ = trung_vi(khac, "dang_ky_tl")
        if du_kenh and tv:
            m = "THẤP" if b < tv else "CAO" if a > tv else "bình thường"
            ra.append(("Đăng ký", m, f"{gon(v['dang_ky_tl']*1000,1)} trên 1.000 lượt xem thật, trung vị kênh {gon(tv*1000,1)}"))
        else:
            ra.append(("Đăng ký", "CHƯA RÕ" if n < VIEW_TOI_THIEU else "GHI NHẬN", f"{gon(v['dang_ky'])} người, tức {gon(v['dang_ky_tl']*1000,1)} trên 1.000 lượt xem thật"))
    return ra


def khau_yeu(ds):
    """Hiển thị là kết quả của các khâu sau và của đề tài, nên chỉ nêu khi các khâu kia không có gì thấp."""
    thap = [t for t, m, _ in ds if m == "THẤP"]
    return next((t for t in thap if t != "Hiển thị"), thap[0] if thap else None)


def bang(dau, dong):
    print("| " + " | ".join(dau) + " |")
    print("|" + "---|" * len(dau))
    for d in dong:
        print("| " + " | ".join(str(x).replace("|", "/") for x in d) + " |")


def canh_bao(vs):
    ra = []
    for v in vs:
        ten = v["tieu_de"][:40] or v["video_id"]
        if v["view_that"] and v["view"] and v["view_that"] > v["view"]:
            ra.append(f"{ten}: view thật lớn hơn view, có thể chép nhầm cột")
        if v["xem_tb"] and v["do_dai"] and v["xem_tb"] > v["do_dai"] and v["loai"] != "shorts":
            ra.append(f"{ten}: thời lượng xem trung bình dài hơn cả video, kiểm tra lại")
        if v["ctr"] is not None and v["ctr"] > .5:
            ra.append(f"{ten}: CTR {pt(v['ctr'])} cao bất thường, cột ctr phải ghi theo phần trăm (1.7 nghĩa là 1,7%)")
        if v["bam"] and v["view"] and v["bam"] > v["view"] * 1.1 + 5:
            ra.append(f"{ten}: lượt bấm từ ảnh bìa ({gon(v['bam'])}) nhiều hơn tổng view ({gon(v['view'])}), hai số có thể lấy ở hai khoảng ngày khác nhau")
        if v["gio_xem"] and v["xem_tb"] and v["mau"]:
            uoc = v["mau"] * v["xem_tb"] / 3600
            if uoc and not .4 < v["gio_xem"] / uoc < 2.5 and v["gio_xem"] > 1:
                ra.append(f"{ten}: giờ xem {gon(v['gio_xem'],1)} lệch xa so với view thật nhân thời lượng xem ({gon(uoc,1)})")
    moi = [v for v in vs if v["tuoi"] is not None and v["tuoi"] < 7]
    if len(moi) == 1:
        ra.append(f"{moi[0]['tieu_de'][:40] or moi[0]['video_id']}: mới đăng {moi[0]['tuoi']} ngày, số còn đổi nhiều")
    elif moi:
        ra.append(f"{len(moi)} trên {len(vs)} video đăng chưa đủ 7 ngày, số còn đổi nhiều")
    return ra


# ---------- lệnh kenh và video ----------

def xuat_json(x):
    print(json.dumps(x, ensure_ascii=False, indent=1, default=str))


def kenh(a):
    vs = doc_bang(a.bang)
    if a.json:
        return xuat_json(vs)
    print(f"# Số liệu kênh, lấy ngày {max(v['ngay_lay'] for v in vs)}\n")
    for loai, ten in (("dai", "Video dài"), ("shorts", "Shorts"), ("live", "Phát trực tiếp")):
        nhom = [v for v in vs if v["loai"] == loai]
        if not nhom:
            continue
        nhom.sort(key=lambda v: -(v["view"] or 0))
        hien, bam = sum(v["hien_thi"] or 0 for v in nhom if v["bam"] is not None), sum(v["bam"] or 0 for v in nhom)
        view, that = sum(v["view"] or 0 for v in nhom), sum(v["mau"] or 0 for v in nhom)
        gio = sum(v["gio_xem"] or 0 for v in nhom)
        dk = sum(v["dang_ky"] or 0 for v in nhom)
        print(f"## {ten}: {len(nhom)} video\n")
        du = lambda c: all(v[c] is not None for v in nhom)
        print(f"- View {gon(view)}" + (f", trong đó lượt xem thật {gon(that)}" if du("view_that") else "") + f". Giờ xem {gon(gio,1) if du('gio_xem') else 'chưa đủ số'}. Đăng ký thêm {gon(dk) if du('dang_ky') else 'chưa đủ số'}.")
        if loai != "shorts" and hien:
            a_, b_ = khoang(bam, hien)
            print(f"- CTR gộp {pt(bam/hien,2)} trên {gon(hien)} lượt hiển thị (khoảng tin cậy {pt(a_)} đến {pt(b_)}).")
        if view and nhom[0]["view"] and len(nhom) > 1:
            print(f"- Video đứng đầu chiếm {pt(nhom[0]['view']/view,0)} tổng view.")
        print()
        if loai == "shorts":
            bang_shorts(nhom, vs)
            continue
        tv_ngay, co = trung_vi(nhom, "view_ngay")
        dong = []
        for v in nhom:
            ds = mat_xich(v, vs)
            r = f"{gon(v['view_ngay']/tv_ngay,1)}x" if v["view_ngay"] is not None and tv_ngay and co >= VIDEO_TOI_THIEU else "-"
            ctr = f"{pt(v['ctr'])} ({pt(v['ctr_kh'][0])} đến {pt(v['ctr_kh'][1])})" if v["ctr_kh"] else "?"
            dong.append([v["tieu_de"][:46] or v["video_id"], v["tuoi"] if v["tuoi"] is not None else "?", gon(v["hien_thi"]), ctr, gon(v["view"]),
                         gon(v["mau"]), phut(v["xem_tb"]), pt(v["ty_le_xem"], 0), gon(v["phut_1000"], 1), gon(v["dang_ky"]), r, khau_yeu(ds) or "chưa thấy"])
        bang(["Video", "Ngày tuổi", "Hiển thị", "CTR (khoảng thật)", "View", "Xem thật", "Xem TB", "Xem %", "Phút/1.000 hiển thị", "Đăng ký", "So trung vị view/ngày", "Khâu yếu"], dong)
        print()
        if len(nhom) < VIDEO_TOI_THIEU:
            print(f"Mới có {len(nhom)} video loại này, chưa đủ {VIDEO_TOI_THIEU} để so video với nhau. Mọi so sánh dưới đây chỉ là gợi ý.\n")
    print("## Bật kiếm tiền (1.000 đăng ký, kèm 4.000 giờ xem trong 12 tháng hoặc 10 triệu lượt Shorts trong 90 ngày)\n")
    gio = sum(v["gio_xem"] or 0 for v in vs if v["loai"] != "shorts")
    if a.tong_dang_ky is not None:
        print(f"- Đăng ký: {gon(a.tong_dang_ky)} / 1.000 ({pt(a.tong_dang_ky/1000,1)})")
    else:
        print("- Đăng ký: chưa có số, thêm --tong-dang-ky")
    print(f"- Giờ xem video dài trong bảng: {gon(gio,1)} / 4.000 ({pt(gio/4000,1)})." if gio else "- Giờ xem video dài: chưa có gì đáng kể (giờ xem Shorts trong luồng Shorts không tính vào mốc này).")
    ngan = [v for v in vs if v["loai"] == "shorts" and v["mau"] and (v["tuoi"] is None or v["tuoi"] <= 90)]
    if ngan:
        tong = sum(v["mau"] for v in ngan)
        print(f"- Lượt xem thật của Shorts đăng trong 90 ngày: {gon(tong)} / 10.000.000 ({pt(tong/1e7,2)}).")
    print("- Con số YouTube xét nằm ở mục Kiếm tiền trong Studio, thường thấp hơn số trên.")
    xem = [v for v in vs if v["loai"] == "dai" and v["mau"] and v["gio_xem"]]
    if xem and sum(v["mau"] for v in xem) >= VIEW_TOI_THIEU:
        moi = sum(v["gio_xem"] for v in xem) / sum(v["mau"] for v in xem)
        print(f"- Với mức xem hiện tại, đủ 4.000 giờ cần khoảng {gon(4000/moi)} lượt xem thật.")
    cb = canh_bao(vs)
    if cb:
        print("\n## Lưu ý về số liệu\n")
        for c in cb:
            print("-", c)


def hang(x):
    """Thứ hạng, các số bằng nhau chia đều hạng."""
    s = sorted(x)
    return [(s.index(a) + len(s) - 1 - s[::-1].index(a)) / 2 for a in x]


def di_cung(vs, c, d="view"):
    """Tương quan hạng Spearman giữa hai cột."""
    cap = [(v[c], v[d]) for v in vs if v.get(c) is not None and v.get(d) is not None]
    if len(cap) < 8:
        return None, len(cap)
    a, b = hang([x for x, _ in cap]), hang([y for _, y in cap])
    ma, mb = statistics.mean(a), statistics.mean(b)
    tren = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    duoi = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return (tren / duoi if duoi else None), len(cap)


def bang_shorts(nhom, vs):
    tv, co = trung_vi(nhom, "view")
    dong = []
    for v in nhom:
        o = f"{pt(v['o_lai'])} ({pt(v['o_lai_kh'][0],0)} đến {pt(v['o_lai_kh'][1],0)})" if v["o_lai_kh"] else "?"
        dong.append([v["tieu_de"][:60] or v["video_id"], "?" if v["tuoi"] is None else v["tuoi"], gon(v["view"]), gon(v["view_that"]), o, phut(v["xem_tb"]), pt(v["ty_le_xem"], 0),
                     "?" if v["like_tl"] is None else gon(v["like_tl"] * 1000, 0), gon(v["dang_ky"]), f"{gon(v['view']/tv,1)}x" if co >= VIDEO_TOI_THIEU and tv and v["view"] is not None else "-", khau_yeu(mat_xich(v, vs)) or "chưa thấy"])
    bang(["Video", "Ngày tuổi", "View", "Xem thật", "Ở lại xem (khoảng thật)", "Xem TB", "Xem %", "Like/1.000", "Đăng ký", "So trung vị", "Khâu yếu"], dong)
    print()
    if co < VIDEO_TOI_THIEU:
        print(f"Mới có {co} Shorts, chưa đủ {VIDEO_TOI_THIEU} để so với nhau.\n")
    ket = []
    for c, ten in (("o_lai", "ở lại xem"), ("ty_le_xem", "phần trăm xem"), ("do_dai", "độ dài"), ("like_tl", "tỉ lệ like")):
        rho, n = di_cung(nhom, c)
        if rho is not None:
            ket.append(f"{ten} {gon(rho,2)}")
    if ket:
        print(f"Đi cùng view tới mức nào ({len(nhom)} Shorts; 1 là cùng tăng giảm, 0 là không liên quan): " + ", ".join(ket) + ". Đi cùng chưa chắc là nguyên nhân, và ít video thì con số này dao động mạnh.\n")


def tim_video(vs, chu):
    k = bo_dau(chu)
    ra = [v for v in vs if v["video_id"] == chu] or [v for v in vs if k in bo_dau(v["tieu_de"])]
    if len(ra) != 1:
        ds = "\n".join(f"  {v['video_id']}  {v['tieu_de']}" for v in (ra or vs))
        sys.exit(("Không thấy video nào khớp" if not ra else "Có nhiều video khớp") + f" '{chu}'. Các video:\n{ds}")
    return ra[0]


def video(a):
    vs = doc_bang(a.bang)
    v = tim_video(vs, a.chon)
    ds = mat_xich(v, vs)
    if a.json:
        return xuat_json({"video": v, "khau": ds})
    print(f"# {v['tieu_de'] or v['video_id']}\n")
    print(f"Đăng {v['ngay_dang'] or '?'}, số lấy ngày {v['ngay_lay']}" + (f" ({v['tuoi']} ngày tuổi)" if v["tuoi"] is not None else "") + f", dài {phut(v['do_dai'])}\n")
    print("## Phễu\n")
    bang(["Khâu", "Mức", "Số"], ds)
    yeu = khau_yeu(ds)
    print(f"\nKhâu yếu nhất: {yeu or 'chưa đủ chứng cứ để chỉ ra'}\n")
    print("## Các số khác\n")
    print(f"- View {gon(v['view'])}, lượt xem thật {gon(v['view_that'])} ({pt(v['view_that_tl'],0)}), mỗi ngày {gon(v['view_ngay'],1)} view")
    if v["bam"] is not None and v["view"] and v["loai"] != "shorts":
        print(f"- Bấm từ ảnh bìa: khoảng {gon(v['bam'])} lượt, phần còn lại đến từ link ngoài, trang kênh, màn hình cuối")
    print(f"- Xem trung bình {phut(v['xem_tb'])} ({pt(v['ty_le_xem'])}), giờ xem {gon(v['gio_xem'],1)}")
    if v["loai"] != "shorts":  # Shorts được đẩy qua luồng vuốt, ảnh bìa hầu như không quyết định gì
        print(f"- Phút xem trên 1.000 lượt hiển thị: {gon(v['phut_1000'],1)}")
    for c, t in (("like", "Like"), ("binh_luan", "Bình luận"), ("dang_ky", "Đăng ký")):
        if v[c + "_kh"]:
            print(f"- {t}: {gon(v[c])}, tức {pt(v[c+'_tl'],2)} (khoảng thật {pt(v[c+'_kh'][0],2)} đến {pt(v[c+'_kh'][1],2)})")
    if v["ctr"] and v["xem_tb"] and v["hien_thi"] and v["loai"] != "shorts":
        print("\n## Nếu cải thiện từng khâu (giữ nguyên số lượt hiển thị)\n")
        co = v["phut_1000"] * v["hien_thi"] / 1000
        bang(["Thay đổi", "Phút xem từ ảnh bìa", "So với bây giờ"], [
            ["Bây giờ", gon(co), ""],
            [f"CTR thêm 1 điểm ({pt(v['ctr']+.01)})", gon(co * (v["ctr"] + .01) / v["ctr"]), f"+{pt(.01/v['ctr'],0)}"],
            [f"Xem trung bình thêm 30 giây ({phut(v['xem_tb']+30)})", gon(co * (v["xem_tb"] + 30) / v["xem_tb"]), f"+{pt(30/v['xem_tb'],0)}"]])
        if v["ctr_kh"] and v["ctr_kh"][1] - v["ctr_kh"][0] > .02:
            print("\nBảng này dựa trên CTR còn sai số lớn, chỉ để thấy khâu nào đòn bẩy mạnh hơn.")
    cb = canh_bao([v])
    if cb:
        print("\n## Lưu ý về số liệu\n")
        for c in cb:
            print("-", c)


# ---------- đường giữ chân ----------

def doc_giu(duong, dai):
    """CSV hai cột: vị trí (giây, phút:giây, hoặc % video) và % còn xem. Có dòng tiêu đề hay không đều được."""
    with open(duong, encoding="utf-8-sig", newline="") as f:
        dong = [d for d in csv.reader(f) if len(d) >= 2 and any(x.strip() for x in d)]
    phan_tram, ra = None, []
    if dong and not re.match(r"^\s*[\d.:,]+\s*%?\s*$", dong[0][0]):
        t = bo_dau(dong[0][0])
        phan_tram = "%" in t or "percent" in t or "phan tram" in t
        dong = dong[1:]
    for d in dong:
        ra.append((d[0].strip(), doc_thap_phan(d[1])))
    if phan_tram is None:
        phan_tram = any("%" in x for x, _ in ra)
    diem = []
    for x, y in ra:
        s = doc_giay(x) if ":" in x else doc_thap_phan(x)
        if phan_tram and ":" not in x:
            s = s / 100 * dai
        diem.append((s, y))
    diem.sort()
    if len(diem) < 5:
        sys.exit("Đường giữ chân cần ít nhất 5 điểm.")
    if max(y for _, y in diem) <= 2:                     # ghi dạng 0,85 thay vì 85
        diem = [(s, y * 100) for s, y in diem]
    if diem[-1][0] > dai * 1.05:
        sys.exit(f"Điểm cuối ở {phut(diem[-1][0])} vượt độ dài {phut(dai)}: kiểm tra --dai, hoặc cột đầu là % mà thiếu tiêu đề.")
    return diem


def tai(diem, s):
    if s <= diem[0][0]:
        return diem[0][1]
    for (a, x), (b, y) in zip(diem, diem[1:]):
        if a <= s <= b:
            return x if a == b else x + (y - x) * (s - a) / (b - a)
    return diem[-1][1]


def doc_moc(duong):
    """timeline.json của phim: trả về (chương, cảnh, chữ)"""
    T = json.load(open(duong, encoding="utf-8"))
    canh = [(s["start"], s["id"]) for s in T.get("shots", [])]
    chu = [(w[0], w[1]) for l in T.get("lines", []) for w in l.get("words", [])]
    chuong = []
    for s, i in canh:
        p = i.split("/")[0] if "/" in i else None
        if p and (not chuong or chuong[-1][1] != p):
            chuong.append((s, p))
    return chuong, canh, chu


def doc_chuong(duong):
    ra = []
    for l in open(duong, encoding="utf-8"):
        m = re.match(r"^[\s>*-]*((?:\d+:)?\d{1,2}:\d{2})\s+(.+?)\s*$", l)
        if m:
            ra.append((doc_giay(m.group(1)), m.group(2)))
    return ra


def giu_ngan(a, diem, dai, buoc, chuong=(), canh=(), chu=()):
    """Video ngắn: đo tỉ lệ người đang xem bỏ đi trong từng đoạn, thay vì so với mức mất sau 30 giây."""
    if buoc > 2:
        sys.exit("Video ngắn cần đường giữ chân dày, tối đa 2 giây một điểm.")
    moc = [0, 4] + [x for x in (10, 20, 30, 45, 60, 90, 120, 180) if x < dai - 2] + [dai]
    doan = [{"tu": s, "den": e, "dau": round(tai(diem, s), 1), "cuoi": round(tai(diem, e), 1), "mat": round(1 - tai(diem, e) / tai(diem, s), 3) if tai(diem, s) else None}
            for s, e in zip(moc, moc[1:])]
    if a.json:
        return xuat_json({"doan": doan})
    print("# Đường giữ chân (video ngắn)\n")
    bang(["Đoạn", "Còn xem", "Số người đang xem bỏ đi", "Mỗi giây"],
         [[f"{phut(d['tu'])} đến {phut(d['den'])}", f"{gon(d['dau'],0)}% còn {gon(d['cuoi'],0)}%", pt(d["mat"], 0), pt(1 - (1 - d["mat"]) ** (1 / (d["den"] - d["tu"])), 1) if d["mat"] is not None and d["mat"] < 1 else "?"] for d in doan])
    if chuong or canh or chu:
        print("\n## Trên hình lúc đó\n")
        def o(ds, d, noi=", "):
            return noi.join([x for t, x in ds if t <= d["tu"]][-1:] + [x for t, x in ds if d["tu"] < t < d["den"]])
        bang(["Đoạn", "Phần", "Cảnh", "Lời"], [[f"{phut(d['tu'])} đến {phut(d['den'])}", o(chuong, d), o([(t, i.split("/")[-1]) for t, i in canh], d),
              " ".join(w for t, w in chu if d["tu"] <= t < d["den"])] for d in doan])
    print("\n- Đoạn 0 đến 4 giây gần như phẳng ở mọi Shorts đã đo, có thể do cách YouTube đếm. Muốn biết cảnh mở đầu giữ được ai thì xem \"ở lại xem\", đừng nhìn đoạn này.")
    print("- So đoạn 4 đến 10 giây với các Shorts khác của kênh: đó là chỗ thấy rõ nhất phần thân có theo kịp hook không.")
    if diem[0][1] > 100:
        print(f"- Bắt đầu ở {gon(diem[0][1],0)}%: có người xem lại vòng hai.")


def giu(a):
    chuong, canh, chu = doc_moc(a.moc) if a.moc else ([], [], [])
    if a.chuong:
        chuong = doc_chuong(a.chuong)
    dai = doc_giay(a.dai)
    diem = doc_giu(a.file, dai)
    buoc = max((b[0] - x[0]) for x, b in zip(diem, diem[1:]))
    if dai <= NGAN:
        return giu_ngan(a, diem, dai, buoc, chuong, canh, chu)
    cua = max(10.0, buoc)                                # độ rộng cửa sổ dò chỗ tụt
    dau = 30.0
    ra = {"giu_30s": tai(diem, 30) if dai > 30 else None, "giua": tai(diem, dai / 2), "cuoi": tai(diem, dai * .95)}

    # Tốc độ mất người bình thường: từ sau 30 giây đến trước phần kết.
    het = dai * .95
    nen = max((tai(diem, dau) - tai(diem, het)) / max(het - dau, 1), 0) if het > dau else 0
    ung = []
    s = dau
    while s + cua <= het:
        mat = tai(diem, s) - tai(diem, s + cua)
        hon = mat - nen * cua
        if s - cua >= 0 and tai(diem, s - cua) < tai(diem, s):   # vừa có chỗ xem lại: phần tụt về mức cũ không tính
            hon = min(hon, tai(diem, s - cua) - tai(diem, s + cua) - nen * 2 * cua)
        ung.append((hon, mat, s))
        s += max(cua / 4, 1)
    chon = []
    for hon, mat, s in sorted(ung, reverse=True):
        if hon > max(1.0, nen * cua * .5) and all(abs(s - t) >= cua * 1.5 for _, _, t in chon):
            chon.append((hon, mat, s))
        if len(chon) == a.so:
            break
    tang = []
    for hon, mat, s in sorted(ung):
        if mat < -1 and all(abs(s - t) >= cua * 1.5 for _, t in tang):
            tang.append((-mat, s))
        if len(tang) == 3:
            break
    ra["tut"] = [{"tu": round(s, 1), "den": round(s + cua, 1), "mat": round(mat, 1), "hon_thuong": round(hon, 1)} for hon, mat, s in chon]
    ra["len"] = [{"tu": round(s, 1), "den": round(s + cua, 1), "tang": round(m, 1)} for m, s in tang]
    if a.json:
        return xuat_json(ra)

    def cho(s, e):
        c = [i for t, i in canh if t <= s][-1:] + [i for t, i in canh if s < t < e]
        loi = " ".join(w for t, w in chu if s - 1 <= t <= e)
        p = [t for m, t in chuong if m <= s][-1:]
        return (p[0] if p else ""), ", ".join(x.split("/")[-1] for x in c), loi

    print("# Đường giữ chân\n")
    print(f"- Còn xem ở 0:30: {gon(ra['giu_30s'],1)}%" if ra["giu_30s"] is not None else "- Video dưới 30 giây")
    print(f"- Còn xem ở giữa video ({phut(dai/2)}): {gon(ra['giua'],1)}%")
    print(f"- Còn xem gần cuối ({phut(dai*.95)}): {gon(ra['cuoi'],1)}%")
    print(f"- Sau 30 giây đầu, trung bình mỗi phút mất {gon(nen*60,1)} điểm phần trăm")
    if buoc > 15:
        print(f"- Các điểm cách nhau tới {buoc:.0f} giây, chỗ tụt chỉ đúng trong khoảng đó")
    moc30 = [x for x in (5, 10, 15, 20, 30) if x < dai]
    if buoc <= 10:
        print("- 30 giây đầu: " + ", ".join(f"{x} giây {gon(tai(diem,x),0)}%" for x in moc30))
    print("\n## Chỗ mất người nhiều hơn mức thường\n")
    if chon:
        bang(["Lúc", "Mất (điểm)", "Hơn mức thường", "Phần", "Cảnh", "Lời đang đọc"],
             [[f"{phut(s)} đến {phut(s+cua)}", gon(mat, 1), gon(hon, 1), *cho(s, s + cua)] for hon, mat, s in sorted(chon, key=lambda x: x[2])])
    else:
        print("Không có chỗ tụt nào nổi bật, người xem rời đi đều đều.")
    if tang:
        print("\n## Chỗ xem lại hoặc tua tới\n")
        bang(["Lúc", "Tăng (điểm)", "Phần", "Cảnh", "Lời đang đọc"], [[f"{phut(s)} đến {phut(s+cua)}", gon(m, 1), *cho(s, s + cua)] for m, s in sorted(tang, key=lambda x: x[1])])
    if chuong:
        print("\n## Theo từng phần\n")
        moc = [m for m, _ in chuong] + [dai]
        dong = []
        for (m, t), e in zip(chuong, moc[1:]):
            if e - m < 1:
                continue
            mat = tai(diem, m) - tai(diem, min(e, dai))
            dong.append([t, f"{phut(m)} đến {phut(e)}", f"{gon(tai(diem,m),0)}% còn {gon(tai(diem,min(e,dai)),0)}%", gon(mat / (e - m) * 60, 1)])
        bang(["Phần", "Lúc", "Người còn xem", "Mất mỗi phút (điểm)"], dong)


# ---------- so hai lần đo, so hai CTR ----------

def noi_p(p):
    return "khác nhau thật" if p < .05 else "chưa chứng minh được là khác, có thể chỉ do may rủi"


def ctr(a):
    n1, n2 = doc_so(a.hien_a), doc_so(a.hien_b)
    p1, p2 = doc_thap_phan(a.ctr_a) / 100, doc_thap_phan(a.ctr_b) / 100
    if not n1 or not n2 or n1 < 0 or n2 < 0:
        sys.exit("Số lượt hiển thị phải lớn hơn 0.")
    if not (0 <= p1 <= 1 and 0 <= p2 <= 1):
        sys.exit("CTR ghi theo phần trăm, từ 0 đến 100 (1.7 nghĩa là 1,7%).")
    k1, k2 = round(n1 * p1), round(n2 * p2)
    p = hai_ti_le(k1, n1, k2, n2)
    for t, k, n in (("A", k1, n1), ("B", k2, n2)):
        x, y = khoang(k, n)
        print(f"{t}: {pt(k/n,2)} ({gon(k)} bấm trên {gon(n)} hiển thị), khoảng thật {pt(x)} đến {pt(y)}")
    print(f"p = {gon(p,3)}: {noi_p(p)}")
    if min(k1, k2) < 5:
        print("Có bên dưới 5 lượt bấm, phép thử này không đáng tin. Đợi thêm số liệu.")
    print("Dù khác thật, nguồn người xem hai giai đoạn có thể không giống nhau. Muốn chắc thì dùng A/B Testing trong Studio.")


def so(a):
    cu, moi = {v["video_id"]: v for v in doc_bang(a.cu)}, doc_bang(a.moi)
    ra = []
    for v in moi:
        c = cu.get(v["video_id"])
        if not c:
            ra.append({"video": v["tieu_de"], "moi": True, **{k: v[k] for k in ("hien_thi", "view", "gio_xem", "dang_ky")}})
            continue
        d = {"video": v["tieu_de"], "moi": False, "ngay": (v["ngay_lay"] - c["ngay_lay"]).days}
        for k in ("hien_thi", "view", "gio_xem", "dang_ky", "bam"):
            d[k] = v[k] - c[k] if v[k] is not None and c[k] is not None else None
        # CTR của riêng giai đoạn sau: lấy số bấm và số hiển thị tăng thêm, không so hai con số cộng dồn.
        if d["hien_thi"] and d["hien_thi"] > 0 and d["bam"] is not None and 0 <= d["bam"] <= d["hien_thi"] and c["hien_thi"]:
            d["ctr_truoc"], d["ctr_sau"] = c["ctr"], d["bam"] / d["hien_thi"]
            d["p"] = hai_ti_le(c["bam"], c["hien_thi"], d["bam"], d["hien_thi"])
        ra.append(d)
    if a.json:
        return xuat_json(ra)
    print("# Thay đổi giữa hai lần đo\n")
    bang(["Video", "Số ngày", "Hiển thị thêm", "View thêm", "Giờ xem thêm", "Đăng ký thêm", "CTR trước", "CTR đoạn sau", "Kết luận về CTR"],
         [[d["video"][:46], "video mới" if d["moi"] else d["ngay"], gon(d["hien_thi"]), gon(d["view"]), gon(d["gio_xem"], 1), gon(d["dang_ky"]),
           pt(d.get("ctr_truoc")), pt(d.get("ctr_sau")), noi_p(d["p"]) if "p" in d else "chưa đủ số"] for d in ra])
    print("\nCả hai bảng phải lấy số cộng dồn từ lúc đăng (khoảng ngày Lifetime / Toàn thời gian), nếu không phép trừ sẽ sai.")
    mat = [v["tieu_de"] for k, v in cu.items() if k not in {x["video_id"] for x in moi}]
    if mat:
        print("Có trong bảng cũ, không còn ở bảng mới:", "; ".join(mat))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    l = p.add_subparsers(dest="lenh", required=True)
    x = l.add_parser("mau"); x.add_argument("file", nargs="?"); x.set_defaults(f=mau)
    x = l.add_parser("nhap"); x.add_argument("file"); x.add_argument("-o", required=True)
    x.add_argument("--ngay", default=str(date.today()), help="ngày xuất file, dạng 2026-12-23"); x.set_defaults(f=nhap)
    x = l.add_parser("kenh"); x.add_argument("bang"); x.add_argument("--tong-dang-ky", type=int); x.add_argument("--json", action="store_true"); x.set_defaults(f=kenh)
    x = l.add_parser("video"); x.add_argument("bang"); x.add_argument("--chon", required=True); x.add_argument("--json", action="store_true"); x.set_defaults(f=video)
    x = l.add_parser("giu"); x.add_argument("file"); x.add_argument("--dai", required=True, help="độ dài video, ví dụ 7:32")
    x.add_argument("--moc", help="timeline.json của phim"); x.add_argument("--chuong", help="file có danh sách chương dạng 0:36 Dinner")
    x.add_argument("--so", type=int, default=4, help="số chỗ tụt muốn xem"); x.add_argument("--json", action="store_true"); x.set_defaults(f=giu)
    x = l.add_parser("so"); x.add_argument("cu"); x.add_argument("moi"); x.add_argument("--json", action="store_true"); x.set_defaults(f=so)
    x = l.add_parser("ctr"); [x.add_argument(c) for c in ("hien_a", "ctr_a", "hien_b", "ctr_b")]; x.set_defaults(f=ctr)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
