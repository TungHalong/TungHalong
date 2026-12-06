# TIẾN ĐỘ AI Studio V0.3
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
