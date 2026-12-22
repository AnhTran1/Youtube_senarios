#!/usr/bin/env python3
"""Đo kịch bản YouTube: thời lượng từng phần, chỗ dễ mất người xem, và tách riêng lời đọc.

  python3 do_kich_ban.py kich-ban.md --muc-tieu 8:00
  python3 do_kich_ban.py kich-ban.md --ghi-moc --loi-doc loi-doc.txt

Quy ước trong phần "## Kịch bản" của file:
  ### Tên phần           mở một phần mới
  > ...                  hình ảnh, âm thanh, chữ trên màn hình: không đọc, không tính giờ
  > [không lời 5s] ...   đoạn không có lời, cộng 5 giây
  [ĐIỀN 10s: ...]        chỗ người làm video tự kể, cộng 10 giây (không ghi số thì tính 8)
  dòng thường            lời đọc

Chỉ dùng thư viện chuẩn, Python 3.8 trở lên.
"""
import argparse
import re
import sys
import unicodedata

# Tính trên cả video, gồm nhạc và quãng nghỉ. Trung vị đo được ở 8 video Việt top view tháng 12/2026
# là khoảng 220 tiếng/phút (thấp nhất 184, cao nhất 310).
TOC_DO = {"vi": 220, "en": 150}
# Shorts nói nhanh hơn hẳn: 5 Shorts Việt từ 1,8 triệu view trở lên đo được 262 đến 325 tiếng/phút, trung vị 265.
# Tiếng Anh mới đo một Short (239 từ/phút) nên đặt thấp hơn cho dễ đọc.
TOC_DO_SHORTS = {"vi": 265, "en": 200}
SHORTS_TOI_DA = 180  # giây
VIET_LIEN = {"ja", "zh", "th", "lo", "km", "my"}  # các tiếng viết liền không có dấu cách, đếm từ sẽ ra số vô nghĩa

# Quãng dài nhất chấp nhận được giữa hai lần đặt câu hỏi hoặc đổi hướng, tính bằng giây.
# Đo ở video giải thích top view tháng 12/2026: thường khoảng 20 giây, 90% dưới 60 giây.
# Video kể chuyện có thật giãn hơn (90% dưới 150 giây) vì bản thân câu chuyện đã kéo người xem.
NGUONG_DAI, NGUONG_SHORTS = 60, 12

DOI_HUONG = re.compile(
    r"\?|\b(?:nhưng|thế mà|vậy mà|ấy thế|hóa ra|hoá ra|cho đến khi|cho tới khi|ngược lại|vấn đề là|trừ khi|"
    r"không phải|khoan|bất ngờ|but|until|turns out|except|yet|instead|however)\b", re.I)
CHAO_HOI = re.compile(
    r"xin chào|chào mừng|chào (?:các )?bạn|chào mọi người|quay trở lại|đăng ký kênh|(?:nhấn|bấm) (?:nút )?(?:đăng ký|like)|"
    r"hôm nay (?:mình|tôi|chúng ta|chúng mình) sẽ|trong video (?:này|hôm nay)|welcome back|in this video|hey guys", re.I)
BAO_HET = re.compile(r"tóm lại|tổng kết lại|vậy là (?:chúng ta|mình)|như vậy là chúng ta|cảm ơn (?:các )?bạn đã|"
                     r"hẹn gặp lại|in conclusion|thanks for watching", re.I)
VAN_MAY = re.compile(
    r"(?:hãy )?cùng (?:mình |tôi |nhau )?(?:khám phá|tìm hiểu)|không chỉ [^.!?]{1,70} mà còn|"
    r"trong (?:thế giới|thời đại|xã hội|bối cảnh|cuộc sống) [^.!?]{0,20}ngày nay|điều (?:thú vị|đáng kinh ngạc|đặc biệt) là|"
    r"không thể phủ nhận|đóng vai trò (?:quan trọng|then chốt)|bức tranh toàn cảnh", re.I)


def tieng_cua_so(n):
    """Số tiếng khi đọc một số nguyên: 1975 -> 7 (một nghìn chín trăm bảy mươi lăm)."""
    if n == 0:
        return 1
    nhom = []
    while n:
        n, g = divmod(n, 1000)
        nhom.append(g)
    tong = 0
    for i in range(len(nhom) - 1, -1, -1):
        if not nhom[i]:
            continue
        tram, du = divmod(nhom[i], 100)
        co_tram = tram or i < len(nhom) - 1  # nhóm sau luôn đọc đủ "không trăm"
        tong += 2 if co_tram else 0
        if 0 < du < 10:
            tong += 2 if co_tram else 1  # "linh năm"
        elif du:
            tong += 1 if du == 10 else 2 if du < 20 or du % 10 == 0 else 3
        tong += 1 if i else 0  # nghìn, triệu, tỷ
    return tong


