# TIẾN ĐỘ V1.5 – Khung quản trị nhiệm vụ và đánh giá dựa trên sản phẩm
10/12/2026. Nghiên cứu hành chính, dữ liệu giả lập; kế thừa V1.4 commit 137e2a26e0425fbf0291ce7452eadc1b8da5951b. Không phải tiêu chí quân đội chính thức, không chạy trên hệ thống quân sự, không dùng dữ liệu thật.

## 1. Ma trận pháp lý, phân phạm vi và phiên bản
- 2026: QĐ 366 (30/8/2025), HD 43 (31/10/2025), HD 02 (22/5/2026, đối tượng lãnh đạo quản lý), CV 2772 (13/11/2026): hồ sơ khung 30/70 theo đối tượng và hướng dẫn; ngoại lệ chuyển tiếp tổ chức đảng theo QĐ 208 và hướng dẫn có thẩm quyền.
- QĐ 227 ngày 19/10/2026 có hiệu lực 01/01/2027, thay thế QĐ 366: tiêu chí chung 4 mức (100%; 90–<100%; 60–<90%; <60%); kết quả nhiệm vụ tối đa 100 điểm, thường xuyên/trọng tâm với trọng số cấp có thẩm quyền xác định. Không cộng cơ học quý thành năm. Lưu kết quả quý đã được phê duyệt và điều kiện pháp lý để người có thẩm quyền đối chiếu, không tự quyết định xếp loại/điều chuyển. Đối tượng quý khác với đánh giá năm; không mặc định tất cả quân nhân thuộc diện đánh giá quý.
- NĐ 335/2025/NĐ-CP (21/12/2025, hiệu lực 01/01/2026): loại trừ đánh giá, xếp loại cơ quan, tổ chức và công chức trong QĐND, CAND, cơ yếu. Chỉ tham khảo đơn vị sản phẩm chuẩn; không đưa các ngưỡng xếp loại công chức thành quy tắc quân đội.
- TT 155/2026/TT-BQP (01/10/2026, hiệu lực cùng ngày): đối chiếu nguyên tắc/điều kiện thi đua, khen thưởng riêng với hồ sơ đã duyệt. Không coi đây là bảng trọng số KPI chung, không tự bình xét thi đua.
- TB 238-TB/VPTW: CSDL vị trí việc làm thống nhất trước 31/12/2026. Danh mục vai trò nghiên cứu BC01–BC12 chưa phải biểu biên chế.
- Luật 117/2025/QH15 (10/12/2025, hiệu lực 01/03/2026), TT 115/2026/TT-BQP (hiệu lực 01/10/2026): yêu cầu quản lý theo thẩm quyền, cơ yếu và môi trường được phép. Offline không đồng nghĩa đủ chuẩn mật. Không nhập hồ sơ thật vào prototype, GitHub hoặc dịch vụ AI. Nghiên cứu không kết nối mạng/hệ thống tác nghiệp quân sự; tích hợp chỉ là yêu cầu nghiệp vụ cần cơ quan có thẩm quyền đánh giá.
- Chưa xác minh bộ tiêu chí chi tiết của Tổng cục Chính trị; để trạng thái pending_authority, không tự gán trọng số/tiêu chí phẩm chất, kỷ luật.

## 2. Bài học HanoiWork và Khánh Hòa
HanoiWork: số liệu đến 30/3/2026 tại 5 đơn vị: 2450 tài khoản, 2361 sử dụng thường xuyên, 248 kế hoạch cấp phòng, 1039 nhiệm vụ; đã công bố tích hợp quản lý văn bản, chữ ký số và nền tảng điều hành. Tiếp thu cây mục tiêu, sáu rõ, kế thừa dữ liệu nguồn; không khẳng định số liệu này chứng minh hiệu quả đánh giá hay chất lượng kết quả. Kiến trúc 3 lớp dưới đây là đề xuất của nghiên cứu, chưa xác minh sơ đồ kỹ thuật gốc.
Khánh Hòa: thí điểm từ tháng 3/2025, triển khai diện rộng từ 01/04/2025. Báo cáo giữa tháng 4 ghi nhận giờ tự kê khai bất thường và yêu cầu hai khối GDĐT, y tế triển khai theo phần mềm phù hợp. Không kết luận gian lận của cá nhân từ số giờ bất thường. Giờ công chỉ là thông tin tham khảo, không làm điểm hoặc tự gán trách nhiệm.

