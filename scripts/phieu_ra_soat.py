# -*- coding: utf-8 -*-
"""Phiếu rà soát gia phả để IN GIẤY, mỗi chi một phiếu, xếp dọc theo đời. Tác giả: tuebc.
Cách chạy: python scripts/phieu_ra_soat.py data.json out/phieu
Sinh ra: out/phieu/index.html, cac-doi-to.html, chi-mot.html ... chi-nam.html (mở bằng trình duyệt -> In -> Lưu PDF).
Dữ liệu lấy thẳng từ Sổ gốc nên mỗi đêm trang dựng lại là phiếu cũng mới theo.
"""
import base64, datetime, html, json, os, re, sys

CHI = ["Chi Một", "Chi Hai", "Chi Ba", "Chi Bốn", "Chi Năm"]
SLUG = {"Chi Một": "chi-mot", "Chi Hai": "chi-hai", "Chi Ba": "chi-ba", "Chi Bốn": "chi-bon", "Chi Năm": "chi-nam"}
VN = datetime.timezone(datetime.timedelta(hours=7))
e = lambda s: html.escape(str(s or ""))

def so(s):
    m = re.match(r"\d+", str(s or ""))
    return int(m.group()) if m else 99

def nap(d):
    P = d["people"]
    by = {p["ID"]: p for p in P}
    con = {}
    for p in P:
        for k in ("ChaID", "MeID"):
            if p.get(k) in by:
                con.setdefault(p[k], []).append(p)
    for k in con:
        con[k].sort(key=lambda p: (so(p.get("ThuTuAnhEm")), p["ID"]))
    vc = {}
    for m in d["marriages"]:
        a, b = m.get("ChongID"), m.get("VoID")
        if a in by and b in by:
            vc.setdefault(a, []).append((b, m.get("ThuTu", "")))
            vc.setdefault(b, []).append((a, "Chồng"))
    la_dau_re = {b for m in d["marriages"] for b in [m.get("VoID")] if b in by and not by[b].get("ChaID") and not by[b].get("MeID")}
    return by, con, vc, la_dau_re

def dong_thong_tin(p, by, vc):
    bits = []
    if p.get("DoiTheoSach"): bits.append(f"đời {p['DoiTheoSach']}")
    if p.get("Nganh"): bits.append(p["Nganh"].lower())
    if p.get("ThuTuAnhEm"): bits.append(f"con thứ {p['ThuTuAnhEm']}")
    if p.get("NamSinh"): bits.append(f"sinh {p['NamSinh']}")
    if p.get("NamMat"): bits.append(f"mất {p['NamMat']}")
    if p.get("NgayGioAm"): bits.append(f"giỗ {p['NgayGioAm']} âm")
    if p.get("TrangThai") and p["TrangThai"] != "Chưa rõ": bits.append(p["TrangThai"].lower())
    vo = [f"{e(t) or 'Vợ/chồng'}: <b>{e(by[i]['HoTen'])}</b>" + (f" (giỗ {e(by[i]['NgayGioAm'])} âm)" if by[i].get("NgayGioAm") else "")
          for i, t in vc.get(p["ID"], [])]
    return " · ".join(e(b) for b in bits), vo

def the_nguoi(p, by, con, vc, dung_o=None, sau=0, xem_phieu=None):
    tt, vo = dong_thong_tin(p, by, vc)
    nu = p.get("GioiTinh") == "Nữ"
    h = [f'<div class="ng{" nu" if nu else ""}" style="--d:{min(sau, 7)}">',
         f'<div class="dau"><span class="o">☐ Đúng</span><b class="ten">{e(p["HoTen"])}</b><span class="ma">{e(p["ID"])}</span></div>']
    if tt: h.append(f'<div class="tt">{tt}</div>')
    for v in vo: h.append(f'<div class="tt">{v}</div>')
    if p.get("ChucDanhHanhTrang"): h.append(f'<div class="tt nghieng">{e(p["ChucDanhHanhTrang"])}</div>')
    if xem_phieu: h.append(f'<div class="tt nghieng">→ con cháu xem phiếu {e(xem_phieu)}</div>')
    h.append('<div class="sua">Sửa / bổ sung:</div></div>')
    out = ["".join(h)]
    if not xem_phieu:
        for c in con.get(p["ID"], []):
            if dung_o is not None and c.get("Chi") and c["Chi"] not in dung_o:
                out.append(the_nguoi(c, by, con, vc, dung_o, sau + 1, xem_phieu=c["Chi"]))
            else:
                out.append(the_nguoi(c, by, con, vc, dung_o, sau + 1))
    return "".join(out)

