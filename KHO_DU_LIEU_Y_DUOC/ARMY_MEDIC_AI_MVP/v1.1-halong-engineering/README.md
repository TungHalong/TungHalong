# ARMY MEDIC AI × Hạ Long UI – V1.1 Engineering DEMO
21/12/2026. Bản phát triển riêng. Không thay thế V1.0 RC1 secure, không mở vault cũ, không dùng hồ sơ thật.

## Chạy
- Mac M1 với Python 3.10+ ARM64: giải nén, chạy `bash START_MAC.command`. Python chỉ dùng thư viện chuẩn; server loopback 127.0.0.1:8899.
- Linux/Windows có Python 3.10+: `python3 app.py --no-browser`, mở http://127.0.0.1:8899.
- SQLite riêng tại ~/.army-medic-v11-demo/demo.sqlite. Có token chống request chéo nguồn; KHÔNG có RBAC, mã hóa DB, quản lý khóa hay chứng nhận an ninh. Chỉ mã DEMO và thông tin mô phỏng. Không dùng ảnh thật.
- Kiểm thử `python3 tests/test_app.py`. Optional browser `python3 tests/test_browser.py` cần Playwright/Chromium; môi trường hiện tại không có executable Chromium thực.
- Sao lưu file mới `python3 app.py --backup /path/copy.sqlite`; kiểm integrity_check. Phục hồi chỉ thử bản sao vào đường dẫn mới bằng --db, không thay vault V1.0.
- GitHub chứa mã mới, không đưa dữ liệu bệnh nhân, không tải lại SDK/tài nguyên người dùng hoặc catalog có trích nguồn vào repo công khai. Để dựng lại checkout, chạy `python3 prepare_inputs.py --rc /path/RC0.1.zip --base /path/RC1.zip --ui /path/Halong.zip` (đúng SHA256 gốc). Gói bàn giao có SDK và catalog đã chuẩn bị.

## 15 phân hệ
| Phân hệ | Trạng thái |
|---|---|
| PH01 Tổng quan | số đếm SQLite, nhật ký |
| PH02 Hồ sơ | thêm mã DEMO, tiền sử/dị ứng giả lập |
| PH03 Khám | lưu lượt, trạng thái bảng kiểm, không khám thật |
| PH04 AI hỗ trợ | truy xuất quan hệ triệu chứng–tài liệu; không dùng LLM, không dự đoán bệnh |
| PH05 Dược | tìm 41 mục thuốc kế thừa và sản phẩm đăng ký gốc, import JSON |
| PH06 Tủ thuốc | lô, giao dịch, kiểm âm tồn và đề nghị bổ sung nháp |
| PH07 Đối chiếu | khớp đầy đủ thành phần/hàm lượng/dạng/đường/phóng thích; thiếu thuộc tính thì không trả ứng viên |
| PH08 An toàn | trùng tên hoạt chất; tương tác, dị ứng và liều đều chưa xác minh |
| PH09 Camera | file picker/capture dạng mobile, xem trước, kích thước; không upload, không AI |
| PH10 Bệnh học | 45 mục bệnh, nguồn, Hạ Long registry SDK |
| PH11 Sơ cấp cứu | bảng kiểm 3 trạng thái và thư viện cảnh báo, chưa phê duyệt lâm sàng |
| PH12 Chuyển tuyến | phiếu nháp, gửi/nhận mô phỏng, không có thông tin liên lạc thực |
| PH13 Phòng dịch | thống kê lượt ngày; chưa phát hiện cụm bệnh/dịch |
| PH14 Báo cáo | JSON mô phỏng; 9 biểu mẫu kế thừa trong catalog chưa nối renderer bảo mật cũ |
| PH15 Quản trị | nhật ký/backup, chưa RBAC/mã hóa |

