# Feng Shui AI Online V0.2
Chuyển định hướng từ Android offline sang ứng dụng web online ưu tiên Android, giữ bản native V0.1 độc lập. La bàn tự vẽ theo mẫu tham khảo: vòng độ, du niên, 24 sơn, 8 hướng, quẻ, hào và âm dương. Không sao chép ảnh gốc hoặc đưa thông tin riêng tư lên GitHub.
- Quy tắc tải từ rules.json cùng origin, nếu lỗi thì khóa kết luận. Quy tắc ngoài sách, không khẳng định đã đối chiếu ấn bản Bát Trạch Minh Cảnh.
- Năm đầu vào là năm tính cung phi do người dùng xác định; giới hạn 1900–2099, không tự đổi lịch. Công thức 5 nam Khôn, nữ Cấn. Kiểm tra mẫu nam 1992, Cấn, 44°, sai số 2° => Đông Bắc, sơn Cấn, Phục Vị.
- Trục nằm phẳng và trục camera tách biệt. Chỉ dùng event absolute=true, không tuyên bố Bắc từ khi trình duyệt chưa xác định mốc. Không biết sai số thì không chốt du niên/sơn. Sai số nhập là số đo ngoài đã xác nhận, không phải đánh giá tự động. Hiệu chuẩn và đối chiếu thực tế là bắt buộc trước nghiệm thu.
- Camera sau trên HTTPS, xử lý tại trình duyệt, không gửi ảnh. Chưa có AI nhận diện, backend, tài khoản, đồng bộ, AR hoặc cài PWA đầy đủ. Manifest là bước chuẩn bị.
## Chạy
Node 20+: node test.mjs. Để thử trên máy tính: python3 -m http.server 8080 trong thư mục này, mở localhost:8080. Android: triển khai thư mục này trên hosting HTTPS; không truy cập camera bằng HTTP LAN. GitHub chưa bật hosting/Pages. Không chỉnh main.
## Nghiệm thu
27 kiểm tra logic đã chạy trên đúng các hàm engine trong môi trường JavaScript khi tạo commit; chưa chạy lại file test.mjs bằng Node, chưa kiểm thử trên Chrome Android, chưa build APK, chưa xác minh hình học cảm biến trên máy thật.
## Nguồn
- https://vanlang.vn/products/bat-trach-minh-canh (thông tin thư mục, không có toàn văn)
- https://www.fahasa.com/bat-trach-minh-canh.html
- https://phongthuybaodia.com/phong-thuy-nha-o/huong-nha/
- https://www.daokeyi.com/vi/xiang/fengshui/bat-trach/
- https://amlichvn.net/xem-huong-nha/cung-gan/
- https://developer.mozilla.org/en-US/docs/Web/API/DeviceOrientationEvent/absolute
- https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia
## Tiếp theo
Bộ quy tắc sách: nhập từng đoạn được phép sử dụng, trang, ấn bản, điều kiện, trạng thái xác minh và trường hợp mâu thuẫn. Chỉ đưa quy tắc đã duyệt vào kết luận. Sau đó backend AI nhận ảnh chỉ khi người dùng chủ động đồng ý, khóa API chỉ ở server; bắt buộc xóa ảnh, kiểm tra kết quả và phân biệt kiến trúc/quan niệm truyền thống. Bổ sung vòng 24 sao/sát chưa được xác minh từ sách và hình tham khảo; không tự chế quy tắc.
