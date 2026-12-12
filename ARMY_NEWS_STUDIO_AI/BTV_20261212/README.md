# BTV Studio · Bản lưu ngày 12/12/2026

Bản lưu có 7 nhóm dữ liệu được mã hóa bằng AES-256-GCM. Khóa mở tệp được chuyển riêng cho người lưu. Giữ khóa ở nơi riêng, ngoài thư mục Git.

## Khôi phục trên Mac

1. Tải đủ thư mục này, gồm cả thư mục `parts`. Đặt `Khoa_BTV_20261212.txt` trong thư mục Downloads.
2. Mở `Khoi_phuc.command`. Nếu dùng Terminal, chuyển vào thư mục chứa tệp này rồi chạy `bash Khoi_phuc.command`.
3. Thư mục mới `~/BTV_20261212` chứa kết quả. Mở `BTV_Studio/Mo_BTV.command` để dùng phần mềm. Video có thể xem trực tiếp trong `ban_giao`. Xem hướng dẫn và các thư viện cần thiết cho phần dựng trong `BTV_Studio/HUONG_DAN.md`.

Trình khôi phục dùng Python 3.9 trở lên có hỗ trợ LZMA và thư viện cryptography. Trên Mac có bộ công cụ dòng lệnh của Apple, chương trình có thể dùng Swift và CryptoKit nếu thiếu cryptography. Cần khoảng 2 GB trống. Với bản cài Python chưa có thư viện, dùng môi trường riêng.

```bash
python3 -m venv ~/btv-restore-env
source ~/btv-restore-env/bin/activate
python3 -m pip install cryptography
python3 khoi_phuc.py --key ~/Downloads/Khoa_BTV_20261212.txt --out ~/BTV_20261212
```

Lệnh kiểm tra khóa, mã xác thực HMAC của danh mục, mã SHA-256 và thẻ xác thực của từng phần trước khi bàn giao thư mục mới. Nếu thư mục đích đã có, hãy dùng đường dẫn khác. Để chỉ lấy bản phần mềm và hồ sơ, chạy lệnh dưới đây.

```bash
python3 khoi_phuc.py --only BTV HO_SO CAP_NHAT --out ~/BTV_rut_gon
```

## Phạm vi lưu

| Nhóm | Dữ liệu có thể khôi phục |
| --- | --- |
| BTV | Gói phần mềm phiên bản mới nhất và thư mục đã giải nén |
| HO_SO | Nội dung trang ở định dạng Markdown, JSON, sổ đối chiếu tệp, kịch bản, nghiên cứu và mã nguồn bổ trợ |
| CAP_NHAT | Bản chụp trang số 265 và ảnh bổ sung |
| LICH_SU | 20 gói dự án trước đó |
| PHIM | 50 tệp bàn giao gồm video, âm thanh và tài liệu |
| NGUON | 5 video nguồn riêng biệt dùng khi đối chiếu |
| WAV2LIP | Mô hình khẩu hình dùng cho bản dựng |

Mở `Trang_BTV/Danh_muc_265.csv` để biết tệp nào còn cần truy cập trang gốc. Bản chụp bao gồm toàn bộ 550 khối ở phiên bản 265. Trong 158 tham chiếu có 24 tệp đã xác minh, 34 mục có tệp cùng dung lượng cần đối chiếu, 1 PDF chỉ có phần văn bản trích xuất và 99 mục chỉ có liên kết. Bản lưu không bao gồm môi trường Python và các bộ trọng số giọng nói bên ngoài. Bảng `Tong_kiem.json` cũng liệt kê mã kiểm tra của bốn mô hình giọng tham khảo và một tên khác của video trùng nội dung.
