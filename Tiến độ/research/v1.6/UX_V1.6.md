# TIẾN ĐỘ V1.6 — UX-first: đăng ký, giao nhận nhiệm vụ, nghiệm thu và KPI
Ngày 10/12/2026. Kế thừa V1.5 tại d96520ab8eb14158031437c5dcc33c65fd1929a5. Đặc tả nghiên cứu độc lập; chưa tích hợp runtime, chưa kiểm thử UI. Chỉ dữ liệu hành chính giả lập; không kết nối hệ thống nghiệp vụ quân sự hoặc sử dụng tài liệu thật trong nghiên cứu.

## 1. Yêu cầu của chủ dự án
Quy trình đăng ký, giao nhận, theo dõi và đánh giá phải chặt chẽ về nghiệp vụ nhưng ngắn gọn, đơn giản khi thao tác; tận dụng tối đa đề xuất AI. Một nguồn dữ liệu, nhiều màn hình và biểu mẫu. Không tăng thủ tục hoặc buộc cán bộ nhập lại thông tin. AI không quyết định thay người có thẩm quyền.

## 2. Khoảng cách hiện trạng (đọc mã V1.5)
- assistant.mjs đang có hai nút đề xuất (từ khóa và mô hình cục bộ), danh sách ứng viên, checkbox từng trường rồi áp dụng vào form. Chuyển thành một thanh nhập thống nhất, tự tạo thẻ dự thảo; chỉ mở từng trường khi có xung đột hoặc người dùng cần sửa.
- assign.mjs đang yêu cầu nhập người giao, người nhận, hạn, tên việc, sản phẩm, căn cứ, số lượng, hệ số; một số trường nên lấy từ phiên đăng nhập/cấu hình đã duyệt, không bắt nhập lại. Không mặc định hệ số 1 là hệ số đã được phê duyệt.
- registration.mjs nhận Word có 7 tiêu đề cột; cần xem trước hàng loạt, cho phép ánh xạ cột khác, đánh dấu thiếu/trùng; không tự coi văn bản đã duyệt.
- workflow.mjs hiện giao việc bằng register+approve; cần tách việc giao hợp lệ và xác nhận nhận việc, không suy diễn nhận việc từ trạng thái active. Giữ audit, quyền và version. app.mjs/server.py vẫn là mô hình snapshot; kiểm tra phía client không đủ cho dữ liệu thật.

## 3. Giao diện mặc định
Trang chính: ô trợ lý AI; bốn lối vào Đăng ký, Giao việc, Tiếp nhận/Duyệt, Kết quả KPI; hộp việc đến hạn, việc chờ xử lý, gợi ý mới. CQ00 và PH-BC01..12 dùng cùng task_id; bộ lọc phạm vi theo quyền. Phân hệ DMNV00, sản phẩm, biểu mẫu, cấu hình chuyên sâu đặt trong quản trị. Ribbon tìm kiếm nhanh, không buộc mở nhiều màn hình. Một thẻ nhiệm vụ có tên, sản phẩm, hạn; mở rộng xem căn cứ, đầu mối, phối hợp, số lượng, mốc, phiên bản, lịch sử, nguồn của từng giá trị.

## 4. Một quy trình, nhiều cách nhập
A. Tự nhập một dòng tiếng Việt (hoặc giọng nói cục bộ khi có module đã thẩm định).
B. Chọn mục Ribbon / danh mục nhiệm vụ.
C. Nhập bảng Word/Excel hoặc văn bản nguồn được phép, xem bảng dự thảo.
D. Gợi ý tự động từ danh mục, kế hoạch đã duyệt, nhiệm vụ chuyển tiếp và mẫu công việc đã xác nhận.
Tất cả đưa về cùng DraftTask. AI chỉ gợi ý ứng viên từ nguồn được phép, gắn source_ref + location/version + provenance từng trường; thiếu căn cứ/hạn/sản phẩm phải hỏi đúng ô thiếu, không bịa dữ liệu. Phân loại mức: có căn cứ, cần xác nhận, chưa đủ dữ liệu. Không coi confidence của mô hình là xác nhận pháp lý. Nếu AI lỗi, fallback Ribbon/từ khóa, không chặn tác nghiệp. Không có cloud fallback. Không chạy đề xuất nền khi chưa có cơ chế được kiểm soát.

