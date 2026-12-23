# Bằng chứng kỹ thuật V2.7 DEMO — 23/12/2026
## Nguồn kế thừa
- V2.6 engineering ZIP: SHA-256 356896b44beec41b7eccfc94dc89466f63c50ae4713ed039f03da494b176578e
- V2.6 Mac ARM64 offline ZIP: SHA-256 06124932fa273bdecd80bdfac7b727367db56c5072c3b89b442cdd359f7616c2
- 39 phân hệ (37 kế thừa, 2 mới PH38/PH39); 13.337 dòng chứng cứ đăng ký DAV lịch sử, 13.331 số đăng ký phân biệt, 54 thẻ tham khảo; không bổ sung hoặc làm mới dữ liệu DAV trong lượt này.
## Kết quả kiểm tra đợt này
- 230 ca Python trong 12 nhóm đã hoàn thành PASS, có 24 ca V2.7 mới và 1 ca di trú độc lập; không cộng lại các lần chạy trùng hoặc lỗi đầu vào.
- 12 script kiểm tra JavaScript VM/static PASS, không phải E2E trình duyệt. Các lỗi lần đầu (chấp nhận null, điều kiện số phân hệ cũ, PYTHONPATH khi gọi thử) được sửa/rerun; log giữ lại riêng. Bộ test app cơ sở 29 ca chưa có kết quả đầy đủ tại thời điểm chốt.
- Mac M1 bundle: kế thừa runtime ARM64 V2.6 theo hash từng tệp, đối chiếu payload và tính toàn vẹn ZIP, DB seed sạch; chạy payload bằng Python Linux, không phải native Mac. Chưa ký, chưa notarize, chưa thử trên máy Mac thật; chưa tạo DMG native.
- Video minh họa 15 cảnh theo dữ liệu do script tutorial thực thi thực tế, 203 giây, H.264, 1600×900/24fps, không âm thanh. Đọc toàn bộ bằng FFmpeg, trích 15 cảnh và kiểm tra bố cục thủ công; không quay trình duyệt thật.
- Không có đầu vào bệnh nhân thật; hồ sơ, lô hàng, số liệu và ảnh QA đều DEMO; không tải DB, ảnh, sao lưu lên GitHub. Camera chỉ đánh giá chất lượng kỹ thuật mẫu, không chẩn đoán. Không có kết luận nghiệm thu lâm sàng, độ phủ toàn quốc hoặc kiểm định pháp lý.
## Bàn giao
- QUAN_Y_SO_BAN_CHQS_V2_7_MAC_M1_20261223.zip: SHA-256 4a5a0c647a78d39fccc5c4af7b2697515a651cb82207b17368c11988fef16320
- HUONG_DAN_SU_DUNG_QUAN_Y_SO_V2_7.mp4: SHA-256 3d487775440dfcb621dcee2ec6f56e9f5a69fd007b4b1448debdb61db71c7478
- TEST_MATRIX_V27.csv, test_evidence_v27/, tutorial/, MIGRATION_V27.md, README_V2_7.md.
