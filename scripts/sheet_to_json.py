# -*- coding: utf-8 -*-
"""Tải Sổ gốc gia phả (Google Sheet) về và chuyển thành data.json.
Tác giả: tuebc.
Cách chạy:  python scripts/sheet_to_json.py <SHEET_ID hoặc đường dẫn .xlsx> data.json
- Nếu đối số 1 là đường dẫn file .xlsx có sẵn -> đọc thẳng file đó (dùng khi thử trên máy).
- Nếu là mã Sheet -> tải bản xuất .xlsx qua link (Sheet phải được chia sẻ "Bất kỳ ai có đường liên kết: Người xem").
"""
import io, json, os, sys, urllib.request
from openpyxl import load_workbook

SHEETS = {"ThanhVien": "people", "HonNhan": "marriages", "CanXacMinh": "issues", "NguonTuLieu": "sources"}

def open_book(arg):
    if os.path.exists(arg):
        return load_workbook(arg, read_only=True, data_only=True)
    url = f"https://docs.google.com/spreadsheets/d/{arg}/export?format=xlsx"
    req = urllib.request.Request(url, headers={"User-Agent": "giapha-build"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    if not data.startswith(b"PK"):  # không phải file xlsx => thường là trang đăng nhập Google
        sys.exit("LỖI: không tải được Sheet. Kiểm tra Sheet đã chia sẻ 'Bất kỳ ai có đường liên kết' chưa.")
    return load_workbook(io.BytesIO(data), read_only=True, data_only=True)

def cell(v):
    if v is None: return ""
    if isinstance(v, float) and v.is_integer(): v = int(v)
    return str(v).strip()

def read(ws):
    rows = list(ws.iter_rows(values_only=True))
    head = [cell(h) for h in rows[0]]
    out = []
    for r in rows[1:]:
        rec = {h: cell(v) for h, v in zip(head, r) if h}
        if any(rec.values()):          # bỏ dòng trống
            out.append(rec)
    return out

def main(src, dst):
    wb = open_book(src)
    missing = [s for s in SHEETS if s not in wb.sheetnames]
    if missing: sys.exit(f"LỖI: Sheet thiếu trang: {', '.join(missing)}")
    d = {key: read(wb[name]) for name, key in SHEETS.items()}
    json.dump(d, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Đã đọc: {len(d['people'])} người, {len(d['marriages'])} hôn nhân, {len(d['issues'])} điểm cần xác minh")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
