# ARMY MEDIC AI V1.9 — Hạ Long UI, kho quyết định DAV và đối soát văn bản
Bản kỹ thuật DEMO ngày 21/12/2026, không phải phần mềm nghiệm thu lâm sàng. Kế thừa V1.8, không ghi đè dữ liệu cũ.
- PH23 tăng lên 8.217 dòng bằng chứng từ 34 quyết định. 8.213 số đăng ký phân biệt; đây không phải số thuốc đang lưu hành.
- PH24 tìm theo đúng trường, lọc tên liên quan Dược quân đội, tìm chuỗi thành phần nguyên văn, đối chiếu hai mã chứng cứ, trường còn thiếu, dấu hiệu xung đột số đăng ký và nguồn DAV.
- PH05 kết nối kho toàn quốc V1.9. PH21/22, PH17, thư viện bệnh học, chuyển tuyến và Camera kế thừa; Camera chỉ kiểm tra chất lượng ảnh tổng hợp, khóa phân loại bệnh. Không thêm mô hình da liễu chưa thẩm định.
- V1.8 là bảng lịch sử riêng và API đọc `national_page_v18` giữ nguyên. Không đồng bộ các chứng cứ vào tủ thuốc hay cấp phát.
## Mac M1
Python 3.10+ ARM64 từ nguồn tin cậy (SQLite đi kèm). Giải nén, đóng bản cũ, chạy `bash START_MAC.command` hoặc `bash BUILD_MAC_APP.command` để tạo .app chưa ký. Build kit có .app đóng gói cấu trúc, không chứa Python. Không tắt Gatekeeper; thực hiện quy trình ký được đơn vị phê duyệt. 
Dữ liệu mới tại ~/.army-medic-v19-demo/demo.sqlite, loopback 127.0.0.1:8899; mã khởi tạo xuất Terminal hoặc ~/Library/Logs/ARMY-MEDIC-V1.9/launch.log. Chỉ dùng dữ liệu DEMO. Tất cả 4 vai trò được đọc PH23/24; không có API sửa kho. Không lưu hồ sơ thật.
## Xuất dữ liệu công khai
`python3 national_drugs_v19.py --sqlite national_v19.sqlite --csv national_v19.csv` (không ghi đè).
Xuất SQLite có chỉ mục PH24, bản CSV và chỉ mục chuỗi nguyên văn: `python3 tools/export_v19.py OUTPUT_DIR` trong gói engineering. OUTPUT_DIR phải chưa tồn tại.
Không tự chia thành phần, chuyển đơn vị, suy diễn hoạt chất tương đương, giá, bán ngoài, quyền cấp phát, hiệu lực hiện hành. Phải kiểm tra nguồn gốc/hiệu lực và chuyên môn.
Xem DATA_DAV_V19.md; kiểm thử và giới hạn tại BUILD_EVIDENCE_V19.md.
