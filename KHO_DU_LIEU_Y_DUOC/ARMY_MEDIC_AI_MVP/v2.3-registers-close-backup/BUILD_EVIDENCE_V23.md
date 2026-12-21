# V2.3 – Bằng chứng kiểm thử kỹ thuật (21/12/2026)
- Hồ sơ gốc V2.2: SHA256SUMS xác minh OK, không sửa.
- Python/HTTP thực chạy trên Linux: 137/137 ca trong 7 bộ; xem TEST_MATRIX_V23.csv và tests/results_v23*.txt.
- 7 bộ JavaScript chạy Node VM/kiểm tra tĩnh, đều PASS; không thay cho thao tác trình duyệt thật.
- 8 sổ mô phỏng × 3 định dạng DOCX/XLSX/HTML (24 tệp). Word mở cấu trúc bằng python-docx, Excel mở bằng openpyxl (3 sheet, không có cell formula/error), LibreOffice render 8 PDF (19 trang A4, dọc hoặc ngang). Kiểm tra bố cục toàn bộ trang qua ảnh thu nhỏ: không thấy cắt chữ ngoài trang. 3 mẫu ngang trải 3 trang; bảng có thể lặp tiêu đề và chữ ký ở trang kế. Chưa xác minh ở Word/Excel Mac.
- Bộ cài arm64: runtime nhị phân kế thừa từ V2.2, chỉ đóng gói lại; byte runtime khớp lock, mã nguồn payload V2.3, SQLite sạch, CRC/permissions ZIP đạt. Smoke test payload chạy bằng Python Linux; số quan sát DAV 9168, 94 dòng số/nguồn thu hồi, 30 chứng cứ nhà sản xuất, 37 thẻ bệnh học.
- Giới hạn: chưa có chạy trực tiếp trên Mac M1, chữ ký/notarization, kiểm chứng DMG V2.3 hoặc kiểm định lâm sàng. Không nghiệm thu biểu mẫu chuyên ngành. Không sử dụng dữ liệu bệnh nhân thật.
