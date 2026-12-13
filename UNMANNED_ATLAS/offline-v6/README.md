# Atlas 1000 V6

Bộ mở rộng ngoại tuyến cho thư viện phương tiện không người lái dân sự. Chạy các lệnh từ thư mục gốc của kho. Ba bộ dữ liệu nghiên cứu nằm trong `UNMANNED_ATLAS/research`.

## Chạy kiểm thử độc lập

Dùng Node.js 22 trở lên. Các lệnh sau chạy trực tiếp từ mã nguồn, không cần dữ liệu ứng dụng hoặc mạng.

```sh
node UNMANNED_ATLAS/offline-v6/test.mjs
node UNMANNED_ATLAS/research/2026-12-12-learning-pack/test-study.mjs
node UNMANNED_ATLAS/research/2026-12-12-reference-intake/test-reference-intake.mjs
```

Bộ kiểm thử kiểm tra phân loại hình học, đối chiếu tên, sao lưu ý kiến, xuất CSV, tính điểm và nhận danh sách nguồn tham khảo. Kết quả khớp tên luôn chờ biên tập viên đối chiếu. Ghi chú nằm trên trình duyệt và có thể xuất sang JSON. Việc nhập lại cần người dùng xác nhận.

## Tạo bốn mô hình Neobotix

Cần Python 3.10 trở lên, NumPy và SciPy. Dùng thư mục làm việc mới. Đặt bản sao [neo_simulation2](https://github.com/neobotix/neo_simulation2/tree/832041452c1a0199afea1e9b65adf37381e96214) đúng phiên bản trong `upstream/`. Giữ nguyên giấy phép MIT của Neobotix.

```sh
python3 UNMANNED_ATLAS/offline-v6/neobotix.py
```

Mã kiểm tra mã băm Git của 30 tệp trong danh sách nguồn trước khi đọc, giải các phép biến đổi trong mô tả từng mẫu, rồi tạo GLB, mô hình xem nhanh và hồ sơ tại `assets/`. Phạm vi bộ đọc chỉ gồm các mẫu và phiên bản trong danh sách đã kiểm tra. Không dùng trình đọc này cho Xacro bất kỳ. Không chạy Python ở chế độ bỏ lệnh assert.

Các cụm màu giúp đọc hình mô phỏng. Khung bao trong danh mục chỉ biểu diễn số đo. Kích thước lưới có thể khác tài liệu hãng do phiên bản hoặc phụ kiện. Cần kiểm tra dựa trên thiết bị thực nếu dùng cho đo đạc.

## Tích hợp với ứng dụng ngoại tuyến

Bản chạy hoàn chỉnh cần các đầu vào do người quản lý Atlas cung cấp riêng. Kho công khai chỉ lưu mã mở rộng và chỉ mục nguồn mở. Dùng `source/Atlas_1000_V5/` đã giải nén từ bản gốc tin cậy, gồm HTML, SQLite, JSON và thư mục tư liệu. Đặt bản sao `Du_lieu/updates.json` của gói V6 thành `updates.json` ở thư mục gốc. Tệp chứa mã thiết bị, tên, liên kết, ghi chú và số đo từng cấu hình bằng milimét. Hãy kiểm tra dữ liệu trước khi đóng gói.

Cần ImageMagick với lệnh `convert`, FFmpeg có libx264, drawtext và AAC, phông DejaVu Sans Bold cùng Noto Sans, ReportLab và PyMuPDF. Thay đường dẫn phông trong `render.cjs` hoặc đặt biến `NOTO_DIR` cho PDF nếu cần. Dùng thư mục đầu ra trống để tránh giữ lại tài sản của phiên bản khác. Các lệnh sẽ tạo hoặc thay các tệp đầu ra.

```sh
python3 UNMANNED_ATLAS/offline-v6/extract_raster.py
node UNMANNED_ATLAS/offline-v6/render.cjs
python3 UNMANNED_ATLAS/offline-v6/bundle.py
python3 UNMANNED_ATLAS/offline-v6/sheets.py
```

Bước đầu chỉ lấy hàm kết xuất trong bản V5 khớp SHA-256 đã kiểm tra. Bước hai dựng ảnh, video 12 giây và phụ đề. Bước ba bổ sung mô hình, hình chiếu, bộ lọc, bảng số đo, xuất CSV, bài học và công cụ rà soát. Bước cuối tạo bốn phiếu đối chiếu số đo, kèm liên kết nguồn.

Mở `dist/Atlas_1000_V6/index.html` để dùng cùng các tệp đi kèm. Bản một tệp `dist/Atlas_1000_V6.html` dùng mô hình xem nhanh. Đọc tài liệu bên ngoài cần kết nối mạng. Tài liệu kiểm thử từng đợt và bảng rà soát nằm trong gói phát hành riêng.

## Tiêu chí rà soát

- Mỗi hồ sơ thuộc đúng một nhóm gồm mô hình riêng, chỉ có khung, có số đo một hoặc hai chiều, hoặc đang thiếu số đo chuẩn hóa.
- Một thiết bị có thể có nhiều cấu hình. Không cộng số tệp hình chiếu vào số thiết bị.
- Khi hai nguồn nêu số đo khác nhau, giữ lại thông tin về phiên bản và vị trí đo. Không co giãn lưới để khớp một bộ số đo.
- Trước khi phổ biến, thử tải dữ liệu, xoay mô hình, chuyển mục, chạy video, sao lưu và khôi phục ý kiến trên các trình duyệt mục tiêu.
