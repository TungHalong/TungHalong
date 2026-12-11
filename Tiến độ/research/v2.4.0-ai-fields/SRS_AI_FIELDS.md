# TIẾN ĐỘ V2.4.0 – AI hỗ trợ từng trường và kiểm soát đầu ra
Nền đã xác minh: 95fde335f20a910c0dac02f9bd4f2923f0624aaf. Không có nhánh V2.4 trước đó tại lần kiểm tra. Phạm vi nghiên cứu: hồ sơ hành chính văn phòng giả lập (office_demo), không có dữ liệu thật, không triển khai quy trình tác nghiệp quân sự hoặc đánh giá/xếp loại nhân sự. Không đổi chương trình hiện hành.

## 1. Hiện trạng đã rà soát
- assistant.mjs: shortlist công việc theo từ khóa, vai trò, danh mục; endpoint /api/assistant/rank lựa chọn chỉ mục; explicitFields đọc số lượng và ngày trong câu nhập. Chưa hỗ trợ AI toàn bộ ô.
- field-ribbon.mjs: một số gợi ý cố định (ngày 15/cuối tháng, số lượng 1/2/3, hệ số mẫu, giá trị DEMO); không được biến những giá trị này thành thông tin có căn cứ.
- index.html: register gồm title, owner, source, output, quantity, coefficient, kind, prior, due, milestones, target, measure và trường No-code động. assign.mjs thêm issuer, thiếu trường chỉ tiêu/biện pháp. workflow.mjs gộp assign với approve; chưa có receipt riêng.
- Nghiên cứu V2.4 lần này chỉ xây dựng cơ chế hỗ trợ/đối chiếu phiếu; không sửa workflow, KPI, SQLite, chức danh hay thẩm quyền.

## 2. Kiến trúc đích
1. Bộ đăng ký schema trường chung: mã trường, kiểu, phạm vi, ràng buộc bắt buộc có điều kiện, nguồn, phụ thuộc, quyền sửa, phương pháp hỗ trợ, phiên bản.
2. Kho nguồn đã xác nhận, danh mục đã duyệt, kho mẫu còn hiệu lực, ngữ cảnh do người dùng xác định. Tài liệu nhập là dữ liệu không đáng tin, không được thực thi chỉ dẫn nhúng trong đó.
3. Bộ truy xuất: lọc phạm vi/kỳ/phiên bản/occurrence/điều kiện hiệu lực trước, sau đó xếp hạng. Không tự gộp theo độ tương tự tiêu đề.
4. Bộ tạo ứng viên theo trường: trích đúng giá trị nguồn, đưa ra cách diễn đạt dự thảo có nhãn, hoặc hỏi bổ sung. Không tự đặt chỉ tiêu, thời hạn, khối lượng, hệ số, người có thẩm quyền, căn cứ, minh chứng. 
5. Mô hình cục bộ xếp hạng/chọn ID ứng viên; nếu muốn sinh văn bản tự do ở tương lai, bắt buộc schema và đối chiếu từng dữ kiện, không tự ghi. 
6. Bộ kiểm soát độc lập với mô hình: kiểu, khoảng giá trị, hiệu lực, mâu thuẫn, điều kiện, trùng ID, tính cụ thể sản phẩm, trạng thái và phiên bản phiếu. Mọi thay đổi do người dùng chọn phải được kiểm tra lại; không tự sửa trường khác.
7. Giao diện một nút AI ở mỗi trường; nguồn, lý do, giá trị hiện tại và đề xuất, cảnh báo thiếu/mâu thuẫn, chọn hoặc bỏ qua. AUTO chuẩn bị cả phiếu nháp; SEMI chỉ mở trường được bấm; PRO chủ động nhập và gọi trợ lý khi cần. Các trường read-only vẫn có nút giải thích/đối chiếu.
8. Dịch vụ ghi hồ sơ ngoài phạm vi mô hình: xác thực, phân quyền và kiểm tra phía máy chủ, xác nhận con người, nhật ký, chống lặp. Mô hình không có quyền gọi API ghi, ký, phê duyệt, xác nhận tiếp nhận hay chấm điểm.
9. Học từ bản đã xác nhận: ghi nhận lựa chọn, sửa, lý do bỏ qua; chỉ đưa vào kho mẫu sau duyệt riêng, không học từ bản nháp hoặc kết quả chưa kiểm chứng. Lưu cục bộ. 
10. Dashboard/No-code/KPI chỉ đọc từ hồ sơ gốc đã xác nhận, không dùng bản nháp AI. Tách mức đầy đủ phiếu, trạng thái tiếp nhận, tiến độ, nghiệm thu và KPI.

