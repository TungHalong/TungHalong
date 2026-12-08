# ARMY EXAM V0.2 — nguyên mẫu offline, EXAM STUDIO

Mở index.html trong trình duyệt. Không cần cài thư viện, không cần mạng Internet. **Chỉ dùng dữ liệu giả lập. Không phải phần mềm thi chính thức.** Đáp án nằm phía máy khách, thao tác duyệt chỉ mang tính mô phỏng, không xác thực danh tính, nhật ký cục bộ có thể sửa. Không nhập dữ liệu cá nhân, tài liệu nội bộ hoặc thông tin hạn chế. Kho GitHub là công khai.

## V0.2: đã triển khai
- Giữ 10 cơ chế thi và chấm của V0.1; thêm giao diện EXAM STUDIO, biên soạn 10 loại câu hỏi, mẫu cấu trúc JSON, phân loại chuyên ngành/chủ đề, độ khó, năng lực, nguồn.
- Luồng nháp → chờ duyệt → duyệt thử → ngừng sử dụng; trả lại, sửa nháp, tạo phiên bản sửa từ câu đã duyệt. Lưu lịch sử đầy đủ từng sự kiện. Chỉ nguồn giả lập tự biên soạn được duyệt thử; nguồn công khai chưa xác minh bị khóa. Không có phê duyệt chính thức.
- Nhập gói JSON hoặc TSV, kiểm tra trước khi nhập, phát hiện trùng mã/nội dung, không ghi một phần khi lỗi, tất cả câu nhập là nháp; xuất gói JSON để nhập lại và xuất lịch sử riêng để đối chiếu.
- Dùng localStorage nếu trình duyệt cho phép, cảnh báo khi lỗi. Trên file:// khả năng lưu tùy trình duyệt; gói JSON là cách sao lưu chuyển máy. Gói JSON không bảo toàn lịch sử hay trạng thái duyệt; tệp lịch sử dùng đối chiếu, chưa có nút phục hồi lịch sử.
- Luyện tập từ câu đã duyệt thử, giữ bộ 10 câu mẫu V0.1 riêng. Bài làm vẫn chỉ giữ trong phiên; đổi phân hệ và bắt đầu bài mới sẽ mất bài đang làm.
- Danh mục 120 biến thể; 22 nguồn tham khảo. Không sao chép mã hoặc dữ liệu của bên thứ ba.

## Nhập dữ liệu
JSON: object { "schemaVersion": 1, "kind": "army-exam-demo-bank", "entries": [...] }. Mỗi entry gồm question, category, topic, difficulty (easy/medium/hard), competency (recall/understand/apply), source (kind: synthetic hoặc public_reference; title; locator). question gồm id, type, prompt, maxPoints, answer, explanation và options/items/tolerance/scoring tùy dạng. Có nút tải mẫu JSON/TSV và cấu trúc mẫu từng loại trong giao diện.
TSV: đúng dòng tiêu đề 17 cột như tệp mẫu; options, answer, items là JSON trong một ô, không có tab hoặc xuống dòng trong ô. Tối đa 500 câu/lần, 2 MB (tệp) hoặc 2 triệu ký tự (nội dung), không đọc trực tiếp XLSX, Word/PDF; có thể chuẩn bị TSV từ bảng tính. Không tự động xác minh pháp lý hay bản quyền.

## Kiểm thử
- V0.1: 43 kiểm tra logic đạt ở commit trước.
- V0.2: 62/62 kiểm tra logic studio đã chạy trong môi trường JavaScript lúc chuẩn bị commit. Chưa chạy Node/test tích hợp trên bản checkout, chưa thử trình duyệt hay mạng LAN. Chạy `node tests.js` và `node studio-tests.js` để kiểm tra lại (studio-tests.js bổ sung 10 phép kiểm tương thích với bộ máy V0.1; chưa chạy trong lượt này).
- Chưa đóng gói, chưa chống gian lận, chưa triển khai mạng.
- V0.3 dự kiến: kéo thả thực, vùng tọa độ ảnh, media offline; sau đó ma trận đề và hội thi.
