# ARMY MEDIC AI × Hạ Long UI — RC0.1
Ngày 21/12/2026. Nhánh phát triển riêng, không ghi đè ứng dụng ARMY MEDIC AI gốc.

## Đối chiếu đầu vào
- `ARMY_MEDIC_AI_V1.0_RC1_SCOPED_ARM64_BUILD_KIT_20261206.zip`: kit build Mac ARM64, tài khoản và dữ liệu DEMO, có kho nguồn 167 mục (41 thuốc, 45 bệnh, 60 triệu chứng, 12 cảnh báo, 9 biểu mẫu). **Chưa build/chạy thực trên Mac M1, chưa nghiệm thu lâm sàng**.
- `ARMY_HALONG_UI_Standalone_1_0(1).zip`: gói `packages/medical/ui`, SDK HTML/CSS/JS không cần CDN. Có giao diện registry, themes và adapter đọc snapshot; chưa phải CRUD/backend.
- Bản mẫu ngoại tuyến RC0.1 do đợt này tạo có ở **ZIP đính kèm trong cuộc trò chuyện**, gồm mã nguồn SDK `medical` nguyên vẹn, `index.html`, `workbench.js`, `workbench.css`, `schema.sql`, dữ liệu seed và 4 kiểm thử tự động. GitHub đang lưu hợp đồng thiết kế và lộ trình; không tuyên bố đã đồng bộ toàn bộ ZIP vào repo.

## Tính năng mẫu
1. Tra cứu tất cả 167 mục tri thức có nguồn và trạng thái; không biến thuốc trong catalog thành biệt dược đã đăng ký hoặc tồn kho.
2. Thiết kế tủ thuốc và mua bổ sung theo **hoạt chất → biệt dược → hàm lượng → dạng bào chế → đường dùng → số giấy phép lưu hành → lô/hạn dùng → trạng thái duyệt**. Có CSV nhập kho và schema SQLite.
3. Bảng kiểm dấu hiệu nguy hiểm để hướng đến báo cáo cấp trên/chuyển tuyến, tuyệt đối không tự chẩn đoán.
4. Chụp/chọn ảnh tổn thương da trên điện thoại, xem trước cục bộ và kiểm tra sơ bộ kích thước ảnh. **Chưa có mô hình AI phân loại bệnh da**, không khẳng định độ chính xác.

## Nguyên tắc triển khai
- Tách biệt `ingredient`, `marketed_product`, `product_ingredient` (sản phẩm đa hoạt chất), `stock_lot`, `stock_movement`, `condition_reference`, `referral_rule`, `clinical_photo`.
- Dữ liệu biệt dược cần nhập theo giấy phép và lịch sử thu hồi/gia hạn tại Cục Quản lý Dược. Cơ sở tra cứu gốc có thể thiếu đính chính, thay đổi, thu hồi mới; không tự đánh dấu đủ điều kiện lưu hành.
- Chỉ người có thẩm quyền sau khi đối chiếu phác đồ, dị ứng, tương tác, hạn dùng, hàm lượng, đường dùng được xác nhận quyết định điều trị/đổi thuốc/cấp thuốc.
- Không commit hồ sơ quân nhân, ảnh bệnh nhân, tên, quân số, đơn vị thực, mật khẩu, dữ liệu máy ảnh lên GitHub công khai.
- AI ảnh da phải có dữ liệu được phép sử dụng, gán nhãn chuyên gia, kiểm định với các sắc tố da và thiết bị, đo sensitivity/specificity và quản lý từ chối khi chất lượng ảnh kém.

## Công việc tiếp theo
ETL dữ liệu đăng ký Việt Nam; kiểm duyệt danh mục bệnh theo tuyến chuyên môn và guideline mới; kết nối SQLite bảo mật hiện có; phân quyền, nhật ký, quy chế ảnh; bộ kiểm thử lâm sàng và vận hành Mac M1/điện thoại trước khi dùng thật.

## Nguồn tra cứu
- https://dichvucong.dav.gov.vn/congbothuoc/index
- https://dichvucong.dav.gov.vn/congbothuockhongkedon/index
- Thông tư 28/2023/TT-BYT (phạm vi phát hiện, xử trí ban đầu tại bộ phận y tế)
- Quyết định 3848/QĐ-BYT ngày 08/12/2026 (hướng dẫn dengue thay thế bản 2023)
- https://onlinelibrary.wiley.com/doi/10.1111/jdv.19521 (EADV, AI ứng dụng bệnh da)

**Chỉ DEMO. Không áp dụng cho chẩn đoán, kê đơn, mua thuốc hoặc xử trí thực tế khi chưa có đánh giá/phê duyệt chuyên môn.**
