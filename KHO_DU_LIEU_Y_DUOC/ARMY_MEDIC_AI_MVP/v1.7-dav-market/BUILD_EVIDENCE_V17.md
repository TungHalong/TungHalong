# Bằng chứng kỹ thuật V1.7 (21/12/2026)

## Thực chạy trong môi trường Linux
- 246/246 phép thử Python: 34 kho thị trường mới, 27 HTTP RBAC (6 mới), 29 app, 32 advanced, 10 HTTP v12, 23 V13, 23 V14, 30 V15, 9 cổng mô hình, 2 gói Mac, 27 kho quân đội V16. Chi tiết `tests/results_v17_market.txt` và `tests/results_v17_final_test_*.txt`. Hai bộ model_gate/military cần PYTHONPATH=. và đã chạy lại thành công.
- 4 nhóm kiểm thử JavaScript chất lượng ảnh kế thừa; 6 nhóm JS mới (VM Node, render HTML nguồn DAV/hãng, mã số dạng text, URL allowlist, escaping, cảnh báo dạng/quy cách, kiểm tra tĩnh wiring). `node --check app.js` đạt. Không gọi kết quả này là kiểm thử trình duyệt.
- Playwright browser smoke `tests/browser_v17.py` đã thử khởi chạy nhưng thiếu tệp thực thi /usr/lib/chromium/chromium trong môi trường. **BLOCKED**, chưa có kết quả render thật 22 màn hình. Giữ log `tests/results_v17_browser.txt`. Kịch bản GUI có thể chạy lại khi Chromium được cài đúng.
- Thử tải 55.000 bản ghi **GIẢ LẬP** vào hệ thống kế thừa, 110 lô, truy vấn và kiểm tra SQLite integrity OK. Log `tests/results_v17_scale.txt`. Không phải 55.000 thuốc thực và không cộng vào kho dữ liệu thật. 
- Kiểm tra 1.938 dòng DAV (1.930 cấp/gia hạn + 8 thu hồi), 18 dòng nguồn hãng và xuất CSV/SQLite độc lập; ID duy nhất, số ĐK nguyên văn, không ghi đè, phát hiện sửa nội dung, từ chối URL ngoài danh sách, phân trang, tìm cũ/mới chính xác, phân quyền đọc, không thay đổi tồn kho. Dữ liệu PH21 vẫn 43 chứng cứ. 
- 35 dòng liên quan Armephaco chờ rà soát: 13 số ĐK đã xuất hiện trong V1.6, 22 số ĐK chưa xuất hiện trong bộ V1.6; chưa hợp nhất, không cộng số lượng V1.6.
- Bundle Mac Apple Silicon kiểm tra cấu trúc plist, quyền launcher, bash syntax, Linux rejection; chưa ký/notarize, chưa chạy trên Mac M1 vật lý, chưa nhúng Python. 
- Không kiểm định lâm sàng, không kiểm chứng mạnh chữ ký PDF, không kiểm toán bảo mật, không xác nhận hiện hành/cung ứng, không đưa bệnh nhân thật lên GitHub. AI phân loại chẩn đoán vẫn bị khóa.

## Kế thừa
Sao chép V1.6 sang V1_7, giữ nguyên bản gốc; thông tin phiên bản trước xem README_V1_6.md. Dữ liệu trực tiếp hãng là tham chiếu độc lập, không tự nối đăng ký hoặc đánh giá tương đương. 
