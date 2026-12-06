# Workflow – tự động hóa bộ hồ sơ liên thông (định hướng nghiệp vụ)
Ngày: 2026-12-06. Tên ứng dụng mẹ ARMY WORKFLOW, tên thư mục GitHub Workflow.
## Mục tiêu
Đối tượng ứng dụng con ưu tiên là công cụ lập một loại bộ hồ sơ nhiều văn bản có quan hệ. Thay thế việc chắt lọc, sao chép thủ công giữa Word và việc liên kết ô/sheet bằng Excel bằng cấu hình do người dùng định nghĩa. Mỗi cấu hình bộ hồ sơ được thiết kế một lần, tái sử dụng cho nhiều hồ sơ độc lập. Phôi không chứa nghiệp vụ cố định, mẫu nội bộ hoặc hồ sơ thật.
## Đơn vị liên kết
- Scalar: text, number, date, boolean, enum.
- Rich text: câu, đoạn, danh sách, bảng có định dạng; giữ cấu trúc và tham chiếu nguồn, không chỉ văn bản thuần.
- Block/subtree: mục, tiểu mục và toàn bộ khối con; có ID bất biến không phụ thuộc số thứ tự hiển thị.
- Record/table/attachment: bản ghi, dòng, cột, vùng bảng, phụ lục; có schema và khóa dòng. File đính kèm bằng tham chiếu local được phép, kiểm soát truy cập.
## Thao tác liên kết đề xuất
Khi thiết kế văn bản B, chọn vị trí đích, chọn nguồn A và khối/trường/bảng nguồn, chọn chế độ: copy giá trị, tham chiếu, lấy nguyên khối, trích vùng được đánh dấu, lọc cột/dòng theo điều kiện đã khai báo, ghép đoạn, định dạng, tổng hợp hoặc lặp theo bản ghi. Cấu hình lưu theo ID ổn định, có kiểu đầu vào/đích, toán tử allowlist và điều kiện. Không dùng câu lệnh JS/SQL tự do. Công thức thân thiện như Excel chỉ là cú pháp giao diện; biên dịch thành AST được kiểm tra.
- Nguồn dữ liệu có thể là trường nhập chung của hồ sơ, hoặc khối/trường do người dùng nhập trong mẫu A. Không bắt buộc mẫu A chứa mọi dữ liệu. Nguồn liên kết có thể là A, B, C hoặc bảng dùng chung của chính ứng dụng.
- Sơ đồ DAG hiển thị văn bản/khối, nhánh, hợp nhất. Mỗi liên kết có nguồn, đích, biến đổi, trigger, điều kiện, cách giải quyết xung đột. Bố cục màn hình không quyết định logic.
- AI cục bộ có thể đề xuất trích đoạn, từ khóa và liên kết; người dùng xác nhận từng đề xuất trước khi lưu. Không tự chọn nội dung nghiệp vụ chính thức hoặc thay đổi quy tắc đã duyệt.
## Vòng đời hồ sơ
Một AppDefinition (phiên bản cấu hình) -> nhiều CaseInstance độc lập -> mỗi hồ sơ có nhiều DocumentInstance và DatasetRecord riêng. Khởi tạo hồ sơ trống theo mẫu đã phát hành; nhập nguồn một lần; tạo bản nháp phụ thuộc; xem trước, chỉnh sửa, kiểm tra, duyệt và xuất. Sửa nguồn cập nhật bản nháp theo trigger; bản đã duyệt/phát hành là snapshot giữ nguyên; thay đổi sau đó tạo revision và yêu cầu duyệt lại. Không ghi đè bản đã phát hành. Tính toán idempotent, khóa theo case/version/node/row key, không nối chéo hồ sơ mặc định. Khi một liên kết thiếu dữ liệu/sai kiểu, hiển thị cảnh báo thay vì bịa nội dung.
## Mẫu minh họa trung tính (không phải văn bản thật)
A: phiếu danh mục có khối nội dung, bảng tài liệu; B: phiếu xác nhận lấy nội dung đã đánh dấu và bảng đã chọn; C: phiếu theo dõi lấy thông tin từ B; D: báo cáo tổng hợp từ các trường/danh sách đã xác nhận. Người dùng tự xác định ánh xạ và quy tắc. Cấu hình, nguồn, tệp và bản ghi thật lưu cục bộ.
## Tiêu chí nghiệm thu đề xuất (chưa chạy)
T01 link một trường; T02 link đoạn; T03 link subtree; T04 link bảng có kiểu dữ liệu; T05 giữ mapping khi chuyển số mục; T06 lấy nhiều nguồn theo thứ tự khai báo; T07 hai hồ sơ không lẫn dữ liệu; T08 clone cấu hình không clone case; T09 thay nguồn cập nhật draft; T10 approved snapshot giữ nguyên; T11 cảnh báo trường thiếu; T12 kiểm tra vòng lặp; T13 hiển thị provenance revision/field/block; T14 xem diff trước khi chấp thuận trích đoạn AI; T15 mở lại app con và lập hồ sơ mới; T16 kết xuất đúng bố cục Word/Excel/PDF sau kiểm thử thực tế.
## Trạng thái
Đây là bổ sung đặc tả, chưa triển khai rich text/subtree mapping, fan-in, snapshot bền vững, case isolation trong SQLite, xuất Word/Excel/PDF hay trình công thức thân thiện. Studio v0.2 có nguyên mẫu cây khối, scalar/list mapping và chọn phương án sinh nhiều bản, đã chạy 30/30 kiểm tra logic JS của nguyên mẫu với dữ liệu giả lập. Không suy ra chức năng mới đã hoạt động. Không thay đổi main.
