# ARMY EXAM V0.3 — Visual Exam

Mở index.html từ thư mục army-exam trên máy tính. Không cần Internet, không cần thư viện bên ngoài. Chỉ dùng dữ liệu giả lập; không phải hệ thống thi chính thức. Đáp án nằm trong mã phía máy khách; không có xác thực hoặc chống gian lận. Không nhập dữ liệu cá nhân, tài liệu nội bộ, bí mật hoặc thông tin hạn chế vào ứng dụng/kho GitHub công khai.

## V0.3
- Giữ 10 dạng V0.1 và EXAM STUDIO V0.2; thêm image_point, audio_choice, video_choice, video_checkpoint (14 dạng). Kéo thả HTML5 cho sắp xếp, ghép nối, phân nhóm; nút lên/xuống hoặc select thay thế cho bàn phím/thiết bị không hỗ trợ kéo thả.
- Bấm một tọa độ chuẩn hóa x,y trên ảnh, chấm đúng nếu nằm trong ít nhất một vùng chữ nhật đáp án; chưa hỗ trợ vẽ đa giác, khoanh tự do hoặc nhiều điểm.
- Audio/video nhúng offline; mốc video dừng và mở câu hỏi khi currentTime >= checkpoint. Cho phép tua, không phải cơ chế chống gian lận; không đo mức độ xem liên tục. Video mẫu WebM 2 giây do FFmpeg tạo; ảnh PNG bốn ô màu và WAV tín hiệu do mã tự tạo; không sử dụng nội dung bên thứ ba.
- 14 câu mẫu (10 cũ, 4 mới). Nút luyện tập 14 câu; có thể nhập 4 câu mẫu vào Studio dưới dạng nháp, duyệt thử nguồn giả lập. Thêm trường mô tả, nhúng tệp, mốc dừng và đáp án tọa độ. Chỉ nguồn synthetic được duyệt thử.
- Media data URL tối đa 600.000 ký tự, tệp chọn tối đa 440.000 byte; PNG/JPEG/WebP, WAV/MP3/OGG, WebM/MP4. Kiểm tra MIME và magic bytes sơ bộ, không phải phân tích toàn bộ tệp hoặc quét mã độc. Khả năng phát phụ thuộc codec/trình duyệt. Câu đa phương tiện nhập JSON, TSV vẫn dành cho 10 dạng cũ. Gói JSON tối đa 2 triệu ký tự hoặc tệp 2 MB; dữ liệu nhúng và lịch sử có thể nhanh chóng vượt localStorage. Nếu lưu thất bại, giữ phiên và cảnh báo xuất gói nhỏ; không lưu nội dung thật.
- Không xây dựng thư viện media dùng chung/tách tệp, kéo thả ảnh với ảnh, đánh dấu nhiều tọa độ, xử lý tình huống phân nhánh, LAN hay chống gian lận trong phiên bản này.
- Danh mục 120 biến thể, 22 nguồn tham khảo; chưa sao chép code hoặc câu hỏi bên thứ ba.

## Kiểm thử
Chạy `node tests.js`, `node studio-tests.js`, `node visual-tests.js` tại thư mục army-exam.
Đã thực thi chính xác nội dung 3 tệp kiểm thử qua trình chạy JS CommonJS giả lập khi chuẩn bị commit: 43 kiểm tra logic V0.1, 62 kiểm tra Studio V0.2, 10 kiểm tra tương thích và 57 kiểm tra V0.3 = 172 kiểm tra đạt. 3 tệp UI qua kiểm tra cú pháp. Chưa chạy Node CLI, trình duyệt thực, thử codec, kéo thả thực tế, LAN hoặc đóng gói. 
