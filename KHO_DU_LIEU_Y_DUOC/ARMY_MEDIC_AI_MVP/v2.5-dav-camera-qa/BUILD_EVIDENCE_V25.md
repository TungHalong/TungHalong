# V2.5 – Biên bản kiểm thử kỹ thuật · 22/12/2026
**Kết quả: DEMO kỹ thuật, không nghiệm thu lâm sàng / không nghiệm thu chạy Mac vật lý.**
## Kiểm thử đã chạy
| Nhóm | Số test Python | Kết quả |
|---|---:|---|
| V2.5 (tất cả 2.021 dòng mới, phân trang, tìm kiếm, quyền, flags, model lock, evaluator) | 14 | PASS |
| V2.4 care, kho, chuyển tuyến | 29 | PASS |
| V2.3 sổ, bản chốt, backup | 23 | PASS |
| V2.2 liên thông, văn bản | 26 | PASS |
| V2.0 kho và thu hồi | 24 | PASS |
| App nền | 29 | PASS |
| Advanced | 32 | PASS |
| Live HTTP V1.5 auth / regression | 32 | PASS |
| Live HTTP V2.0 | 3 | PASS |
| Live HTTP V2.4 | 3 | PASS |
| Live HTTP V2.5 | 3 | PASS |
| Migration V2.4 -> V2.5 | 1 | PASS |
| **Tổng** | **219** | **219 PASS** |

9 script JS (VM/mock/static) PASS, gồm kiểm quyền camera bằng mock, đóng camera khi grant đến muộn hoặc ẩn tab, các guard dữ liệu, 9 mẫu đối chiếu đặc trưng và classifier Python/JS riêng (PASS). Không phải test trình duyệt/camera vật lý.
Trích xuất dữ kiện DAV từ bản text nguồn kiểm thử tái lập: diff -qr không khác. SQLite integrity ok. Kho public CSV/SQLite 11.189 dòng, không bảng hồ sơ. Tải riêng 55.158 sản phẩm giả lập theo 111 batch, 3.373 giây nạp, 0.758 giây truy vấn PH05 (lần chạy Linux này; không phải hiệu năng Mac), SQLite 87.642.112 byte, integrity ok. 13 seed sản phẩm riêng trong bảng operational; không trộn giả lập vào kho chứng cứ DAV.
Mô hình QA kỹ thuật synthetic test 450/450 đơn lớp, stress 150 ca nhiều lỗi: 23 đúng nhãn lỗi chính, 40 từ chối, 87 nhãn khác. Không đại diện ảnh thực; không công bố độ chính xác nhận diện bệnh. Cảnh báo riêng chống kết quả lạc quan; chưa có test sức bền ngoài đời.
Gói Mac ZIP CRC và từng byte tệp khớp nguồn, runtime arm64 pin phiên bản và byte-by-byte khớp V2.4, seed sạch dữ liệu vận hành và integrity ok; code thực từ payload chạy Linux Python -I/-B xác nhận (11189,11189,94,30,47). Mach-O arm64 được kiểm header; chưa chạy Mach-O trên Apple Silicon. Chưa ký/notarize, chưa DMG native, chưa test Safari/camera/điện thoại; không đưa bệnh nhân thật vào DEMO.
## Lỗi phát hiện khi cập nhật
- Kiểm thử legacy active PH23 cũ kỳ vọng 9.168 dòng; cập nhật assertion đúng phạm vi V2.5 (API v20 vẫn giữ 9.168). HTTP legacy và VM kiểm số phân hệ/route cũ đã được sửa và chạy lại đạt. Test lịch sử không sửa dữ liệu đầu vào nhằm làm đẹp số liệu.
- Lần gọi http_v20 trực tiếp thiếu PYTHONPATH; chạy lại với PYTHONPATH=. đạt. Log lỗi bước đầu lưu tên results_v25_http_v15.txt; chỉ kết quả rerun pass được tính.
- Hai dòng tài liệu chưa rõ cách ly; xung đột số lượng quyết định 331 lưu riêng, không tự làm sạch theo giả định.
## Chạy lại
Từ thư mục source Python 3.12, Node: python tests/test_v25.py; PYTHONPATH=. python tests/http_v25.py; node tests/camera_js_v25.cjs; python tests/scale_v25.py. Training tùy chọn cần numpy/scikit-learn; chạy tools/train_quality_v25.py chỉ synthetic. Không cần các thư viện này để dùng app. Migration cần V2_4 nguyên bản nằm cạnh V2_5 để test lịch sử. Dữ liệu kiểm nghiệm thật, thiết bị M1 và phê duyệt chuyên môn còn thiếu.
