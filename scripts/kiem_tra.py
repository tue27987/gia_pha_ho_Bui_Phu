# -*- coding: utf-8 -*-
"""Cửa kiểm tra: dữ liệu có lỗi thì DỪNG, không đăng trang. Tác giả: tuebc.
Cách chạy:  python scripts/kiem_tra.py data.json   (thoát mã 1 nếu có lỗi nghiêm trọng)
"""
import json, re, sys
from collections import Counter

d = json.load(open(sys.argv[1], encoding="utf-8"))
P, M = d["people"], d["marriages"]
ids = {p.get("ID", ""): p for p in P}
loi, canh_bao = [], []

# 1. Mã ID: đúng mẫu BP-0000, không trùng
for p in P:
    if not re.fullmatch(r"BP-\d{4}", p.get("ID", "")):
        loi.append(f"Mã sai mẫu: '{p.get('ID','')}' ({p.get('HoTen','')}) — mã phải dạng BP-0123")
for k, n in Counter(p.get("ID", "") for p in P).items():
    if n > 1: loi.append(f"Trùng mã {k}: {n} dòng")
# 2. Họ tên không trống
for p in P:
    if not p.get("HoTen"): loi.append(f"{p.get('ID')}: thiếu Họ tên")
# 3. Cha/Mẹ phải tồn tại, không tự làm cha mình
for p in P:
    for f in ("ChaID", "MeID"):
        v = p.get(f, "")
        if v and v not in ids: loi.append(f"{p['ID']} {p.get('HoTen')}: {f} = {v} không có trong sổ")
        if v and v == p.get("ID"): loi.append(f"{p['ID']}: {f} trỏ vào chính mình")
# 4. Không có vòng lặp tổ tiên
def vong(pid):
    seen, cur = set(), ids.get(pid)
    while cur:
        par = cur.get("ChaID") or cur.get("MeID")
        if not par or par not in ids: return False
        if par in seen or par == pid: return True
        seen.add(par); cur = ids[par]
    return False
vl = [p for p in P if vong(p["ID"])]
for p in vl[:5]: loi.append(f"{p['ID']} {p.get('HoTen')}: vòng lặp tổ tiên (cha/mẹ trỏ ngược xuống con cháu)")
if len(vl) > 5: loi.append(f"... và {len(vl)-5} người khác bị ảnh hưởng bởi cùng vòng lặp")
# 5. Hôn nhân trỏ đúng người
for m in M:
    for f in ("ChongID", "VoID"):
        if m.get(f) and m[f] not in ids: loi.append(f"HonNhan: {f} = {m[f]} không có trong sổ")
# 6. Giá trị danh mục (chỉ cảnh báo)
for p in P:
    if p.get("GioiTinh") not in ("Nam", "Nữ", "Chưa rõ", ""): canh_bao.append(f"{p['ID']}: GioiTinh lạ '{p['GioiTinh']}'")
    if p.get("TrangThai") not in ("Đã mất", "Còn sống", "Chưa rõ", ""): canh_bao.append(f"{p['ID']}: TrangThai lạ '{p['TrangThai']}'")
    if p.get("NgayGioAm") and not re.fullmatch(r"\d{1,2}/\d{1,2}", p["NgayGioAm"]):
        canh_bao.append(f"{p['ID']}: NgayGioAm '{p['NgayGioAm']}' nên ghi dạng ngày/tháng, vd 27/3")
# 7. Không để lộ số điện thoại lên trang
phone = re.compile(r"(?<!\d)(0|\+84)\d{8,10}(?!\d)")
for p in P:
    for k, v in p.items():
        if phone.search(v.replace(" ", "").replace(".", "")):
            loi.append(f"{p['ID']}: cột {k} có vẻ chứa số điện thoại — danh bạ phải để file riêng")

print(f"Tổng: {len(P)} người · {len(M)} hôn nhân")
for x in canh_bao: print("CẢNH BÁO:", x)
for x in loi: print("LỖI:", x)
if loi:
    print(f"\n==> {len(loi)} lỗi. KHÔNG đăng trang. Sửa trong Sheet rồi chờ lần chạy sau.")
    sys.exit(1)
print("==> Đạt kiểm tra.")
