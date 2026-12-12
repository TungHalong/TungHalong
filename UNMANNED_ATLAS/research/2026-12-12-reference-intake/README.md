# UNMANNED ATLAS — Reference intake 02

Kế thừa commit 71267771f95c0c6f210aa33acdac36f5a685432d. Phạm vi: quản trị thư mục tài liệu giáo dục và khoa học dân sự offline; không thu thập dữ liệu nhận diện tác chiến hay tự động thu thập thông số phương tiện.

## Sản phẩm
- `upstream-review.json`: khảo sát 6 kho nguồn mở, đường dẫn tệp, SHA blob, nhận xét và tình trạng giấy phép. Đây là nghiên cứu đoạn mã, chưa sao chép thư viện vào dự án.
- `education-sources.json`: 6 nguồn học liệu/metadata công khai, mỗi mục chờ người duyệt, chỉ lưu liên kết.
- `approved-urls.json`: danh sách URL biên tập viên chọn thủ công; không phải bộ lọc nội dung tự động.
- `reference-intake.mjs`: kiểm tra JSON có giới hạn dung lượng, trường bắt buộc, định danh, URL chính xác, ngày, Unicode, trùng lặp và trạng thái duyệt. Không gọi mạng hoặc thực thi dữ liệu. Chưa tích hợp giao diện.
- `test-reference-intake.mjs`: 27 ca kiểm thử, chạy lại bằng Node.js 18+ với lệnh `node test-reference-intake.mjs` tại thư mục này, không cài phụ thuộc.
- `acceptance.json`: kết quả kiểm thử thực thi và rà soát dữ liệu đợt trước.

## Nghiệm thu
34/34 kiểm tra thực thi JavaScript đạt, gồm 27 kiểm thử mô-đun và 7 kiểm tra dữ liệu trước. Chưa chạy Node CLI hoặc CI, chưa build ứng dụng, chưa xác minh độc lập nội dung các phương tiện. Cả 23 hồ sơ ứng viên trước mới có một nguồn tham chiếu. Không công bố dữ liệu hoặc tải ảnh/video/3D khi quyền chưa rõ.

## Định hướng tích hợp
Ưu tiên đánh giá PapaParse và Ajv trên bộ dữ liệu thư mục học liệu giả lập; MiniSearch trên tiêu đề tiếng Việt; sql.js cần kiểm thử lưu/khôi phục thực tế và rà soát giấy phép. OpenRefine và DataCite tham khảo về quy trình chuẩn hóa và trích dẫn. Chỉ đưa tài nguyên được biên tập viên duyệt vào gói học liệu; không nhập dữ liệu người dùng từ tài liệu mật vào kho công khai.
