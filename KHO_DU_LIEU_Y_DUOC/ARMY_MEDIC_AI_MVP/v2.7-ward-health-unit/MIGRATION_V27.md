# Nâng cấp DEMO V2.6 -> Quân y số V2.7
Đóng hai ứng dụng, giữ bản sao V2.6. Bản V2.7 dùng profile riêng. Với Python 3.12 từ mã nguồn đã giải nén, chạy:
```bash
python3 migrate_v27.py "$HOME/Library/Application Support/ARMY MEDIC AI/V2.6/demo.sqlite" "$HOME/Library/Application Support/QUAN Y SO/V2.7/demo.sqlite"
```
Đích phải chưa tồn tại. Chỉ dành cho cơ sở dữ liệu DEMO đã khởi tạo. Lấy bản sao bằng SQLite backup, kiểm integrity/FK, hash toàn bộ các bảng nghiệp vụ chọn trước và sau, kiểm kho 13.337/13.337/94/30/54, xuất đích mới độc quyền. Nếu đích đã tồn tại, dừng; không xóa bất kỳ dữ liệu nào chỉ để chạy migration. Quản trị xác minh tài khoản, hồ sơ, kho, báo cáo, backup trên máy đích. Cấu hình PH38 và checklist PH39 khởi đầu mặc định, vì V2.6 không có các bảng đó.