def dong_doi(p, by):
    L = []
    while p:
        L.append(p)
        p = by.get(p.get("ChaID")) or by.get(p.get("MeID"))
    return " → ".join(e(re.sub(r"\s*\(.*?\)", "", x["HoTen"])) for x in reversed(L))

CSS = """
@font-face{font-family:Lora;src:url(data:font/woff2;base64,__LORA__) format('woff2');font-weight:400 700}
@page{size:A4;margin:14mm 13mm 16mm}
*{box-sizing:border-box}
body{font-family:Lora,Georgia,serif;color:#1c1917;font-size:12.5pt;line-height:1.4;margin:0;background:#fff}
.giay{max-width:190mm;margin:0 auto;padding:8mm 0}
h1{font-size:20pt;margin:0;color:#7a1f1f}
.phu{color:#57534e;font-size:10.5pt;margin:2px 0 10px}
.hd{border:1.5px solid #7a1f1f;border-radius:6px;padding:8px 12px;margin:10px 0 14px;font-size:11pt;background:#fdf8f3}
.hd b{color:#7a1f1f}
.dd{font-size:10.5pt;color:#44403c;margin:0 0 12px}
.ng{margin-left:calc(var(--d)*7mm);border-left:2px solid #d6c7b0;padding:5px 0 5px 9px;break-inside:avoid;page-break-inside:avoid}
.ng.nu{border-left-color:#e7b8b8}
.dau{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}
.ten{font-size:13.5pt}
.ma{font-size:9pt;color:#78716c;margin-left:auto}
.o{font-size:10pt;color:#57534e;white-space:nowrap}
.tt{font-size:10.5pt;color:#44403c;margin-left:62px}
.nghieng{font-style:italic}
.sua{margin:4px 0 0 62px;font-size:9.5pt;color:#a8a29e;border-bottom:1px dotted #a8a29e;height:20px}
h2{font-size:14pt;color:#7a1f1f;margin:18px 0 6px;break-after:avoid}
table{width:100%;border-collapse:collapse;font-size:10.5pt}
th,td{border:1px solid #a8a29e;padding:4px 6px;text-align:left;vertical-align:top}
td{height:30px}
.moi{break-before:page;page-break-before:always}
.ky{display:flex;justify-content:space-between;margin-top:22px;font-size:11pt}
.chan{margin-top:18px;font-size:9pt;color:#78716c;text-align:center}
.ds a{display:block;padding:10px 0;font-size:14pt;color:#7a1f1f}
@media screen{body{background:#f5f1ea}.giay{background:#fff;padding:12mm;margin:16px auto;box-shadow:0 1px 6px #0002}}
"""

def trang(tieu_de, than, lora, cap_nhat):
    return f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><meta name="author" content="tuebc"><title>{e(tieu_de)}</title>
<style>{CSS.replace('__LORA__', lora)}</style></head><body><div class="giay">{than}
<div class="chan">Gia phả họ Bùi Phú · dữ liệu cập nhật {e(cap_nhat)} · biên soạn số: tuebc</div></div></body></html>"""

HUONG_DAN = """<div class="hd"><b>Xin nhờ các bác, các anh chị:</b> đọc từng người, đúng thì đánh dấu ô <b>☐ Đúng</b>;
sai thì gạch và viết lại vào dòng <b>Sửa / bổ sung</b>. Người còn thiếu (con cháu mới sinh, dâu rể) xin ghi vào bảng ở trang cuối.
Phiếu <b>không ghi số điện thoại, địa chỉ</b>; nếu cần liên lạc xin ghi riêng cho người giữ sổ. Làm xong xin chụp ảnh gửi người giữ sổ.</div>"""

def bang_thieu(n=12):
    rows = "".join("<tr><td></td><td></td><td></td><td></td><td></td></tr>" for _ in range(n))
    return f"""<h2 class="moi">Người còn thiếu trong phiếu</h2>
