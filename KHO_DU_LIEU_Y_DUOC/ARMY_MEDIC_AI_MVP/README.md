# ARMY MEDIC AI – Đặc tả MVP 0.1 (2026-12-05)

## Phạm vi
Thay định hướng toàn năng bằng 6 chức năng: từ điển hoạt chất/biệt dược/hình ảnh; tra cứu triệu chứng và dấu hiệu nguy hiểm; thư viện tài liệu/phác đồ đã được thẩm định; tủ thuốc thực tế đơn vị; hỗ trợ soạn nháp theo mẫu người có thẩm quyền chọn; AI truy xuất nguồn và OCR nhập liệu. Không triển khai bệnh viện, viện phí, giường bệnh, tiêm chủng hoặc giám sát dịch quy mô lớn. Không tự chẩn đoán, tự quyết định phối hợp thuốc, tự chọn liều, tự ký/phát hành đơn hay cấp phát.

## Luồng người dùng
1. Tra cứu tên thương mại, hoạt chất, tên đồng nghĩa, mã đăng ký hoặc quét nhãn; hiển thị cả thuốc đơn và nhiều hoạt chất; ảnh hộp/vỉ/nhãn giúp đối chiếu chứ không xác định thuốc chỉ bằng hình dáng.
2. Nhập thuốc thực tế: nhập tay/CSV/Excel/OCR từ ảnh hộp hoặc phiếu cấp; bắt buộc người phụ trách xác nhận đúng thành phần, hàm lượng, đơn vị, dạng bào chế, đường dùng, cơ chế phóng thích, nguồn và lô. Thuốc chưa xác minh chỉ ở khu chờ duyệt.
3. Nhập biểu hiện: thời gian, mức độ, nhiệt độ, sinh hiệu nếu đo được, dấu hiệu nguy hiểm, tuổi/cân nặng khi cần, bệnh nền, dị ứng, thuốc đang dùng và đã dùng, nguy cơ đặc biệt. Dữ liệu thiếu không được hiểu là bình thường. Cần đánh giá chuyển tuyến khi có dấu hiệu nguy hiểm; danh mục dấu hiệu phải do chuyên gia duyệt.
4. Trả về các tài liệu liên quan có nguồn, phiên bản và điều kiện áp dụng; không biến triệu chứng thành chẩn đoán. Người có thẩm quyền chọn chẩn đoán/phác đồ sau khám và nhập yêu cầu thuốc/liều/đường dùng/thời gian; mẫu phối hợp thuốc phải lấy từ hướng dẫn đã thẩm định.
5. Đối chiếu yêu cầu đã nhập với danh mục và tồn kho: chỉ hiển thị ứng viên cùng đầy đủ thành phần, hàm lượng theo đơn vị, dạng bào chế, đường dùng, dạng phóng thích; tương đương điều trị/sinh học và tá dược phải được kiểm tra riêng. Không tự thay thế. Ưu tiên lô đủ điều kiện còn hạn, FEFO; thiếu số lượng hoặc không có sản phẩm phù hợp thì ghi nhận thiếu và lập đề xuất bổ sung, không thêm thuốc chỉ vì đang có.
6. Kiểm tra tất cả hoạt chất trùng với thuốc trong phương án và thuốc đã dùng; kiểm tra tương tác, dị ứng, chống chỉ định, giới hạn liều theo từng đối tượng và tổng liều 24h theo dữ liệu chuyên môn có phiên bản. Nếu thiếu nguồn hoặc không đủ thông tin, chặn phát hành. Không coi “không phát hiện trùng” là “an toàn”.
7. Người hành nghề có phạm vi chuyên môn phù hợp kiểm tra; quyết định điều trị/cấp thuốc hoặc chuyển tuyến. Thuốc thiếu được thể hiện riêng trong phiếu đề xuất bổ sung; đơn mua ngoài chỉ được lập, ký và phát hành theo quy định áp dụng tại cơ sở. Không ghi thuốc ngoài nếu chưa có quyết định chuyên môn. Kiểm tra lại tồn kho trước cấp; cập nhật giao dịch có nhật ký và không âm tồn.

## Giao diện
- Trang chủ: ô tìm hoạt chất/biệt dược/triệu chứng; 4 thẻ: Tra cứu thuốc, Tủ thuốc đơn vị, Tài liệu điều trị, Phiếu hỗ trợ.
- Trang hoạt chất: các biệt dược phân theo đơn chất/phối hợp, dạng bào chế, hàm lượng; ảnh nhãn có nguồn và thời điểm xác minh; bộ lọc có sẵn tại đơn vị.
- Trang tủ thuốc: tên sản phẩm, số đăng ký, lô, hạn, số lượng, nguồn cấp (quân đội/đơn vị/khác), tình trạng kiểm duyệt, điều kiện bảo quản, chứng từ nội bộ.
- Trang hỗ trợ: triệu chứng và nguồn ở trái, tài liệu ở giữa, thuốc trong kho/thiếu thuốc ở phải; cảnh báo ưu tiên; không có nút tự kê đơn.
- Ưu tiên offline-first, SQLite mã hóa trên thiết bị; giao diện tiếng Việt. AI chỉ truy xuất/giải thích tài liệu và tạo nháp dữ liệu; rules engine xác định cảnh báo từ dữ liệu thẩm định, không lấy LLM làm nguồn quyết định.

