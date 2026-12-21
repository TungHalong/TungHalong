# ARMY MEDIC AI V1.8 — Kho quyết định DAV toàn quốc
Engineering DEMO 21/12/2026, kế thừa nguyên trạng V1.7; thêm PH23, tổng 23 phân hệ. Dữ liệu công khai, không chứa bệnh nhân. **Không sử dụng cho quyết định điều trị, thay thế thuốc, mua hoặc cấp phát.**

## Tra cứu
- PH05: tra cứu hợp nhất chứng cứ DAV V1.8, liên kết PH21–23.
- PH21: 43 chứng cứ Dược quân đội V1.6 riêng biệt; không cộng vào thống kê PH23 do trùng lặp.
- PH22: 1.938 chứng cứ và 18 ghi nhận nguồn hãng; không cộng nguồn hãng vào PH23.
- PH23: 5.618 dòng chứng cứ từ 20 quyết định, 5.615 số đăng ký phân biệt; 75 dòng khớp tên liên quan Dược quân đội (không xác nhận biên chế, sở hữu, tồn kho). Tìm không dấu, tên thuốc, hoạt chất/hàm lượng, số trước/hậu, lọc năm/phạm vi/sự kiện/cơ sở. Xem phụ lục/STT/nguồn, giá trị gốc, SHA-256; liên kết số ĐK chính xác, cảnh báo nhánh, trùng số và khác biệt văn bản.
- Công cụ nhập bản xuất DAV đã có ở PH17: `dav_v14.py` đọc CSV/XLSX ngoại tuyến với ánh xạ cột, SHA tệp, sổ snapshot; không tự đưa vào kho điều trị. Không có tệp xuất 55.158 dòng thì không tuyên bố hoàn tất.
- Nguồn giấy phép không phải hướng dẫn sử dụng, không bảo đảm trạng thái đang lưu hành. Không tự chuẩn hóa hỗn hợp dược liệu, không tự suy diễn liều/đường dùng, không biến tuổi thọ công bố thành hạn lô.

## Cài đặt trên Mac Apple Silicon
Giải nén ZIP; cần Python 3.10+ ARM64 tin cậy và SQLite. Chạy `bash START_MAC.command` hoặc build kit .app chưa ký. Dùng quy trình ký của quản trị nếu bị chặn; không vô hiệu Gatekeeper. Dữ liệu riêng `~/.army-medic-v18-demo/demo.sqlite`; server loopback 127.0.0.1:8899. Đóng bản cũ trước khi mở. Mã khởi tạo trong Terminal hoặc `~/Library/Logs/ARMY-MEDIC-V1.8/launch.log`. Tạo tài khoản DEMO và mật khẩu 12–128 ký tự. Không tự sao chép hồ sơ bản cũ, không ghi đè bản gốc. Mọi vai trò có quyền đọc PH23, không có API ghi vào kho.
DB hoạt động chưa mã hóa. AI phân loại bệnh da chưa mở vì thiếu mô hình có chứng cứ thẩm định; PH09 chỉ đo kỹ thuật ảnh. Chưa chứng nhận Mac M1 vật lý hoặc lâm sàng.

## Xuất riêng kho công khai
`python3 national_drugs_v18.py --sqlite national.sqlite --csv national.csv`
Chỉ tạo file mới; SQLite chuẩn xác các trường dạng text. CSV UTF-8 BOM dùng để xem/tra cứu; mở định dạng text để không làm mất số 0 đầu. CSV chống giá trị mở đầu bằng ký tự công thức nhưng không thay đổi JSON/SQLite. Không có tài khoản, dữ liệu bệnh nhân hay tồn kho từ app.

Các phân hệ khác và giới hạn: README_V1_7.md, README_V1_6.md, README_V1_5.md. Chi tiết nguồn và kiểm thử: DATA_DAV_V18.md, BUILD_EVIDENCE_V18.md.
