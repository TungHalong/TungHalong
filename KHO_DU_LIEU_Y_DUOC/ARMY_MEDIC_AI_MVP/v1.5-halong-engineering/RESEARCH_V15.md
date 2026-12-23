# Nghiên cứu và quyết định thiết kế V1.5 (21/12/2026)
Mọi nội dung là tóm tắt tham khảo, không phải phác đồ hay hướng dẫn kê đơn. Cần thẩm định của quân y/dược sĩ và nguồn Bộ Y tế Việt Nam trước sử dụng thực tế.
| Chủ đề | Nguồn chính | Ứng dụng / giới hạn |
|---|---|---|
| Tên hoạt chất | WHO INN https://www.who.int/teams/health-product-policy-and-standards/inn | Dùng tên cấu phần có kiểm soát; không suy ra hai muối tương đương. |
| Tương đương thuốc | FDA Orange Book https://www.fda.gov/drugs/drug-approvals-and-databases/orange-book-data-files | Chỉ tham khảo nguyên tắc tách tương đương dược phẩm và điều trị; không áp dụng FDA như pháp luật Việt Nam. |
| Thuốc lưu hành | DAV https://dichvucong.dav.gov.vn/congbothuoc/index/ và https://dichvucong.dav.gov.vn/congbothuockhongkedon/index | Kế thừa 20 dòng quan sát; 55.158 là mốc công bố, chưa có bản xuất đầy đủ, snapshot không xác minh hiện hành. |
| Quan sát sinh hiệu | HL7 FHIR R4 https://hl7.org/fhir/R4/observation-vitalsigns.html | Tham khảo mô hình thời điểm, đơn vị, trạng thái thiếu; không tuyên bố tuân thủ FHIR. |
| Giao tiếp chuyển tuyến | WHO/ICRC Basic Emergency Care https://www.who.int/publications/i/item/9789241513081 | SBAR là mẫu ghi chép giao tiếp; chuyển tuyến ưu tiên đánh giá thực, không chờ hoàn tất phần mềm. |
| Mật khẩu | OWASP https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html | PBKDF2-HMAC-SHA256, salt và chi phí 600k; không xác nhận chứng nhận bảo mật. |
| Phiên | OWASP https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html | Phiên ngẫu nhiên, thu hồi/hết hạn; hạn chế quyền, không dùng token lâu dài. |
| MRSA | CDC https://www.cdc.gov/mrsa/about/ | Thẻ tham khảo, không xác định tác nhân chỉ qua hình. |
| Rôm sảy | CDC/NIOSH https://www.cdc.gov/niosh/heat-stress/about/illnesses.html | Thẻ tham khảo sức khỏe lao động, không thay đánh giá bệnh. |
| Viêm họng liên cầu | CDC https://www.cdc.gov/group-a-strep/about/strep-throat.html | Cần phân biệt nguyên nhân, không kê kháng sinh. |
| Norovirus | CDC https://www.cdc.gov/norovirus/about/ | Thẻ tham khảo lây truyền/nguồn. |
| Chấn động não | CDC https://www.cdc.gov/traumatic-brain-injury/signs-symptoms/index.html | Thẻ tham khảo; không kết luận từ ứng dụng. |

## Dữ liệu và hồ sơ
- Mục tiêu DAV: xác nhận xuất đầy đủ, ngày snapshot, tổng công bố, loại đăng ký, khóa GPLH, mã nguồn, trường bắt buộc, giấy phép; đối soát sai khác và nguồn vòng đời. Không gộp OTC với tổng toàn quốc. Cấu phần nhiều hoạt chất cần kiểm độc lập; danh mục thô không tự động chuyển thành kho dùng được.
- Không có thống kê mắc bệnh theo đơn vị/tiểu đoàn; 33 thẻ là danh sách tài liệu tham khảo ưu tiên, không phải bảng xếp hạng tỷ suất.
- Dữ liệu giả lập riêng; sao lưu được kiểm tra toàn vẹn. Bản V1.5 chưa mã hóa cơ sở dữ liệu hoạt động, chưa kiểm toán độc lập; logger cục bộ không bảo đảm chống sửa cấp OS.

## AI Camera
- Kiểm thử stress ngoài bộ sinh phát hiện độ nhạy hướng do feature cạnh ngang; 3/8 trường hợp trả abstain. Không suy ra độ chính xác bệnh; không tự thay trọng số trước khi có quy trình đánh giá.
- Bước chuẩn bị dữ liệu: thẩm tra quyền sử dụng, chấp thuận thu nhận/cơ sở dữ liệu có phê duyệt, nguồn gốc nhãn và đối tượng bằng token bảo mật, tách đối tượng độc lập, kiểm trùng, thiết bị, điều kiện chụp, tông da, vùng da, phân bố nhãn, dữ liệu ngoại lai.
- Bước đánh giá tương lai: dữ liệu ngoại kiểm độc lập phù hợp Việt Nam; báo cáo độ nhạy/đặc hiệu theo bệnh, độ phủ và từ chối, độ tin cậy/hiệu chuẩn, sai sót theo lớp và nhóm; xác định mục đích sử dụng lâm sàng, giám sát, quy trình chuyển tuyến, bảo mật. Không có bằng chứng các điều kiện này đã đạt.
- Gate V1.5 chỉ kiểm metadata; lỗi trùng/hash/split/nhãn không mở khóa chẩn đoán, kể cả nếu không có lỗi. Không thu ảnh bệnh nhân thật hay tải lên GitHub.
