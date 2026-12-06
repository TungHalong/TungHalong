# Phôi phần mềm: người dùng sở hữu dữ liệu, AI nội bộ hỗ trợ thiết kế
Ngày xác lập: 2026-12-06. Tên ứng dụng ARMY WORKFLOW, thư mục GitHub Workflow.
## Quyết định nghiệp vụ
Phôi trắng chỉ cung cấp engine chung. Không nhập sẵn thư viện nghiệp vụ, hồ sơ thật hoặc cơ sở tri thức riêng của từng đơn vị. Người dùng tự số hóa nguồn, tự điền và cập nhật dữ liệu, hoặc dùng AI nội bộ đề xuất cấu trúc, biểu mẫu, quan hệ và luồng phù hợp. Tất cả dữ liệu nghiệp vụ và cấu hình thật được tạo tại chỗ. Ví dụ tổng quát giả lập tách riêng.
## Ba chế độ
1. Manual: thiết kế trực tiếp cấu trúc đệ quy của văn bản, trường, bảng, danh mục, liên kết; nhập/sửa bản ghi.
2. Assisted digitization: nhập file DOCX/XLSX/PDF/ảnh được phép, trích cấu trúc và dữ liệu cục bộ; lưu nguồn, vị trí, phiên bản, độ chắc chắn; cho người dùng sửa lỗi nhận dạng trước khi chấp thuận.
3. Local AI assistant: người dùng mô tả nghiệp vụ hoặc chọn nguồn cục bộ được phép. AI đề xuất mẫu, cấu trúc, từ khóa ổn định, dữ liệu tham chiếu, luồng và điều kiện bằng JSON có schema; không tự ban hành, không chạy mã tùy ý, không có quyền ghi trực tiếp vào kho chính thức. Không gửi dữ liệu đến cloud; khi không có mô hình cục bộ hoặc thiếu căn cứ, chế độ thủ công vẫn chạy. Không suy đoán nội dung biểu mẫu chính thức thiếu nguồn.
## Kiến trúc
Input adapters -> local source vault -> local extraction/OCR -> project-scoped retrieval -> local model -> structured proposal -> schema/graph/type validator -> review and diff -> explicit approval -> transaction apply to draft revision -> normal publication procedure.
- SourceVault: file gốc bất biến theo revision, hash, phân loại, quyền truy cập, tham chiếu trang/ô/đoạn. Kho dữ liệu mỗi ứng dụng độc lập; không truy xuất chéo mặc định.
- DataSource: manual records, structured imports, local file references; dữ liệu tĩnh/động, nguồn gốc, ngày cập nhật, quy tắc kiểm tra, chủ sở hữu. Không ghi đè dữ liệu đã duyệt khi nhập lại; đưa thay đổi vào staging.
- AI proposals: template structure, field schema, dataset schema, field mapping, workflow rule, form draft, validation suggestion. Mỗi đề xuất có nguồn, giả định, điểm cần kiểm tra, căn cứ chưa có. Phân biệt trường đã trích xuất và trường suy luận.
- Proposal revision: gắn workspace ID và base revision. Kiểm tra cùng workspace, revision không cũ, cấu trúc hợp lệ, không có script/SQL tùy ý, không có nguồn chưa được phép, điều kiện sai kiểu, vòng lặp hoặc xung đột. Đề xuất sai bị chặn. Người dùng chọn từng đề xuất; có diff, audit, rollback. Chấp thuận chỉ tạo/sửa bản nháp cấu hình; publish/duyệt hồ sơ là quy trình riêng.
- AI không cần thiết ở runtime: resolver xác định theo rule đã công bố, chạy offline, không phụ thuộc LLM; thay đổi nguồn tính lại nháp, bản duyệt giữ snapshot. Dữ liệu chưa xác nhận không được tự điền vào hồ sơ chính thức. Không tự học xuyên dự án, không fine-tune từ hồ sơ nhạy cảm mặc định.
## AI cục bộ đề xuất (chưa tích hợp)
Tách adapter OCR/text extraction, local embedding/retrieval, local LLM, JSON validator. Có thể khảo sát OCRmyPDF/Tesseract/PaddleOCR cho tài liệu tiếng Việt và llama.cpp/MLX cho Mac ARM64; chỉ chọn sau kiểm tra chất lượng, tài nguyên, giấy phép và bảo mật. Các tên này là ứng viên kỹ thuật, không phải kết quả kiểm thử. Không có API cloud fallback. Model và phụ thuộc được kiểm tra, cài từ nguồn được phép, sau đó chạy không mạng.
## UX
Màn hình nguồn tư liệu: thêm tệp/nhập tay, chọn vùng, xem nguồn, sửa dữ liệu. Màn hình AI: chọn phạm vi tư liệu, mô tả yêu cầu, xem đề xuất bên cạnh tài liệu gốc, so sánh diff, chọn chấp thuận/từ chối, mô phỏng. Màn hình cấu hình: lưu phiên bản, xuất gói cấu hình không chứa hồ sơ mặc định; cảnh báo gói cấu hình vẫn có thể chứa thông tin nội bộ. Không sao lưu/đồng bộ lên GitHub tự động.
## Nghiệm thu dự kiến, chưa chạy
T01 phôi rỗng; T02 nhập thủ công không AI; T03 OCR lưu vị trí nguồn; T04 lỗi nhận dạng có thể sửa; T05 đề xuất trường thiếu căn cứ được gắn cờ; T06 AI không ghi trực tiếp; T07 từ chối đề xuất không đổi cấu hình; T08 base revision cũ bị chặn; T09 truy cập chéo workspace bị chặn; T10 schema sai/vòng lặp bị chặn; T11 nội dung tài liệu không được coi là chỉ thị hệ thống; T12 mô hình tắt, engine vẫn chạy; T13 network disabled; T14 dữ liệu thật không có trong gói mã nguồn; T15 log, backup và rollback; T16 kiểm thử dữ liệu tiếng Việt trên ARM64.
## Trạng thái
Đây là đặc tả bổ sung, chưa xây dựng OCR, local LLM, vault, staging/approval hay kiểm thử offline thực tế. Studio 0.2 trước đó có 30/30 kiểm tra logic với dữ liệu giả lập; không suy ra các chức năng AI đã đạt.