def dem(van_ban, ngon_ngu):
    """Số tiếng (tiếng Việt) hoặc số từ (ngôn ngữ khác)."""
    if ngon_ngu != "vi":
        return len(re.findall(r"[^\W_]+(?:['’.,]\w+)*", van_ban))
    khong_dau = "".join(c for c in unicodedata.normalize("NFD", van_ban.lower()) if not unicodedata.combining(c))
    tong = 0
    for tu in re.findall(r"\d+(?:[.,]\d+)*|[^\W\d_]+|[%°]", khong_dau):
        if tu[0].isdigit():
            if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+|\d+", tu):
                tong += tieng_cua_so(int(re.sub(r"\D", "", tu)))
            else:
                nguyen, _, le = re.sub(",", ".", tu).partition(".")
                tong += tieng_cua_so(int(nguyen)) + 1 + tieng_cua_so(int(re.sub(r"\D", "", le)))
        elif tu == "%":
            tong += 2
        else:
            # Mỗi tiếng Việt có đúng một cụm nguyên âm, nên từ có nhiều cụm là từ nước ngoài.
            cum = len(re.findall(r"[aeiouy]+", tu))
            tong += max(1, cum - (cum > 1 and bool(re.search(r"[^aeiouyl]e$", tu))))
    return tong


def giay_cua(chuoi):
    giay = 0
    for x in chuoi.split(":"):
        giay = giay * 60 + int(x)
    return giay


def dong_ho(giay):
    giay = int(round(giay))
    return f"{giay // 60}:{giay % 60:02d}"


