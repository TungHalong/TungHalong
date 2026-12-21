# Kết quả kiểm thử V1.4
- 29 core + 32 advanced + 10 HTTP + 23 hồi quy V1.3 + 23 mới V1.4 + 2 kiểm tra bundle = 119/119 Python.
- V1.4 kiểm thử nhập 2 CSV x 55.158 dòng giả lập, đối chiếu 55.157 không đổi, 1 thay đổi, không lộ dữ liệu synthetic trong tra cứu. Không phải dữ liệu thuốc thật.
- 800 mẫu tổng hợp huấn luyện, 400 mẫu tổng hợp test seed riêng, đúng 400/400, không có giá trị lâm sàng. 3 trường hợp JS phân loại, 2 guard, tất cả đạt.
- Kiểm thử rollback, mapping hash, scope, tách synthetic, công thức, mã số dạng text, đếm dòng trống, khác biệt snapshot, thẻ bệnh, khóa lâm sàng. Kết quả riêng trong tests.
- Cú pháp JS và shell, cấu trúc Info.plist, quyền launcher, Linux rejection. Không thực thi app trên Mac M1. Bundle unsigned, Python ARM64 ngoài.
- Chromium thiếu binary; không có chứng cứ giao diện thực/camera điện thoại/Safari. ONNX runtime và trọng số da liễu chưa có. Không nghiệm thu lâm sàng, không kiểm toán an ninh.