## Dược phẩm: thu thập và ETL
Cổng DAV công bố khoảng 55.158 bản ghi đăng ký gốc tại thời điểm tra cứu, nhưng cổng tự nêu chưa đầy đủ thay đổi, đính chính, thu hồi. **Không phải số thuốc hiện hành**, không phải số biệt dược đã tải. Chỉ 1 bản ghi sản phẩm Qrifum số GPLH 890100221626 được đối chiếu trên công bố OTC của DAV, lưu nguyên tên/hoạt chất/hàm lượng/quyết định/hạn công bố; trường phóng thích chưa xác minh, toàn bộ sản phẩm chờ duyệt. Route suy từ dạng kem ngoài da; không xác nhận tương đương điều trị. Không mua/cấp/kê theo bản này.
Để nhập hàng loạt: sử dụng bản xuất được phép từ DAV, giữ file gốc, hash, ngày và quyết định; ánh xạ thủ công các cột theo data/dav_import_template.csv. Tách thành phần và hàm lượng từng hoạt chất bằng đối chiếu nhãn, không suy từ tên. Chạy `python3 import_dav.py mapped.csv batches` (tách tối đa 500 dòng/lô); nhập JSON từng lô PH05. Nhập nguyên tử, từ chối trùng số GPLH. Lô có cập nhật số đăng ký đã tồn tại phải được đối soát, không ghi đè. Chưa có đồng bộ tự động, thu hồi/gia hạn, review workflow dược sĩ thật, kho thật hay giá mua.
Yêu cầu bước sau: bổ sung lịch sử phiên bản sản phẩm, tài liệu nguồn với SHA256, giấy phép nhập, dữ liệu nhãn/thu hồi/gia hạn, đối chiếu danh mục thực cấp quân y; xác minh độc lập trước mở trạng thái sử dụng.

## Bệnh và triệu chứng
Kế thừa 167 mục, 35 nguồn, 41 liên kết; bổ sung 7 nguồn chính thống định hướng gồm DAV, WHO BEC và WHO Việt Nam. Không coi là danh sách đầy đủ hoặc thống kê tần suất ở tiểu đoàn. Ưu tiên nghiên cứu hô hấp, tiêu hóa, sốt truyền nhiễm, da liễu, tổn thương huấn luyện, bệnh do nhiệt; cần dữ liệu tổng hợp đã ẩn danh và phê duyệt. Không ghi quy tắc chẩn đoán hoặc phác đồ tự tạo.
WHO BEC hỗ trợ cấu trúc đánh giá ban đầu; chương trình không thay hướng dẫn cấp cứu. Cờ có dấu hiệu nguy hiểm → cần báo ngay theo quy trình, chưa rõ → không đủ thông tin, tất cả không → vẫn cần đánh giá chuyên môn.

## AI camera, kế hoạch đủ điều kiện
Chưa có trọng số, dữ liệu huấn luyện hay dự đoán. Mô hình triển khai sau cần: phê duyệt quyền ảnh; dữ liệu từng bệnh và ca không thuộc phạm vi; nhãn bác sĩ độc lập; chia train/test theo người, cơ sở và thiết bị; kiểm định ngoài trên sắc tố da và ánh sáng; đo độ nhạy, đặc hiệu, false negatives, từ chối dự đoán và hiệu chuẩn; tiền cứu, giám sát drift, giám sát sự cố. Không suy ra độ chính xác từ test UI. Điện thoại chưa kết nối mạng riêng; thiết kế sau cần TLS, ghép thiết bị, quyền, mã hóa và xóa ảnh theo quy chế.

## Bảo toàn và nghiệm thu
3 đầu vào đã kiểm SHA256; RC0.1 và RC1 kiểm manifest, SDK trùng bytes bản Hạ Long gốc ngoại trừ profile tùy chỉnh. Giữ mã gốc độc lập. Gói V1.1 là workbench mới, chưa hợp nhất secure_v10, chưa build .app Mac, không nghiệm thu lâm sàng, không kiểm thử thiết bị thật. 29 test backend/API đạt; trình duyệt bị chặn do thiếu executable. Xem tests/results.txt và browser-results.txt. Không xem test kỹ thuật là bằng chứng an toàn.
