#!/usr/bin/env python3
"""Đổi khung giờ nên đăng ở nước của người xem sang giờ Việt Nam, có tính giờ mùa hè.

Ví dụ:
  python3 gio_dang.py US
  python3 gio_dang.py US GB DE --xong "2026-12-25 20:00" --han 2026-12-27
  python3 gio_dang.py "Hàn Quốc" --loai shorts

Nước đầu tiên là nước chính, khung giờ tính theo nước đó. Các nước sau chỉ để xem lúc đó ở họ là mấy giờ.
Khung giờ là mốc khởi đầu cho kênh chưa có số liệu, lấy từ hai nghiên cứu ghi trong references/dang-video.md.
Kênh đã có báo cáo "Thời điểm khán giả xem YouTube" thì theo báo cáo đó.

Chỉ dùng thư viện chuẩn, Python 3.8 trở lên.
"""
import argparse
import sys
from datetime import date, datetime, timedelta, timezone

sys.dont_write_bytecode = True
from top_video import NUOC, ma_nuoc, ten_nuoc  # noqa: E402

VN = 7
CHO_TOI_DA = 12  # giờ. Quy ước của skill: trend đang lên mà phải chờ lâu hơn thế thì đăng luôn
THU = ["thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật"]

# Mã nước: thành phố đại diện, số giờ lệch với giờ quốc tế, luật giờ mùa hè. Nước rộng thì lấy nơi đông dân nhất.
# Luật đổi giờ xem ngày 23/12/2026. Mỹ và châu Âu đều đang bàn bỏ đổi giờ, nên thấy lệch một tiếng thì xem lại chỗ này.
MUI_GIO = {"VN": ("Hà Nội", 7, ""), "US": ("New York", -5, "MY"), "CA": ("Toronto", -5, "MY"), "GB": ("London", 0, "AU_CHAU"),
           "FR": ("Paris", 1, "AU_CHAU"), "DE": ("Berlin", 1, "AU_CHAU"), "ES": ("Madrid", 1, "AU_CHAU"), "IT": ("Rome", 1, "AU_CHAU"),
           "AU": ("Sydney", 10, "UC"), "EG": ("Cairo", 2, "AI_CAP"), "RU": ("Moskva", 3, ""), "TR": ("Istanbul", 3, ""),
           "SA": ("Riyadh", 3, ""), "JP": ("Tokyo", 9, ""), "KR": ("Seoul", 9, ""), "TW": ("Đài Bắc", 8, ""), "HK": ("Hồng Kông", 8, ""),
           "SG": ("Singapore", 8, ""), "MY": ("Kuala Lumpur", 8, ""), "PH": ("Manila", 8, ""), "TH": ("Bangkok", 7, ""),
           "ID": ("Jakarta", 7, ""), "KH": ("Phnom Penh", 7, ""), "LA": ("Viêng Chăn", 7, ""), "IN": ("Delhi", 5.5, ""),
           "PK": ("Karachi", 5, ""), "BD": ("Dhaka", 6, ""), "BR": ("São Paulo", -3, ""), "MX": ("Mexico City", -6, "")}


