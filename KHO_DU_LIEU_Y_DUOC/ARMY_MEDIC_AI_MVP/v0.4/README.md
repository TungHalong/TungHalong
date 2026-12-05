# ARMY MEDIC AI V0.4 — Phạm vi quân y tiểu đoàn

Ngày 05/12/2026. Điều chỉnh phạm vi triển khai theo yêu cầu chủ dự án; kế thừa V0.1–V0.3, không xóa dữ liệu nghiên cứu.

## Đối tượng và phạm vi
- Quân y tiểu đoàn là đầu mối sử dụng chuẩn duy nhất của giai đoạn này. Không triển khai nghiệp vụ khám chữa bệnh tại Ban CHQS phường/xã; không phát triển phần mềm độc lập cho trung đội, đại đội hay bệnh viện. Đây là quyết định phạm vi sản phẩm, không phải nhận định về biên chế của toàn quân.
- Trung đội, đại đội, tiểu đoàn là các trường tổ chức phục vụ sổ khám và báo cáo. Tuyến trên chỉ liên quan chuyển tuyến, kết quả xét nghiệm mang về, báo cáo và hướng dẫn chuyên môn. Hỗ trợ nhân dân chỉ trong nhiệm vụ và phạm vi chuyên môn được phép.
- Căn cứ Thông tư 21/2025/TT-BQP Điều 8, Phụ lục I/II: cấu hình cơ sở cấp ban đầu có bác sĩ hoặc không có bác sĩ theo hồ sơ thực tế. Không suy quyền từ cấp bậc hoặc tên chức danh. Người hành nghề thực hiện theo phạm vi được cấp/duyệt; mặc định khóa các chức năng cần thẩm quyền khi chưa xác minh. Không cản trở sơ cấp cứu, liên hệ cấp cứu hoặc chuyển tuyến.

## Nghiệp vụ
Giữ tám mục giao diện V0.3: Dashboard, Sổ khám bệnh, Bệnh học, Dược phẩm, Tủ thuốc và vật tư, Đọc xét nghiệm, Phòng bệnh và sơ cứu, Sổ sách và báo cáo. Một luồng chính: đăng ký lượt khám -> ghi triệu chứng tự thuật -> thăm khám và dấu hiệu cần chuyển tuyến -> tra cứu bệnh học/ảnh tham khảo -> kết luận của người có thẩm quyền -> nếu phù hợp, soạn nháp theo chỉ định đã được xác nhận -> kiểm tra dược học, tồn kho -> cấp phát theo thẩm quyền hoặc chuyển tuyến -> thống kê. Không tự chẩn đoán, kê đơn hoặc thay đổi liều.

Trang bị tối thiểu theo mô hình người dùng mô tả: nhiệt kế, huyết áp kế, ống nghe, hỏi bệnh, quan sát, đếm mạch/nhịp thở. Camera chỉ hỗ trợ ghi nhận và so sánh đặc điểm tổn thương; không chẩn đoán ảnh. Không giả định có máy xét nghiệm, X-quang, siêu âm. Chức năng xét nghiệm chỉ đọc phiếu tuyến trên mang về; xác nhận khoảng tham chiếu của phiếu, đơn vị và dòng kết quả. Chỉ ghi kết quả thực đo; chưa đo phải để trạng thái chưa đo, không điền bình thường.

## Ba lớp danh mục vật tư
1. Tiêu chuẩn tham khảo theo Điều 8, Phụ lục II Thông tư 45/2026/TT-BQP, căn cứ Nghị định 02/2026/NĐ-CP; là tiêu chuẩn trang bị lần đầu, không phải bằng chứng đơn vị hiện có thiết bị hoặc được phép làm kỹ thuật tương ứng.
2. Danh mục thực có: người có trách nhiệm nhập và xác nhận số lượng, chất lượng, hạn dùng, lô, nguồn cấp và trạng thái. Không lưu dữ liệu thật vào GitHub công khai. Thực hiện yêu cầu đăng ký/thống kê theo Thông tư 68/2026/TT-BQP.
3. Đề nghị bảo đảm bổ sung: so sánh tiêu chuẩn áp dụng đã xác minh và tồn thực tế, gửi người có thẩm quyền xem xét. Không tự lập kế hoạch mua sắm hay xác định định mức khi thiếu căn cứ; chỉ phục vụ vật tư chăm sóc sức khỏe.

## Mẫu biểu và bảo mật
Giữ danh mục F01–F09 của V0.3 ở trạng thái chờ mẫu gốc Cục Quân y/quân y cấp trên. Mẫu nội bộ thử nghiệm không phải mẫu ngành. Chỉ xuất chính thức sau khi đối chiếu mẫu gốc, thẩm quyền, thể thức và kiểm thử in; văn bản hành chính theo NĐ30/2020 và TT68/2023, còn mẫu chuyên ngành giữ nguyên mẫu được phê duyệt. Chỉ huy xem số liệu tổng hợp theo quyền, không mặc nhiên xem hồ sơ cá nhân. Dữ liệu người bệnh, BHYT, ảnh, thuốc thực có, quân số thật và tài liệu nội bộ hạn chế phổ biến không đưa vào kho công khai.

## Trạng thái
Đây là đặc tả điều chỉnh phạm vi, chưa phải ứng dụng đã build. Chưa tích hợp các mô-đun thử nghiệm V0.1–V0.3 thành sản phẩm, chưa xác minh biên chế/giấy phép từng cơ sở, chưa thu đủ mẫu gốc và danh mục thuốc, chưa kiểm thử lâm sàng. Cấu hình JSON là tài liệu thiết kế, không phải cơ chế phân quyền thực tế.
