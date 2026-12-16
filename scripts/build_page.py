# -*- coding: utf-8 -*-
"""Dựng trang phả đồ từ data.json + mẫu trang. Tác giả: tuebc.
Cách chạy: python scripts/build_page.py data.json site/page_template.html out/index.html
Biến môi trường (không bắt buộc): FORM_URL, FORM_ENTRY, ZALO, PAGE_URL
Sinh thêm: lich-gio.ics (lịch giỗ) và thư mục phieu/ (phiếu rà soát in theo chi) cạnh index.html
"""
import base64, datetime, json, os, sys
import lich_gio, phieu_ra_soat
src, tpl, out = sys.argv[1], sys.argv[2], sys.argv[3]
d = json.load(open(src, encoding="utf-8"))
K = dict(ID="id", HoTen="n", TenHuy="huy", TenTu="tu", TenHieu="hieu", GioiTinh="g", GhiChuGioiTinh="gg",
         ChaID="cha", MeID="me", ThuTuAnhEm="tt", Chi="chi", Nganh="nganh", DoiTheoSach="doi", NamSinh="sinh",
         NamMat="mat", NgayGioAm="gio", TrangThai="st", ChucDanhHanhTrang="cd", TieuSu="ts", NguonID="src",
         TrangTaiLieu="trang", DoTinCay="tin", TrangThaiDuyet="duyet", GhiChu="gc")
people = [{K[k]: v for k, v in p.items() if v not in ("", None) and k in K} for p in d["people"]]
data = dict(p=people, m=d["marriages"], i=d["issues"], s=d["sources"])
# Ngày giỗ: 12 tháng tới cho trang, 5 năm tới cho file lịch .ics
ds_gio = lich_gio.danh_sach(d["people"])
THU = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
nam_sau = datetime.date.today() + datetime.timedelta(days=366)
gio = [dict(id=g["id"], n=g["ten"], am=g["am"], d=g["duong"].strftime("%d/%m/%Y"), w=THU[g["duong"].weekday()]) for g in ds_gio if g["duong"] <= nam_sau]
js = "const GIO=" + json.dumps(gio, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n"
js += "const DATA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";"
here = os.path.dirname(os.path.abspath(tpl))
f64 = lambda f: base64.b64encode(open(os.path.join(here, "fonts", f), "rb").read()).decode()
vn = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
safe = lambda s: s.replace('"', "").replace("\\", "").replace("<", "")
html = open(tpl, encoding="utf-8").read()
html = (html.replace("/*__DATA__*/", js).replace("__LORA__", f64("lora.woff2")).replace("__CJK__", f64("cjk.woff2"))
        .replace("__FORM_URL__", safe(os.environ.get("FORM_URL", ""))).replace("__FORM_ENTRY__", safe(os.environ.get("FORM_ENTRY", "")))
        .replace("__ZALO__", safe(os.environ.get("ZALO", ""))).replace("__BUILD_TIME__", vn.strftime("%H:%M %d/%m/%Y")))
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
open(out, "w", encoding="utf-8").write(html)
out_dir = os.path.dirname(out) or "."
lich_gio.viet_ics(ds_gio, os.path.join(out_dir, "lich-gio.ics"), os.environ.get("PAGE_URL", ""))
phieu_ra_soat.main(src, os.path.join(out_dir, "phieu"))
print("Đã dựng", out, "·", len(people), "người ·", len(html) // 1024, "KB ·", len(ds_gio), "lần giỗ trong lịch")
