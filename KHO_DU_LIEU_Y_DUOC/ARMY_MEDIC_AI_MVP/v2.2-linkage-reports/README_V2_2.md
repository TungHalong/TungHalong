# ARMY MEDIC AI HẠ LONG V2.2 — ứng viên kỹ thuật DEMO
**Không phải phần mềm điều trị đã nghiệm thu. Chỉ dữ liệu mô phỏng; không nhập bệnh nhân thật hoặc ảnh thật.**
## Cài Mac M1
- Mac Apple Silicon arm64, macOS 12 trở lên. Giải nén ZIP trực tiếp trên Mac bằng Archive Utility, kéo .app vào Applications, mở ứng dụng. Nếu Gatekeeper chặn ứng dụng chưa công chứng, xác minh SHA-256 bộ cài, dùng chuột phải → Open hoặc Settings → Privacy & Security → Open Anyway nếu người quản trị cho phép. Không tắt Gatekeeper toàn hệ thống.
- Không cần cài Python hoặc Office để xuất Word/Excel; runtime arm64 Python 3.12.16 và cơ sở dữ liệu SQLite có sẵn. Cấu hình riêng tại ~/Library/Application Support/ARMY MEDIC AI/V2.2, không ghi đè V2.1. Khi mở lần đầu, dùng mã thiết lập một lần, tạo tài khoản DEMO và mật khẩu 12–128 ký tự. KHÔNG mang cơ sở dữ liệu bệnh nhân thật sang bản này.
- Phần mềm chưa ký Developer ID/notarize, chưa kiểm thử khởi chạy trực tiếp trên Mac M1 trong phiên này. Native DMG có thể dựng từ .app đã kiểm tra trên Mac bằng hdiutil; ZIP là bộ cài ứng viên.
## Nghiệp vụ PH27–29
1. Tạo hồ sơ PH02, lượt khám PH03; PH19 ghi nhận sự kiện/sinh hiệu, PH12 chuyển tuyến. PH27 mở toàn bộ liên kết theo ID lượt khám.
2. PH06 ghi nhận lô DEMO. PH29 lập yêu cầu theo số đăng ký sản phẩm hồ sơ tủ, chọn lô và người thứ hai rà soát; người có quyền kho cấp phát **mô phỏng**. Không có chọn thuốc, chỉ định hay thay thế thuốc tự động. Không nhập lô thật hoặc dữ liệu bệnh nhân. Nhật ký bất biến; số lượng tồn và sổ kho cập nhật nguyên tử. PH29 đối chiếu sổ.
3. PH28 chọn 8 mẫu, phạm vi ngày Việt Nam UTC+7 hoặc ID nguồn. Tạo bản chốt có hash SHA-256; xem bản chốt, tải DOCX/XLSX/HTML; PDF bằng in HTML hoặc Word. Kiểm tra độc lập vẫn không phải phê duyệt/ban hành. Một bản chốt giữ nguyên khi nguồn đổi; lập bản chốt mới nếu cần cập nhật.
4. Quyền: admin tất cả; medic hồ sơ/yêu cầu và báo cáo lâm sàng; pharmacy dữ liệu kho và báo cáo kho, không hồ sơ bệnh nhân; reviewer đọc hồ sơ và báo cáo lâm sàng, rà soát độc lập. RBAC cục bộ không thay thế mã hóa/cách ly OS.
## Mẫu văn bản
Các mẫu hành chính tham khảo Nghị định 30/2020/NĐ-CP, Phụ lục I (https://vanban.chinhphu.vn/?pageid=27160&docid=199378). A4, lề 20/20/30/15 mm, Times New Roman Unicode, quốc hiệu–tiêu ngữ, số dự thảo, địa danh–ngày, tên, nội dung, nơi nhận, khối ký; DOCX đánh số trang trên giữa trừ trang 1. Bảng rộng ngang A4. XLSX là bảng nghiệp vụ có thiết lập in, HTML là bản in không phụ thuộc Office; không tuyên bố tương đương tuyệt đối với Word trên mọi trình in. Không có mẫu chuyên ngành BQP đã xác minh; tất cả mẫu chỉ dự thảo DEMO.
## Dữ liệu nguồn
Kế thừa nguyên trạng V2.1: 9.168 chứng cứ đăng ký DAV, 94 dòng thu hồi, 30 chứng cứ nguồn hãng, 37 thẻ bệnh học tham khảo. Không phải đủ toàn bộ 55.158 bản ghi; không khẳng định hiệu lực lưu hành hay khả năng cấp phát. AI phân loại bệnh da vẫn khóa vì chưa có mô hình được kiểm định.
## Phục hồi/hoàn tác
Không ghi đè V2.1. Cài song song, giữ bản chính và bản sao lưu riêng; đóng app trước phục hồi. SQLite hoạt động chưa mã hóa. Chỉ bản sao lưu dữ liệu mô phỏng. Không chia sẻ tệp chứa hồ sơ.
