# Nguồn tham khảo và phạm vi tái sử dụng
Ngày rà soát 06/12/2026. Đây là bản triển khai mới, không sao chép mã thực thi từ các kho ngoài. Các liên kết khóa tại commit đã đọc.
| Nguồn | Thành phần áp dụng | Phạm vi |
|---|---|---|
| [SaigonOS-KPI](https://github.com/tynnpdhsp/SaigonOS-KPI/tree/a70d43346af5c955eeab9a83d9e89d7feb3e6d1b) (Apache-2.0) | Phê duyệt danh mục, giao việc, nghiệm thu, lịch sử, khóa kỳ; tham chiếu docs/assignments.md, docs/monthly-forms.md, database/0004_periods_assignments.sql, database/0006_scoring.sql, tests/scoring.test.ts | Chuyển mô hình nghiệp vụ sang JS/SQLite; không dùng công thức trừ điểm công chức |
| [Operately](https://github.com/operately/operately/tree/54704dc6b177a1445f1526a9a7d08018b7947f67) | Check-in định kỳ, mốc kết quả, xác nhận chủ động, lịch sử | Tham khảo Form.tsx/useForm.tsx; không sao chép mã vì cần xác định phạm vi giấy phép |
| [Oslo OKR Tracker](https://github.com/oslokommune/okr-tracker/tree/6b047af7c8342840ceb7ee907f1dce46ddc4e295) (MIT) | Mục tiêu định lượng, theo dõi tiến độ | Chỉ mô hình nghiệp vụ; không phụ thuộc Firebase |
| [OKR-KPI Na Mèo](https://github.com/damcanhbien-sys/okr-pki-nameo/tree/549fb8f3fab4b61c152007abcde69f42dd2f4703) | Đăng ký cấp xã, đối chiếu tiến độ | Chưa rõ giấy phép; không lấy dữ liệu hoặc HTML |
| [KPI Tracker](https://github.com/kienlee1990-jpg/KPI-Tracker/tree/7d74eabc93fae651cf6fc76f1521f266c2ef52f4) | Tham khảo kiến trúc cục bộ SQLite | Chưa rõ giấy phép; tuyệt đối không lấy cơ sở dữ liệu, thông tin đăng nhập hoặc cấu hình gốc |
| [Documents](https://github.com/hungmanh02/documents), [DGCBCC](https://github.com/pvagithub/DGCBCC), [QuanlyKPI](https://github.com/ThaiVinh12/QuanlyKPI), [NukeViet eGovernment](https://github.com/nukeviet/eGovernment) | Khảo sát danh mục quản trị văn bản, đánh giá, cơ cấu cơ quan | Không tích hợp mã do chưa đủ rà soát phù hợp và giấy phép |

Không dùng dữ liệu thật. Các chỉ số là số liệu tiến độ quản trị công việc, không phải công thức xếp loại chính thức và không tự động xác định lỗi, kỷ luật hoặc đánh giá cá nhân.
