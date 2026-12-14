# Atlas 1000 V7 · Sổ nguồn số đo

Phần mở rộng cho danh mục ngoại tuyến về robot dân sự và thiết bị nghiên cứu. V7 giữ nguyên mã hồ sơ của V6. Sổ nguồn lưu giá trị gốc, đơn vị, thứ tự trục, cấu hình, link tài liệu, ngày xem và lý do chờ đối chiếu. Trạng thái `recorded` cho phép nhập số đo. Trạng thái `review` chỉ hiển thị số tham khảo và lý do chờ. Mọi khung hình hộp đều tách biệt với mô hình riêng.

Kho công khai lưu mã và hướng dẫn. Dữ liệu biên tập, phần mềm đầu vào, mô hình, video và các tệp phát hành được phân phối riêng theo quyền sử dụng từng tư liệu. Mã không tải trang web hoặc tự động duyệt dữ liệu.

## Thử bằng dữ liệu giả lập

Chạy từ thư mục gốc của kho với Python 3.10 trở lên, NumPy và SciPy. Dùng phiên bản offline-v6 đi kèm để tái sử dụng hàm tạo hình và khung.

```sh
python3 UNMANNED_ATLAS/offline-v7/test_input.py
```

15 ca kiểm tra gồm đổi đơn vị, trùng mã và cấu hình, số đo không hợp lệ, nhận sai tên, trùng trục, nguồn thiếu tin cậy, hồ sơ chưa đối chiếu và bảo vệ số đo cũ.

## Dựng lại bản nghiên cứu

Dùng một thư mục làm việc riêng. Giải nén gói V6 nguyên vẹn tại `dist/Atlas_1000_V6`. Sao chép `Du_lieu/Cap_nhat_V7.json` từ gói V7 tới `batch7.json` ở gốc kho. Đầu ra là `dist/Atlas_1000_V7` và `dist/Atlas_1000_V7.html`. Chỉ dùng thư mục đầu ra mới, tránh lẫn tệp cũ. Bản dựng chỉ dùng với đầu vào tin cậy đã được biên tập, gồm mẫu HTML và các tệp của V6. Kiểm tra SHA256.txt trước khi dựng.

```sh
set -e
src=UNMANNED_ATLAS/offline-v7
out=dist/Atlas_1000_V7
python3 "$src/build.py" batch7.json
python3 "$src/html7.py"
python3 "$src/guide7.py"
python3 "$src/prepare7.py"
python3 "$src/test_input.py" > "$out/Kiem_thu/Nhap_lieu_V7.txt" 2>&1
```

Dữ liệu của lô phát hành ngày 14/12/2026 có 205 hồ sơ được đối chiếu. 271 cấu hình của 162 hồ sơ được nhập. 59 cấu hình thuộc 43 hồ sơ chờ xác minh. Tránh dùng lượt xem hoặc số tệp làm số thiết bị. Trong SQLite, đọc cột status của measurements7 trước khi tổng hợp. Bảng dimensions chỉ lưu cấu hình được chấp nhận. Xem thêm notes7 cho ghi chú phiên bản và đề xuất.

## Kiểm tra và đóng gói

Dùng Node.js 24 có `@napi-rs/canvas`, Blender 4.3, FFmpeg và ffprobe, Python có Pillow và PyMuPDF. Nên chạy tuần tự để giới hạn bộ nhớ. Các phép kiểm tra giao diện dùng DOM giả lập và canvas. Chưa kiểm tra cách hiển thị trên trình duyệt thật hoặc đối chứng với vật thể. Báo cáo mô-đun V6 được kế thừa. Có thể chạy lại ba bộ kiểm thử mô-đun theo [hướng dẫn V6](../offline-v6/README.md).

```sh
set -e
src=UNMANNED_ATLAS/offline-v7
out=dist/Atlas_1000_V7
t="$out/Kiem_thu"
for script in test_blender.py test_frames.py
do
  blender -b --factory-startup -t 3 --python-exit-code 1 --python "$t/$script" -- "$PWD/$out"
done
python3 "$t/verify_media.py" > "$t/Video.json"
for pair in test.cjs:HTML test_ui6.cjs:UI test_ui7.cjs:Research
do
  js=${pair%:*}
  suite=${pair#*:}
  node "$t/$js" > "$t/${suite}_goi.json"
  node "$t/$js" "$out.html" > "$t/${suite}_gon.json"
done
python3 "$t/verify.py" "$out.html" > "$t/Ket_qua.json"
python3 "$src/package7.py"
```

Chỉ đóng gói sau khi mọi lệnh thành công. Gói ZIP ghi mã SHA-256 của từng tệp và đọc lại nội dung lưu trữ sau khi đóng gói. Các kiểm tra tích hợp trong `checks7.py`, `test7.js` và `prepare7.py` dùng số đếm của lô V7 cố định. Khi phát hành lô khác, cần đối chiếu lại chỉ tiêu, dòng hướng dẫn, phiên bản và mã nguồn được cấp phép.
