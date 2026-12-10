# Tiến độ V0.2 — bản thử nghiệm
Ứng dụng quản trị công việc hành chính trên một máy, tiếng Việt. Python 3.10+ (stdlib), trình duyệt hiện đại; không tải CDN, không gửi dữ liệu ra ngoài. Chỉ dùng dữ liệu giả lập. **Không dùng hồ sơ nội bộ hoặc dữ liệu cá nhân thực tế.**

## Chạy
```sh
cd "Tiến độ"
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

## V0.2 – Biểu mẫu và luồng liên kết
- Form Designer: tạo mẫu, thêm/sửa/xóa/sắp xếp trường; nhóm mục/tiểu mục bằng tên; sáu kiểu dữ liệu, bắt buộc và danh sách chọn. Mỗi lần lưu tạo phiên bản mới. Trường lõi nhiệm vụ được bảo vệ.
- Flow Designer: ánh xạ trường có kiểm tra kiểu và trường bắt buộc; cho phép dây chuyền nhiều mẫu, cấm vòng; không ghi ngược vào nhiệm vụ; mỗi cặp luồng–bản ghi nguồn chỉ sinh một bản ghi đích. Mẫu mặc định nối đăng ký → đôn đốc, kể cả nháp nhưng nháp chưa kích hoạt cảnh báo. Sửa hạn/chuyển đầu mối đồng bộ tự động, ghi chú riêng không bị ghi đè.
- Bản ghi cũ giữ phiên bản mẫu và phiên bản ánh xạ; bản ghi không tương thích phiên bản được bỏ qua và báo số lượng. Muốn thay trường bắt buộc đang nối, tắt luồng, tạo phiên bản mẫu phù hợp rồi lưu ánh xạ mới; không tự di trú dữ liệu cũ.
- Chốt tuần/tháng lưu thêm snapshot biểu mẫu; tháng khóa không chỉnh sửa bản ghi. Có nút đồng bộ thủ công.
- Chạy kiểm thử: `node tests-forms.mjs`. 28 ca kiểm thử engine đã chạy với bộ mô phỏng giao diện lõi (contract adapter), chưa xác nhận tích hợp thực tế với Node/trình duyệt/Python. Chưa có kéo thả bố cục in, nhóm lặp, công thức tùy ý, điều kiện kích hoạt nâng cao, xuất Word/Excel/PDF theo mẫu, xác thực, mã hóa hoặc bảo mật đủ chuẩn. Không dùng dữ liệu thật.

Đã kiểm tra thêm 28/28 ca bằng chính mã lõi V0.1 và engine V0.2 trong môi trường JavaScript Code Mode; không phải kiểm thử trình duyệt.

## KPI V0.5 (thử nghiệm)
Màn hình điều hành KPI tập thể, khóa kế hoạch tháng, chia tuần theo lịch, chốt tuần bằng căn cứ, đôn đốc theo khâu thực hiện/kiểm tra, tách kế hoạch gốc và nhiệm vụ phát sinh/chuyển tiếp, báo cáo JSON. Dùng giao diện tại cổng 8765, không cần AI. Ngưỡng nhắc 2 ngày lịch chỉ là mặc định thử nghiệm. Chưa kiểm thử DOM/Python/SQLite đầu cuối, chưa thẩm định quy định hoặc bảo mật. Không dùng để tự động đánh giá, xếp loại cá nhân. Xem KPI_TESTS.md.

### Trợ lý soạn phiếu ngoại tuyến

Trong Tự đăng ký hoặc Giao nhiệm vụ, nhập mô tả giả lập rồi chọn **Đề xuất phiếu** để tra danh mục theo kỳ và chức danh. **Nhờ AI trên máy chọn** dùng mô hình cục bộ để chọn trong danh sách ứng viên. Kiểm tra từng ô trước khi áp dụng. Lệnh lưu nháp hoặc giao việc vẫn thực hiện riêng.

Mô hình và llama.cpp được cung cấp riêng trên máy. Ứng dụng tìm chương trình `llama-server` trong PATH hoặc thư mục Homebrew trên Mac ARM64. Có thể đặt biến môi trường `ARMY_KPI_MODEL` tới tệp GGUF cục bộ tương thích Qwen3. Cấu hình mặc định trên Mac dùng `~/AI_WORKSTATION/models/Qwen3-4B-GGUF/Qwen3-4B-Q4_K_M.gguf`. Khi mô hình chưa sẵn sàng, ứng dụng tiếp tục cho chọn theo từ khóa. Trợ lý chỉ đề xuất nội dung hành chính thử nghiệm. Căn cứ giao việc do người lập phiếu cung cấp.