## 5. Thao tác chuẩn và ngân sách thao tác UX
Ngân sách là mục tiêu thiết kế, đo số lần xác nhận chính từ thẻ đã hiển thị, không tính mở ứng dụng, đọc kỹ, sửa ngoại lệ hoặc đính kèm. Chưa đo usability.
- Đăng ký tháng: mở danh sách đề xuất -> chọn/sửa/xóa -> gửi đăng ký (mục tiêu 2–3 hành động chính cho cả nhóm việc phù hợp). Người duyệt xem thay đổi, ngoại lệ, căn cứ -> duyệt mục đã chọn / trả lại có lý do.
- Giao việc: một câu yêu cầu hoặc chọn văn bản -> AI chuẩn bị thẻ (tên, người nhận, hạn, sản phẩm, căn cứ) -> người có quyền xác nhận giao. Có nhiều đầu mối phối hợp nhưng chỉ một chủ trì, không nhân bản KPI.
- Tiếp nhận: hộp việc mới -> mở và xác nhận nhận việc; có lựa chọn đề nghị làm rõ/điều chỉnh. Nhận không đồng nghĩa nghiệm thu hoặc đồng ý thay đổi hạn. Không xác nhận thay người nhận, không xem im lặng là đã nhận.
- Thực hiện: mở thẻ -> cập nhật mốc/ghi chú/minh chứng nếu có thay đổi; dữ liệu dùng chung tự cập nhật sổ. AI có thể dự thảo nhắc việc từ trạng thái thực tế, không tự gửi ra ngoài.
- Nộp: mở thẻ -> đính kèm sản phẩm hoặc chọn hồ sơ nguồn -> bấm Nộp kết quả. AI đối chiếu danh mục sản phẩm/định dạng/mục thiếu, không tự chứng thực.
- Nghiệm thu: xem sản phẩm, minh chứng, tiêu chuẩn và lịch sử -> chấp nhận hoặc trả bổ sung với lý do. Chỉ chấp nhận đã được người có thẩm quyền xác nhận mới được tính khối lượng. Xử lý hàng loạt có bản tóm tắt từng mục; mục thiếu/trùng/xung đột không được bỏ qua.
- KPI: tự tổng hợp chỉ số nhiệm vụ và sản phẩm theo kỳ; không nhập bảng KPI riêng. Tách kế hoạch gốc, phát sinh, chuyển tiếp; hạn gốc và hạn hiện hành; chất lượng, đúng hạn, minh chứng. Điểm/đánh giá chính thức theo cấu hình có thẩm quyền và quy trình phê duyệt; không tự xếp loại hoặc tự đưa ra hệ quả nhân sự.

## 6. Máy trạng thái và kiểm soát
Đăng ký: draft -> submitted_registration -> approved | returned. Giao việc: draft -> issued; nhận: issued -> acknowledged | clarification_requested. Thực hiện: active -> submitted_result -> accepted | rework; có thể gửi lại. Trạng thái nghiệp vụ đề xuất, phải ánh xạ sang core hiện hữu qua migration được thử nghiệm. Nhiệm vụ đã đăng ký và duyệt có thể bắt đầu mà không tạo lại nhiệm vụ giao; nếu cần giao chính thức phải có event liên kết cùng ID. Hủy/gia hạn/đổi đầu mối là lệnh riêng có căn cứ, lý do và thẩm quyền; giữ baseline và lịch sử. Kỳ đã khóa chỉ đính chính theo phụ bản.
Mỗi lệnh kiểm tra người thao tác, quyền, revision, idempotency key, cấu hình kỳ, nguồn và trạng thái trước khi commit. Không tin actor_id do client tự nhập; không coi phân hệ giao diện là ACL. Không gửi toàn snapshot thay cho kiểm tra lệnh server ở bản triển khai. Kiểm soát nằm phía sau, giao diện chỉ nêu lỗi có thể hành động. Chế độ một máy do quản trị viên sử dụng: ghi nhận giao/nhận theo chứng từ, phân biệt người ghi nhận với người xác nhận; không giả lập tài khoản của người khác. Chế độ nhiều người là thiết kế sau, không tự giả định đang có đồng bộ hoặc tài khoản thật.

