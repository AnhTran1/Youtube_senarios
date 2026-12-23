#!/usr/bin/env python3
"""Dựng và đo tiếng cho video kể chuyện: tách lời, ghép giọng, trộn nhạc, đo độ lớn.

  tach  Tách kịch bản thành từng cụm lời kèm khoảng nghỉ, ghi ra cum.csv để sửa tay được
  doc   Đọc nháp bằng giọng có sẵn trên máy Mac, chỉ để canh giờ, không dùng để đăng
  ghep  Ghép các file giọng theo cum.csv, cho ra giong.wav và mốc thời gian thật
  tron  Trộn giọng với nhạc, hiệu ứng, tiếng gốc của video. Không bao giờ ghi đè file có sẵn
  do    Đo độ lớn, đỉnh, khoảng lặng, độ hụt khi nghe một loa
  so    Cắt cùng một đoạn ở hai bản, chỉnh cho to bằng nhau để người dùng nghe và chọn

Ví dụ:
  python3 am_thanh.py tach kich-ban.md --ra am-thanh --muc-tieu 0:35
  python3 am_thanh.py doc am-thanh
  python3 am_thanh.py ghep am-thanh --muc-tieu 0:35
  python3 am_thanh.py tron am-thanh --nhac nhac.mp3 --im 13.2-15.2 --hieu-ung "whoosh.mp3@7.2:-3" --ra ban-1.wav
  python3 am_thanh.py do ban-1.wav
  python3 am_thanh.py so ban-1.wav ban-2.wav --tu 0:05 --den 0:12 --ra nghe-thu

Cần ffmpeg. Python 3.9 trở lên, chỉ dùng thư viện chuẩn.
"""
import argparse
import array
import csv
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HZ = 48000
DUOI = (".wav", ".mp3", ".m4a", ".aiff", ".aif", ".flac", ".ogg")
COT = ["ma", "phan", "loi", "doc", "nghi_sau", "chi_dan"]

# Khoảng nghỉ khởi đầu, tính bằng giây: (giữa hai ý, trước lời giải). Là mốc để thử, sửa ngay trong cum.csv.
# Shorts Việt nhiều view nói khoảng 265 tiếng/phút tính cả quãng nghỉ, nên nghỉ dài như video dài là trễ nhịp.
NGHI = {"shorts": (0.1, 0.3), "dai": (0.3, 0.7)}
SHORTS_TOI_DA = 180  # giây
CUM_TOI_DA = 60      # tiếng. Đoạn dài hơn thì cắt theo câu, để sửa một câu không phải đọc lại cả đoạn

GIONG_LUFS = -16  # độ lớn của giọng trước khi trộn
CACH_NHAC = 20    # nhạc nhỏ hơn giọng chừng này dB lúc đang có lời
NOI_LEN = 5       # chỗ không có lời thì nhạc được to thêm chừng này dB
QUANG_LANG = 0.6  # giây. Quãng ngắn hơn là nhịp thở, nhạc giữ nguyên để khỏi phập phồng
DICH_LUFS, DICH_DINH = -14, -1.5  # đích của bản cuối. Chừa thêm 0,5 dB vì nén sang AAC có thể làm đỉnh nhô lên


def chay(lenh, bao_loi):
    kq = subprocess.run([str(x) for x in lenh], capture_output=True, text=True, errors="replace")
    if kq.returncode:
        sys.exit(f"{bao_loi}\n{kq.stderr.strip()[-600:]}")
    return kq


