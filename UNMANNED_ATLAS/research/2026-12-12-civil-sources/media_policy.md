# Quy tắc tư liệu offline

1. Mỗi tài nguyên ảnh/video/3D cần ghi: mã tài nguyên, tên, tác giả, chủ sở hữu, URL gốc, giấy phép cụ thể, ngày xem xét, điều kiện ghi công, trạng thái duyệt và SHA-256 sau khi có tệp.
2. Mặc định chỉ lưu liên kết. Không suy diễn quyền sao chép từ việc trang web công khai. Kiểm tra giấy phép từng tài nguyên, bao gồm quyền bên thứ ba, trước khi phân phối offline.
3. NOAA Digital Photo Collection: nhiều hình ảnh thuộc phạm vi công cộng, ngoại lệ theo chú thích; video phải xem xét riêng. Ghi công, không hàm ý NOAA bảo trợ.
4. WHOI/NDSF: tra chính sách dữ liệu và quyền hình ảnh; chưa tự động cho phép đóng gói.
5. glTF Sample Assets: kiểm tra README và giấy phép từng mẫu. Không đồng nhất giấy phép mã nguồn với giấy phép tài nguyên.
6. Thư viện GLB/glTF có thể dùng cho mô hình giáo dục chung. Kiểm tra định dạng bằng glTF Validator; đánh giá model-viewer hoặc Khronos Sample Viewer như giải pháp hiển thị cục bộ. Không thực thi nội dung tải về; không tự động tải qua URL từ ứng dụng offline.
7. Chỉ đưa vào gói học liệu sau khi người biên tập xác nhận nội dung, nguồn và quyền tái sử dụng. Hình minh họa không được gắn nhãn ảnh thật.

Tham chiếu: S16–S21 trong sources.json.