## 3. Thiết kế ba lớp khái niệm
Lớp dữ liệu: vị trí việc làm, danh mục sản phẩm, nhiệm vụ và nguồn, phiên bản kế hoạch, minh chứng nghiệm thu, lịch sử thay đổi, hồ sơ đánh giá đã duyệt; dùng định danh ổn định, nguồn gốc đến từng trường.
Lớp nghiệp vụ: tiếp nhận nguồn hành chính được phép, đăng ký trực tiếp/Word/Ribbon/AI gợi ý, người duyệt phân loại nhiệm vụ, chốt danh mục và kế hoạch, theo dõi, nghiệm thu, tổng hợp; Policy Engine theo phạm vi/kỳ/version/authority. Tách kết quả nhiệm vụ, nhận xét chung do người có thẩm quyền xác nhận, thi đua và kiểm điểm; AI chỉ hỗ trợ dự thảo, không đánh giá phẩm chất hay đề xuất nhân sự.
Lớp trình bày: CQ00, PH-BC01..12 và DMNV00 dùng cùng dữ liệu; view chi bộ và cơ quan tách phạm vi; tháng/quý/năm, danh sách công việc, biểu mẫu, báo cáo, phản hồi/chỉnh sửa và hậu kiểm. Không tạo bảng xếp hạng cán bộ hoặc điểm tổng hợp tự động.

## 4. Định lượng sản phẩm chuẩn (đề xuất thử nghiệm)
Catalog có product_id, role_scope, đơn vị tính, hệ số quy đổi, tiêu chuẩn nghiệm thu, nguồn, ngày hiệu lực, người duyệt, version. Phân biệt khối lượng kế hoạch gốc/phát sinh/chuyển tiếp; sản phẩm đếm theo số lượng được giao đã duyệt, nghiệm thu từng phần có mã riêng và minh chứng. Hệ số do cấp có thẩm quyền xác định theo từng nhóm sản phẩm; không mặc định hệ số giữa nghề/đơn vị so sánh được. Sản phẩm đặc thù hành chính, giáo dục và quân y cần danh mục riêng được thẩm định; không dùng thông tin bệnh nhân hoặc dữ liệu hoạt động quân sự thật.
Công thức demo: tổng khối lượng quy đổi = tổng (số lượng × hệ số); tỷ lệ thực hiện = khối lượng nghiệm thu đến ngày chốt / khối lượng đã giao × 100%; tỷ lệ nhiệm vụ đến hạn tính riêng theo hạn hiện hành; tỷ lệ đúng hạn trên số lượng đã nghiệm thu tính riêng theo hạn gốc/hạn hiện hành. Mẫu số 0 trả về null. Phát sinh không âm thầm thay mẫu số gốc. Hủy nhiệm vụ hiển thị riêng; ở bản tích hợp phải giữ ảnh chụp kế hoạch gốc và lịch sử điều chỉnh, không coi hủy là chưa thực hiện hay xóa dấu vết. Định lượng không phải bảng điểm xếp loại.
Chống sai số: không sử dụng giờ tự khai trong tính toán; mã nhiệm vụ và mã nghiệm thu duy nhất; không nhân đôi cùng sản phẩm; trạng thái pending/rejected không tính; chứng từ và xác nhận của người có thẩm quyền là điều kiện ghi nhận, không tự chứng thực; ngoại lệ và sai khác chuyển hàng đợi rà soát.

## 5. Policy Engine cấu hình theo phiên bản
Bản thiết kế: policy_id, legal_ref, effective_from/to, subject_scope, reporting_period, approval_ref, status, criteria_set, weighting, exceptions, rule_version. Khi chưa có tài liệu chính thức, trạng thái pending_authority; chỉ cho phép mô phỏng. Gắn bản cấu hình vào hồ sơ kỳ, không đổi hồi tố; kiểm tra phạm vi/hiệu lực, nhật ký, phản hồi và đính chính có thẩm quyền. Khung 2026 và 2027 là biểu mẫu/hồ sơ cấu hình; quyết định mức xếp loại và mọi hệ quả nhân sự do cơ quan có thẩm quyền thực hiện. Điều kiện thi đua chỉ là checklist nguồn có thể kiểm tra. Chưa triển khai engine pháp lý chấm điểm.

