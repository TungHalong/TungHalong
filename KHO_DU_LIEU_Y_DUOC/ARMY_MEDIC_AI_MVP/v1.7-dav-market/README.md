# ARMY MEDIC AI V1.7 — Kho thuốc các hãng dược Việt Nam
Bản engineering DEMO Hạ Long UI (21/12/2026), nâng cấp bản V1.6; không sửa bản gốc. 22 phân hệ, dữ liệu công khai và hồ sơ DEMO. PH22 bổ sung tra cứu từ DAV và nguồn trực tiếp hãng, PH05 hiển thị kết quả từ kho quân đội lẫn kho khác. PH21 giữ nguyên 43 chứng cứ của V1.6.

## Chức năng mới
- SQLite ngoại tuyến: 1.930 bản ghi cấp/gia hạn và 8 quyết định thu hồi ĐKLH dạng sự kiện (1.938 quan sát; 5 văn bản), 18 quan sát riêng từ hãng. 140 tên cơ sở sản xuất chuẩn hóa nhẹ, không phải số pháp nhân xác minh. Tìm theo tên, hoạt chất/hàm lượng, dạng, cơ sở, số ĐK hiện có trong văn bản và số trước; phân trang, lọc, xem chứng cứ gốc.
- Phân biệt cơ sở đăng ký/sản xuất, bảo toàn khác biệt dạng thuốc và tên/thành phần; không tự ghép nguồn hãng. Nếu quan sát sự kiện thu hồi cùng số ĐK, hiển thị cảnh báo, không tự đánh giá lô hàng. Không quyết định mua/cấp phát/thay thế.
- 29 dòng chưa đọc đủ từ 3 quyết định cấp/gia hạn, 35 dòng Armephaco tách riêng chưa hợp nhất PH21. Chưa có toàn bộ 55.158 dòng DAV quốc gia. Tất cả trạng thái hiện hành và khả năng cung ứng chưa xác minh. Chi tiết DATA_DAV_V17.md.

## Chạy Mac Apple Silicon
Giải nén; có Python 3.10+ ARM64 đã cài từ nguồn tin cậy. Chạy `bash START_MAC.command` hoặc mở app bundle chưa ký trong build kit. Dùng quy trình ký của quản trị nếu bị chặn, không vô hiệu Gatekeeper. DB riêng `~/.army-medic-v17-demo/demo.sqlite`, server chỉ loopback 127.0.0.1:8899; đóng bản cũ trước khi chạy. Mã khởi tạo một lần trong Terminal hoặc `~/Library/Logs/ARMY-MEDIC-V1.7/launch.log`. Bản v1.7 dùng DB riêng, không ghi đè bản v1.6; không tự chuyển dữ liệu. Các vai trò đều có quyền đọc PH22, không có API ghi kho công khai.
Cơ chế, hạn chế, các phân hệ 1–21: README_V1_6.md và README_V1_5.md. Chưa mã hóa DB live; không nhập bệnh nhân thật. AI phân loại bệnh da vẫn khóa do thiếu mô hình đã kiểm định, không tuyên bố nghiệm thu lâm sàng. Bundle ARM64 launcher + Python nguồn, không nhúng runtime, không ký/notarize, chưa chạy trên Mac M1 vật lý.
