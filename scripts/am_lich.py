# -*- coding: utf-8 -*-
"""Đổi ngày âm lịch Việt Nam sang dương lịch. Tác giả: tuebc.
Thuật toán thiên văn của Hồ Ngọc Đức (tính điểm sóc và trung khí), múi giờ +7 (giờ Hà Nội).
Lưu ý: lịch Việt (+7) và lịch Trung Quốc (+8) có vài năm lệch nhau, nên KHÔNG dùng thư viện lịch Trung Quốc.
Dùng: am_sang_duong(ngay, thang, nam_am, nhuan=False) -> datetime.date
"""
import datetime, math

TZ = 7.0

def _jd_from_date(dd, mm, yy):
    a = (14 - mm) // 12
    y = yy + 4800 - a
    m = mm + 12 * a - 3
    jd = dd + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045
    if jd < 2299161:
        jd = dd + (153 * m + 2) // 5 + 365 * y + y // 4 - 32083
    return jd

def _date_from_jd(jd):
    return datetime.date.fromordinal(jd - 1721425)

def _new_moon(k):
    T = k / 1236.85
    T2, T3 = T * T, T * T * T
    dr = math.pi / 180
    Jd1 = 2415020.75933 + 29.53058868 * k + 0.0001178 * T2 - 0.000000155 * T3
    Jd1 += 0.00033 * math.sin((166.56 + 132.87 * T - 0.009173 * T2) * dr)
    M = 359.2242 + 29.10535608 * k - 0.0000333 * T2 - 0.00000347 * T3
    Mpr = 306.0253 + 385.81691806 * k + 0.0107306 * T2 + 0.00001236 * T3
    F = 21.2964 + 390.67050646 * k - 0.0016528 * T2 - 0.00000239 * T3
    C1 = (0.1734 - 0.000393 * T) * math.sin(M * dr) + 0.0021 * math.sin(2 * dr * M)
    C1 -= 0.4068 * math.sin(Mpr * dr) - 0.0161 * math.sin(dr * 2 * Mpr)
    C1 -= 0.0004 * math.sin(dr * 3 * Mpr)
    C1 += 0.0104 * math.sin(dr * 2 * F) - 0.0051 * math.sin(dr * (M + Mpr))
    C1 -= 0.0074 * math.sin(dr * (M - Mpr)) + 0.0004 * math.sin(dr * (2 * F + M))
    C1 -= 0.0004 * math.sin(dr * (2 * F - M)) - 0.0006 * math.sin(dr * (2 * F + Mpr))
    C1 += 0.0010 * math.sin(dr * (2 * F - Mpr)) + 0.0005 * math.sin(dr * (2 * Mpr + M))
    if T < -11:
        deltat = 0.001 + 0.000839 * T + 0.0002261 * T2 - 0.00000845 * T3 - 0.000000081 * T * T3
    else:
        deltat = -0.000278 + 0.000265 * T + 0.000262 * T2
    return Jd1 + C1 - deltat

def _sun_longitude(jdn):
    T = (jdn - 2451545.0) / 36525
    T2 = T * T
    dr = math.pi / 180
    M = 357.52910 + 35999.05030 * T - 0.0001559 * T2 - 0.00000048 * T * T2
    L0 = 280.46645 + 36000.76983 * T + 0.0003032 * T2
    DL = (1.914600 - 0.004817 * T - 0.000014 * T2) * math.sin(dr * M)
    DL += (0.019993 - 0.000101 * T) * math.sin(dr * 2 * M) + 0.000290 * math.sin(dr * 3 * M)
    L = (L0 + DL) * dr
    L -= math.pi * 2 * int(L / (math.pi * 2))
    if L < 0:
        L += 2 * math.pi
    return L

def _new_moon_day(k):
    return int(_new_moon(k) + 0.5 + TZ / 24)

def _sun_lon_day(jdn):
    return int(_sun_longitude(jdn - 0.5 - TZ / 24) / math.pi * 6)

def _lunar_month11(yy):
    off = _jd_from_date(31, 12, yy) - 2415021
    k = int(off / 29.530588853)
    nm = _new_moon_day(k)
    if _sun_lon_day(nm) >= 9:
        nm = _new_moon_day(k - 1)
    return nm

def _leap_month_offset(a11):
    k = int((a11 - 2415021.076998695) / 29.530588853 + 0.5)
    i = 1
    arc = _sun_lon_day(_new_moon_day(k + i))
    while True:
        last = arc
        i += 1
        arc = _sun_lon_day(_new_moon_day(k + i))
        if not (arc != last and i < 14):
            break
    return i - 1

def am_sang_duong(ngay, thang, nam, nhuan=False):
    if thang < 11:
        a11, b11 = _lunar_month11(nam - 1), _lunar_month11(nam)
    else:
        a11, b11 = _lunar_month11(nam), _lunar_month11(nam + 1)
    k = int(0.5 + (a11 - 2415021.076998695) / 29.530588853)
    off = thang - 11
    if off < 0:
        off += 12
    if b11 - a11 > 365:
        leap_off = _leap_month_offset(a11)
        leap_month = leap_off - 2
        if leap_month < 0:
            leap_month += 12
        if nhuan and thang != leap_month:
            raise ValueError("tháng này không nhuận")
        if nhuan or off >= leap_off:
            off += 1
    month_start = _new_moon_day(k + off)
    return _date_from_jd(month_start + ngay - 1)

def so_ngay_thang(thang, nam):
    """Số ngày của tháng âm (29 hoặc 30): dùng khi giỗ ngày 30 mà năm ấy tháng thiếu."""
    a = am_sang_duong(1, thang, nam)
    nxt = am_sang_duong(1, thang + 1, nam) if thang < 12 else am_sang_duong(1, 1, nam + 1)
    return (nxt - a).days
