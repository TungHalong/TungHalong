# ARMY MEDIC AI V1.5 — Hạ Long UI / Engineering DEMO
Ngày bàn giao 21/12/2026. Kế thừa bản V1.4, SHA-256 gói nguồn `3da019508d3ee5379f7ed106b7b5b167f2f0ce7dedb5711dae7d2386cc0f93a0`. Không ghi đè bản cũ. **Chỉ nghiên cứu kỹ thuật với dữ liệu giả lập; không sử dụng bệnh nhân thật, quyết định lâm sàng, cấp thuốc hay gửi chuyển tuyến thật.**

## Khởi chạy Mac M1
- Giải nén gói nguồn; chạy `bash START_MAC.command` trên Mac Apple Silicon có Python ARM64 3.10+ hoặc mở .app kit đã giải nén (giữ quyền executable). Bản .app là shell launcher, không nhúng Python, chưa ký/notarize, chưa thử Mac thật. Nếu môi trường chặn ứng dụng chưa ký, liên hệ quản trị; không vô hiệu Gatekeeper. `bash BUILD_MAC_APP.command` dựng lại bundle khi có Python phù hợp.
- Server chỉ nghe loopback 127.0.0.1:8899; DB mới `~/.army-medic-v15-demo/demo.sqlite`. Không kết nối điện thoại qua LAN, không gửi ảnh/dữ liệu lên đám mây.
- Lần đầu server hiện mã thiết lập dùng một lần trong terminal; với .app xem `~/Library/Logs/ARMY-MEDIC-V1.5/launch.log` (quyền 600). Dùng mã đó ở màn hình thiết lập, tạo admin với mật khẩu riêng tối thiểu 12 ký tự. Không có mật khẩu mặc định. Thêm tài khoản DEMO riêng tại PH20. Một lần đóng server kết thúc phiên đăng nhập.
- Bản CLI `python3 app.py --db /đường/dẫn/demo.sqlite --no-browser` cho thử nghiệm. `--legacy-demo` chỉ tương thích kiểm thử cũ với DB giả lập không có tài khoản, **không sử dụng thường xuyên**. Không chuyển DB V1.4 thật sang bản này; nếu nghiên cứu dữ liệu giả lập, sao chép sang DB mới, kiểm tra backup và phiên bản trước.
- Dừng tiến trình server khi hoàn thành; tầng đăng nhập không thay cho bảo vệ tài khoản macOS và đĩa lưu trữ.

## 20 phân hệ
| PH | Nội dung |
|---|---|
| 01–04 | Tổng quan, hồ sơ sức khỏe, khám, bảng kiểm hỗ trợ |
| 05–08 | Thuốc, tủ thuốc, đối chiếu thuốc, an toàn thuốc |
| 09–12 | Camera kỹ thuật, bệnh học, dấu hiệu cảnh báo, phiếu chuyển tuyến nháp |
| 13–16 | Thống kê, báo cáo, nhật ký/backup, truy xuất nguồn |
| 17 | Snapshot DAV, số liệu nhận/trùng/thiếu/xung đột và đối chiếu theo phạm vi |
| 18 | Cấu phần thuốc có chứng cứ; tra nhóm cấu trúc, thẩm tra độc lập |
| 19 | Sinh hiệu, dị ứng, lịch sử thuốc, sự kiện theo thời gian và bàn giao SBAR mô phỏng |
| 20 | Tài khoản, vai trò, phiên, nhật ký bảo mật và kiểm tra toàn vẹn |

## PH17–18: Catalog và đối chiếu
Kế thừa V1.4: chỉ **20 dòng quan sát** từ 2 snapshot (10 toàn quốc + 10 OTC; có mã trùng, không phải 20 thuốc duy nhất), PH05 còn 13 mục. Mốc công bố 55.158 bản ghi đăng ký toàn quốc; chưa nhận đủ tệp chính thức, không tạo bản ghi giả hoặc xác nhận còn lưu hành. Xem README_V1_4.md và DATA_PROVENANCE.md về nguồn, giấy phép cần xác minh; trường hợp tải được CSV/XLSX đầy đủ thì dùng bộ nạp `dav_v14.py` trên bản sao DB giả lập khi máy chủ đã dừng.
- Hồ sơ cấu trúc mới gắn snapshot và SHA của dòng raw; giữ số GPLH, dạng hóa học, hàm lượng/lượng, đơn vị, cơ sở tham chiếu (đơn vị, ml, g, 100ml, 100g, dose), dạng bào chế, đường dùng, giải phóng. Chuẩn hóa mg/g/mcg bằng số thập phân; các đơn vị khác yêu cầu khớp chính xác; chưa hỗ trợ quy đổi IU/nồng độ/muối tương đương/dược động học. Nhiều cấu phần được sắp xếp; thiếu/xung đột hoặc trường unknown không vào nhóm. Phân tách nguồn giả lập và quan sát.
- Tra cứu chỉ là **khớp cấu trúc dữ liệu**, không kết luận tương đương sinh học/điều trị, không đề xuất thay thế/cấp thuốc. Kiểm tra cờ giữ vòng đời. Độc lập kiểm tra nội dung do người dùng nhập; chưa có bộ cấu phần toàn quốc hoặc chuyên gia xác nhận. Không tự cập nhật kho cấp phát.

