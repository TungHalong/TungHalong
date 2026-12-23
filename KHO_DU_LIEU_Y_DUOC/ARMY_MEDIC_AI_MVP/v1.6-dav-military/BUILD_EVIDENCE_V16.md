# Kiểm thử V1.6 — 21/12/2026
Môi trường Linux x86_64, Python 3.12.16. Dữ liệu thuốc PH21 từ tài liệu DAV công khai, các ca kiểm thử nghiệp vụ/tài khoản/DB và hồ sơ sức khỏe là giả lập. Không có dữ liệu người bệnh thật. 
| Suite | Kết quả |
|---|---:|
| test_app | 29/29 |
| test_advanced | 32/32 |
| test_http_v12 | 10/10 |
| test_mac_packaging | 2/2 |
| test_v13 | 23/23 |
| test_v14 | 23/23 |
| test_v15 | 30/30 |
| test_http_v15 (5 phép thử PH21 mới) | 21/21 |
| test_model_gate_v15 | 9/9 |
| test_military_v16 | 27/27 |
| **Tổng Python** | **206/206** |
| quality_js_v14.cjs | 4 nhóm đạt |
| node --check | 2 file đạt |
| compileall, bash -n | Đạt |

27 ca kho dược: thống kê nguồn, phân nhóm cơ sở, tìm có/không dấu, thành phần phối hợp, số cũ/mới, không gộp sai cơ sở, liên kết/lọc/trang, từ chối kiểu số đăng ký numeric, thiếu nguồn/sai domain, không tự xác nhận còn lưu hành, idempotence, từ chối thay đổi nguồn và trùng ID, phát hiện hash dữ liệu sai, không sửa tủ thuốc, quyền tra cứu và SQLite độc lập. 5 ca HTTP: không token, 4 role, lọc, input sai, cấm API ghi. 
Bằng chứng tại tests/results_v16_final_*.txt. Không phải kiểm tra độ chính xác lâm sàng hay xác minh vòng đời thuốc. Vẫn chưa chạy trình duyệt thực (Chromium binary không có), chưa chạy Mac M1 vật lý, chưa ký/notarize app. Không có phê duyệt lâm sàng.
