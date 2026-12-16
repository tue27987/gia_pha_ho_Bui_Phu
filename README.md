# Gia phả họ Bùi Phú – bản điện tử

Tác giả: tuebc

## Cách hệ thống chạy
1. **Sổ gốc** là Google Sheet `GiaPha_BuiPhu_SoGoc` (thư mục ClaudeCW trên Drive). Mọi thay đổi chỉ sửa ở đây.
2. **Mỗi đêm 2 giờ sáng**, GitHub tự kéo Sheet về, chạy `scripts/kiem_tra.py`:
   - Đạt: dựng lại trang và đăng lên.
   - Có lỗi (trùng mã, cha/mẹ không tồn tại, vòng lặp, lộ số điện thoại…): **không đăng**, trang cũ giữ nguyên, GitHub gửi email báo lỗi.
3. Muốn cập nhật ngay: vào tab **Actions → Dựng trang gia phả → Run workflow**.

## Trang sinh kèm
- `lich-gio.ics`: lịch giỗ đổi âm → dương cho 5 năm tới (thuật toán Hồ Ngọc Đức, múi giờ +7, đúng lịch Việt — ví dụ Tết 1985 là 21/01/1985, khác lịch Trung Quốc). Giỗ ngày 30 mà tháng thiếu thì làm ngày 29. Người thân đăng ký link này một lần, lịch tự cập nhật.
- `phieu/`: phiếu rà soát in giấy theo từng chi (và phần các đời tổ), có ô "Đúng" và dòng trống để sửa bằng bút.

## Người giữ sổ cần nhớ
- Mỗi người một dòng ở trang `ThanhVien`. Mã `BP-0001…` **không bao giờ đổi, không dùng lại**. Người mới lấy số tiếp theo.
- Quan hệ cha–con chỉ ghi qua cột `ChaID` / `MeID`. Vợ chồng ghi ở trang `HonNhan`.
- Ngày giỗ ghi dạng `ngày/tháng` âm lịch, ví dụ `27/3`.
- **Không** ghi số điện thoại, địa chỉ vào Sổ gốc. Danh bạ để file riêng.
- Góp ý của họ hàng về qua Google Form; duyệt xong mới chép vào Sổ gốc.

## Cấu hình (Settings → Secrets and variables → Actions)
- Secret `SHEET_ID`: mã của Google Sheet (Sheet chia sẻ "Bất kỳ ai có đường liên kết: Người xem").
- Variable `FORM_URL`, `FORM_ENTRY`: link Google Form báo sửa và mã ô điền sẵn (không bắt buộc).
- Variable `ZALO`: số Zalo người giữ sổ (không bắt buộc).

## Chạy thử trên máy
```
pip install openpyxl
python scripts/sheet_to_json.py GiaPha_BuiPhu.xlsx data.json
python scripts/kiem_tra.py data.json
python scripts/build_page.py data.json site/page_template.html out/index.html
```