def ffmpeg(*ts, bao_loi="ffmpeg báo lỗi."):
    return chay(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", *ts], bao_loi).stderr


def giay(s):
    """'0:35', '1:02:03', '7.2' -> giây."""
    try:
        tong = 0.0
        for x in str(s).split(":"):
            tong = tong * 60 + float(x.replace(",", "."))
        return tong
    except ValueError:
        raise argparse.ArgumentTypeError(f"không đọc được mốc thời gian '{s}', ghi kiểu 0:35 hoặc 7.2")


def dong_ho(g):
    return f"{int(g // 60)}:{g % 60:04.1f}"


def dem_tieng(s):
    return len(re.findall(r"\w+", s))


# ---------- tach ----------

def tach_loi(doan):
    """Cắt một đoạn thành cụm: luôn cắt sau câu hỏi để chừa chỗ nghỉ trước lời giải, đoạn quá dài thì cắt theo câu."""
    cum, dang = [], ""
    for cau in re.split(r"(?<=[.!?…])\s+", doan.strip()):
        if dang and dem_tieng(dang) + dem_tieng(cau) > CUM_TOI_DA:
            cum.append(dang)
            dang = ""
        dang = f"{dang} {cau}".strip()
        if cau.endswith("?"):
            cum.append(dang)
            dang = ""
    return cum + ([dang] if dang else [])


def doc_kich_ban(van_ban):
    """Hiểu quy ước của skill kich-ban-youtube-viral. File chỉ có lời thì mỗi đoạn là một cụm."""
    dong = van_ban.splitlines()
    dau = next((i for i, d in enumerate(dong) if re.match(r"##\s.*(?:kịch bản|script)", d, re.I)), None)
    cuoi = len(dong)
    if dau is not None:
        cuoi = next((i for i in range(dau + 1, len(dong)) if re.match(r"##?\s", dong[i])), cuoi)
    ra, phan, chi_dan = [], "", []

    def them(loi="", im=None):
        ra.append({"phan": phan, "loi": loi, "doc": loi, "im": im, "chi_dan": " ".join(chi_dan)})
        chi_dan.clear()

    for d in (x.strip() for x in dong[0 if dau is None else dau + 1:cuoi]):
        if d.startswith("#"):
            phan = re.sub(r"^\W*\d+:\d\d(?:\s*[-–—]\s*\d+:\d\d)?\W*", "", d.lstrip("# "))
        elif d.startswith(">"):
            chi_dan.append(d.lstrip("> "))
            im = sum(map(int, re.findall(r"\[không lời\s*(\d+)\s*s", d, re.I)))
            if im:
                them(im=im)
        elif d and not d.startswith(("|", "<!--")) and not re.fullmatch(r"[-*_]{3,}", d):
            d = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", d)
            for manh in re.split(r"(\[ĐIỀN[^\]]*\])", d, flags=re.I):
                if m := re.match(r"\[ĐIỀN\s*(\d*)", manh, re.I):
                    chi_dan.append(manh)
                    them(im=int(m[1] or 8))
                elif manh.strip(" .,"):
                    for c in tach_loi(re.sub(r"[*_`]+|^[-+]\s+", "", manh)):
                        them(c)
    if chi_dan and ra:  # chỉ dẫn nằm sau câu cuối
        ra[-1]["chi_dan"] = (ra[-1]["chi_dan"] + " " + " ".join(chi_dan)).strip()
    return ra


def lenh_tach(ts):
    cum = doc_kich_ban(Path(ts.kich_ban).read_text(encoding="utf-8-sig"))
    if not any(c["loi"] for c in cum):
        sys.exit("Không thấy lời đọc nào trong file. Lời đọc là các dòng thường, nằm dưới mục '## Kịch bản'.")
    tieng = sum(dem_tieng(c["loi"]) for c in cum)
    loai = ts.loai or ("shorts" if (ts.muc_tieu or tieng / 265 * 60) <= SHORTS_TOI_DA else "dai")
    giua, lo = NGHI[loai]
    ra = Path(ts.ra)
    tep = ra / "cum.csv"
    if tep.exists():
        sys.exit(f"Đã có {tep}, có thể bạn đã sửa trong đó. Chọn thư mục khác bằng --ra.")
    for i, c in enumerate(cum):
        c["ma"] = f"{i + 1:03d}"
        ke = cum[i + 1] if i + 1 < len(cum) else None
        if c["im"] is not None:
            c["nghi_sau"] = c["im"]
        else:
            c["nghi_sau"] = 0 if ke is None or ke["im"] is not None else lo if c["loi"].endswith("?") else giua
    (ra / "giong").mkdir(parents=True, exist_ok=True)
    with open(tep, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, COT, extrasaction="ignore")
        w.writeheader()
        w.writerows(cum)
    nghi = sum(c["nghi_sau"] for c in cum if c["im"] is None)
    print(f"{len(cum)} cụm, {tieng} tiếng, nhịp {'Shorts' if loai == 'shorts' else 'video dài'}: "
          f"nghỉ {giua} giây giữa ý, {lo} giây trước lời giải, tổng {nghi:.1f} giây.")
    print(f"Đã ghi {tep}. Sửa cách đọc ở cột doc, khoảng nghỉ ở cột nghi_sau. Cột loi giữ nguyên để làm phụ đề.")
    print(f"File giọng thật đặt vào {ra / 'giong'}, tên theo cột ma: 001.wav, 002.mp3...")
    for c in cum:
        if c["im"] is not None and "ĐIỀN" in c["chi_dan"].upper():
            print(f"Cụm {c['ma']} còn chỗ phải tự kể: {c['chi_dan']}")


def doc_cum(thu_muc):
    tep = Path(thu_muc) / "cum.csv"
    if not tep.exists():
        sys.exit(f"Không thấy {tep}. Chạy lệnh tach trước.")
    with open(tep, encoding="utf-8-sig", newline="") as f:
        cum = list(csv.DictReader(f))
    for c in cum:
        try:
            c["nghi_sau"] = float((c["nghi_sau"] or "0").replace(",", "."))
        except (ValueError, KeyError, AttributeError):
            sys.exit(f"{tep}: cụm {c.get('ma')} có nghi_sau không phải là số.")
    return cum


# ---------- doc, ghep ----------

def lenh_doc(ts):
    if not shutil.which("say"):
        sys.exit("Đọc nháp chỉ có trên máy Mac. Máy khác thì tự thu, hoặc dùng dịch vụ giọng đọc (references/giong-doc.md).")
    cum = [c for c in doc_cum(ts.thu_muc) if c["doc"].strip()]
    nhap = Path(ts.thu_muc) / "nhap"
    nhap.mkdir(exist_ok=True)

    def mot(c):
        tam = nhap / f"{c['ma']}.aiff"
        chay(["say", "-v", ts.giong, "-r", ts.toc_do, "-o", tam, "--", c["doc"]],
             f"Máy không đọc được giọng {ts.giong}. Xem các giọng có sẵn: say -v '?'")
        ffmpeg("-v", "error", "-y", "-i", tam, nhap / f"{c['ma']}.wav")
        tam.unlink()

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(mot, cum))
    print(f"Đã đọc nháp {len(cum)} cụm vào {nhap}. Bản này chỉ để canh giờ: giấy phép macOS chỉ cho dùng giọng máy "
          "cho việc cá nhân, phi thương mại. Trước khi đăng phải thay bằng giọng thật hoặc giọng có quyền dùng.")


