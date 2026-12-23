# ARMY MEDIC AI V1.6 — Kho thuốc thật, ưu tiên Dược quân đội
Bản engineering DEMO Hạ Long UI (21/12/2026); kế thừa bản V1.5 có SHA-256 gói nguồn 5ca2d1a149a90cf868600c3a9f1e5db81fbe2fef50963e393240aa0a68de4463. Không sửa bản gốc.

## Mục tiêu V1.6
- PH21 lưu **43 dòng chứng cứ thật, 43 số đăng ký được quan sát, 40 nhóm số đăng ký liên kết** từ 14 PDF công khai của Cục Quản lý Dược (DAV), tài liệu 2018–2025. 24 dòng gia hạn có liên kết số đã cấp/số gia hạn; 3 số cũ có dòng lịch sử tương ứng trong bộ này. Đây là một đợt thu nhận có chọn lọc, không phải toàn bộ kho quốc gia.
- 26 dòng xác định cơ sở sản xuất 120 Armephaco (APHARMA), 17 dòng 150 Cophavina (COPHAVINA). 27 dòng mà cơ sở đăng ký cùng nhóm cơ sở sản xuất; 16 dòng do cơ sở khác đứng đăng ký. Các tên tổ chức dựa trên tài liệu tại thời điểm công bố, không kết luận quan hệ sở hữu/quản lý hiện tại.
- PH05 hiển thị kết quả thực song song với danh mục mô phỏng; PH21 tìm tên, hoạt chất và hàm lượng, số đăng ký cũ/mới, dạng bào chế, cơ sở đăng ký/sản xuất, lọc theo nhóm cơ sở, mở chứng cứ DAV gốc. Xem DATA_DAV_V16.md về nguồn và phạm vi.
- Dữ liệu này KHÔNG đồng nghĩa với thuốc cấp phát trong quân đội, KHÔNG chứng minh tình trạng lưu hành hiện tại và KHÔNG xác nhận khả năng mua/cấp phát/thay thế. Không kê đơn. Không gán kê đơn/OTC khi thiếu căn cứ cụ thể. Kho tủ thuốc PH06 không tự thay đổi; dữ liệu người bệnh vẫn giả lập.
- Học viện Quân y và các tổ chức sản xuất khác chưa có đủ dòng thông tin đăng ký được xác minh trong đợt này. Chưa có danh mục thuốc do quân y cấp có thẩm quyền cung cấp hoặc dữ liệu tồn kho thật.

## Cách chạy Mac M1
Giải nén và chạy `bash START_MAC.command` (Python ARM64 3.10+). Hoặc mở .app kit chưa ký, cần Python ARM64 đã cài. Nếu OS/tổ chức chặn bản chưa ký, dùng quy trình ký của quản trị; không vô hiệu Gatekeeper. Server 127.0.0.1:8899; DB riêng `~/.army-medic-v16-demo/demo.sqlite`. Thiết lập tài khoản một lần từ Terminal hoặc `~/Library/Logs/ARMY-MEDIC-V1.6/launch.log`. Không có mật khẩu mặc định. 4 vai trò đọc PH21, không có API sửa các dòng nguồn.
Thiết kế DB/backup/role/AI của V1.5 giữ nguyên, xem README_V1_5.md. Chưa mã hóa DB live, chưa kiểm toán độc lập, không chạy với hồ sơ bệnh nhân thật; AI chẩn đoán vẫn khóa. Bản dựng .app chưa thử trên Mac thật, chưa nhúng Python hay ký/notarize.

## Dữ liệu và tra cứu
`data/military_dav_v16.json` là tập dữ liệu gốc trích trường thực từ tài liệu DAV. `data/military_dav_v16.csv` cho đối soát; khi nhập spreadsheet, đặt cột registration và previous_registration kiểu text. Quy cách đóng gói được rút gọn, không phải bản sao toàn văn PDF. Đọc PDF gốc nếu cần đối chiếu; mở đường dẫn nguồn cần Internet nhưng tra cứu SQLite chạy ngoại tuyến.
- Phân biệt cấp (grant), gia hạn (renewal), danh mục lịch sử (registration_listed). Số cũ không bị xóa khi ghi số mới. Chỉ liên kết dựa trên cột số cũ/số gia hạn rõ trong tài liệu, không gộp theo tên gần giống. Không suy diễn số mới hơn là đang hợp lệ.
- Từng chứng cứ: mã tài liệu, năm, mục/STT, nguồn PDF, tên, hoạt chất/hàm lượng nguyên văn theo trích xuất, dạng bào chế, quy cách tóm tắt, tiêu chuẩn, tuổi thọ theo tháng, cơ sở đăng ký/sản xuất, số đăng ký, ngày quan sát, trạng thái chưa xác minh và SHA-256 của dòng dữ liệu chuẩn hóa. Hash không phải hash PDF hoặc chữ ký điện tử của DAV.
- Xuất SQLite độc lập:
```
python3 military_drugs_v16.py --export-sqlite military_public_v16.sqlite
```
Chỉ bảng mil_dav_evidence, không bệnh nhân. Không ghi đè đích đã có. Giá trị tuổi thọ không phải hạn dùng của lô cụ thể.
- Muốn cập nhật theo tệp DAV mới, tạo bộ dữ liệu nguồn với chứng cứ được kiểm tra thủ công, tách trường đúng, đính kèm tài liệu và kiểm tra mã chứng cứ duy nhất. Hàm load từ chối trùng/xung đột; chưa tự kéo toàn quốc hay tự phát hiện thu hồi. Không nhập dữ liệu giả vào PH21. Phải rà soát vòng đời và HDSD được phê duyệt trước quyết định thực tế.

## Kiểm thử
BUILD_EVIDENCE_V16.md và tests/results_v16_final_*.txt. Không tuyên bố nghiệm thu lâm sàng, chưa kiểm thử trình duyệt đầy đủ hoặc Mac M1 vật lý. Các thao tác sử dụng dữ liệu bệnh nhân vẫn là DEMO. Xem README_V1_5.md và BUILD_EVIDENCE_V15.md để kế thừa hướng dẫn các phân hệ PH01–PH20.
