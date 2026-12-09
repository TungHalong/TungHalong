# V0.9.9 · Kiểm tra bản thử nghiệm
Ngày 09/12/2026 trên Mac ARM64, các bộ JavaScript trong thư mục chính và Studio đã chạy thành công. 18 ca mẫu Office và 4 ca PDF đạt. Hai ca HTTP kiểm tra quét, xuất, mở lại Word/Excel và từ chối lượt lưu đã lỗi thời. Kiểm thử phục hồi so khớp nội dung SQLite, giữ bản trước phục hồi và tăng phiên bản ghi.

**Quản trị cấu hình.** Mở Quản trị cấu hình nghiệp vụ, chọn danh mục, bổ sung chức danh, chuyên ngành, chức trách, sản phẩm, tiêu chí, biểu mẫu hoặc quy tắc. Ghi từng mục vào bản nháp, kiểm tra liên kết, lưu gói, xác nhận thử nghiệm và gắn phiên bản vào tháng. Khi nhập cấu hình schema 1 cũ, màn hình thông báo những thuộc tính được bổ sung. Đối chiếu kết quả trước khi lưu.

**Mẫu giả lập.** Trong phần nhập mẫu, chọn DOCX, XLSX hoặc PDF rồi xác nhận và quét. Đối chiếu trường và vị trí nguồn. Với trường Office đánh dấu {{TEN}}, nhập giá trị rồi tải bản sao theo mẫu gốc. Mốc này đã thử với đoạn văn, bảng và ô gộp. Chưa nghiệm thu bản in, OCR trang quét hay bảng có số hàng biến đổi.

**Sao lưu.** Trong thư mục nguồn chạy python3 backup.py backup DATABASE COPY. Để phục hồi chạy python3 backup.py restore DATABASE COPY PREVIOUS. Dùng đường dẫn mới cho COPY khi sao lưu và cho PREVIOUS khi phục hồi. Tải lại giao diện sau phục hồi. Dữ liệu của bản đóng gói ở Library/Application Support/ARMY KPI/demo.sqlite3 trên Mac và LOCALAPPDATA/ARMY KPI/demo.sqlite3 trên Windows.

**Đóng gói.** Trên hệ điều hành đích có Python 3.12, cài PyInstaller, lxml và pypdf, chạy python build_offline.py. Chạy python smoke_binary.py với đường dẫn chương trình để kiểm tra bản đóng gói (môi trường kiểm thử cần python-docx). Bản Mac đã chạy với dữ liệu tạm. Nghiệm thu nghiệp vụ của đơn vị, đối chiếu in thực tế và xác nhận biểu mẫu chính thức còn mở.
