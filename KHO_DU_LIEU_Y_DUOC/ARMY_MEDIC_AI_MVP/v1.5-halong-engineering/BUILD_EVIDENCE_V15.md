# Báo cáo bằng chứng kiểm thử V1.5 — 21/12/2026
**Trạng thái: Engineering DEMO / đạt hồi quy kỹ thuật trong môi trường hiện có; chưa nghiệm thu thực tế hoặc lâm sàng.**
Môi trường Linux x86_64, Python 3.12.16, SQLite 3.55.0, cryptography 50.0.0. DB tạm thời, dữ liệu mô phỏng. Không sử dụng hồ sơ/ảnh bệnh nhân.
| Chương trình | Số phép thử | Kết quả |
|---|---:|---|
| test_app | 29 | 29 đạt |
| test_advanced | 32 | 32 đạt |
| test_http_v12 | 10 | 10 đạt |
| test_mac_packaging | 2 | 2 đạt (cấu trúc, từ chối Linux) |
| test_v13 | 23 | 23 đạt |
| test_v14 | 23 | 23 đạt, gồm 2 snapshot giả lập mỗi snapshot 55.158 dòng, nhận đủ, 55.157 không đổi + 1 thay đổi |
| test_v15 | 30 | 30 đạt: role, auth, nguồn, cấu phần/đơn vị, hold, phiên bản và backup |
| test_http_v15 | 16 | 16 đạt: không token mặc định, sai quyền, origin, actor, bootstrap, logout |
| test_model_gate_v15 | 9 | 9 đạt: manifest, leakage, nhãn, metadata |
| **Tổng Python** | **174** | **174 đạt** |
| quality_js_v14.cjs | 4 nhóm | 4 nhóm đạt |
| node --check | 2 file | Đạt |
| bash -n, compileall | script/5 Python module | Đạt |

Bằng chứng thô: tests/results_v15_final_*.txt. Lệnh:
```bash
for t in test_app test_advanced test_http_v12 test_mac_packaging test_v13 test_v14 test_v15 test_http_v15 test_model_gate_v15; do
 python3 -m unittest discover -s tests -p "$t.py" -v
done
node --check app.js
node --check quality_v14.js
node tests/quality_js_v14.cjs
python3 tests/stress_quality_v15.py
```

### Kiểm thử stress Camera
8 mảng 64x64 khác bộ sinh huấn luyện: phẳng, đen, trắng, sọc dọc/ngang, caro, gradient, nửa tối/nửa sáng. 5 có nhãn kỹ thuật, 3 abstain; sọc dọc textured, sọc ngang abstain → bất nhất hướng. Không gán nhãn lâm sàng, không coi 5 nhãn là 5/8 đúng; kết quả thô tại tests/stress_quality_v15_results.json. Mô hình bệnh vẫn bị khóa; kết quả 400/400 tổng hợp V1.4 chỉ từ cùng generator khác seed, không suy rộng.

### Chưa thực hiện/đạt
- Browser automation: wrapper Chromium tại /usr/bin/chromium nhưng binary /usr/lib/chromium/chromium vắng; không có bằng chứng render/điều khiển UI thực tế mới. Kiểm HTTP, JS syntax và logic kỹ thuật không tương đương E2E trình duyệt.
- Mac M1 vật lý: chỉ kiểm cấu trúc unsigned .app, kiến trúc khai báo, quyền executable, shell syntax, từ chối Linux. Chưa cài trên macOS, chưa ký/notarize/đóng gói Python.
- DAV: chưa có bộ xuất thật đủ 55.158 dòng, không xác nhận vòng đời. Scale test dùng dữ liệu giả lập, không tính độ phủ thuốc.
- Bảo mật: 4 role cấp module/action và backup AES-GCM, chưa có đánh giá độc lập, cơ sở dữ liệu sống chưa mã hóa. Mô hình threat tối thiểu local OS user.
- Lâm sàng: 33 thẻ tham khảo, chưa thẩm định chuyên khoa/tại Việt Nam; không có mô hình chẩn đoán lâm sàng, không chuyển tuyến/cấp thuốc thật.

### Điều kiện chuyển từ DEMO
Tệp nguồn DAV được cấp quyền, xác minh tính đầy đủ và thẩm định; dữ liệu bệnh học phê duyệt; Mac M1 chạy qua E2E, camera/quyền OS/kết nối ngoại tuyến; kiểm toán bảo mật, bảo vệ live DB, quản trị dữ liệu; nghiên cứu ngoại kiểm độc lập, hội đồng lâm sàng duyệt và quản lý rủi ro. Không tự bật tính năng chẩn đoán.