## 6. Prototype và kiểm thử
product-metrics.mjs chỉ tổng hợp sản phẩm hành chính giả lập ở phạm vi tập thể. Hệ số biểu diễn milli-unit; từ chối không đúng phạm vi demo, cấu hình chưa xác nhận thử nghiệm, trùng ID, phiên bản sai và vượt số lượng. Chưa chứng thực nội dung tài liệu hoặc quyền người duyệt; synthetic flag chỉ là guard demo. Không có kết quả xếp loại. Vẫn cần adapter V1.4, kiểm thử SQLite, khóa kỳ, snapshot, browser và tích hợp ứng dụng.
24/24 kiểm thử chạy trực tiếp trên hàm JS trong phiên nghiên cứu; chưa chạy Node, server hoặc toàn bộ regression.
1. PASS weighted products and fractional coefficient
2. PASS additional tasks separate denominator
3. PASS pending acceptance excluded
4. PASS rejected acceptance excluded
5. PASS future acceptance excluded as of cutoff
6. PASS draft excluded
7. PASS canceled excluded and visible
8. PASS other period excluded
9. PASS future deadline excluded from due denominator
10. PASS approved changed deadline shows both measures
11. PASS unreviewed deadline rejected
12. PASS duplicate task ID rejected
13. PASS duplicate acceptance ID rejected across tasks
14. PASS verified quantities above plan rejected
15. PASS verified acceptance requires review evidence
16. PASS unknown product rejected
17. PASS catalog mismatch rejected
18. PASS unreviewed catalog rejected
19. PASS duplicate catalog ID rejected
20. PASS invalid date rejected
21. PASS empty denominator is null
22. PASS real or individual scopes rejected
23. PASS self reported hours ignored
24. PASS no official rating or source mutation
Chạy lại: node "Tiến độ/research/v1.5/tests-product-metrics.mjs"

## 7. Nguồn công khai đối chiếu
- QĐ 227, hiệu lực và chuyển tiếp: https://xaydungchinhsach.chinhphu.vn/danh-gia-tap-the-ca-nhan-bao-dam-yeu-cau-sau-ro-va-mot-xuyen-suot-119261022115310974.htm
- Tiêu chí QĐ 227: https://xaydungchinhsach.chinhphu.vn/tieu-chi-dieu-kien-tap-the-ca-nhan-duoc-xep-loai-hoan-thanh-nhiem-vu-119261022165608519.htm
- CV 2772: https://www.sav.gov.vn/vi/page/tongkiemtoan/bai-viet/ban-to-chuc-trung-uong-huong-dan-kiem-diem-danh-gia-xep-loai-nam-2026
- HD 02: https://www.qdnd.vn/chinh-tri/tin-tuc/huong-dan-danh-gia-dinh-ky-hang-quy-doi-voi-can-bo-lanh-dao-quan-ly-cac-cap-trong-he-thong-chinh-tri-1041251
- NĐ 335: https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-dinh-so-335-2025-nd-cp-ve-danh-gia-xep-loai-co-quan-hanh-chinh-nha-nuoc-va-cong-chuc-119251226103533251.htm
- TT 155: https://vanban.chinhphu.vn/?docid=219908&orggroupid=4&pageid=27160
- Luật 117: https://vanban.chinhphu.vn/?classid=1&docid=216500&orggroupid=1&pageid=27160
- TT 115: https://www.qdnd.vn/quoc-phong-an-ninh/tin-tuc/quy-dinh-moi-ve-bao-ve-bi-mat-nha-nuoc-trong-bo-quoc-phong-1053655
- TB 238: https://xaydungchinhsach.chinhphu.vn/ket-luan-cua-dong-chi-tong-bi-thu-chu-tich-nuoc-tai-hoi-nghi-truc-tuyen-toan-quoc-ve-hoan-thien-he-thong-vi-tri-viec-lam-trong-he-thong-chinh-tri-gan-voi-xay-dung-doi-ngu-can-bo-va-quan-ly-bien-che-119261208115508042.htm
- HanoiWork: https://thanglong.chinhphu.vn/ha-noi-doi-moi-danh-gia-can-bo-lay-hieu-qua-cong-viec-va-du-lieu-so-lam-thuoc-do-103260703174743686.htm
- Khánh Hòa: https://baokhanhhoa.vn/chinh-tri/202504/co-quan-don-vi-co-so-gio-lam-viec-trung-binh-hang-ngay-cao-bat-thuong-phai-giai-trinh-1442bb1/
- Khánh Hòa thời gian triển khai: https://vov.vn/chinh-tri/khanh-hoa-thi-diem-ap-dung-kpi-rat-it-can-bo-lam-du-8-giongay-post1188354.vov