def ngay_thu(nam, thang, thu, lan):
    """Ngày 'thứ X' lần thứ mấy trong tháng, lan = -1 là lần cuối. thu: 0 là thứ Hai, 6 là Chủ nhật."""
    if lan > 0:
        dau = date(nam, thang, 1)
        return dau + timedelta(days=(thu - dau.weekday()) % 7 + 7 * (lan - 1))
    cuoi = date(nam + thang // 12, thang % 12 + 1, 1) - timedelta(days=1)
    return cuoi - timedelta(days=(cuoi.weekday() - thu) % 7)


def lech_gio(ma, ngay):
    """Số giờ lệch với giờ quốc tế ở nước đó, tính vào ban ngày của ngày đó."""
    _, goc, luat = MUI_GIO[ma]
    nam = ngay.year
    he = {"": lambda: False,
          "MY": lambda: ngay_thu(nam, 3, 6, 2) <= ngay < ngay_thu(nam, 11, 6, 1),
          "AU_CHAU": lambda: ngay_thu(nam, 3, 6, -1) <= ngay < ngay_thu(nam, 10, 6, -1),
          "UC": lambda: ngay < ngay_thu(nam, 4, 6, 1) or ngay >= ngay_thu(nam, 10, 6, 1),
          "AI_CAP": lambda: ngay_thu(nam, 4, 4, -1) <= ngay <= ngay_thu(nam, 10, 3, -1)}[luat]()
    return goc + he


def sang_vn(luc, ma):
    return luc + timedelta(hours=VN - lech_gio(ma, luc.date()))


def tu_vn(luc, ma):
    # Đoán ngày ở nước đó bằng giờ gốc trước, rồi mới tra giờ mùa hè theo đúng ngày ấy.
    ngay = (luc + timedelta(hours=MUI_GIO[ma][1] - VN)).date()
    return luc + timedelta(hours=lech_gio(ma, ngay) - VN)


def khung_gio(thu, loai):
    """Khung giờ nên đăng, theo giờ của người xem."""
    if loai == "shorts":
        return (16, 19) if thu == 4 else (18, 20)
    return (9, 11) if thu >= 5 else (14, 16)


def cac_khung(ma, loai, xong, het):
    """Các khung (bắt đầu, kết thúc) theo giờ Việt Nam, từ lúc video xong tới hết hạn."""
    ngay, ra = tu_vn(xong, ma).date(), []
    while True:
        dau, cuoi = (sang_vn(datetime(ngay.year, ngay.month, ngay.day, g), ma) for g in khung_gio(ngay.weekday(), loai))
        if dau >= het:
            return ra
        if cuoi > xong:
            ra.append((max(dau, xong), min(cuoi, het)))
        ngay += timedelta(days=1)


def ghi_luc(dau, cuoi):
    """'21:00 đến 23:00 thứ Bảy 26/12'"""
    ngay = f"{THU[dau.weekday()]} {dau:%d/%m}"
    if cuoi.date() == dau.date():
        return f"{dau:%H:%M} đến {cuoi:%H:%M} {ngay}"
    return f"{dau:%H:%M} {ngay} đến {cuoi:%H:%M} hôm sau"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("nuoc", nargs="+", help="mã hay tên nước của người xem, nước chính đứng đầu")
    p.add_argument("--loai", choices=["dai", "shorts"], default="dai")
    p.add_argument("--xong", type=datetime.fromisoformat, help='lúc video sẵn sàng, giờ Việt Nam, dạng "2026-12-25 20:00" (mặc định: bây giờ)')
    p.add_argument("--han", type=date.fromisoformat, help="ngày cuối nên đăng để kịp trend, giờ Việt Nam (mặc định: ba ngày sau khi xong)")
    ts = p.parse_args()

    cac_ma = list(dict.fromkeys(ma_nuoc(n) for n in ts.nuoc))
    la = [m for m in cac_ma if m not in MUI_GIO]
    if la:
        sys.exit(f"Chưa có múi giờ của: {', '.join(la)}. Các nước dùng được: "
                 + ", ".join(f"{ten_nuoc(m)} ({m})" for m in NUOC if m in MUI_GIO))
    # Tính từ giờ quốc tế để không phụ thuộc múi giờ của máy đang chạy.
    xong = (ts.xong or datetime.now(timezone.utc) + timedelta(hours=VN)).replace(second=0, microsecond=0, tzinfo=None)
    han = ts.han or xong.date() + timedelta(days=3)
    if han < xong.date():
        sys.exit(f"Hạn đăng {han:%d/%m/%Y} đã qua trước khi video xong ({xong:%d/%m/%Y}). Trend này coi như muộn, xem lại ý tưởng.")

    chinh = cac_ma[0]
    print(f"{'Shorts' if ts.loai == 'shorts' else 'Video dài'} cho người xem ở {ten_nuoc(chinh)}. "
          f"Video xong {xong:%H:%M} {THU[xong.weekday()]} {xong:%d/%m}, hạn đăng hết ngày {han:%d/%m}.\n")
    khung = cac_khung(chinh, ts.loai, xong, datetime(han.year, han.month, han.day) + timedelta(days=1))[:4]
    if not khung:
        print("Không còn khung giờ nào trước hạn. Đăng ngay khi video xong: kịp trend quan trọng hơn đúng giờ.")
        return
    print("| Đăng lúc (giờ Việt Nam) | " + " | ".join(f"Giờ ở {ten_nuoc(m)} ({MUI_GIO[m][0]})" for m in cac_ma) + " |")
    print("|---" * (len(cac_ma) + 1) + "|")
    for dau, cuoi in khung:
        print(f"| {ghi_luc(dau, cuoi)} | " + " | ".join(ghi_luc(tu_vn(dau, m), tu_vn(cuoi, m)) for m in cac_ma) + " |")
    cho = (khung[0][0] - xong).total_seconds() / 3600
    print(f"\nNên chọn khung đầu tiên: {khung[0][0]:%H:%M} {THU[khung[0][0].weekday()]} {khung[0][0]:%d/%m}, giờ Việt Nam.")
    if cho > CHO_TOI_DA:
        print(f"Khung này phải chờ {cho:.0f} giờ. Trend đang lên thì đừng chờ, đăng luôn khi video xong.")


if __name__ == "__main__":
    main()
