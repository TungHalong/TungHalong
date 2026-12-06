# ARMY KPI Offline V0.1 — bản thử nghiệm
Ứng dụng quản trị công việc hành chính trên một máy, tiếng Việt. Python 3.10+ (stdlib), trình duyệt hiện đại; không tải CDN, không gửi dữ liệu ra ngoài. Chỉ dùng dữ liệu giả lập. **Không dùng hồ sơ nội bộ hoặc dữ liệu cá nhân thực tế.**

## Chạy
```sh
cd ARMY_KPI_OFFLINE
python3 server.py
```
Mở http://127.0.0.1:8765. Dừng bằng Ctrl+C. Cơ sở dữ liệu snapshot SQLite ở data/demo.sqlite3. Chỉ sao chép DB khi đã dừng server; bản JSON xuất chỉ dùng kiểm tra/đối chiếu, chưa có nhập phục hồi.

## Chức năng
- Đăng ký tháng (nhiệm vụ, căn cứ, sản phẩm, số lượng, hệ số, mốc có trọng số), phê duyệt có căn cứ, giữ kế hoạch gốc.
- Nhiệm vụ phát sinh/chuyển tiếp, xác nhận mốc, nộp, nghiệm thu, yêu cầu bổ sung, gia hạn, chuyển đầu mối.
- So sánh kế hoạch/thực tế, tỷ lệ đến hạn, đúng hạn theo hạn gốc và hạn hiện hành, đôn đốc có nhật ký; không tự động quy trách nhiệm.
- Chốt tuần tại thời điểm ghi nhận, khóa tháng, CSV và JSON. Mốc được xác nhận riêng và không cộng trùng vào tiến độ sản phẩm cuối.
- Không có tự động xếp loại cá nhân; kết quả cần xem xét theo thẩm quyền.

## Kiểm thử
```sh
node tests.mjs
```
25 kiểm tra logic đã chạy bằng chính hàm JS được xuất trong core.mjs trong môi trường kiểm thử Code Mode ngày 06/12/2026. Chưa chạy server Python, kiểm thử trình duyệt, kiểm thử SQLite thực tế hoặc macOS/Windows. Chưa chạy bộ test upstream.

## Giới hạn cần xử lý trước khi sử dụng
Bản mẫu lưu snapshot toàn trạng thái, kiểm tra quy tắc ở client; không phải cơ sở dữ liệu quan hệ có kiểm soát bất biến từ server. Chưa có xác thực, phân quyền, mã hóa, phục hồi, chữ ký, chứng thực minh chứng hoặc chống sửa file trực tiếp; đồng hồ máy có thể sai. Không lưu hồ sơ thật. Chưa có thông báo nền, xuất DOCX/XLSX/PDF, AI, quản lý công văn chuyên sâu, catalog sản phẩm được duyệt, báo cáo quý/năm, điều chỉnh kết quả đã khóa, hay bộ quy tắc được cấp có thẩm quyền phê duyệt. Chốt tuần là snapshot tại ngày hiện tại, không tái tạo lịch sử. Hệ số chỉ thử nghiệm. Phần mềm không tự xác định lỗi hoặc xếp loại cán bộ. Xem SOURCES.md.
