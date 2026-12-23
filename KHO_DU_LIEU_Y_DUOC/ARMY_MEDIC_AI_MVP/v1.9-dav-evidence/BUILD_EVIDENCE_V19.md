# Bằng chứng kỹ thuật V1.9 — 21/12/2026
Môi trường Linux x86_64, Python, SQLite, Node; không phải Mac M1 hay thử nghiệm lâm sàng.
- Bộ PH24/V1.9: 16/16 test đạt (results_v19_evidence.txt). Thử số lượng kho, đối soát trường nguyên văn, phân biệt đơn vị/dạng, loại tham số sai và SQL injection, phân trang, phân quyền, liên kết, tách kho khỏi tủ thuốc.
- Đồ thị số đăng ký tổng hợp: 3/3 ca nhánh, chu trình, trùng số, kiểm tra sửa SHA. Không đưa dữ liệu mô phỏng vào kho thật. (results_v19_graph.txt.)
- API loopback có xác thực: 2/2 nhóm test đọc của 4 vai trò, truy vấn, so sánh, từ chối ghi, dữ liệu sai, cross-origin (results_v19_http.txt). 
- JavaScript VM: 17 nhóm kiểm tra in ra PASS (PH23, PH22, mô hình chất lượng ảnh, PH24), encode HTML, link nguồn, số ĐK text, cảnh báo và wiring tĩnh. Node --check đạt. Không phải browser thực.
- 80 truy vấn SQLite PH24 trên 8.217 dòng: median 5,35 ms; p95 7,08 ms; max 8,42 ms; integrity_check=ok. Mốc Linux trong phiên thử này; không suy ra hiệu năng Mac.
- Tái trích 14 quyết định: 2.599/2.603 dòng; 4 cách ly. Đối chiếu byte toàn bộ 22 JSON tái tạo. 210/2024 (193 dòng) chưa nhập. Chưa đối chiếu thủ công từng dòng, chưa xác minh hiệu lực/độ chính xác lâm sàng từng thuốc.
- Tệp công khai: SQLite chỉ có national_dav_v19 và evidence_projection_v19, integrity_check=ok, 8.217 dòng CSV và 5.398 chuỗi thành phần trong chỉ mục. Không có dữ liệu bệnh nhân/tài khoản hay mô phỏng 55.158 dòng trong gói dữ liệu công khai.
- Browser V1.9: thử chạy thực, bị chặn trước khi render do thiếu Chromium executable (/usr/lib/chromium/chromium). Log results_v19_browser.txt. Không có chứng cứ test giao diện thực.
- Cấu trúc .app (plist, ARM64, launcher quyền thực thi, bash -n, từ chối Linux) kiểm thử; runtime trong Resources trên Linux mở PH23/24 với 8.217 dòng. Chưa chạy Mac M1 vật lý/chưa ký hoặc notarize.
- Mô hình phân loại bệnh da chưa thẩm định/khóa; kiểm tra chất lượng ảnh tổng hợp kế thừa. Không tuyên bố chẩn đoán chính xác.

## Hồi quy toàn bộ
`python -m unittest discover -s tests -v`: 288 ca, **287 PASS, 1 ERROR môi trường** (import test_browser, thiếu Chromium executable). 396,815 giây; log đầy đủ results_v19_regression.txt. Bộ 16 test PH24 nằm trong tổng 288, không cộng lại khi báo tổng. 2 HTTP độc lập và 3 đồ thị độc lập ngoài bộ discover. Các thử tải 55.158 dòng **mô phỏng** (V13/V14) trong bộ hồi quy; thử 55.000 dòng tổng hợp riêng (chạy khi import test_scale) có 110 lô, 2,375 giây nhập và 0,478 giây tìm, SQLite integrity ok. Không dùng làm bằng chứng đủ 55.158 thuốc DAV thật. Test matrix V1.9 lưu cả ca đạt và điểm chặn.
Sau thay đổi giao dịch đọc PH24/V1.9, chạy lại 16/16 và 2/2 test chuyên biệt đạt. Các kiểm thử trích xuất và gói runtime cũng đạt. SHA256 ZIP V1.8 gốc trước/sau vẫn là 485f146611936b25c27b46f4d39e97aa921f9d9558e84bdda77a3862efd3339a.
