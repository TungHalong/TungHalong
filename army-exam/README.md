# ARMY EXAM V0.5 — EXAM SHOW
Mở index.html trên trình duyệt; không cần mạng hay thư viện bên ngoài. Chỉ dữ liệu giả lập; không nhập hồ sơ cá nhân, bí mật hoặc tài liệu nội bộ. Kho GitHub công khai. Không phải phần mềm thi chính thức: đáp án nằm ở máy khách, duyệt thử và nhật ký không có xác thực.
## V0.4
- 17 cơ chế, 20 câu mẫu, gồm 6 câu nghiệp vụ tự biên soạn (2 tình huống, 2 biểu mẫu tổng hợp, 2 rà soát hồ sơ). Các ví dụ hành chính, tuyển quân, DQTV, chính sách chỉ minh họa số liệu/quy tắc hư cấu, không phải quy trình pháp lý.
- scenario_branch: cây có hướng không chu trình, 2–40 nút, 2–8 lựa chọn/nút, kiểm tra nút không đến được, điểm tối đa theo đường đi tốt nhất, điểm từng quyết định và giải thích sau khi nộp. Chỉ đường đi hoàn chỉnh tới nút kết thúc mới hợp lệ; cho phép quay lại trong chế độ luyện tập.
- form_fill: trường số (sai số, dấu chấm hoặc dấu phẩy thập phân), chữ (NFC, không phân biệt hoa thường), lựa chọn; trọng số từng trường; không chấm khi thiếu trường/đáp án không hợp lệ.
- dossier_audit: phân loại phù hợp, có sai sót, cần xác minh; trọng số từng dòng; giải thích sau khi nộp.
- Studio hỗ trợ nhập/soạn 17 loại; định nghĩa tình huống/biểu mẫu/bảng rà soát bằng JSON và cấu trúc mẫu. Chưa có trình vẽ cây kéo thả trực quan. Duyệt thử chỉ cho nguồn synthetic. Dữ liệu JSON, TSV chỉ dành 10 dạng V0.1. Lưu localStorage có giới hạn; xuất JSON sao lưu.
- Giữ nguyên các tính năng V0.3: media nhúng giới hạn 600.000 ký tự, tệp chọn <=440.000 byte; 1 mốc video; HTML5 kéo thả có lựa chọn thay thế. Chưa kiểm tra codec/browser hoặc file đầy đủ. Không có thư viện media độc lập.
- 120 biến thể trong catalog.json, 29 ánh xạ cơ chế nguyên mẫu, 22 nguồn tham khảo, không sao chép mã hoặc dữ liệu bên thứ ba.
## V0.5 – EXAM SHOW
- Phân hệ độc lập trên một máy; 2–12 đội giả lập, tối đa 12 vòng/300 câu; 4 chế độ: đồng loạt, giành quyền, loại trực tiếp, chọn chủ đề và mức điểm. Hai cấu hình mẫu gồm 16 câu tự biên soạn, tách 20 câu luyện tập cá nhân. Có thể sửa cấu hình JSON trước khi bắt đầu.
- Đồng hồ 5–300 giây, tạm dừng/tiếp tục, hết giờ khóa giành quyền. Người điều hành chấm đúng/sai/bỏ qua; điểm âm nếu cấu hình có phạt; một lần chấm mỗi đội mỗi câu. Sau trả lời sai, đội không giành lại quyền trong cùng câu. Loại trực tiếp: loại đội sai/bỏ qua, dừng khi <=1 đội còn lại, xếp hạng theo trụ lại rồi điểm. Đồng hạng giữ nguyên, nếu không còn đội trụ lại cần xử lý theo thể lệ.
- Bảng điểm, bảng chủ đề, trình chiếu cửa sổ riêng nếu trình duyệt cho phép. Dữ liệu màn hình công khai không có đáp án trước khi chốt câu. Host có đáp án. Phím 1–9 hoặc nút đội trên máy điều hành, không phải thiết bị bấm chuông vật lý/mạng LAN.
- Xuất cấu hình, kết quả, nhật ký JSON; core có replay đối chiếu trạng thái; chưa có phục hồi phiên trong giao diện, tải lại trang mất phiên. Nhật ký không chống sửa đổi. Đổi phân hệ tạm dừng đồng hồ hoặc ghi hết giờ, đóng cửa sổ trình chiếu.
- Chưa làm ô chữ, vòng quay, đuổi hình bắt chữ, tiếp sức, cứu trợ, câu hỏi phụ tự động, rubric, thiết bị ngoại vi, LAN; chưa nối ngân hàng Studio vào bộ tạo kịch bản hội thi. Danh mục 120 biến thể/29 ánh xạ dạng câu hỏi giữ nguyên.
## Kiểm thử
Chạy node tests.js, node studio-tests.js, node visual-tests.js, node scenario-tests.js, node show-tests.js. Đã thực thi 4 tệp kiểm thử cũ và tệp show-tests.js qua CommonJS shim: 239 kiểm tra hồi quy + 69 kiểm tra mới = 308 đạt. Hai tệp UI thay đổi vượt kiểm tra cú pháp. Chưa chạy Node CLI, trình duyệt thật, cửa sổ trình chiếu, đồng hồ thực tế, thiết bị bấm chuông, LAN, đóng gói hay đánh giá bảo mật.
## V0.6
Dự kiến ma trận đề và sinh nhiều mã đề từ câu đã duyệt thử.