## Mô hình dữ liệu (thiết kế)
- ingredient: ID ổn định, INN, tên đồng nghĩa, mã ATC/RxCUI nếu có, mô tả có nguồn.
- product: ID, tên thương mại, số đăng ký Việt Nam, nhà sản xuất, thị trường, trạng thái lưu hành, thời điểm xác minh, form/route/release, thông tin kê đơn/không kê đơn, tá dược và nhãn.
- product_ingredient: product_id, ingredient_id, muối/dạng hoạt chất, amount, unit, basis, nồng độ/đơn vị quy đổi đã xác minh.
- product_image: product_id, góc chụp, source_url, quyền dùng, ngày chụp/thu thập, hash, trạng thái duyệt, đường dẫn cục bộ; không tái sử dụng ảnh không rõ quyền.
- batch: product_id, lot_number, expiry, quantity, unit, origin, receipt_ref, storage_status, quarantine_status; dữ liệu đơn vị chỉ lưu riêng tư.
- stock_movement: batch_id, signed delta, reason, timestamp, actor, reference, audit.
- reference_document: issuer, URL, version, effective_date, review_date, reviewer, scope, status, content_hash.
- clinical_template: reference_id, indications, inclusion/exclusion, red_flags, medication requirements, alternatives and evidence, review status; cần chuyên gia nhập và phê duyệt, không có mẫu tự sinh.
- interaction_rule: canonical ingredients, severity, evidence, version, applicability, reviewer; missing knowledge = unknown.
- assessment/draft: local-only, pseudonymous ID, symptoms, history, measurements, selected approved template, clinician input, safety status, supply gaps, signature status; dữ liệu thật không vào repo công khai.
- audit_event: actor, time, action, revision, reason.

## Nguồn dữ liệu
Cục Quản lý Dược là nguồn ưu tiên cho Việt Nam; danh mục cấp gốc chưa gồm đầy đủ thay đổi/thu hồi nên cần đối soát cập nhật. RxNorm dùng chuẩn hóa tên, liên kết hoạt chất/biệt dược, không xác nhận lưu hành Việt Nam. DailyMed dùng tham khảo nhãn quốc tế và phương tiện hình ảnh theo điều kiện sử dụng, không thay nhãn Việt Nam. Hình ảnh: ưu tiên mẫu nhãn được phép công bố hoặc ảnh tự chụp đúng sản phẩm; không lấy ảnh internet tùy tiện. Tờ hướng dẫn và hướng dẫn điều trị tại Việt Nam phải được chuyên gia thẩm định. Không cam kết bao phủ toàn bộ thị trường nếu chưa đo được độ bao phủ.
Căn cứ cần rà soát áp dụng: Thông tư 26/2025/TT-BYT (ban hành 30/6/2025, hiệu lực 1/7/2025) và văn bản chuyên ngành quân y, sửa đổi/thay thế nếu có. Không triển khai xuất đơn hợp pháp trước khi xác minh thẩm quyền và mẫu biểu.

## Nguồn GitHub ưu tiên
Tái sử dụng theo giấy phép từ source-lock.json cấp trên: RxNorm JS/RxNorm Data (thuật ngữ, cần kiểm tra API cũ), OpenHMIS Pharmacy (quy trình nhà thuốc), OpenMRS/OpenEMR (mô hình đơn và thông tin thuốc), OpenBoxes (lô/hạn/tồn), Open mSupply (tham khảo thiết kế, giấy phép hạn chế), FHIR (Medication/MedicationRequest/MedicationDispense, chọn release phù hợp), CHT/OpenSRP (offline nếu cần). Các kho khác lưu nghiên cứu, không kéo vào ứng dụng. Không nhúng nguyên khối upstream; kiểm tra LICENSE/NOTICE và dữ liệu từng nguồn.

## Nghiệm thu
Giai đoạn 1: thu thập và duyệt danh mục thuốc thực cấp đơn vị trước; mở rộng danh mục thị trường theo nhóm hoạt chất. Giai đoạn 2: tìm tên/alias và liên kết thành phần, nhập ảnh/lô/tồn; giai đoạn 3: thư viện tài liệu chuyên môn có phiên bản, đánh giá triệu chứng và cửa kiểm soát; giai đoạn 4: đối chiếu tủ thuốc, thử nghiệm độc lập với hồ sơ giả lập; giai đoạn 5: chuyên gia y tế thẩm định, thử máy thực, đánh giá bảo mật và quy định trước triển khai.
core.mjs chỉ thử nghiệm logic tìm kiếm và đối chiếu dữ liệu giả lập, không triển khai triage y khoa, không tính liều, không cấp đơn, không có xác thực, database hoặc UI thật. Các cờ *_demo không phải xác nhận chuyên môn. Test không chứng minh an toàn lâm sàng.
