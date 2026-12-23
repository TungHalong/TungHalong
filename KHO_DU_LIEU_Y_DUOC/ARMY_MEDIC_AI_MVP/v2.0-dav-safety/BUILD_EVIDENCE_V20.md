# Bằng chứng kỹ thuật V2.0 — 21/12/2026
## Nền tảng và giới hạn
Linux x86_64, Python 3.12, SQLite, Node.js. Kế thừa nguyên gói V1.9 Engineering (SHA-256 f94f510a11e503f2e11db87125c26c63f6f2fdfc001f0040960a7d3bd66126e0). Không ghi đè. Test bằng dữ liệu công khai và hồ sơ giả lập. Không nghiệm thu y khoa, bảo mật sản xuất, triển khai Mac thật hoặc mô hình chẩn đoán.

## Kết quả
- Hồi quy Python A: 71/71; B: 138/138; C: 46/46; D: 32/32. Tổng 287/287.
- Python V2.0: 24/24 (bao gồm 243 tổ hợp dấu hiệu trong một phương pháp thử và kiểm tra băm nguồn); API loopback mới: 3/3; API loopback V1.9: 2/2. Tổng 316/316 phương pháp thử Python thực thi, không cộng 243 tổ hợp như các phương pháp riêng.
- JS: 17 dòng PASS, gồm các kiểm tra helper bằng VM, escape HTML, chặn URL không hợp lệ, số đăng ký, cảnh báo, wire route; không phải kiểm thử render trình duyệt thật.
- Trích xuất lại từ đầu vào đã lưu trong lượt này: 8 phần dữ liệu, coverage/quarantine và danh sách số nguồn thu hồi khớp từng byte. Không phải kiểm chứng thủ công nội dung toàn bộ hồ sơ.
- Tải 55.000 dòng mô phỏng, 110 batch, 2,652 giây nhập và 0,656 giây tìm (Linux cùng lúc tải kiểm thử khác, không suy rộng Mac M1). SQLite integrity ok. Không tính vào số thuốc thật.
- Public export: SQLite integrity ok; schema chỉ 5 bảng dữ liệu công khai, 1 view hợp nhất. 9.168 quan sát lịch sử, 30 quan sát hãng, 94 số-nguồn, 5.945 chuỗi thành phần.
- Bundle: tạo .app unsigned, plist version 2.0, arm64, không nhúng SQLite/ONNX, kiểm tra bash; thử mã chạy từ Resources trên Linux với DB tạm, PH23/24/25/26 và PH22 khớp. Cần Python arm64 bên ngoài. Không phải binary Mac độc lập.
- Browser end-to-end chưa thực hiện được: /usr/lib/chromium/chromium không tồn tại; log giữ nguyên (không kết luận giao diện đạt).
- Chưa test trên Mac M1 vật lý, chưa ký/notarize app, chưa thẩm định nội dung lâm sàng, AI da bị khóa. Không sử dụng hồ sơ/ảnh người bệnh thật trong bản DEMO.

Chi tiết: tests/results_v20_*.txt; TEST_MATRIX_V20.csv. Xem DATA_DAV_V20.md về giới hạn nguồn chính thống và 55.158 hồ sơ mục tiêu.
