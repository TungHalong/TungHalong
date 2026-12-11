# V2.4.1 – Verifiable fields / Human control
Kế thừa 76db5c275acfa707afc5d90a702d842d2ffbcece. Chỉ hồ sơ hành chính văn phòng giả lập, nghiên cứu độc lập, không thay workflow đang chạy, không kết nối tác nghiệp, không xếp loại nhân sự.

## Bốn tiêu chí nghiệm thu
1. Coverage = số trường có trạng thái + phương thức hỗ trợ / tổng trường đăng ký, gồm trường động và chỉ đọc. Mục tiêu 100%; không đồng nghĩa tỷ lệ trường có giá trị được điền. Mọi schema mới cần đăng ký và kiểm thử.
2. Traceability = số ứng viên có mã nguồn, phiên bản, vị trí / tổng ứng viên thực sự được hiển thị. Nếu không có ứng viên: N/A, không báo 100%. Truy vết không phải xác minh chữ ký hay độ đúng chuyên môn.
3. Không phát sinh dữ kiện không nguồn từ cơ chế đề xuất: thiếu dữ liệu thì hỏi; nguồn sai/mâu thuẫn thì chặn; không tự tạo giá trị. Mẫu hiện chỉ trích giá trị nguồn đã đánh dấu verified_demo. Không có LLM thực.
4. Mọi thay đổi do thao tác xác nhận tường minh; AUTO chọn nhóm các ứng viên cụ thể, SEMI/PRO chọn từng trường. Thay giá trị đang có cần cờ replace riêng. Nhập tay/để trống/từ chối đều được; nhập tay có nhãn user_declared, chưa phải nguồn đã kiểm chứng. Giữ quyền quyết định không có nghĩa bỏ kiểm tra nguồn hoặc thay thế thẩm quyền.

## Bổ sung
- Recompute preview từ registry hiện thời, schema và context; so sánh toàn bộ snapshot trước áp dụng. Phát hiện sửa giả giá trị/căn cứ, nguồn thu hồi, thay phiên bản, revision phiếu và schema. Registry do caller cung cấp phải đáng tin; cơ chế không phải xác thực server.
- Nếu nguồn cung cấp giá trị không hợp lệ, hoặc có nhiều phiên bản hoạt động cùng mã, không bỏ qua lỗi để chọn giá trị còn lại. Giữ blocked_source.
- Một giao dịch lựa chọn một hoặc nhiều trường; xác nhận thay riêng, kiểm tra ngữ cảnh cuối. Không tự ghi đè; các trường liên quan giữ giá trị và cờ rà soát, chọn lại cùng giá trị không tạo vòng lặp. Trường custom hỗ trợ dependsOn và chặn chu trình. Ghi quyết định chọn, nhập tay, bỏ chọn. Không phải nhật ký chống sửa đổi; chưa lưu SQLite.
- inspect phân biệt thiếu, sai kiểu, chung chung (heuristic), mâu thuẫn, nguồn cũ, người dùng khai và phụ thuộc cần xem lại; readyForHumanReview không phê duyệt. Hồ sơ tiếp nhận chỉ đọc trong mô-đun này; không tạo sự kiện thật.
- Các chỉ tiêu đạt trong fixture không chứng minh 100% toàn bộ UI ứng dụng. Chưa có UI áp dụng, chưa có giải quyết thủ công mâu thuẫn nguồn, luồng duyệt nguồn, RAG, mô hình, browser/HTTP/SQLite, phân quyền, native Node/CI hay build. Snapshot giữ nội dung fixture trong bộ nhớ; sản xuất cần snapshot id/hash đáng tin cậy, validation server, nguồn chính thức, kiểm thử prompt injection và giới hạn dữ liệu. Không dùng dữ liệu thật.

## Kiểm thử thực tế
46/46 ca mới; 34/34 ca hồi quy V2.4.0, chạy bằng JavaScript Code Mode trên chính mã module. Không phải CI.
- PASS all 30 base fields and one custom supported
- PASS every candidate traceable
- PASS read-only fields explain not generate
- PASS unknown values remain missing
- PASS semi only one field
- PASS pro only one field
- PASS unknown custom dependency
- PASS cyclic custom dependency
- PASS malformed source ID
- PASS inactive source excluded
- PASS invalid source competing with valid blocks
- PASS two active revisions block
- PASS same locator conflicting values block
- PASS source conflict not selectable
- PASS revoked source invalidates displayed choice
- PASS new source invalidates displayed choice
- PASS forged candidate value rejected
- PASS forged candidate ref rejected
- PASS changed schema rejected
- PASS stale draft rejected
- PASS no confirmation rejected
- PASS duplicate selection rejected
- PASS fake candidate ID rejected
- PASS immutable input and trace recorded
- PASS user decision recorded
- PASS batch prepared from confirmed individual choices
- PASS no missing lineage in full batch
- PASS same value review does not invalidate dependents
- PASS manual changes clearly labeled
- PASS dependent values retained, transitive/custom review marked
- PASS user value not represented as source verified
- PASS silent overwrite forbidden
- PASS explicit replace restores source but not dependent review
- PASS review resolution without editing unrelated fields
- PASS dismissal retains values
- PASS manual cannot create event
- PASS manual cannot modify received record
- PASS manual invalid quantity rejected
- PASS clear permitted, missing reported
- PASS source revision change detected after earlier selection
- PASS raw prefilled values require origin review
- PASS conflict remains review blocker even for manually entered value
- PASS generic result fails readiness
- PASS receipt entirely read only
- PASS receipt cannot be selected
- PASS receipt cannot be declared ready for registration
Chạy lại tại máy đích: node tests-verifiable-fields.mjs.
