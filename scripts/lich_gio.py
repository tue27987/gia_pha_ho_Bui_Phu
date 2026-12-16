# -*- coding: utf-8 -*-
"""Lịch giỗ: đổi ngày giỗ âm (cột NgayGioAm, dạng "13/8") sang dương, xuất file .ics. Tác giả: tuebc.
Cách chạy riêng: python scripts/lich_gio.py data.json out/lich-gio.ics
Quy ước: giỗ ngày 30 mà năm ấy tháng thiếu (29 ngày) thì làm vào ngày 29. Tháng nhuận: giỗ theo tháng thường.
"""
import datetime, re, sys, json
from am_lich import am_sang_duong, so_ngay_thang

VN = datetime.timezone(datetime.timedelta(hours=7))
SO_NAM = 5  # sinh lịch cho 5 năm tới; trang dựng lại mỗi đêm nên luôn đủ

def doc_ngay_am(s):
    m = re.match(r"\s*(\d{1,2})\s*/\s*(\d{1,2})", s or "")
    if not m: return None
    d, t = int(m.group(1)), int(m.group(2))
    return (d, t) if 1 <= d <= 30 and 1 <= t <= 12 else None

def ngay_duong(d, t, nam_am):
    d2 = min(d, so_ngay_thang(t, nam_am)) if d >= 29 else d
    return am_sang_duong(d2, t, nam_am)

def danh_sach(people, hom_nay=None):
    """Mọi lần giỗ từ hôm nay đến SO_NAM năm sau, đã sắp theo ngày."""
    hom_nay = hom_nay or datetime.datetime.now(VN).date()
    out = []
    for p in people:
        da = doc_ngay_am(p.get("NgayGioAm"))
        if not da or p.get("TrangThai") == "Còn sống": continue
        for nam in range(hom_nay.year - 1, hom_nay.year + SO_NAM + 1):
            dd = ngay_duong(da[0], da[1], nam)
            if hom_nay <= dd <= hom_nay.replace(year=hom_nay.year + SO_NAM):
                out.append(dict(id=p["ID"], ten=p["HoTen"], am=f"{da[0]}/{da[1]}", duong=dd, doi=p.get("DoiTheoSach", "")))
    return sorted(out, key=lambda x: (x["duong"], x["id"]))

def _fold(line):
    b = line.encode("utf-8"); parts = []
    while len(b) > 74:
        cut = 74
        while (b[cut] & 0xC0) == 0x80: cut -= 1   # không cắt giữa ký tự tiếng Việt
        parts.append(b[:cut]); b = b[cut:]
    parts.append(b)
    return "\r\n ".join(x.decode("utf-8") for x in parts)

def _esc(s): return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")

def viet_ics(ds, path, url_trang=""):
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//tuebc//Gia pha ho Bui Phu//VI", "CALSCALE:GREGORIAN",
         "METHOD:PUBLISH", "X-WR-CALNAME:Giỗ họ Bùi Phú", "X-WR-TIMEZONE:Asia/Ho_Chi_Minh",
         "REFRESH-INTERVAL;VALUE=DURATION:P1D", "X-PUBLISHED-TTL:P1D"]
    for g in ds:
        d = g["duong"]; d1 = d + datetime.timedelta(days=1)
        mo_ta = f"Ngày {g['am']} âm lịch" + (f" · đời {g['doi']}" if g["doi"] else "") + (f"\nXem trên phả đồ: {url_trang}#{g['id']}" if url_trang else "")
        L += ["BEGIN:VEVENT", f"UID:{g['id']}-{d.isoformat()}@giapha-buiphu", f"DTSTAMP:{now}",
              f"DTSTART;VALUE=DATE:{d:%Y%m%d}", f"DTEND;VALUE=DATE:{d1:%Y%m%d}",
              _fold("SUMMARY:" + _esc("Giỗ cụ " + g["ten"])), _fold("DESCRIPTION:" + _esc(mo_ta)), "TRANSP:TRANSPARENT",
              "BEGIN:VALARM", "ACTION:DISPLAY", _fold("DESCRIPTION:" + _esc("Mai là giỗ cụ " + g["ten"])), "TRIGGER:-PT15H", "END:VALARM",
              "END:VEVENT"]
    L.append("END:VCALENDAR")
    open(path, "w", encoding="utf-8", newline="").write("\r\n".join(L) + "\r\n")

if __name__ == "__main__":
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    ds = danh_sach(d["people"])
    viet_ics(ds, sys.argv[2])
    print(f"Lịch giỗ: {len(ds)} lần giỗ trong {SO_NAM} năm tới -> {sys.argv[2]}")
