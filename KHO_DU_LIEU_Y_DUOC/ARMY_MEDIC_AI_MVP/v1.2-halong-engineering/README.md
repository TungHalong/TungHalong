# ARMY MEDIC AI · Hạ Long UI V1.2 – Engineering DEMO
21/12/2026 — tiếp nối V1.1, không thay thế ứng dụng bảo mật gốc V1.0 RC1.
## Khởi chạy
Mac M1: giải nén, Python 3.10+ ARM64, chạy `bash START_MAC.command`. Không yêu cầu CDN. Hoặc `python3 app.py --no-browser` rồi mở http://127.0.0.1:8899. DB mới mặc định ~/.army-medic-v12-demo/demo.sqlite; không mở vault V1.0 hoặc DB V1.1 gốc. Chỉ dữ liệu DEMO, không nhập hồ sơ thật. Đã kiểm tra backend Linux; chưa build .app, kiểm tra Safari/Mac M1/trình duyệt hoặc camera thiết bị thực.
## Mở rộng
15 phân hệ kế thừa và PH16 Trung tâm kiểm soát chuyên sâu:
- Danh mục phân trang (tối đa 500/trang), tìm hoạt chất/tên/GPLH, tổng số kết quả.
- Nhập lô tối đa 500 dòng: kiểm số dòng khai báo, định danh lô SHA256, nhập nguyên tử, phát hiện lặp giữa lô, lưu mâu thuẫn thành phiên bản riêng, không ghi đè dữ liệu hiện có. Ghi nhận đối soát/từ chối với mã DEMO; KHÔNG có quyền duyệt lâm sàng.
- Cách ly sản phẩm, lô; chặn giảm tồn khi cách ly/hết hạn ở cả API cũ và mới. FEFO chỉ lập phương án mô phỏng, loại lô hết hạn, sai đơn vị, cách ly, thiếu số lượng. Không thực hiện cấp thuốc.
- Ghi sổ điều chỉnh có khóa chống lặp; yêu cầu đồng thời cùng mã chỉ ghi một lần; mã đã dùng với nội dung khác bị từ chối.
- Kiểm kê đối chiếu số dư/sổ giao dịch; integrity_check, kiểm khóa ngoại.
- Diễn biến nhiều lần theo lượt khám, nháp bàn giao tập hợp bảng kiểm dấu hiệu, diễn biến, phiếu chuyển tuyến. Không tự kết luận an toàn hoặc chẩn đoán.
- Thẻ tham khảo WHO 6 chủ đề, có nguồn/phiên bản, không phác đồ điều trị.
## Dữ liệu và giới hạn
167 mục tri thức và 41 liên kết kế thừa, 42 nguồn kế thừa V1.1, 13 sản phẩm từ công bố DAV (1 cũ + 12 mới), 6 thẻ tham khảo riêng. Không cộng thẻ thành 6 bệnh mới độc lập vì có thể trùng catalog. Không tự xác nhận giấy phép hiện hành. Nhiều trường đường dùng/phóng thích chưa xác minh. Không có danh mục tủ thuốc quân y thật, giá, tồn thật, tương tác/định liều được thẩm định hoặc mô hình AI ảnh.
DAV công bố 55.158 bản ghi đăng ký gốc tại kết quả tra cứu; không đồng nghĩa 55.158 thuốc hiện hành. Chưa tải toàn bộ dữ liệu đăng ký, thu hồi, gia hạn, thay đổi. Bản ghi quan sát không phải giấy phép đang còn hiệu lực. Mọi sản phẩm ở trạng thái pending cho sử dụng, mọi phiên bản đối soát chỉ DEMO.
### Nhập dữ liệu đầy đủ khi có tệp nguồn
1. Xuất bản được phép từ DAV, gồm quyết định gốc, thay đổi/gia hạn/thu hồi; lưu nguyên tệp, ngày, SHA256, số dòng.
2. Ánh xạ CSV theo data/dav_import_template.csv; giữ tên hoạt chất và hàm lượng từng thành phần, không tự suy đoán. Chạy `python3 import_dav.py mapped.csv batches`.
3. PH16 nhập mỗi JSON và số dòng khai báo; xem hash, số nhập, lặp, mâu thuẫn. Dùng catalog phân trang đối chiếu số dòng.
4. Dược sĩ đối soát nhãn, muối, thành phần, hàm lượng, dạng, đường, cơ chế phóng thích, thu hồi/gia hạn và phạm vi sử dụng. Chỉ ghi nhận đối soát DEMO trong bản này; chưa có quy trình phê duyệt thật.
5. Quản lý file gốc, phân quyền và review chuyên môn trước khi nhập hệ thống thật. Hash lô hiện tính trên nội dung JSON chuẩn hóa, không thay hash file gốc. PH05 API nhập cũ còn giữ cho hồi quy, PH16 là luồng khuyến nghị.
## Kiểm thử
`python3 tests/test_app.py` — 29 ca hồi quy.
`python3 tests/test_advanced.py` — 32 ca chuyên sâu.
`python3 tests/test_http_v12.py` — 10 ca HTTP.
`python3 tests/test_scale.py` — 55.000 bản ghi hoàn toàn giả lập, 110 lô. Không lưu bộ giả lập vào ZIP, không coi là thuốc thật.
Kết quả lưu trong tests/*.txt, scale-results.json, TEST_MATRIX.csv. Tốc độ phụ thuộc máy; kết quả Linux không suy diễn cho M1. Kiểm tra cú pháp JS, launcher; browser thực bị chặn vì thiếu executable. Không kiểm thử an ninh độc lập.
## Bảo mật và AI
Chạy loopback, token phiên và kiểm tra Origin/Host; file tĩnh bị giới hạn đường dẫn. Chưa mã hóa DB, phân quyền nhiều người dùng, tích hợp vault, kiểm toán độc lập. AI ảnh vẫn khóa, ảnh thử chỉ cục bộ; không phân tích, không gửi ảnh. Nếu có dấu hiệu nguy hiểm, không chờ AI. Không dùng phiên bản này với hồ sơ thật, mua/cấp thuốc hoặc quyết định điều trị.
## GitHub
Mã mới và dữ liệu công bố nguồn công khai đặt ở nhánh phát triển riêng của PR #1; SDK và catalog kế thừa không đồng bộ vào kho công khai khi chưa rà quyền. Checkout dựng lại bằng prepare_inputs.py với ba ZIP gốc. Không ghi đè nhánh main.