def doc_kich_ban(dong):
    """Trả về danh sách phần. Mỗi phần có tên, số dòng tiêu đề, lời đọc và số giây không lời."""
    dau = next((i for i, d in enumerate(dong) if re.match(r"##\s.*(?:kịch bản|script)", d, re.I)), None)
    cuoi = len(dong)
    if dau is not None:
        cuoi = next((i for i in range(dau + 1, len(dong)) if re.match(r"##?\s", dong[i])), cuoi)
    cac_phan = [{"ten": "(chưa đặt tên)", "dong": None, "loi": [], "khong_loi": 0, "dien": 0}]
    for i in range(0 if dau is None else dau + 1, cuoi):
        d = dong[i].strip()
        phan = cac_phan[-1]
        if d.startswith("#"):
            ten = re.sub(r"^\W*\d+:\d\d(?:\s*[-–—]\s*\d+:\d\d)?\W*", "", d.lstrip("# "))
            cac_phan.append({"ten": ten, "dong": i, "loi": [], "khong_loi": 0, "dien": 0})
        elif d.startswith(">"):
            phan["khong_loi"] += sum(map(int, re.findall(r"\[không lời\s*(\d+)\s*s", d, re.I)))
        elif d and not d.startswith(("|", "<!--")) and not re.fullmatch(r"[-*_]{3,}", d):
            for so in re.findall(r"\[ĐIỀN\s*(\d*)[^\]]*\]", d, re.I):
                phan["khong_loi"] += int(so or 8)
                phan["dien"] += 1
            phan["loi"].append(re.sub(r"[*_`]+|^[-+]\s+", "", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", d)))
    return [p for p in cac_phan if p["loi"] or p["khong_loi"]]


def doc_tieu_de(dong):
    """Các tiêu đề ở cột đầu của bảng trong phần '## Tiêu đề ...'."""
    dau = next((i for i, d in enumerate(dong) if re.match(r"##\s.*tiêu đề", d, re.I)), len(dong))
    cot_dau = []
    for d in dong[dau + 1:]:
        if d.startswith("#"):
            break
        if d.strip().startswith("|"):
            cot_dau.append(re.sub(r"[*_`]", "", d.strip()[1:].split("|")[0]).strip())
    return [t for t in cot_dau[1:] if t.strip("-: ")]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--muc-tieu", help="thời lượng mong muốn, ví dụ 8:00 hoặc 0:45")
    p.add_argument("--ngon-ngu", default="vi", help="vi (đếm tiếng) hoặc en và ngôn ngữ khác (đếm từ)")
    p.add_argument("--toc-do", type=int, help=f"số tiếng hoặc số từ mỗi phút của người đọc (mặc định tiếng Việt: video dài "
                   f"{TOC_DO['vi']}, Shorts {TOC_DO_SHORTS['vi']})")
    p.add_argument("--nguong", type=int, help=f"số giây tối đa giữa hai lần đổi hướng (mặc định {NGUONG_DAI}, "
                   f"Shorts {NGUONG_SHORTS}; video kể chuyện nên dùng 150)")
    p.add_argument("--ghi-moc", action="store_true", help="ghi mốc thời gian đã tính vào tiêu đề từng phần trong file")
    p.add_argument("--loi-doc", help="xuất riêng lời đọc ra file, để đọc thu âm hoặc dùng giọng máy")
    ts = p.parse_args()
    ts.ngon_ngu = re.split(r"[-_]", ts.ngon_ngu.lower())[0]
    if ts.ngon_ngu in VIET_LIEN:
        sys.exit("Tiếng này viết liền không có dấu cách nên không đếm được số từ. Đọc to cả bài rồi bấm giờ.")

    with open(ts.file, encoding="utf-8-sig") as f:
        dong = unicodedata.normalize("NFC", f.read()).splitlines()
    cac_phan = doc_kich_ban(dong)
    if not cac_phan:
        sys.exit("Không thấy lời đọc nào. Lời đọc phải là dòng thường nằm dưới tiêu đề '## Kịch bản'.")
    don_vi = "tiếng" if ts.ngon_ngu == "vi" else "từ"
    # Là Shorts khi mục tiêu không quá 3 phút. Không cho mục tiêu thì ước lượng từ độ dài kịch bản.
    toc_do_dai = TOC_DO.get(ts.ngon_ngu, 150)
    uoc_luong = sum(ph["khong_loi"] + dem(re.sub(r"\[ĐIỀN[^\]]*\]", "", " ".join(ph["loi"]), flags=re.I), ts.ngon_ngu)
                    * 60 / toc_do_dai for ph in cac_phan)
    la_shorts = (giay_cua(ts.muc_tieu) if ts.muc_tieu else uoc_luong) <= SHORTS_TOI_DA
    toc_do = ts.toc_do or (TOC_DO_SHORTS.get(ts.ngon_ngu, 200) if la_shorts else toc_do_dai)

    # Tính mốc từng phần và từng câu
    luc, cau_theo_gio = 0.0, []
    print(f"| Mốc | Phần | {don_vi.capitalize()} | Dài |\n|---|---|---|---|")
    for phan in cac_phan:
        phan["luc"], tong = luc, 0
        for cau in re.split(r"(?<=[.!?…])[\"”’)]*\s+", " \n".join(phan["loi"])):
            cau = re.sub(r"\[ĐIỀN[^\]]*\]", "", cau, flags=re.I).strip()
            n = dem(cau, ts.ngon_ngu) if cau else 0
            if n:
                cau_theo_gio.append((luc + tong * 60 / toc_do, n, cau))
                tong += n
        dai = tong * 60 / toc_do + phan["khong_loi"]
        print(f"| {dong_ho(luc)} | {phan['ten']} | {tong} | {dai:.0f}s |")
        luc += dai
    tong_tieng = sum(n for _, n, _ in cau_theo_gio)
    print(f"\nTổng: {tong_tieng} {don_vi}, khoảng {dong_ho(luc)} ở tốc độ {toc_do} {don_vi}/phút"
          f"{' (nhịp Shorts)' if la_shorts and not ts.toc_do else ''}.")
    if ts.ngon_ngu not in TOC_DO and not ts.toc_do:
        print("Tốc độ này mượn của tiếng Anh. Đọc to một đoạn, bấm giờ, rồi chạy lại với --toc-do là số từ đọc được mỗi phút.")

    if ts.muc_tieu:
        lech = (luc - giay_cua(ts.muc_tieu)) * toc_do / 60
        if abs(lech) <= 0.1 * giay_cua(ts.muc_tieu) * toc_do / 60:
            print(f"Đạt mục tiêu {ts.muc_tieu} (sai số dưới 10%).")
        else:
            print(f"Lệch mục tiêu {ts.muc_tieu}: cần {'cắt' if lech > 0 else 'thêm'} khoảng {abs(lech):.0f} {don_vi}.")

    if tieu_de := doc_tieu_de(dong):
        print(f"Tiêu đề dài {', '.join(str(len(t)) for t in tieu_de)} ký tự.")

    # Những gì nên đọc lại
    moc_hook = 3 if la_shorts else 15
    hook = " ".join(c for g, _, c in cau_theo_gio if g < moc_hook)
    print(f"\nNgười xem nghe trong {moc_hook} giây đầu:\n  {hook}\n\nNên đọc lại (gợi ý, không phải luật):")
    ghi_chu = []
    for t in tieu_de:
        if len(t) > 100:
            ghi_chu.append(f"Tiêu đề “{t[:40]}…” dài {len(t)} ký tự, YouTube chỉ nhận tối đa 100.")
        elif len(t) > 70:
            ghi_chu.append(f"Tiêu đề “{t[:40]}…” dài {len(t)} ký tự, điện thoại có thể cắt phần sau. Xem cụm gây tò mò đã nằm ở nửa đầu chưa.")
    if m := CHAO_HOI.search(" ".join(c for g, _, c in cau_theo_gio if g < 30)):
        ghi_chu.append(f"Có lời chào hoặc giới thiệu trong 30 giây đầu: “{m[0]}”.")
    nguong = ts.nguong or (NGUONG_SHORTS if la_shorts else NGUONG_DAI)
    bat_dau, dau_cau = 0.0, cau_theo_gio[0][2] if cau_theo_gio else ""
    for g, n, cau in cau_theo_gio + [(luc, 0, "?")]:
        if DOI_HUONG.search(cau):
            if g - bat_dau > nguong:
                ghi_chu.append(f"{dong_ho(bat_dau)} đến {dong_ho(g)}: {g - bat_dau:.0f} giây không có câu hỏi hay cú đổi hướng, bắt đầu từ “{dau_cau[:60]}…”")
            bat_dau, dau_cau = g + n * 60 / toc_do, ""
        elif not dau_cau:
            dau_cau = cau
    dai = sorted((x for x in cau_theo_gio if x[1] > 32), key=lambda x: -x[1])
    for g, n, cau in dai[:4]:
        ghi_chu.append(f"{dong_ho(g)}: câu dài {n} {don_vi}, khó đọc một hơi: “{cau[:60]}…”")
    if len(dai) > 4:
        ghi_chu.append(f"Và {len(dai) - 4} câu dài khác trên 32 {don_vi}.")
    for g, _, cau in cau_theo_gio:
        if m := VAN_MAY.search(cau):
            ghi_chu.append(f"{dong_ho(g)}: nghe như văn máy: “{m[0][:60]}”.")
        if g > 0.8 * luc and (m := BAO_HET.search(cau)):
            ghi_chu.append(f"{dong_ho(g)}: “{m[0]}” báo hiệu sắp hết, người xem sẽ thoát sớm.")
    if so_dien := sum(x["dien"] for x in cac_phan):
        ghi_chu.append(f"Còn {so_dien} chỗ [ĐIỀN] người làm video phải tự bổ sung.")
    if 420 <= luc < 480:
        ghi_chu.append("Chưa tới 8 phút nên chưa bật được quảng cáo giữa video. Nếu kênh kiếm tiền từ quảng cáo thì thêm một "
                       "chi tiết thật đáng nghe, đừng kéo dài cho đủ giờ.")
    if la_shorts and luc > SHORTS_TOI_DA:
        ghi_chu.append("Dài hơn 3 phút thì YouTube không coi là Shorts nữa.")
    elif la_shorts and luc > 60:
        ghi_chu.append("Dài hơn 1 phút: nhạc bị khiếu nại bản quyền sẽ khiến Shorts bị chặn toàn cầu, nên dùng nhạc sạch.")
    print("\n".join(f"- {x}" for x in ghi_chu) or "- Không có gì nổi cộm.")

    if ts.ghi_moc:
        for phan in cac_phan:
            if phan["dong"] is not None:
                cap = re.match(r"#+", dong[phan["dong"]].strip())[0]
                dong[phan["dong"]] = f"{cap} [{dong_ho(phan['luc'])}] {phan['ten']}"
        with open(ts.file, "w", encoding="utf-8") as f:
            f.write("\n".join(dong) + "\n")
        print(f"\nĐã ghi mốc thời gian vào {ts.file}")
    if ts.loi_doc:
        with open(ts.loi_doc, "w", encoding="utf-8") as f:
            # Bỏ chỗ [ĐIỀN], nếu không giọng máy sẽ đọc to cả câu hướng dẫn trong đó.
            loi = ([re.sub(r"\s*\[ĐIỀN[^\]]*\]", "", d, flags=re.I).strip() for d in x["loi"]] for x in cac_phan)
            f.write("\n\n".join("\n".join(filter(None, d)) for d in loi if any(d)) + "\n")
        print(f"\nĐã xuất lời đọc ra {ts.loi_doc}" + (f". File này chưa có {so_dien} đoạn [ĐIỀN]: điền vào kịch bản rồi xuất lại." if so_dien else ""))


if __name__ == "__main__":
    main()
