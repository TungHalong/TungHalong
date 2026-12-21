# V2.6 — Biên bản kiểm thử kỹ thuật, 22/12/2026
**DEMO kỹ thuật, không nghiệm thu lâm sàng, không nghiệm thu chạy trên Mac vật lý.**
## Bằng chứng test
| Nhóm | Test Python | Kết quả |
|---|---:|---|
| V2.6 (từng dòng provenance/hash, độ phủ, truy vết, phân trang, thành phần, quyền, camera và evaluator) | 22 | PASS sau sửa API |
| V2.5 hồi quy | 14 | PASS |
| V2.4 kho, chuyển tuyến, đợt khám, báo cáo | 29 | PASS |
| V2.3 sổ, chốt kỳ và backup | 23 | PASS |
| V2.2 liên thông, văn bản, khóa bản chốt | 26 | PASS |
| V2.0 kho và thu hồi | 24 | PASS |
| App nền | 29 | 29/29 PASS lần chạy lại đầy đủ (lần đầu 28/29; HTTP startup allowance đã sửa) |
| Advanced | 32 | PASS |
| Live HTTP V1.5 phân quyền, bảo mật | 32 | PASS |
| Live HTTP V2.0 | 3 | PASS |
| Live HTTP V2.4 | 3 | PASS |
| Live HTTP V2.5 | 3 | PASS |
| Live HTTP V2.6 | 3 | PASS sau sửa API, có tìm paracetamol thực |
| Migration V2.5 -> V2.6 | 1 | PASS |
| **Tổng distinct theo nhóm (kết quả qua cả lượt sửa và chạy lại)** | **244** | **244 PASS** |

11 script JavaScript PASS (VM/mock/static, không phải trình duyệt thật): 9 fixture Python/JS, kiểm từ chối, cấp quyền muộn, ẩn tab, xóa canvas, ký tự thoát, API binding, phân quyền UI, PH37. Log tests/results_v26_js.txt và results_v26_ingredient_js.txt.
### Dữ liệu, mô hình & tải
- Trích xuất lại 2.148 dòng từ text nguồn đánh số: byte-identical, 63 cách ly. Tổng 13.337 dòng, 13.331 số đăng ký phân biệt; kiểm 13.337 hash, integrity, FK. SQLite/CSV xuất public, 7.994 ứng viên thành phần, không bảng hồ sơ người bệnh. Kiểm CSV không có ô bắt đầu =, +, -, @ sau bỏ khoảng trắng.
- Test quy mô kho operational **55.158 dòng giả lập**, không phải dữ liệu DAV: 111 batch, 3,286s nạp, 0,544s truy vấn, SQLite 98.615.296 byte, integrity ok trên Linux tại lần chạy này.
- Camera training/eval synthetic: 2.000/600/600/600 ảnh train/calibrate/test/stress; all-defect callback 459/459 bình thường và 457/461 stress có cờ hoặc từ chối; không dùng các số này để khẳng định hiệu quả nhận diện bệnh.
- Head synthetic embeddings: 90/90 trong miền, 20/20 OOD từ chối, không phải ảnh hay bệnh thật.
### Gói
Đã kiểm tra CRC toàn ZIP, byte tệp, quyền execute, phiên bản Info.plist, runtime được pin khớp byte-for-byte V2.5, Mach-O header arm64, seed SQLite không dữ liệu vận hành. Smoke chạy mã nguồn **từ đúng payload ZIP** bằng Linux Python: (13337,13337,94,30,54), PH27–PH37 truy xuất, gate bệnh AI đóng. Chưa chạy trên Mac M1 thật, chưa ký/notarize, không DMG native trong lượt này. Tạo DMG bằng công cụ macOS theo hướng dẫn riêng; không tắt Gatekeeper.
### Lỗi thực sự đã phát hiện và xử lý
1. API national_page_v26 nhận query nhưng overview nhận q; test số ĐK cũ thất bại. Đã sửa ánh xạ tại app.py, giữ API query, thêm kiểm tìm kiếm thực qua HTTP, chạy lại đạt. Giữ log initial và thử đổi q bị validator từ chối.
2. Test HTTP nền 50 lần x 0,1s không đủ startup khi chạy nhiều tiến trình và dựng kho lớn. Tăng startup allowance tối đa 400 lần x 0,1s trong test, không thay đổi kiểm tra quyền hoặc logic app. Test HTTP riêng và toàn bộ 29 phép thử nền chạy lại đạt; log lần đầu/target/full retry giữ lại. 
3. Mô hình quality V26.1 trên stress bỏ sót nhiều ảnh thiếu chi tiết, lưu kết quả ban đầu; V26.2 cải thiện đặc trưng làm trơn và đánh giá độc lập, còn 4 ảnh lỗi không cờ/từ chối trong 461 ảnh lỗi stress. Không dùng ảnh bệnh thực hoặc đưa model vào luồng chẩn đoán.
4. PH21/22 giữ dữ liệu chuyên biệt lịch sử, tra bộ hợp nhất V2.6 ở PH23/24/37; không tuyên bố danh mục thuốc Việt Nam đầy đủ hoặc hiệu lực đã xác minh.
### Tái lập
Python 3.12, Node: python tests/test_v26.py; PYTHONPATH=. python tests/http_v26.py; node tests/camera_js_v26.cjs; node tests/ingredient_js_v26.cjs. Chạy regression cùng tên trong tests/. Nghiên cứu tùy chọn numpy/scikit-learn; runtime DEMO không cần chúng. Test migration cần V2_5 cùng cấp. Không có ảnh thực, điện thoại/Mac đích, quyền sử dụng trọng số lâm sàng hoặc kết quả kiểm định độc lập — các nội dung đó chưa đạt điều kiện nghiệm thu.