## 3. Hợp đồng hỗ trợ mọi trường
- title: hành động + đối tượng/phạm vi; output: tên sản phẩm, đơn vị, số lượng; scopeText: phạm vi cụ thể; acceptanceCriteria: điều kiện kiểm tra; evidenceType: loại tài liệu chứng minh dự kiến (không phải bằng chứng đã có).
- owner, issuer: đối chiếu nguồn/phân công hiện có, không suy ra thẩm quyền; source: chỉ nguồn có mã, phiên bản, vị trí; target/measure: đúng nội dung nguồn hoặc dự thảo rõ nhãn, cần xác nhận lại.
- kind: theo kế hoạch/phát sinh/chuyển tiếp; prior: chỉ khi chuyển tiếp, dẫn hồ sơ gốc hợp lệ.
- due: ngày trong kỳ và có nguồn; quantity/coefficient: từ định mức/nguồn đã kiểm tra, không lấy mặc định cũ làm chuẩn; unit: đơn vị sản phẩm; milestones: tên/mốc/hạn/trọng số từ nguồn, không dùng phần trăm suy diễn.
- month/occurrence/taskId: ngữ cảnh hệ thống, không để AI cấp mã hoặc đổi kỳ.
- Trường động No-code: có schema kiểu, enum/điều kiện, nguồn. Khi không có nguồn, trả lời cần làm rõ, không điền DEMO + tên trường.
- Phiếu tiếp nhận: dùng lại taskId và nội dung hồ sơ đã giao. Nguồn và kết quả yêu cầu chỉ đọc. AI tóm tắt bằng trích xuất, rà soát thiếu/mâu thuẫn, gợi ý câu hỏi làm rõ. 
- receiptActor/recorder/receiptDate/receiptEvidence/receiptStatus/approval/signature/actualResult: chỉ kiểm tra hoặc hướng dẫn xác nhận, không tạo giá trị sự kiện thật. Im lặng không phải đã nhận. Chỉ người dùng/cơ chế ghi nhận hợp lệ được xác nhận thực tế.

## 4. Chất lượng đầu ra
Cổng chuẩn bị trình duyệt gồm: rõ việc, phạm vi, nguồn, đầu mối, sản phẩm hữu hình hoặc kết quả kiểm tra được, đơn vị/số lượng, yêu cầu đạt, hạn, tiêu chí kiểm tra và loại minh chứng dự kiến. Nếu nguồn thiếu trường thì giữ nháp và hỏi, không tự bổ sung. Tách phát hiện câu chung chung (heuristic, có thể sai) khỏi xác nhận chuyên môn. Không tuyên bố điểm chất lượng tự động là KPI hoặc quy định pháp lý. Không suy diễn rằng dữ liệu có cấu trúc đồng nghĩa nội dung đúng.
Ví dụ giả lập: đối chiếu danh mục tài liệu mẫu kỳ 01/2027; sản phẩm là 01 bảng đối chiếu; phạm vi bộ hồ sơ DEMO-A; tiêu chí: mỗi mục có trạng thái đối chiếu và ghi chú sai lệch; minh chứng dự kiến: bảng đã trình kiểm tra. Đây chỉ là ví dụ hành chính, không phải yêu cầu thực tế.

## 5. Kế hoạch thử nghiệm
- Bao phủ toàn bộ field registry, AUTO/SEMI/PRO, nguồn đã xác nhận/thiếu/hết hiệu lực/mâu thuẫn, giá trị sai kiểu, đổi ngữ cảnh/revision, chuyển tiếp, trường động.
- Kiểm tra mô hình chỉ được xếp hạng ID hợp lệ, từ chối ID tự tạo, không được ghi đè, fallback khi lỗi; tách model adapter và bộ kiểm soát.
- Kiểm tra phiếu tiếp nhận chỉ đọc, không tạo nhận nhiệm vụ giả, không cấp quyền hoặc ký thay.
- Tích hợp tương lai: native Node/browser/HTTP/SQLite, RAG nội bộ, xác thực, quản lý log, kiểm thử thực nghiệm mô hình, đo thời gian thao tác. 
- Chỉ sử dụng dữ liệu giả lập; không tải tài liệu thật hoặc thông tin cá nhân lên GitHub.

## 6. Tài liệu kỹ thuật (không phải căn cứ nghiệp vụ)
- JSON Schema – conditional validation: https://json-schema.org/understanding-json-schema/reference/conditionals
- OWASP – prompt injection: https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html
Các hướng dẫn này hỗ trợ thiết kế validation độc lập, đặc quyền tối thiểu, xác nhận con người và phân biệt tài liệu với chỉ dẫn; không bảo đảm tuyệt đối chống sai lệch.
