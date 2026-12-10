# SRS V1.4 – Nghiên cứu liên thông nhiệm vụ và bộ hồ sơ
Ngày 10/12/2026. Mốc nền ab9f9a3b44bcc9d9a28da635d20533f3243e70dc (SRS V1.3, 14:48 giờ Việt Nam). Bản nghiên cứu độc lập, dữ liệu giả lập, không phải phần mềm triển khai hay cấu hình nghiệp vụ chính thức.

## 1. Hiện trạng kiểm chứng qua mã nguồn
- `role-suggestions.mjs`: registry BC01–BC12, mã PH-BCxx, CQ00 và DMNV00; dự báo giao diện theo chủ sở hữu hiện hành. Không phải cơ chế xác thực/phân quyền. Các tên/chức danh do người dùng cung cấp chưa thẩm định biểu biên chế.
- `seats.mjs`: navigation phân hệ, xem nhiệm vụ theo tháng, gợi ý Ribbon. Cần kiểm thử browser/hash navigation, chuyển đầu mối và trường owner cũ.
- `bank.mjs`, `workflow.mjs`: đăng ký theo duty/product/role và policy version; nhập hàng loạt Word tối đa 100 dòng. Cần mã tham chiếu nguồn đến cấp dòng văn bản và cơ chế phát hiện trùng đa kênh.
- `registration.mjs`: nhận bảng Word có 7 tiêu đề xác định; ô gộp/dòng dài yêu cầu rà soát. Chưa có hồ sơ nhập đa dạng.
- `app.mjs` gửi snapshot toàn state; `server.py` kiểm revision chống ghi đè nhưng chưa phải API lệnh nghiệp vụ với phân quyền và kiểm tra bất biến phía server.
- `studio/ENGINE.md`, `studio/README.md`: engine ánh xạ nhiều văn bản, bảng và biểu thức an toàn; Office hiện chưa hỗ trợ bảng lặp. Phải tách engine tính dữ liệu và renderer định dạng; không tự thay đổi mẫu đã duyệt.
- `ACCEPTANCE.md`: ghi nhận 18 ca Office, 4 ca PDF, 2 HTTP, backup/restore, chạy Mac ARM64 ngày 09/12. Chưa nghiệm thu bản in, OCR, bảng nhiều dòng, biểu mẫu chính thức. Không chạy lại bộ upstream trong vòng này.

## 2. Kiến trúc đích (đề xuất)
CQ00 và PH-BC01…12 là các góc nhìn trên cùng nguồn nhiệm vụ; DMNV00 là danh mục định nghĩa, không phải bảng giao việc thực tế. Phân tách:
- TaskDefinition: duty_id, product_id, version, role_ids, acceptance_schema, status.
- TaskInstance: task_id bất biến, period, definition_ref (nullable), owner_role_id, stage, due_original, due_current, revision; duy nhất một đầu mối chính.
- SourceRef: source_id, source_version, document_hash (khi nhập cục bộ), location/page/section/row, kind, review_status. TaskSource là liên kết nhiều-nhiều. Các bản nháp AI không là căn cứ giao việc.
- TaskEvent: event_id, task_id, prior_revision, action, actor_id, timestamp, evidence_ref; append-only tại tầng ứng dụng. Chưa có chống sửa ngoài hệ thống.
- FormDefinition / FormVersion: template_id, version, field_id, type, required, repeat_group, source mapping, verification status.
- DocumentInstance / DocumentFieldLineage: document_id, task_id hoặc period scope, template_version, rule_version, input_revision, field_id, entity_id, source_field, reference_version, manual_override_reason.
- PeriodSnapshot: period, config_version, revision, frozen data and rendered document refs; điều chỉnh bằng phụ bản, không sửa trực tiếp lịch sử.
- Attachment và ExportRecord: checksum, template/version, thời điểm, người duyệt, danh mục nguồn. Chỉ lưu cục bộ với dữ liệu giả lập trong giai đoạn nghiên cứu.

## 3. Luồng No-code
Nguồn công văn/kế hoạch/đăng ký → chuẩn hóa và rà soát bản nháp → chọn hoặc liên kết mã định nghĩa DMNV00 → mã TaskInstance → giao đầu mối → màn hình 12 vai trò và CQ00 → sổ theo dõi → nộp minh chứng → kiểm tra/ nghiệm thu → báo cáo kỳ. Mọi đầu ra dùng cùng ID, trường và phiên bản.
Mỗi dòng bảng lặp có row_key ổn định từ task_id; phân loại theo stage; lọc kỳ và cấu hình, sắp xếp theo hạn rồi mã. Xem trước diff trước xuất. Mẫu chưa xác minh chỉ có preview/nhãn thử nghiệm, không xuất làm văn bản chính thức. Nếu đổi nguồn, bản nháp được tái chiếu; bản đã duyệt giữ ảnh chụp phiên bản. Không tự chấm điểm hay xếp loại cá nhân.

