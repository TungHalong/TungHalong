"""Create a compact Vietnamese quick start, retaining the V6 attribution and media details."""
from build import OLD,write
t=(OLD/'BAT_DAU.txt').read_text(encoding='utf-8')
extra=t[t.index('RÀ SOÁT ĐỀ XUẤT'):t.index('KIỂM THỬ VÀ MÃ NGUỒN')].strip()
extra=extra.replace('Bốn mô hình mới lấy từ','Bốn mô hình V6 lấy từ').replace('Du_lieu/updates.json là đầu vào bổ sung cho công cụ dựng bản.', 'Du_lieu/updates.json lưu đầu vào của V6.')
extra=extra[:extra.index('ĐỌC ĐÚNG DỮ LIỆU')]+"""PHẠM VI VÀ TƯ LIỆU

Có 1.000 hồ sơ gồm 426 UAV, 157 flycam, 266 UGV, 54 USV và 97 UUV, với 4.687 trường thông số. Mức độ xác minh của từng trường có thể khác nhau. Còn 967 hồ sơ thiếu mô hình riêng.

"""+extra[extra.index('Thư mục GLB chứa'):]
extra=extra.replace('358 hình hộp','545 hình hộp').replace('589 hình SVG','860 hình SVG')
write('BAT_DAU.txt',"""ATLAS 1000 V7   /   THƯ VIỆN THIẾT BỊ KHÔNG NGƯỜI LÁI
Bản nghiên cứu ngoại tuyến ngày 14/12/2026

TRA CỨU

1. Giải nén toàn bộ Atlas_1000_V7, giữ nguyên thư mục và mở index.html bằng trình duyệt máy tính có bật JavaScript. Tra cứu, so sánh và xem tư liệu trong gói khi ngắt mạng. Cần Internet để mở đường dẫn tới tài liệu gốc.
2. Chọn “Sổ nguồn V7”. Nhập tên, mã, hãng hoặc miền trang web. Có thể lọc theo trạng thái và nhóm, rồi chọn “Xuất CSV”. Mỗi dòng ứng với một cấu hình. Bấm tên để mở hồ sơ, chọn “Sổ nguồn” để trở về và giữ bộ lọc.
3. Trên màn hình chính, chọn nhóm UAV, Flycam, UGV, USV hoặc UUV. Thử tìm theo mã. Nút “162 đã nhập số đo” lọc các hồ sơ được bổ sung trong đợt này. Nút “43 chờ đối chiếu” chỉ ra thông số chưa xác nhận và lý do. Nút “351 cần tìm số đo” liệt kê các hồ sơ còn lại chưa có số đo chuẩn hóa. Nhấn lại nút để bỏ lọc.
4. Nhấn dấu cộng trên tối đa bốn hồ sơ để so sánh. Chọn “4 mẫu Neobotix” và mở UGV-0096 để xem theo cấu hình. Xem các phiếu trong hai tập PDF khi cần in. Bản HTML một tệp phát hành riêng dùng để xem nhanh. Gói đầy đủ có thêm video, PDF, ảnh PNG, mô hình GLB và SQLite.

CÁCH ĐỌC SỐ LIỆU

606 trong 1.000 hồ sơ có số đo chuẩn hóa. Có 400 hồ sơ đủ ba chiều ở ít nhất một cấu hình, tạo thành 545 khung. Một khung là hộp biểu diễn số đo. Có 33 mô hình riêng, trong đó 30 hồ sơ cũng có khung. Tránh cộng trùng. Bốn nhóm loại trừ nhau trên màn hình chính gồm 33 mô hình riêng, 370 hồ sơ chỉ có khung, 203 hồ sơ có một hoặc hai chiều và 394 hồ sơ chưa có số đo chuẩn hóa.

V7 bổ sung 271 cấu hình của 162 thiết bị. Giữ nguyên đơn vị gốc và thứ tự trục khi quy đổi về mm. Ký hiệu X, Y, Z dùng cho thứ tự trong tài liệu khi chưa xác định rõ tên trục. Ký hiệu ≈ biểu thị xấp xỉ. Lưu ý các trạng thái gấp, mở, có hoặc không có phụ kiện. Không dùng đường chéo hoặc khoảng cách trục thay cho chiều dài. Số liệu trích từ tài liệu chưa qua đo thực tế.

Sổ nguồn có thêm 59 cấu hình của 43 hồ sơ đang chờ đối chiếu, nằm trong nhóm 394. Cần kiểm tra tài liệu gốc, phiên bản và phạm vi phép đo trước khi nhập. Các ghi chú bổ sung cho 8 đề xuất đang chờ và 3 hồ sơ Neobotix không làm tăng số thiết bị.

TỆP DỮ LIỆU V7

• Du_lieu/Kiem_ke_1000.csv liệt kê trạng thái, liên kết tư liệu và phần còn thiếu theo từng mã.
• Du_lieu/Cap_nhat_V7.csv có 330 dòng cấu hình, gồm cả số liệu tham khảo. Lọc cột Trạng thái để chọn “Đã nhập”. Du_lieu/Cap_nhat_V7.json là dữ liệu đầu vào tương ứng.
• Du_lieu/Can_bo_sung.csv có 394 hồ sơ. Du_lieu/Cho_doi_chieu_V7.csv chứa riêng 59 cấu hình cần kiểm tra.
• Du_lieu/Ghi_chu_V7.csv có 11 ghi chú. Nguon/Chi_muc_V7.csv liệt kê 192 đường dẫn được sử dụng, mã liên quan và ngày tra cứu. Một số nguồn cũng đã xuất hiện ở các phiên bản trước.
• Trong SQLite, research7 lưu tình trạng từng hồ sơ, measurements7 lưu cả số gốc và số quy đổi, notes7 chứa ghi chú. Các bảng specs và dimensions chỉ nhận cấu hình V7 đã nhập. Các phụ lục V4 đến V6 lưu kết quả lịch sử.

"""+extra+"""

KIỂM THỬ

Xem Kiem_thu/Ket_qua.json và các báo cáo kèm theo. Đã đối chiếu HTML, JSON, CSV, SQLite, 33 mô hình và 545 khung trong Blender, 33 video bằng FFmpeg và 2 tập PDF. Có 68 ca kiểm thử mô-đun, 15 ca kiểm tra đầu vào V7 và 38 nhóm kiểm tra trên mỗi bản HTML trong môi trường giả lập DOM và kết xuất canvas. Chưa xác minh trình bày và tương tác trên trình duyệt thực tế hoặc thiết bị vật lý.

Trong thư mục chứa index.html, dùng shasum -a 256 -c SHA256.txt để kiểm tra toàn vẹn. Chạy python3 Kiem_thu/verify.py với Python 3, Pillow và PyMuPDF để kiểm tra dữ liệu cùng kết quả đi kèm.

Mã mở rộng V7 và hướng dẫn dựng từ V6
https://github.com/TungHalong/TungHalong/tree/feat/unmanned-atlas-v7-research/UNMANNED_ATLAS/offline-v7
""")
