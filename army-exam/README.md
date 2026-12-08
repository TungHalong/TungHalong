# ARMY EXAM V0.1 — nguyên mẫu nghiên cứu

**Không phải phần mềm thi chính thức.** Mở index.html trực tiếp trên trình duyệt (không cần cài thư viện, không cần Internet). Dữ liệu tự biên soạn, giả lập, không thu thập thông tin cá nhân, không lưu bài làm lâu dài. Khi tải lại trang bài làm sẽ mất. Có thể xuất kết quả JSON thủ công. Đáp án nằm trong mã phía máy khách: không dùng cho thi có yêu cầu chống gian lận.

## Đã triển khai
- 10 loại cơ chế: single, multi, tf, text, match, order, number, group, sjt, hotspot (lựa chọn vùng văn bản minh họa, chưa có tọa độ ảnh).
- 10 câu mẫu, mỗi câu 10 điểm; chấm từng phần hoặc toàn phần tùy dạng; kiểm tra dữ liệu đầu vào; chỉ chấp nhận status=demo.
- Điều hướng câu hỏi, xem tiến độ hợp lệ, cảnh báo trước khi nộp thiếu câu, tổng hợp điểm và giải thích, xuất JSON.
- Sắp xếp và ghép nối bằng danh sách chọn, chưa phải thao tác kéo thả.
- Danh mục 120 biến thể nghiên cứu: catalog.json. Ánh xạ prototype_mapping chỉ là khả năng dùng cơ chế mẫu, không phải chức năng hoàn chỉnh.
- Chỉ mục 20 nguồn công khai: sources.json. Không sao chép mã hoặc câu hỏi từ kho khác. Thông tin giấy phép là ghi nhận sơ bộ, phải kiểm tra tệp LICENSE và quyền nội dung trước khi tích hợp.

## Kiểm thử
Chạy `node tests.js` tại thư mục này. Đã thực hiện 43/43 kiểm tra logic trong môi trường JavaScript khi tạo commit; chưa kiểm thử trên trình duyệt thực, chưa đóng gói ứng dụng, chưa kiểm thử hai máy/LAN. Không có cam kết bảo mật cho kỳ thi chính thức.

## Hướng tiếp theo
1. Thiết kế trình nhập câu hỏi, nguồn và duyệt phiên bản; chỉ dùng tài liệu công khai được phép sử dụng.
2. Tách máy chủ lưu đề/đáp án, máy khách, đồng hồ, phiên thi, chấm điểm, phân quyền và nhật ký. Kiểm thử ngắt kết nối, khôi phục, nộp lại idempotent.
3. Bổ sung ảnh tương tác, âm thanh, video, tình huống phân nhánh, hội thi, giám khảo, ma trận đề và kiểm định độ khó.
4. Không nhập thông tin thật, dữ liệu hạn chế hoặc tài liệu nội bộ lên GitHub công khai. Khi có máy thứ hai, thử LAN cô lập với dữ liệu giả lập.
