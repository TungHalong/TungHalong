# Kho dữ liệu y dược – ARMY MEDICAL AI

Ngày lập: 2026-12-05. 17 kho gốc + 4 kho thành phần Go.Data, khóa commit và Git tree. Kho công khai: chỉ mã nguồn công khai, không lưu bệnh án, dữ liệu cá nhân, tài khoản hoặc bí mật.

## Phân biệt lưu trữ và tải về
- `upstream/`: 17 Git submodule (gitlink), không chứa bản sao vật lý trong Git chính; sau khi khởi tạo submodule, máy người dùng tải đúng commit.
- `companion/`: 4 Git submodule bổ sung của WHO Go.Data.
- `snapshots/amida-tech__rxnorm-js/`: bản sao đầy đủ sáu tệp của commit 967682eef73c531ea14e43bb01af99015a1989eb; cây Git gốc khớp 306436c8fbd58f0b1ca0c3d8a14c0650c8c2dfbe. Giữ LICENSE và README gốc. Không phải cơ sở dữ liệu thuốc.
- `source-lock.json`: 21 kho với URL, commit, tree, giấy phép, chức năng nghiên cứu.
- `verify_sources.py`: chỉ kiểm tra checkout, không chạy mã upstream, không tải mạng.

## Tải về
Từ một máy có Internet và Git (ví dụ MacBook):

```sh
git clone https://github.com/TungHalong/TungHalong.git
a=./TungHalong
cd "$a"
git submodule update --init --jobs 2
python3 KHO_DU_LIEU_Y_DUOC/verify_sources.py
```

Với kho đã clone: kiểm tra không có sửa đổi chưa commit, rồi `git pull --ff-only` và chạy hai lệnh cuối. Lưu ý Git submodule lồng nhau và Git LFS có thể cần tải riêng sau khi kiểm tra URL, quyền truy cập và giấy phép. Không chạy script cài đặt upstream chưa rà soát. Không thay thế bản khóa bằng nhánh mới nhất một cách tự động.

## Khai thác
Hồ sơ và API: OpenEMR/OpenMRS/Bahmni; dược phẩm: RxNorm/OpenHMIS; kho: OpenBoxes/mSupply; thống kê: DHIS2; dịch tễ: SORMAS/Go.Data; ngoại tuyến: CHT/OpenSRP; chuẩn liên thông và tiêm chủng: FHIR/WHO SMART. Red Cross first-aid chỉ là tài liệu quản trị GitHub. Dùng tài liệu Bộ Y tế/WHO/IFRC đã thẩm định cho nội dung sơ cứu và phác đồ; không lấy dữ liệu RxNorm làm căn cứ kê đơn ở Việt Nam. Các cảnh báo tương tác/liều dùng phải do cán bộ có thẩm quyền thẩm định. Không tự động kê đơn hoặc đưa hồ sơ y tế lên dịch vụ ngoài.

## Giấy phép
Kiểm tra điều kiện theo từng tệp, dữ liệu và phụ thuộc trước khi tích hợp. GPL/AGPL/MPL/EPL có nghĩa vụ riêng; mSupply có điều kiện sử dụng/phân phối bổ sung, WHO SMART phân biệt phần hướng dẫn và phần software, HL7 FHIR có nhiều giấy phép. Không coi public GitHub đồng nghĩa với quyền tích hợp vô điều kiện. Ưu tiên kiến trúc mô-đun và API, giữ nguồn gốc/NOTICE; kiến trúc không tự động loại bỏ nghĩa vụ giấy phép.

## Trạng thái nghiệm thu
Đã xác minh commit và tree trên GitHub ở đợt nghiên cứu trước; chưa checkout 21 kho trong môi trường này, chưa build, chưa thử trên M1, chưa kiểm thử lâm sàng. Các gitlink là cơ chế thu thập có thể tái lập; không phải bản sao lưu độc lập nếu upstream biến mất. Snapshot RxNorm JS đã đối chiếu cây Git. Không chứa dữ liệu y khoa thật.
