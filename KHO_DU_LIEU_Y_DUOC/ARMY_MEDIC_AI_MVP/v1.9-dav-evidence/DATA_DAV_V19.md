# Nguồn và quy trình V1.9
Nguồn: phụ lục quyết định DAV tại dav.gov.vn; ngày quan sát 21/12/2026. Dữ liệu là bản trích văn bản lập chỉ mục, không phải tệp đầy đủ 55.158 bản ghi trên cổng DAV. Không xác nhận còn lưu hành, cung ứng, giá hoặc tương đương. Bảo toàn số ĐK, tên, chuỗi thành phần, đơn vị và dạng công bố; chuẩn hóa khoảng trắng từ văn bản PDF, không khẳng định đúng từng kiểu chữ. Trường cơ sở sản xuất là vai trò sản xuất trích được, có thể không đủ toàn bộ chuỗi cơ sở/sản xuất công đoạn. Cần đối chiếu PDF gốc khi sử dụng.
Kế thừa chứng cứ V1.8 và nguồn hãng độc lập V1.7; không cộng chồng nguồn hãng/PH21 vào tổng quốc gia. Thêm 2.599/2.603 dòng từ 14 quyết định; 4 dòng cách ly theo STT; quyết định 210/2024 (193 dòng) chưa nhập vì ô bảng lập chỉ mục gộp nhiều thuốc. Xem coverage.json và quarantine.json (data/national_v19). 17 dòng thiếu V1.8 và 29 dòng thiếu V1.7 chưa khắc phục.
SHA-256 của dòng chuẩn hóa là kiểm tra bất biến sau trích, không phải chữ ký DAV hay chứng minh độ chính xác. Tên liên quan Dược quân đội chỉ khớp chuỗi; không xác nhận nhà sản xuất còn thuộc quân đội, quyền mua/cấp phát hay danh mục trang bị.
PH24 chỉ dùng khóa NFC và khoảng trắng cho so khớp chính xác, phân biệt hoa thường, không đổi dấu, dạng hóa học hay đơn vị. Chế độ tìm chứa từ khóa không dấu không phải chuẩn hóa dược học. Hai mã chứng cứ đều phải có nguồn; thiếu trường báo MISSING, khác chữ báo DIFFERENT_TEXT, cùng chữ SAME_TEXT; không có kết luận tương đương điều trị. 

| Quyết định | Số dòng trích/công bố | Nguồn |
|---|---:|---|
| 135/QĐ-QLD (2026) | 97/98 | https://dav.gov.vn/upload_images/files/135_QD_QLD%202026_signed.pdf |
| 645/QĐ-QLD (2025) | 106/107 | https://dav.gov.vn/upload_images/files/645_QD_QLD%202025_signed.pdf |
| 419/QĐ-QLD (2025) | 5/5 | https://dav.gov.vn/upload_images/files/419_QD_QLD%202025_signed.pdf |
| 864/QĐ-QLD (2024) | 44/44 | https://dav.gov.vn/upload_images/files/864_QD_QLD_2024_signed.pdf |
| 806/QĐ-QLD (2024) | 71/71 | https://dav.gov.vn/upload_images/files/806_QD_QLD_2024_signed.pdf |
| 96/QĐ-QLD (2024) | 33/35 | https://dav.gov.vn/upload_images/files/96_QD_QLD%202024_signed.pdf |
| 407/QĐ-QLD (2024) | 174/174 | https://dav.gov.vn/upload_images/files/407_QD_QLD%202024_signed.pdf |
| 340/QĐ-QLD (2024) | 111/111 | https://dav.gov.vn/upload_images/files/340_QD_QLD%202024_signed.pdf |
| 593/QĐ-QLD (2024) | 317/317 | https://dav.gov.vn/upload_images/files/593_QD_QLD%202024_signed.pdf |
| 698/QĐ-QLD (2024) | 498/498 | https://dav.gov.vn/upload_images/files/698_QD_QLD%202024_signed.pdf |
| 804/QĐ-QLD (2024) | 171/171 | https://dav.gov.vn/upload_images/files/804_QD_QLD_2024_signed.pdf |
| 614/QĐ-QLD (2024) | 663/663 | https://dav.gov.vn/upload_images/files/614_QD_QLD%202024_signed.pdf |
| 783/QĐ-QLD (2024) | 130/130 | https://dav.gov.vn/upload_images/files/783_QD_QLD%202024_signed.pdf |
| 182/QĐ-QLD (2024) | 179/179 | https://dav.gov.vn/upload_images/files/182_QD_QLD%202024_signed.pdf |

## Tái lập kỹ thuật
`tools/extract_dav_v19.py INPUT_DIR OUTPUT_DIR` đọc tệp văn bản lập chỉ mục (01 dòng nguồn = 01 dòng; tên tệp theo số quyết định, ví dụ 135.txt; bảng HTML/Markdown như đầu vào quan sát). Đầu ra phải là thư mục mới. Không phải chương trình tự động tải PDF hoặc OCR. Văn bản toàn bộ của PDF không được đóng gói; các liên kết DAV và định vị phụ lục/STT cho phép đối chiếu. Đã chạy lại trích xuất từ bản lưu tạm đầu vào và so sánh byte với 22 tệp JSON bản phát hành; trùng khớp. Dòng định vị có nghĩa theo văn bản lập chỉ mục, không phải số trang PDF.
