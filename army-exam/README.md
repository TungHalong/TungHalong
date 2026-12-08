# ARMY EXAM V0.4 — SCENARIO EXAM
Mở index.html trên trình duyệt; không cần mạng hay thư viện bên ngoài. Chỉ dữ liệu giả lập; không nhập hồ sơ cá nhân, bí mật hoặc tài liệu nội bộ. Kho GitHub công khai. Không phải phần mềm thi chính thức: đáp án nằm ở máy khách, duyệt thử và nhật ký không có xác thực.
## V0.4
- 17 cơ chế, 20 câu mẫu, gồm 6 câu nghiệp vụ tự biên soạn (2 tình huống, 2 biểu mẫu tổng hợp, 2 rà soát hồ sơ). Các ví dụ hành chính, tuyển quân, DQTV, chính sách chỉ minh họa số liệu/quy tắc hư cấu, không phải quy trình pháp lý.
- scenario_branch: cây có hướng không chu trình, 2–40 nút, 2–8 lựa chọn/nút, kiểm tra nút không đến được, điểm tối đa theo đường đi tốt nhất, điểm từng quyết định và giải thích sau khi nộp. Chỉ đường đi hoàn chỉnh tới nút kết thúc mới hợp lệ; cho phép quay lại trong chế độ luyện tập.
- form_fill: trường số (sai số, dấu chấm hoặc dấu phẩy thập phân), chữ (NFC, không phân biệt hoa thường), lựa chọn; trọng số từng trường; không chấm khi thiếu trường/đáp án không hợp lệ.
- dossier_audit: phân loại phù hợp, có sai sót, cần xác minh; trọng số từng dòng; giải thích sau khi nộp.
- Studio hỗ trợ nhập/soạn 17 loại; định nghĩa tình huống/biểu mẫu/bảng rà soát bằng JSON và cấu trúc mẫu. Chưa có trình vẽ cây kéo thả trực quan. Duyệt thử chỉ cho nguồn synthetic. Dữ liệu JSON, TSV chỉ dành 10 dạng V0.1. Lưu localStorage có giới hạn; xuất JSON sao lưu.
- Giữ nguyên các tính năng V0.3: media nhúng giới hạn 600.000 ký tự, tệp chọn <=440.000 byte; 1 mốc video; HTML5 kéo thả có lựa chọn thay thế. Chưa kiểm tra codec/browser hoặc file đầy đủ. Không có thư viện media độc lập.
- 120 biến thể trong catalog.json, 29 ánh xạ cơ chế nguyên mẫu, 22 nguồn tham khảo, không sao chép mã hoặc dữ liệu bên thứ ba.
## Kiểm thử
Chạy node tests.js, node studio-tests.js, node visual-tests.js, node scenario-tests.js. Đã thực thi nội dung 4 tệp kiểm thử qua trình chạy JS có CommonJS shim: 172 kiểm tra hồi quy + 67 kiểm tra V0.4 = 239 kiểm tra đạt. 4 tệp UI kiểm tra cú pháp. Chưa chạy Node CLI/trình duyệt thật, chưa kiểm thử kéo thả/codec, LAN, đóng gói hay bảo mật.
## V0.5
Dự kiến bộ máy hội thi, điểm theo vòng, điều hành người dẫn chương trình và trình chiếu trên một máy; chưa triển khai trong V0.4.