<table><tr><th style="width:26%">Họ tên</th><th style="width:24%">Con của ai (ghi mã nếu biết)</th><th style="width:12%">Năm sinh</th><th style="width:18%">Vợ / chồng</th><th>Ghi chú (ngày giỗ, nơi ở…)</th></tr>{rows}</table>
<div class="ky"><div>Người rà soát: ……………………………………</div><div>Ngày: ……/……/………</div></div>"""

def main(src, outdir):
    d = json.load(open(src, encoding="utf-8"))
    by, con, vc, dau_re = nap(d)
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site", "fonts", "lora.woff2")
    lora = base64.b64encode(open(here, "rb").read()).decode()
    cap_nhat = datetime.datetime.now(VN).strftime("%H:%M %d/%m/%Y")
    os.makedirs(outdir, exist_ok=True)
    trang_ds = []

    # 1) Các đời tổ: từ Thủy tổ xuống, dừng ở người đứng đầu mỗi chi
    goc = [p for p in d["people"] if not p.get("ChaID") and not p.get("MeID") and p["ID"] not in dau_re and not p.get("Chi")]
    chua_ro = [p for p in goc if not con.get(p["ID"]) and p["ID"] != "BP-0001"]
    goc = [p for p in goc if p not in chua_ro]
    than = f"<h1>Phiếu rà soát · Các đời tổ</h1><p class='phu'>Từ Thủy tổ đến các cụ đứng đầu 5 chi · dành cho trưởng tộc và các cụ cao niên</p>{HUONG_DAN}"
    than += "".join(the_nguoi(p, by, con, vc, dung_o=set()) for p in goc)
    if chua_ro:
        than += "<h2>Sách có ghi nhưng chưa rõ là con ai, vợ ai</h2>" + "".join(the_nguoi(p, by, con, vc, dung_o=set()) for p in chua_ro)
    than += bang_thieu(6)
    open(os.path.join(outdir, "cac-doi-to.html"), "w", encoding="utf-8").write(trang("Phiếu rà soát · Các đời tổ", than, lora, cap_nhat))
    trang_ds.append(("cac-doi-to.html", "Các đời tổ (đời 1–8)", len(goc)))

    # 2) Mỗi chi một phiếu
    for chi in CHI:
        nguoi = [p for p in d["people"] if p.get("Chi") == chi]
        dau = [p for p in nguoi if not ((by.get(p.get("ChaID")) or {}).get("Chi") == chi or (by.get(p.get("MeID")) or {}).get("Chi") == chi)]
        than = f"<h1>Phiếu rà soát · {e(chi)}</h1><p class='phu'>{len(nguoi)} người trong sổ · xếp theo đời, con trưởng trước</p>{HUONG_DAN}"
        for p in dau:
            than += f"<p class='dd'><b>Dòng dõi:</b> {dong_doi(p, by)}</p>" + the_nguoi(p, by, con, vc, dung_o={chi})
        than += bang_thieu()
        open(os.path.join(outdir, SLUG[chi] + ".html"), "w", encoding="utf-8").write(trang(f"Phiếu rà soát · {chi}", than, lora, cap_nhat))
        trang_ds.append((SLUG[chi] + ".html", chi, len(nguoi)))

    ds = "".join(f'<a href="{f}">{e(t)} <small>· {n} người</small></a>' for f, t, n in trang_ds)
    than = f"<h1>Phiếu rà soát để in</h1><p class='phu'>Mở phiếu của chi mình → bấm In (hoặc Chia sẻ → In) → chọn khổ A4. Muốn gửi Zalo thì chọn “Lưu thành PDF”.</p><div class='ds'>{ds}</div>"
    open(os.path.join(outdir, "index.html"), "w", encoding="utf-8").write(trang("Phiếu rà soát gia phả họ Bùi Phú", than, lora, cap_nhat))
    print("Phiếu rà soát:", ", ".join(f"{t} ({n})" for _, t, n in trang_ds), "->", outdir)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