## 4. Chống trùng, phiên bản, phê duyệt
Phát hiện khóa trùng chính xác (task_id), ứng viên gần trùng (cùng đầu mối, tên, sản phẩm, hạn) và về sau fingerprint source_id+row+period+definition; chỉ cảnh báo người duyệt, không tự gộp. Cùng một văn bản có thể giao nhiều việc. Cho phép nhiều căn cứ trên một việc. Chuyển đầu mối giữ task_id, lịch sử owner và căn cứ; không cộng kết quả hai lần.
Khi tích hợp, chuyển từ POST snapshot sang API lệnh (expected_revision, command_id, action, payload), kiểm tra schema/quyền/trạng thái/kỳ khóa phía server, lưu transaction. Dedupe command_id phải so cả payload; server không tin role từ client. Không coi role projection là ACL. Bảo mật, xác thực và kiểm soát dữ liệu chưa nghiệm thu; không sử dụng dữ liệu thật hoặc hồ sơ mật.

## 5. Prototype độc lập
`task-packet.mjs` tạo các bảng dự thảo đăng ký, đôn đốc và nghiệm thu từ một danh sách nguồn giả lập. Adapter tương lai phải chuyển task.source của lõi sang sources[], phân giải owner cũ qua registry V1.3 và đọc version/revision từ hệ thống; chưa nối runtime hoặc UI. Bản mẫu chỉ làm projection, không ghi DB, không dựng DOCX, không xác thực, không sửa kỳ khóa và không có xếp loại.
`tests-task-packet.mjs`: 21/21 ca đã thực thi trên chính hàm JS được lưu trong prototype bằng Code Mode ngày 10/12/2026; chưa chạy Node/browser/server. Chạy lại: `node "Tiến độ/research/v1.4/tests-task-packet.mjs"`.
1. PASS single task appears once in shared agency
2. PASS registration and followup reference same task ID
3. PASS all 12 stable workspaces present
4. PASS accepted excluded from followup and included in acceptance
5. PASS draft not treated as active
6. PASS canceled retained in agency count but excluded from forms
7. PASS other month excluded
8. PASS duplicate task IDs rejected
9. PASS possible duplicate warning, no silent merge
10. PASS same title in two roles not automatically duplicate
11. PASS multiple sources preserved without duplicate refs
12. PASS source lineage records stable ID and revision
13. PASS unknown owner unresolved rather than guessed
14. PASS explicit extension role recognized
15. PASS locked month cannot be reprojected
16. PASS stale revision rejected
17. PASS invalid date rejected
18. PASS missing sources rejected
19. PASS non-synthetic flag rejected
20. PASS original task unchanged and no automatic rating
21. PASS stable ordering by due date then ID

## 6. Cổng nghiệm thu vòng sau
1. Adapter nguồn và role resolver thực tế + test giao việc/đổi đầu mối/nhập lại Word.
2. Tích hợp DMNV00, form engine và Studio bằng canonical field ID; kiểm tra mapping mismatch, version mismatch, dòng lặp, không sinh trùng.
3. Mẫu DOCX nhiều dòng: fixture có ô gộp, STT, header lặp trang, nhóm dòng và dữ liệu rỗng; render và đối chiếu Word thực tế. XLSX kiểm ô và tổng; PDF kiểm bản in; không tuyên bố giữ nguyên bố cục khi chưa render.
4. API lệnh + lưu trữ, ACL, rollback, stale revision, backup/restore; migration không mất dữ liệu giả lập.
5. Chạy toàn bộ regression, browser trên Mac/Windows, kiểm thử đóng gói và rà soát nghiệp vụ. Mọi kiểm thử chưa chạy được ghi rõ BLOCKED/NOT RUN. Chỉ chốt phiên bản khi đủ bằng chứng.

## 7. Nguồn trong kho
Mọi đường dẫn lấy tại commit nền: https://github.com/TungHalong/TungHalong/tree/ab9f9a3b44bcc9d9a28da635d20533f3243e70dc/Ti%E1%BA%BFn%20%C4%91%E1%BB%99 . Thay đổi bổ sung trong research/v1.4; không thay đổi nhánh nền hay mã runtime.
