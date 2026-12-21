# V1.8 — Bằng chứng kiểm thử kỹ thuật 21/12/2026
Môi trường Linux/Python 3.12, SQLite cục bộ. Chưa chạy trên Mac M1 vật lý; không có nghiệm thu lâm sàng. 
- Bộ riêng PH23: **20/20 đạt** (tests/results_v18_national.txt), bao gồm số lượng, phạm vi, tên quân đội, tìm không dấu, truy xuất alias, thu hồi, xung đột, phân trang, từ chối tham số sai và SQL injection, idempotent, từ chối ghi đè, file export, tách bảng lâm sàng, RBAC.
- Hồi quy discover: **272 ca**, 271 đạt, 1 lỗi môi trường khi import test_browser do thiếu Chromium binary (/usr/lib/chromium/chromium). Không ghi thành 272 PASS. Bao gồm 5 ca HTTP mới (xác thực, 4 vai trò, phân trang, chặn ghi và truy cập tệp thô), kiểm thử đóng gói, mô hình gate, nghiệp vụ, tải 55.158 dòng tổng hợp **mô phỏng** qua kiểm tra nhập CSV. Log: tests/results_v18_regression.txt. Bài tải riêng 55.000 dòng mô phỏng in 2.841 s, search 0.563 s, integrity ok; không phải dữ liệu thuốc thật.
- JavaScript VM: 5 nhóm PH23 và 6 nhóm PH22 đạt, gồm escape HTML, nguồn link an toàn, giữ số đăng ký text, cảnh báo, điều khiển và kiểm tra wiring tĩnh. Node --check đạt; không thay thế trình duyệt thực.
- 80 truy vấn SQLite trên 5.618 dòng công khai: trung vị 15,01 ms, p95 37,23 ms, max 42,05 ms, integrity_check ok (tests/results_v18_query_benchmark.json); mốc Linux, không phải Mac M1.
- Browser PH23: thử thực tế nhưng bị chặn trước khi render do Chromium thực thi bị thiếu; tests/results_v18_browser.txt. Giữ script chạy lại trên môi trường có Chromium. Không có ảnh giao diện giả tạo.
- Cấu trúc ứng dụng Mac ARM64 kiểm tra plist, launcher chmod, bash -n, không đính kèm DB hoạt động, từ chối chạy Linux. App chưa ký/notarize, Python ARM64 3.10+ cài sẵn. 
- Kiểm thử dữ liệu: 3.645/3.662 dòng mới được đưa vào PH23; 17 STT chưa thu thập được hoặc không chắc chắn; 5.618 chứng cứ sau hợp nhất. Trích xuất văn bản, kiểm tra cấu trúc/STT, không xác nhận hiệu lực từng thuốc, không thẩm định thủ công từng dòng.
- Tất cả tệp DB kiểm thử tạm thời, không đưa DB vận hành/dữ liệu bệnh nhân/credentials lên GitHub. Kho DAV đóng gói độc lập chỉ gồm dữ liệu công khai.

Chạy lại: `python tests/test_national_v18.py`; `python -m unittest discover -s tests -p 'test_*.py'`; `node tests/national_js_v18.cjs`; `python tests/browser_v18.py` trên máy có Chromium; chạy Mac thực và đối soát chuyên môn trước khi sử dụng lâm sàng.
