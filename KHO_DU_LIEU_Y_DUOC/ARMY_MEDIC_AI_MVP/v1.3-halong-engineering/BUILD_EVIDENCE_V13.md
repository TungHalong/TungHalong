# Kiểm thử V1.3
Môi trường Linux; không phải Mac M1.
- 29/29 hồi quy core, 32/32 advanced (cập nhật phép thử đếm thẻ để xác nhận đủ 6 thẻ kế thừa thay vì đòi đúng 6), 10/10 HTTP, 23/23 mới = 94/94 phép thử Python thành công.
- 55.158 bản ghi tổng hợp được nhập vào kho thô, phân trang cuối 158 dòng, cách ly dữ liệu synthetic khỏi tìm kiếm thông thường. Không phải dữ liệu thuốc thực.
- Test CSV giữ số 0 đầu, XLSX, hash, idempotency, rollback, lỗi nguồn, trường trống, trùng/xung đột trong snapshot, sự kiện cách ly; kiểm camera metrics Python với các pixel giả lập, xác nhận không chạy lâm sàng, kiểm tensor NumPy/manifest.
- `node --check app.js`, `bash -n START_MAC.command` thành công. Chromium smoke không chạy: wrapper có nhưng binary /usr/lib/chromium/chromium không tồn tại (exit 127). Chưa kiểm chứng giao diện/camera trình duyệt thực, Safari/iOS, Mac M1.
- ONNX Runtime/ONNX chưa có; chỉ kiểm hợp đồng, không kiểm suy luận thật. Không có tập dữ liệu và trọng số lâm sàng đã thẩm định.
- Tất cả kết quả là kiểm thử phần mềm, không phải nghiệm thu lâm sàng hoặc kiểm toán an ninh.
