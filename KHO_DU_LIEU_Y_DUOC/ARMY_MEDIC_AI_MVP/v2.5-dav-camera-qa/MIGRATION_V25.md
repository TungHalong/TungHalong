# Chuyển riêng dữ liệu giả lập V2.4 -> V2.5 (tùy chọn)
Dừng hai ứng dụng, sao lưu bản cũ, không sử dụng nếu có hồ sơ thật. Dùng mã nguồn với Python 3.12:
```bash
python3 migrate_v25.py "$HOME/Library/Application Support/ARMY MEDIC AI/V2.4/demo.sqlite" "$HOME/Library/Application Support/ARMY MEDIC AI/V2.5/demo.sqlite"
```
Chỉ đích chưa tồn tại. Nguồn được mở chỉ đọc, SQLite backup tạo bản mới, kiểm tính toàn vẹn + khóa ngoại, SHA từng bảng nghiệp vụ cũ trước/sau, kiểm số lượng danh mục và tạo đích bằng hard link độc quyền. Không tự ghi đè, không tự di chuyển hồ sơ. Chỉ kiểm mã DEMO; người vận hành phải đảm bảo không có dữ liệu thật. Thử nghiệm trên bản V2.4 giả lập tạo mới đã lưu log. Không chạy migrate_v24.py từ V2.5 (công cụ lịch sử dùng đúng mã nguồn V2.4).
