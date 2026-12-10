# ARMY HALONG — Standalone UI Template Pack 1.0

Bộ phôi giao diện tách độc lập để đưa vào mã nguồn của từng phần mềm. Nguồn nhận diện và bảng màu: ARMY HALONG UI Master V13 / Design System SDK 0.1. Không cần chạy UI Master, không có cơ sở dữ liệu chung bắt buộc, không phụ thuộc CDN.

## Sử dụng
- Mở `gallery.html` sau khi giải nén để xem 13 gói, chọn `demo.html` hoặc `index.html` của gói tương ứng.
- `packages/<id>/ui/` là thư mục mã nguồn và tài nguyên có thể sao chép vào một dự án phần mềm. `demo.html` + `demo-adapter.js` chỉ để minh họa; `index.html` + `host-entry.js` là khung tích hợp trống.
- `packages/starter/` là phôi dành cho phần mềm mới. `create_ui.py` tự sinh một gói riêng từ tên, ID, màu, pattern và mục menu.
- Xem `INTEGRATION.md` để biết hợp đồng dữ liệu, cách mount và các điều kiện tích hợp. `TEST_RESULTS.txt` ghi kiểm tra thực tế.

## Nội dung
13 gói (12 phân hệ và 1 phôi tổng quát), 8 renderer thực tế, 104 theme gốc V13. Mỗi gói có logo, trống đồng chìm, nền satin, họa tiết Hạ Long, dải ảnh và băng rôn hai vùng độc lập, chế độ tập trung, tổng quan, menu nghiệp vụ, bộ chỉ số, bảng và cài đặt. Các template chia theo mục đích nghiệp vụ; một số dùng chung renderer với cấu hình khác nhau, không phải 13 kiến trúc hoặc 13 phần mềm hoàn chỉnh.

Danh mục 140 bố cục V13 (`v13-layout-catalog-reference.json`) được giữ làm tham chiếu. Chưa chuyển toàn bộ 140 renderer gốc thành 140 phôi riêng.

## Kiểm tra và giới hạn
112/112 kiểm tra Chromium, 1.352 lượt thay theme (13 x 104), 13 gói ở 390 và 768 px, điều hướng nội bộ, adapter, tìm/lọc, 2 bộ đếm, Focus Mode, trạng thái rỗng và xử lý lỗi. Môi trường chặn file:// và điều hướng HTTP; dùng bản HTML nhúng cùng JS/CSS/tài nguyên, thay bộ phân giải asset bằng data URI tương đương. Chưa kiểm tra trực tiếp chạy từ file://, lưu cài đặt native, framework/native app, WCAG toàn diện, nghiệp vụ hoặc dữ liệu thật.
