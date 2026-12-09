# TIẾN ĐỘ AI Studio V0.3
## V0.9.5.5 — kiểm kê PDF giả lập
Có thể chọn PDF tối đa 6 MiB để xem số trang, kích thước trang, số dòng và lớp chữ trích xuất theo từng trang. Tệp mã hóa bị từ chối; trang không có lớp chữ được đánh dấu để OCR và kiểm tra thủ công. PDF chỉ để nhận diện/đối chiếu, chưa nhập trường và chưa kết xuất theo mẫu. Chạy `python3 -m unittest -q test_pdf_structure` để kiểm thử bốn ca giả lập. Nguồn nghiên cứu KPI nằm tại `../KPI_FRAMEWORK.md`; tên thư mục trên Mac là ARMY KPI.
Bản thử nghiệm dữ liệu giả lập. Giữ nguyên V0.2. Chưa đủ điều kiện xử lý dữ liệu thật.
## Chạy
```
cd "Tiến độ/studio"
python3 server.py
```
Mở http://127.0.0.1:8766. Có ví dụ A–D, chỉnh JSON, xem chuỗi phụ thuộc, đề xuất AI, chọn đề xuất, chạy thử, đối chiếu kỳ vọng và xuất HTML offline. Không cần cài AI để thử ví dụ có sẵn. Giao diện thiết kế JSON trước, chưa có kéo thả. Tệp thành phẩm dùng trình duyệt, không gọi Ollama; không phải exe, không có lưu hồ sơ hoặc xuất DOCX/XLSX; in qua trình duyệt.
## Ollama Windows / AMD RX 5700 XT
Mục tiêu thử Qwen3.5 9B Q4, dự phòng 4B hoặc Qwen3 8B. Cài driver và Ollama, kiểm tra tên tag trong thư viện trước khi pull. Chỉ cho phép endpoint 127.0.0.1:11434; không có fallback cloud. Cần cấu hình Ollama no-cloud, tắt mạng khi thử nghiệm. API /api/tags và /api/chat, schema JSON, một yêu cầu cùng lúc, keep_alive=0. Chưa đo Vulkan/VRAM hoặc gọi mô hình thật. Chưa có embedding, OCR, nhập Word, xác thực, mã hóa, ký số, bảo vệ chống sửa file. Không đưa tài liệu mật vào môi trường.
## Test
node tests.mjs — 38 ca engine thực tế đã chạy trong môi trường JS Code Mode. Server/UI/HTML export chưa được chạy end-to-end. Gói thử nghiệm không có dữ liệu mẫu, nhưng cấu hình do người dùng nhập có thể chứa nội dung nhạy cảm nên chỉ dùng dữ liệu giả lập.

## V0.3.1 — thao tác trực quan và thành phẩm
- Tạo/xóa văn bản; thêm/sửa/xóa/sắp xếp trường; mục/tiểu mục; cấu hình cột bảng; chèn từ khóa vào thân văn bản. Mã trường/văn bản đã tạo không đổi. Chặn xóa nguồn đang dùng và chặn sửa kiểu gây lỗi.
- Chọn nguồn–đích hoặc kéo mã nguồn lên dòng đích để soạn công thức LAY. Chỉ lưu khi nhấn Lưu quy tắc; thay quy tắc phải xác nhận. Có danh sách các cạnh phụ thuộc, không phải canvas kéo thả vị trí node.
- Lưu/mở dự án JSON, tạo dự án mới. Nhập TXT đã đánh dấu từ khóa {{MA_TRUONG}}; tất cả trường nhập mặc định là text. Chưa đọc DOCX/XLSX/PDF hoặc tự nhận dạng cấu trúc bằng AI.
- Packager tách riêng, kiểm thử đầy đủ trước khi xuất; runtime HTML có bảng nhập theo dòng, tự tính lại, in và lưu/mở dữ liệu JSON đúng mã phiên bản. Fingerprint chỉ là mã nhận diện phiên bản không phải chữ ký hay kiểm chứng chống sửa. Thành phẩm không gọi AI và không có kết nối mạng.
- Chạy node tests.mjs và node tests-designer.mjs. Xem V031_TESTS.md: 38 hồi quy + 34 ca mới đã chạy trong môi trường JS Code Mode, chưa kiểm thử trình duyệt/Windows, Ollama/GPU, Python HTTP hoặc file thật. Không dùng dữ liệu nội bộ.

## V0.4 — mẫu Office
Cài `python -m pip install -r requirements-office.txt` trước khi sử dụng. Đánh dấu {{MA_TRUONG}} trong DOCX/XLSX, quét mẫu, nhập danh mục trường vào văn bản mới, đổi kiểu và nối luồng. Chọn đúng mã văn bản, nhập dữ liệu đầu vào và xuất bản sao Office từ engine. Tệp gốc không bị ghi đè; mẫu được giữ trong RAM phiên trình duyệt, chưa lưu cùng dự án và phải chọn lại khi mở. Không tự nhận diện trường chưa đánh dấu. Không hỗ trợ bảng lặp, đoạn nhiều dòng, công thức tính lại Excel, PDF/OCR hoặc xuất Office từ thành phẩm HTML. Cần máy chủ Python cục bộ để xuất Office. 18/18 kiểm thử mô-đun Python đạt; tích hợp HTTP/UI chưa chạy end-to-end. Xem V04_OFFICE_TESTS.md. Chỉ dữ liệu giả lập.
