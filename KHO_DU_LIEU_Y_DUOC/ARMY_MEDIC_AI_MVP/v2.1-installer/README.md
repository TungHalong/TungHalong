# ARMY MEDIC AI V2.1 — Bộ cài ngoại tuyến DEMO
Ngày 21/12/2026. Mac Apple Silicon, dự kiến macOS 12 trở lên; cần kiểm thử trên Mac thật. Không yêu cầu cài Python hay pip: CPython 3.12.16 arm64, SQLite, thư viện chuẩn, mã và toàn bộ dữ liệu V2.0 nằm trong payload nén. Chỉ mở cổng HTTP loopback 127.0.0.1, không yêu cầu Internet khi dùng thông thường. Trình duyệt hệ thống là giao diện; các URL nguồn công khai chỉ mở khi người dùng chọn, cần mạng để xem nguồn trực tuyến.
## Cài đặt
1. Xác minh SHA-256 tập tin DMG theo hồ sơ phát hành, thực hiện quy trình phê duyệt phần mềm của đơn vị. Bộ cài cross-build chưa Developer ID/notarization; không vô hiệu hóa Gatekeeper. Nếu macOS chặn, chưa dùng cho đơn vị cho đến khi ký/kiểm định.
2. Mở DMG, kéo ARMY MEDIC AI V2.1 DEMO.app vào Applications. Mở ứng dụng bằng Finder; lần đầu giải nén offline và mở trình duyệt cục bộ. Không cần lệnh Terminal.
3. Hộp thoại khởi tạo hiển thị mã dùng một lần; sao chép mã, mở trang khởi tạo, tạo DEMO-ADMIN với mật khẩu riêng tối thiểu 12 ký tự. Không nhập thông tin/ảnh người bệnh thật.
4. Dữ liệu mặc định: ~/Library/Application Support/ARMY MEDIC AI/V2.1. SQLite đã kiểm tra, tạo từ hệ thống sạch không có tài khoản hoặc hồ sơ bệnh nhân; bản đầu sao chép vào thư mục người dùng, không ghi đè nếu đã có. Không tự nhập V2.0. Phiên bản V2.0 và dữ liệu cũ vẫn được giữ nguyên. Bộ chạy lưu cache riêng dưới ~/Library/Caches/vn.halong.armymedic.v21.
5. Gỡ cài đặt: thoát chương trình, đưa .app vào Thùng rác. Không tự xóa SQLite/bản sao lưu; quản trị viên quyết định lưu hoặc xóa dữ liệu qua quy trình riêng.
## Giới hạn
9.168 dòng chứng cứ đăng ký lịch sử; 30 quan sát hãng; 94 số-nguồn thu hồi; 37 thẻ bệnh học. Chưa đủ mục tiêu 55.158 hồ sơ, chưa xác nhận thuốc hiện hành. AI ảnh da khóa; không sử dụng để quyết định điều trị. Chưa ký/notarize, chưa nghiệm thu lâm sàng. Không đưa dữ liệu bệnh nhân lên GitHub.

Trong PH20, quản trị viên có thể bấm **Sao lưu DEMO** (bản SQLite cục bộ 0600, chỉ dữ liệu mô phỏng) và **Dừng ứng dụng**. Khi mở lại, tự tạo tối đa một bản sao lưu theo ngày trong Backups nếu trước đó chưa có. Không tự xóa bản sao. Cơ chế phục hồi kỹ thuật chỉ tạo bản SQLite mới ở thư mục Restored, không ghi đè DB đang chạy; chưa có giao diện chọn phục hồi. Chỉ dùng DEMO; bản sao SQLite chưa mã hóa.
