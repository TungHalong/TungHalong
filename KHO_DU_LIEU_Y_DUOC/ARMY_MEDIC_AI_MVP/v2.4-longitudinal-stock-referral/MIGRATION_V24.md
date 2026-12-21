# Chuyển bản sao dữ liệu DEMO từ V2.3
1. Dừng cả V2.3 và V2.4, xuất bản sao V2.3, giữ bản gốc. Không áp dụng cho dữ liệu người bệnh thật.
2. Dùng Python 3.12 trong thư mục mã nguồn V2.4:
   python3 migrate_v24.py "/path/to/V2.3/demo.sqlite" "/path/to/V2.4/demo.sqlite"
3. Đích phải chưa tồn tại. Không nhập đè lên DB V2.4 đã khởi tạo. Công cụ dùng SQLite backup, giữ source ở chế độ đọc, kiểm integrity/foreign keys, kiểm băm từng bảng nghiệp vụ cũ trước và sau nâng cấp và tạo mốc baseline lịch sử. Tài khoản DEMO cũ được giữ trong dữ liệu local, không truyền lên mạng.
4. Mở V2.4 với dữ liệu vừa tạo. Nếu cần hoàn nguyên, dừng V2.4 và mở V2.3; không thay source bằng đích. Không xuất dữ liệu thật vào công cụ.
