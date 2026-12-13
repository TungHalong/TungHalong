# ARMY 3D MODEL CREATOR — V0.9 product baseline

Parent commit: 82521503b1c24170855f0abb7e6cd65ce79a8469.

## Mục tiêu
Công cụ tạo sản phẩm trình chiếu trực quan độc lập, phục vụ thuyết minh và giảng dạy trên máy tính offline. Ưu tiên chất lượng đồ họa và khả năng trình chiếu, không mở rộng sang nghiệp vụ hành chính.

## Phạm vi đầu ra
- Vật thể phi vũ khí (ví dụ quả địa cầu, ghế gỗ, bình gốm): mục tiêu nghiên cứu gồm 3D tổng quan, minh họa bộ phận, minh họa bóc tách, hoạt cảnh lắp ghép vật dụng thông thường.
- Vũ khí thực: chỉ hỗ trợ tư liệu nhận diện ngoại hình, lịch sử và an toàn ở mức không hướng dẫn thao tác. Không triển khai tái dựng hình học, chi tiết linh kiện, cơ cấu bên trong, bóc tách, tháo lắp hoặc mô phỏng vận hành vũ khí. Không xây dựng công cụ tái tạo đa dụng nhằm xử lý tư liệu vũ khí.
- Không đăng ảnh/video riêng lên kho công khai.

## Nguyên tắc
Phân biệt rõ ảnh/video gốc, mô hình minh họa và mô hình có căn cứ độc lập. Không tự suy diễn độ chính xác của hình học từ hình ảnh đẹp. Thiếu bằng chứng thì giữ trạng thái chưa xác minh. Ảnh hoặc video 360 độ không đảm bảo có mô hình 3D chính xác.

## Mốc nghiệm thu
1. Tích hợp trình xem GLB cho danh mục tài sản phi vũ khí đã thu thập; kiểm tra quyền sử dụng và hiển thị thực tế.
2. Hoàn thiện giao diện trình chiếu, chú thích, thuyết minh, chuyển trang, toàn màn hình cho học liệu phù hợp.
3. Đánh giá phương pháp số hóa vật thể phi vũ khí trong phạm vi giáo dục; không coi nghiên cứu là triển khai.
4. Sản phẩm độc lập mở được trên máy khác, không cần phần mềm biên tập hay Internet.
5. Kiểm thử trình duyệt thực tế, kiểm tra hiệu năng, lưu trữ và đóng gói theo hệ điều hành.

## Trạng thái kế thừa
V0.6: trình xem tư liệu 2D cục bộ. V0.7: công cụ xuất HTML từ hai mẫu hình học CSS. V0.8: sáu tài sản GLB và danh mục; chưa tích hợp trình xem. V0.9 là đặc tả định hướng, không có bộ tái tạo ảnh/video thành 3D, hoạt cảnh bóc tách, mã đồ họa mới hoặc bộ cài. Chưa chạy build hay kiểm thử mới. Các phiên bản trước giữ nguyên.
