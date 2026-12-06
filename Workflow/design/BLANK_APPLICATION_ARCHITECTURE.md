# Workflow — kiến trúc phôi ứng dụng (quy ước thiết kế)
Tên sản phẩm mẹ: ARMY WORKFLOW. Tên lưu trữ GitHub: Workflow.
## Nguyên tắc
Phần mềm mẹ là một phôi đa năng, không phải bộ hồ sơ cố định. Phôi mặc định không có biểu mẫu nghiệp vụ, dữ liệu người dùng, quy tắc hoặc danh mục dựng sẵn. Các ví dụ thử nghiệm phải tách riêng và chỉ dùng dữ liệu giả lập. Người dùng tự khai báo tên, biểu tượng, menu, phân hệ, biểu mẫu, trường, dữ liệu, quan hệ, điều kiện, quy trình, quyền và kết xuất. Không mặc định bất kỳ nghiệp vụ cụ thể nào. Bộ lõi xử lý dùng chung không đổi khi định hình nghiệp vụ mới.
## Thành phần
- Studio: thiết kế ứng dụng; cấu trúc khối đệ quy của biểu mẫu; bảng/cột động; từ điển trường có ID ổn định; thiết kế đồ thị; điều kiện và ánh xạ; xem trước; kiểm tra tính hợp lệ.
- Compiler/validator: kiểm tra cấu hình, tham chiếu, kiểu, đồ thị và điều kiện; tạo manifest có phiên bản; không chạy mã tùy ý từ cấu hình.
- Runtime: nạp manifest đã kiểm tra, tự dựng menu, giao diện nhập liệu, luồng xử lý và kết xuất. Nhiều ứng dụng dùng chung runtime nhưng dữ liệu và cấu hình độc lập. Mở ứng dụng con không buộc mở Studio.
- Package manager: tạo phôi mới, nhân bản chỉ cấu hình, nhập/xuất gói cấu hình, định hình tên/biểu tượng, tạo shortcut, sao lưu/phục hồi riêng. Sau này có thể đóng gói runtime + cấu hình thành app riêng trên ARM64/Windows.
## Vòng đời
EMPTY -> DESIGNING -> VALIDATED -> PUBLISHED. Không phát hành phôi rỗng hoặc chưa hợp lệ. Sửa cấu hình đã phát hành tạo bản nháp phiên bản mới; kiểm tra migration và sao lưu trước kích hoạt. Không sửa lịch sử hồ sơ đã duyệt. Khởi tạo dự án mới sinh ID mới và không mang theo dữ liệu hồ sơ. Không nhầm đổi tên hiển thị với đổi ID.
## Ranh giới dữ liệu
Chỉ lưu mã nguồn chung và ví dụ tổng quát lên GitHub. Biểu mẫu và dữ liệu nội bộ thật lưu cục bộ trong vùng được phép; không tự gửi Internet, AI trực tuyến hoặc GitHub. Tách gói cấu hình và backup hồ sơ; gói cấu hình cũng có thể nhạy cảm và không mặc nhiên an toàn để chia sẻ. Kiểm quyền truy cập, phân vùng dự án, kiểm tra gói nhập, mã hóa backup và kiểm tra bảo mật trước triển khai thật.
## Tiêu chí nghiệm thu dự kiến
1. Khởi tạo hai phôi rỗng, tên và ID riêng.
2. Thiết kế hai cấu hình khác nhau không sửa mã lõi; không cài phụ thuộc theo từng nghiệp vụ.
3. Publish có kiểm tra; runtime dựng đúng menu và mẫu; chạy không mạng.
4. Nhân bản chỉ cấu hình, không sao chép hồ sơ.
5. Cập nhật v2 của một ứng dụng không đổi v1 của ứng dụng khác; kiểm tra migration.
6. Gỡ ứng dụng không tự xóa dữ liệu; xuất/sao lưu có xác nhận.
7. Mở ứng dụng con bằng shortcut hoặc gói độc lập; khởi động lại vẫn đúng cấu hình.
## Trạng thái thực tế
studio-v0.2 đã có cây khối, ánh xạ, chọn phương án sinh một hoặc nhiều văn bản, nhân bản cấu hình và 30/30 kiểm tra logic JS của bản mẫu. Chưa có trình quản lý phôi rỗng, runtime độc lập, SQLite, publish/migration, đóng gói ứng dụng, kiểm thử browser/ARM64, hoặc nghiệm thu bảo mật. Manifest kèm theo là đặc tả đề xuất, không phải cấu hình đầu vào chạy được với v0.2. Không tuyên bố đã tạo ứng dụng con độc lập.
