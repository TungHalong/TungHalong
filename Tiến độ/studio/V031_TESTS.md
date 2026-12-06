# V0.3.1 — Logic validation
Ngày 06/12/2026. Đã chạy 38 ca engine cũ và 34 ca designer/packager mới bằng mã JS thực tế trong môi trường Code Mode. Ca kiểm tra cú pháp JS thành phẩm sử dụng Function constructor CHỈ trong kiểm thử, không trong runtime. Không phải kiểm thử DOM/browser. Không chạy Ollama/GPU, Python hoặc build exe.

- PASS S01 thêm văn bản
- PASS S02 chặn trùng văn bản
- PASS S03 thêm trường
- PASS S04 chặn trùng trường
- PASS S05 sửa nhãn
- PASS S06 sắp xếp
- PASS S07 nối nhiều tầng
- PASS S08 không ghi đè ngầm
- PASS S09 thay quy tắc có xác nhận
- PASS S10 chặn xóa nguồn
- PASS S11 chặn xóa văn bản đang liên kết
- PASS S12 chặn đổi kiểu
- PASS S13 chặn từ khóa không có
- PASS S14 sửa mẫu
- PASS S15 sơ đồ đúng
- PASS S16 gỡ liên kết
- PASS S17 chặn xóa từ khóa đang in
- PASS S18 xóa trường an toàn
- PASS S19 xóa văn bản không liên kết
- PASS S20 không lưu trường tính
- PASS S21 mở/lưu dự án
- PASS S22 phân biệt dự án và thành phẩm
- PASS S23 nhận từ khóa và loại trùng
- PASS S24 báo từ khóa sai
- PASS S25 thành phẩm offline
- PASS S26 không kèm dữ liệu thử hoặc endpoint AI
- PASS S27 hai khối script
- PASS S28 cú pháp JS thành phẩm
- PASS S29 runtime đọc package
- PASS S30 escape dữ liệu HTML
- PASS S31 yêu cầu xác nhận khóa
- PASS S32 chặn nguồn engine sai
- PASS S33 định danh phiên bản ổn định
- PASS S34 phát hiện phiên bản đổi

Chạy lại bằng `node tests.mjs` và `node tests-designer.mjs`.