## PH19: Lượt khám và chuyển tuyến
Ghi sinh hiệu từng phép đo với trạng thái đo/chưa đo/không rõ và thời điểm ISO 8601 có offset, đơn vị, kiểm tra miền số kỹ thuật (không phải ngưỡng lâm sàng). Ghi sự kiện dị ứng và lịch sử thuốc, không kê đơn. Soạn SBAR thủ công, lưu snapshot phiên bản và SHA-256; chỉ tiến qua draft → reviewed → simulated_sent → simulated_received với vai trò và người độc lập. Không thay đổi phiên bản đã gửi; phiên bản mới không sửa bản trước. Không gửi email, không API bệnh viện, không trì hoãn chuyển tuyến cấp cứu chờ ứng dụng.

## PH20: An toàn dữ liệu
4 vai trò admin, medic, pharmacy, reviewer; phân quyền module/action ở API, actor lấy từ phiên, không tin actor do trình duyệt gửi. PBKDF2-HMAC-SHA256 600.000 vòng, salt, token ngẫu nhiên băm trong RAM; hết hạn sau 15 phút bất hoạt/8 giờ tuyệt đối, đăng xuất/khóa tài khoản thu hồi phiên. Giới hạn thử đăng nhập toàn cục trong RAM; chưa chống toàn bộ DoS, không MFA, không phân quyền sâu theo đơn vị hoặc từng bệnh nhân. Nhật ký và checksum phát hiện sai lệch cơ bản, không bất biến trước quản trị hệ thống. SQLite đang hoạt động **chưa mã hóa**, quyền file phụ thuộc OS; không triển khai với PHI. Không lưu ảnh, hồ sơ thật, token, DB runtime hoặc dữ liệu SDK chưa rà quyền lên GitHub.

## Backup mã hóa (CLI)
Cần Python ARM64 3.11+ có SQLite serialize/deserialize và gói cryptography tương thích, cài đặt trước từ nguồn được duyệt; không nhúng dependency vào ZIP. Đóng máy chủ trước thao tác phục hồi, chọn đích mới.
```bash
python3 vault_v15.py create --source ~/.army-medic-v15-demo/demo.sqlite --dest demo-backup.amv
python3 vault_v15.py restore --source demo-backup.amv --dest restored-demo.sqlite
```
AES-256-GCM, PBKDF2 600.000 vòng, salt/nonce ngẫu nhiên, kiểm tra integrity/FK, từ chối sai mật khẩu/tamper/ghi đè; giới hạn file 250.000.000 byte (xem mã). Cụm mật khẩu nhập ẩn; bảo quản riêng. File phục hồi là SQLite **không mã hóa**. Lệnh --backup V1.4 còn để kiểm thử, chỉ tạo bản rõ. Không coi mã hóa backup là mã hóa toàn hệ thống.

## Bệnh học và Camera
33 thẻ tham khảo có nguồn (28 kế thừa + 5 thẻ mới: MRSA, rôm sảy, viêm họng liên cầu, norovirus, chấn động não); 167 mục và 41 liên kết kế thừa, không cộng chồng thành số bệnh. Chưa có dịch tễ tiểu đoàn, nội dung chưa thẩm định chuyên gia Việt Nam.
Camera chạy mô hình chất lượng ảnh trên máy (800 mảng tổng hợp huấn luyện, 400 test cùng bộ sinh khác seed ở V1.4). V1.5 kiểm thử thêm 8 mảng ngoài bộ sinh: 3 từ chối, phát hiện bất nhất ngang/dọc; không dùng làm lọc lâm sàng. PH09 trả trạng thái khóa suy luận bệnh. `model_gate_v15.py` chỉ kiểm metadata nghiên cứu cục bộ: từ vựng nhãn, tách nhóm subject token giả danh/hash ảnh, lớp thiếu, trùng ảnh, rò rỉ train/val/test. Không kiểm chứng nội dung ảnh, nhãn, giấy phép, tính độc lập hoặc hiệu năng; không mở khóa dù kiểm tra đạt. Không dùng định danh cá nhân; chỉ chạy manifest giả lập tại thời điểm bàn giao.
```
python3 model_gate_v15.py manifest.json labels.json
```
Manifest là JSON list, mỗi object chỉ gồm subject_token và image_sha256 (64 hex), label (vocabulary), split (train/validation/test). Báo cáo tổng hợp, không in token. Không đưa dữ liệu nghiên cứu nhạy cảm lên repo. Chưa có trọng số mô hình da liễu được kiểm định hoặc đánh giá lâm sàng; điều kiện phát hành phải được hội đồng chuyên môn phê duyệt.

## Kiểm thử và kế thừa
Xem BUILD_EVIDENCE_V15.md, tests/results_v15_* và stress_quality_v15_results.json. Tất cả chạy trên Linux x86_64 bằng dữ liệu mô phỏng; không nghiệm thu Mac thật, trình duyệt thật hoặc lâm sàng. Xem README_V1_4.md, README_V1_3.md và RESEARCH_V15.md cho nguồn và quy trình kế thừa.