def tim_giong(thu_muc, cum):
    """File giọng của từng cụm. Không trộn bản nháp với giọng thật."""
    can = [c["ma"] for c in cum if c["doc"].strip()]
    for ten in ("giong", "nhap"):
        co = {}
        for f in sorted((Path(thu_muc) / ten).glob("*")):
            if f.suffix.lower() in DUOI:
                if f.stem in co:
                    sys.exit(f"Cụm {f.stem} có hai file: {co[f.stem].name} và {f.name}. Bỏ bớt một file rồi chạy lại.")
                co[f.stem] = f
        if co:
            thieu = [m for m in can if m not in co]
            if thieu:
                sys.exit(f"Thư mục {ten} còn thiếu cụm: {', '.join(thieu)}.")
            return co, ten == "nhap"
    sys.exit("Chưa có file giọng nào. Đặt file vào thư mục giong, hoặc chạy lệnh doc để đọc nháp.")


def lenh_ghep(ts):
    goc = Path(ts.thu_muc)
    cum = doc_cum(goc)
    tep, la_nhap = tim_giong(goc, cum)
    cat = "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.03"

    with tempfile.TemporaryDirectory() as tam:
        def mot(ma):
            tho, ra = Path(tam) / f"{ma}-tho.wav", Path(tam) / f"{ma}.wav"
            kq = ffmpeg("-y", "-i", tep[ma], "-af", f"aresample={HZ},aformat=channel_layouts=mono,{cat},areverse,{cat},areverse,volumedetect",
                        "-c:a", "pcm_s16le", tho, bao_loi=f"Không đọc được {tep[ma]}.")
            tb, dinh = (re.search(rf"{k}_volume: (-?[\d.]+|-inf) dB", kq) for k in ("mean", "max"))
            if not tb or tb[1] == "-inf":
                sys.exit(f"{tep[ma]} không có tiếng.")
            tb, dinh = float(tb[1]), float(dinh[1])
            tang = min(-20 - tb, -2 - dinh)  # đưa các cụm về cùng độ lớn, không để vỡ tiếng
            ffmpeg("-v", "error", "-y", "-i", tho, "-af", f"volume={tang:.2f}dB,afade=t=in:d=0.005", "-c:a", "pcm_s16le", ra)
            return ma, ra, tb, dinh

        with ThreadPoolExecutor(4) as ex:
            da_cat = {ma: (ra, tb, dinh) for ma, ra, tb, dinh in ex.map(mot, [c["ma"] for c in cum if c["ma"] in tep])}
        luc, moc = 0, []
        with wave.open(str(goc / "giong.wav"), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(HZ)
            for c in cum:
                dau = luc
                if c["ma"] in da_cat:
                    with wave.open(str(da_cat[c["ma"]][0])) as r:
                        luc += r.getnframes()
                        w.writeframes(r.readframes(r.getnframes()))
                    # Chỗ [ĐIỀN] và quãng không lời đã có file thật thì khỏi chèn khoảng lặng thay thế.
                    lang = c["nghi_sau"] if c["doc"].strip() else 0
                else:
                    lang = c["nghi_sau"]
                    luc += round(lang * HZ)
                    w.writeframes(b"\0\0" * round(lang * HZ))
                    lang = 0
                moc.append({"ma": c["ma"], "tu": round(dau / HZ, 2), "den": round(luc / HZ, 2), "phan": c["phan"],
                            "loi": c["loi"] or "(không lời)"})
                luc += round(lang * HZ)
                w.writeframes(b"\0\0" * round(lang * HZ))
    with open(goc / "moc.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, ["ma", "tu", "den", "phan", "loi"])
        w.writeheader()
        w.writerows(moc)

    print("| Cụm | Từ | Đến | Lời |\n|---|---|---|---|")
    for m in moc:
        print(f"| {m['ma']} | {dong_ho(m['tu'])} | {dong_ho(m['den'])} | {m['loi'][:60]}{'…' if len(m['loi']) > 60 else ''} |")
    tong = luc / HZ
    co_loi = sum(m["den"] - m["tu"] for m, c in zip(moc, cum) if c["doc"].strip())
    tieng = sum(dem_tieng(c["loi"]) for c in cum)
    print(f"\nTổng {dong_ho(tong)}: lời {co_loi:.1f} giây ({tieng / co_loi * 60:.0f} tiếng/phút), "
          f"nghỉ và không lời {tong - co_loi:.1f} giây. Mốc thật ghi ở {goc / 'moc.csv'}.")
    if ts.muc_tieu:
        du = tong - ts.muc_tieu
        if abs(du) <= ts.muc_tieu * 0.05:
            print(f"Đạt mục tiêu {dong_ho(ts.muc_tieu)}.")
        elif du > 0:
            print(f"Dài hơn mục tiêu {du:.1f} giây. Chọn một: đọc nhanh hơn {du / max(co_loi - du, 0.1) * 100:.0f}%, "
                  f"cắt khoảng {du * tieng / co_loi:.0f} tiếng, hoặc bớt khoảng nghỉ.")
        else:
            print(f"Ngắn hơn mục tiêu {-du:.1f} giây.")
    muc = sorted((tb, ma) for ma, (_, tb, _) in da_cat.items())
    if muc[-1][0] - muc[0][0] > 6:
        print(f"Các file giọng to nhỏ lệch nhau {muc[-1][0] - muc[0][0]:.0f} dB (nhỏ nhất {muc[0][1]}, to nhất {muc[-1][1]}). "
              "Đã kéo về gần nhau, nhưng nên nghe lại hai cụm đó.")
    vo = [ma for ma, (_, _, dinh) in da_cat.items() if dinh > -0.1]
    if vo and not la_nhap:
        print(f"Có thể đã vỡ tiếng từ lúc thu: cụm {', '.join(vo)}. Nên thu lại.")
    if la_nhap:
        print("Đang dùng giọng đọc nháp của máy, chỉ để canh giờ, không dùng để đăng.")


# ---------- đo ----------

def do_lon(tep, *loc):
    """Độ lớn trung bình (LUFS), đỉnh thật (dBTP), độ dao động (LU)."""
    kq = ffmpeg("-i", tep, "-vn", "-af", ",".join([*loc, "ebur128=peak=true"]), "-f", "null", "-", bao_loi=f"Không đọc được tiếng của {tep}.")
    cuoi = kq[kq.rfind("Summary:"):]
    so = [re.search(mau, cuoi) for mau in (r"I:\s+(-?[\d.]+|-inf) LUFS", r"Peak:\s+(-?[\d.]+|-inf) dBFS", r"LRA:\s+([\d.]+) LU")]
    if not all(so) or so[0][1] == "-inf":
        sys.exit(f"{tep} không có tiếng.")
    return tuple(float(x[1]) for x in so)


def do_dai(tep):
    kq = chay(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", tep], f"Không mở được {tep}.")
    return float(kq.stdout.strip())


def co_luong(tep, loai):
    return bool(chay(["ffprobe", "-v", "error", "-select_streams", loai, "-show_entries", "stream=index", "-of", "csv=p=0", tep],
                     f"Không mở được {tep}.").stdout.strip())


def quang_lang(tep, dai=QUANG_LANG, nguong=-45):
    kq = ffmpeg("-i", tep, "-vn", "-af", f"silencedetect=n={nguong}dB:d={dai}", "-f", "null", "-")
    dau = [max(0.0, float(x)) for x in re.findall(r"silence_start: (-?[\d.]+)", kq)]
    cuoi = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", kq)]
    return list(zip(dau, cuoi + [do_dai(tep)] * (len(dau) - len(cuoi))))


def lenh_do(ts):
    print("| File | Dài | Độ lớn | Đỉnh | Dao động | Lặng dài nhất |\n|---|---|---|---|---|---|")
    ghi = []
    for tep in ts.tep:
        i, dinh, lra = do_lon(tep)
        lang = quang_lang(tep)
        dai_nhat = max(lang, key=lambda x: x[1] - x[0], default=None)
        ten = Path(tep).name
        print(f"| {ten} | {dong_ho(do_dai(tep))} | {i:.1f} LUFS | {dinh:.1f} dBTP | {lra:.1f} LU | "
              + (f"{dai_nhat[1] - dai_nhat[0]:.1f} giây ở {dong_ho(dai_nhat[0])}" if dai_nhat else "không có") + " |")
        if dinh > -1:
            ghi.append(f"{ten}: đỉnh {dinh:.1f} dBTP, dễ rè sau khi YouTube nén lại. Nên để từ -1 trở xuống.")
        hut = i - do_lon(tep, "pan=stereo|c0=.5*c0+.5*c1|c1=.5*c0+.5*c1")[0] if so_kenh(tep) == 2 else 0
        if hut > 3:
            ghi.append(f"{ten}: nghe một loa thì hụt {hut:.0f} dB, hai kênh đang triệt tiêu nhau. Kiểm tra nhạc hoặc hiệu ứng stereo.")
    print()
    print("\n".join(ghi) if ghi else "Không có gì bất thường trong các số đã đo.")
    print("Đây là số đo. Hay hay dở, hợp cảnh hay không thì phải nghe.")


def so_kenh(tep):
    kq = chay(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels", "-of", "csv=p=0", tep], f"Không mở được {tep}.")
    return int(re.sub(r"\D", "", kq.stdout) or 0)


# ---------- tron ----------

def khoang(s):
    m = re.fullmatch(r"([\d:.,]+)-([\d:.,]+)", s.strip())
    if not m or giay(m[1]) >= giay(m[2]):
        raise argparse.ArgumentTypeError(f"'{s}' phải có dạng 13.2-15.2, mốc đầu nhỏ hơn mốc cuối")
    return giay(m[1]), giay(m[2])


def hieu_ung(s):
    m = re.fullmatch(r"(.+)@([\d.,]+(?::\d\d(?:[.,]\d+)?)?)(?::([+-]\d+(?:\.\d+)?))?", s.strip())
    if not m:
        raise argparse.ArgumentTypeError(f"'{s}' phải có dạng file@giây hoặc file@giây:-3 (nhỏ đi 3 dB)")
    return m[1], giay(m[2]), float(m[3] or 0)


def ghi_duong_muc(tep, dai, trong, im, doc_=0.25):
    """Đường to nhỏ của nhạc, ghi thành một file wav để nhân với nhạc: thấp khi có lời, nhô ở quãng trống, 0 ở chỗ tắt."""
    hz = 1000
    thap = 10 ** (-NOI_LEN / 20)
    n = int((dai + 1) * hz)
    muc = array.array("h", [round(32767 * thap)]) * n

    def di_qua(a, b):  # trả về từng điểm và độ "vào trong" khoảng, lên xuống trong doc_ giây
        for i in range(max(0, int((a - doc_) * hz)), min(n, int((b + doc_) * hz))):
            yield i, max(0, min(1, (i / hz - a) / doc_ + 1, (b - i / hz) / doc_ + 1))

    for a, b in trong:
        for i, r in di_qua(a, b):
            muc[i] = max(muc[i], round(32767 * thap ** (1 - r)))
    for a, b in im:
        for i, r in di_qua(a, b):
            muc[i] = round(muc[i] * (1 - r))
    if sys.byteorder == "big":
        muc.byteswap()
    with wave.open(str(tep), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(hz)
        w.writeframes(muc.tobytes())


def tron_vao(ts, ra, giong, tam):
    dai = do_dai(ts.video) if ts.video else do_dai(giong)
    lang = quang_lang(giong)
    vao, loc, tron = ["-i", giong], [], ["[v]"]
    loc.append(f"[0:a:0]aresample={HZ},aformat=channel_layouts=stereo,volume={GIONG_LUFS - do_lon(giong)[0]:.2f}dB,apad,atrim=0:{dai:.3f}[v]")
    so = 1
    if ts.nhac:
        i = do_lon(ts.nhac)[0]
        cuoi_giong = do_dai(giong)
        trong = [(a, b) for a, b in lang if b < cuoi_giong - 0.01] + ([(cuoi_giong, dai + 1)] if dai > cuoi_giong + QUANG_LANG else [])
        # Trong lúc có lời: thấp hơn giọng ts.cach dB. Quãng trống thì nhô lên, trừ những chỗ yêu cầu tắt hẳn.
        ghi_duong_muc(tam / "muc.wav", dai, [(a + .25, b - .25) for a, b in trong], ts.im)
        vao += ["-stream_loop", "-1", "-i", ts.nhac, "-i", tam / "muc.wav"]
        # pan chứ không phải aformat: đổi một kênh thành hai bằng aformat sẽ nhỏ đi 3 dB
        loc.append(f"[{so + 1}:a:0]aresample={HZ},pan=stereo|c0=c0|c1=c0[m]")
        loc.append(f"[{so}:a:0]aresample={HZ},aformat=channel_layouts=stereo,atrim=0:{dai:.3f},volume={GIONG_LUFS - i - ts.cach + NOI_LEN:.2f}dB[n0]")
        loc.append(f"[n0][m]amultiply,afade=t=in:d=0.4,afade=t=out:st={max(0, dai - 1.2):.3f}:d=1.2[n]")
        tron.append("[n]")
        so += 2
    for k, (tep, luc, them) in enumerate(ts.hieu_ung):
        if luc >= dai:
            sys.exit(f"Hiệu ứng {tep} đặt ở {luc} giây, nhưng bản này chỉ dài {dai:.1f} giây.")
        dinh = float(re.search(r"max_volume: (-?[\d.]+) dB", ffmpeg("-i", tep, "-vn", "-af", "volumedetect", "-f", "null", "-"))[1])
        vao += ["-i", tep]
        loc.append(f"[{so}:a:0]aresample={HZ},aformat=channel_layouts=stereo,volume={-12 + them - dinh:.2f}dB,"
                   f"adelay={round(luc * 1000)}:all=1,atrim=0:{dai:.3f}[h{k}]")
        tron.append(f"[h{k}]")
        so += 1
    if ts.video:
        vao += ["-i", ts.video]
        if ts.tieng_goc is not None:
            if not co_luong(ts.video, "a"):
                sys.exit("Video này không có tiếng gốc, bỏ --tieng-goc rồi chạy lại.")
            loc.append(f"[{so}:a:0]aresample={HZ},aformat=channel_layouts=stereo,"
                       f"volume={GIONG_LUFS - ts.tieng_goc - do_lon(ts.video)[0]:.2f}dB[g]")
            tron.append("[g]")
        elif co_luong(ts.video, "a"):
            print("Bỏ tiếng gốc của video. Muốn giữ tiếng thật thì thêm --tieng-goc 15 (nhỏ hơn giọng 15 dB).")

    tho = tam / "tho.wav"
    ffmpeg("-v", "error", *vao, "-filter_complex", ";".join(loc) + f";{''.join(tron)}amix={len(tron)}:normalize=0:duration=first[a]",
           "-map", "[a]", "-t", f"{dai:.3f}", "-c:a", "pcm_f32le", tho, bao_loi="Không trộn được.")
    # Nâng đều cả bản rồi chỉ chặn các đỉnh, để chỗ to chỗ nhỏ vẫn đúng như đã dựng.
    i, dinh, _ = do_lon(tho)
    tang = DICH_LUFS - i
    chan = ""
    if dinh + tang > DICH_DINH:
        chan = f",aresample=192000,alimiter=limit={10 ** (DICH_DINH / 20):.4f}:level=disabled:attack=5:release=60,aresample={HZ}"
        tang += DICH_LUFS - do_lon(tho, f"volume={tang:.2f}dB{chan}")[0]  # chặn đỉnh làm nhỏ đi một chút, bù lại
    chuan = f"volume={tang:.2f}dB{chan}"
    nen = ["-c:a", "pcm_s16le"] if ra.suffix.lower() == ".wav" else ["-c:a", "aac", "-b:a", "320k"] if ts.video or ra.suffix.lower() == ".m4a" else []
    if ts.video:
        ffmpeg("-v", "error", "-n", "-i", ts.video, "-i", tho, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", chuan, "-ar", HZ, *nen, ra)
        if abs(dai - do_dai(giong)) > 0.5:
            print(f"Video dài {dong_ho(dai)}, giọng dài {dong_ho(do_dai(giong))}. Kiểm tra lại chỗ kết.")
    else:
        ffmpeg("-v", "error", "-n", "-i", tho, "-af", chuan, "-ar", HZ, *nen, ra)


def lenh_tron(ts):
    ra = Path(ts.ra)
    if ra.exists():
        sys.exit(f"Đã có {ra}. Đặt tên khác, ví dụ ban-2, để giữ bản cũ mà so.")
    if ts.video and ra.suffix.lower() not in (".mp4", ".mov", ".mkv"):
        sys.exit("Có --video thì --ra phải là file .mp4, .mov hoặc .mkv.")
    giong = Path(ts.giong)
    if giong.is_dir():
        giong = giong / "giong.wav"
    for f in [giong, ts.nhac, ts.video, *(h[0] for h in ts.hieu_ung)]:
        if f and not Path(f).exists():
            sys.exit(f"Không thấy file {f}.")
    with tempfile.TemporaryDirectory() as tam:
        tron_vao(ts, ra, giong, Path(tam))
    print(f"Đã xuất {ra}.\n")
    ts.tep = [ra]
    lenh_do(ts)


# ---------- so ----------

def lenh_so(ts):
    ra = Path(ts.ra)
    ra.mkdir(parents=True, exist_ok=True)
    for t in "AB":
        if (ra / f"{t}.wav").exists():
            sys.exit(f"Đã có {ra / (t + '.wav')}. Đặt --ra khác để giữ lượt so trước.")
    if ts.den - ts.tu < 1:
        sys.exit("Đoạn so phải dài ít nhất 1 giây.")
    cat = f"atrim={ts.tu}:{ts.den},asetpts=PTS-STARTPTS"
    do_ = [do_lon(t, cat) for t in (ts.a, ts.b)]
    muc = min(-16, *(i + (-1 - dinh) for i, dinh, _ in do_))  # cùng độ lớn, và không bản nào bị vỡ
    for ten, tep, (i, _, _) in zip("AB", (ts.a, ts.b), do_):
        ffmpeg("-v", "error", "-n", "-i", tep, "-vn", "-af", f"{cat},volume={muc - i:.2f}dB", "-ar", HZ, "-c:a", "pcm_s16le", ra / f"{ten}.wav")
    print(f"Đã cắt {dong_ho(ts.tu)} đến {dong_ho(ts.den)}, cả hai cùng {muc:.1f} LUFS:")
    print(f"  {ra / 'A.wav'}  từ {ts.a} (trước khi chỉnh {do_[0][0]:.1f} LUFS)\n  {ra / 'B.wav'}  từ {ts.b} (trước khi chỉnh {do_[1][0]:.1f} LUFS)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    c = p.add_subparsers(dest="lenh", required=True)
    x = c.add_parser("tach", help="tách kịch bản thành cum.csv")
    x.add_argument("kich_ban")
    x.add_argument("--ra", default="am-thanh", help="thư mục làm việc (mặc định am-thanh)")
    x.add_argument("--muc-tieu", type=giay, help="thời lượng mong muốn, ví dụ 0:35")
    x.add_argument("--loai", choices=["dai", "shorts"], help="mặc định đoán theo thời lượng, tới 3 phút là Shorts")
    x = c.add_parser("doc", help="đọc nháp bằng giọng máy Mac")
    x.add_argument("thu_muc")
    x.add_argument("--giong", default="Linh", help="mặc định Linh, tiếng Việt")
    x.add_argument("--toc-do", type=int, default=260, help="tốc độ của lệnh say (mặc định 260)")
    x = c.add_parser("ghep", help="ghép giọng theo cum.csv")
    x.add_argument("thu_muc")
    x.add_argument("--muc-tieu", type=giay)
    x = c.add_parser("tron", help="trộn giọng, nhạc, hiệu ứng")
    x.add_argument("giong", help="thư mục làm việc đã ghep, hoặc một file giọng")
    x.add_argument("--nhac")
    x.add_argument("--cach", type=float, default=CACH_NHAC, help=f"nhạc nhỏ hơn giọng bao nhiêu dB khi có lời (mặc định {CACH_NHAC})")
    x.add_argument("--im", type=khoang, action="append", default=[], help="tắt hẳn nhạc trong khoảng này, ví dụ 13.2-15.2. Dùng nhiều lần được")
    x.add_argument("--hieu-ung", type=hieu_ung, action="append", default=[], help='"file@giây" hoặc "file@giây:-3". Dùng nhiều lần được')
    x.add_argument("--video", help="ghép tiếng mới vào video này, hình giữ nguyên")
    x.add_argument("--tieng-goc", type=float, help="giữ tiếng gốc của video, nhỏ hơn giọng chừng này dB")
    x.add_argument("--ra", required=True)
    x = c.add_parser("do", help="đo file tiếng hoặc video")
    x.add_argument("tep", nargs="+")
    x = c.add_parser("so", help="cắt cùng đoạn ở hai bản để nghe so")
    x.add_argument("a")
    x.add_argument("b")
    x.add_argument("--tu", type=giay, required=True)
    x.add_argument("--den", type=giay, required=True)
    x.add_argument("--ra", default="nghe-thu")
    ts = p.parse_args()
    if ts.lenh != "tach" and not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        sys.exit("Máy chưa có ffmpeg. Trên Mac có Homebrew thì chạy: brew install ffmpeg. Máy khác xem https://ffmpeg.org/download.html")
    {"tach": lenh_tach, "doc": lenh_doc, "ghep": lenh_ghep, "tron": lenh_tron, "do": lenh_do, "so": lenh_so}[ts.lenh](ts)


if __name__ == "__main__":
    main()