## 7. Hộp việc và trợ lý
- Gợi ý tháng theo vị trí việc làm, danh mục, nguồn công việc, nhiệm vụ chuyển tiếp; cho xem căn cứ và lý do đề xuất, không học từ nội dung chưa duyệt.
- Nhắc việc sắp đến hạn, quá hạn, cần bổ sung, chờ kiểm tra theo dữ liệu hiện có; không tự nhận định thái độ/ý thức cá nhân.
- Tìm nhiệm vụ bằng câu tự nhiên, lọc theo tháng, trạng thái, nguồn, mã.
- Dự thảo báo cáo từ dữ liệu đã duyệt; liên thông Form/Studio/V1.4 và product metrics V1.5.
- Người dùng có quyền tắt gợi ý, chỉnh sửa, từ chối, lưu mẫu đã duyệt. Không tự tạo/giao việc/duyệt/nhận/khóa tháng, không tự đổi người hay hạn, không suy diễn lỗi cá nhân.

## 8. Điều kiện nghiệm thu thiết kế (chưa chạy)
U01 Một nguồn hợp lệ tạo một thẻ đầy đủ, không cần nhập lại.
U02 Nguồn thiếu hạn/căn cứ chặn xác nhận, nêu đúng ô thiếu.
U03 Đề xuất có provenance, không ghi đè trường đã sửa nếu chưa xác nhận.
U04 AI mất kết nối vẫn tạo việc được bằng Ribbon/form nhanh.
U05 Gửi danh sách tháng xử lý hợp lệ theo lô; ngoại lệ nổi bật, không duyệt ngầm.
U06 Giao và xác nhận nhận là hai event riêng; cùng task_id.
U07 Nhiệm vụ nhập lại từ nhiều kênh chỉ cảnh báo trùng; không tự hợp nhất.
U08 Chuyển đầu mối/hạn giữ lịch sử, không làm tăng khối lượng.
U09 Chưa có minh chứng hoặc chưa nghiệm thu không tính sản phẩm.
U10 Trả bổ sung, nộp lại, nghiệm thu lần cuối không cộng trùng.
U11 Kỳ khóa hoặc revision cũ bị từ chối, không ghi đè.
U12 Báo cáo tháng đọc dữ liệu chuẩn, không nhập KPI lần hai; không tự xếp loại.
U13 Kiểm thử điều hướng, phím tắt, đọc rõ trên màn hình laptop, thao tác bằng chuột và bàn phím.
U14 Đo trung vị số hành động/thời gian thao tác trên bộ nhiệm vụ giả lập so với form hiện tại, ghi số thật.
U15 Kiểm thử quyền, audit, backup và xử lý xung đột phía server trước bất kỳ triển khai nào.
Tất cả là tiêu chí yêu cầu, không phải kết quả PASS.

## 9. Lộ trình thực hiện
P1 Thẻ nhiệm vụ nhanh, unified assistant, provenance và progressive disclosure (giữ đường form cũ).
P2 Đăng ký nhóm từ gợi ý/Word/Ribbon, hàng đợi ngoại lệ, chống trùng.
P3 Hộp giao nhận, nhận việc, đề nghị làm rõ, lịch sử và quyền.
P4 Nộp/duyệt sản phẩm nhanh và tích hợp V1.4/V1.5.
P5 Đo UX, test hồi quy, tích hợp giao diện/SQLite, kiểm tra bảo mật và nghiệm thu.
Chưa sửa runtime trong vòng đặc tả; không tuyên bố đã chạy kiểm thử. 
