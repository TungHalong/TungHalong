# Kho thuốc hãng dược Việt Nam — V1.7 (21/12/2026)

## Nguồn và độ phủ thực tế
Nền dữ liệu công khai, **không phải danh mục thuốc quân y, kho mua sắm, danh mục đủ điều kiện lưu hành hiện tại hay dữ liệu xác nhận tương đương**. Dữ liệu là trường sự kiện ĐKLH từ quyết định DAV. Nguồn gốc cơ sở theo thời điểm văn bản; cơ sở đăng ký có thể khác cơ sở sản xuất. Đợt 217 có cả thuốc/nguyên liệu làm thuốc, không suy đoán phân loại khi văn bản trích không có trường này.

| Văn bản | Phạm vi công bố | Đọc đủ trường | Ngoài nhóm Armephaco | Tách rà soát | Thiếu |
|---|---:|---:|---:|---:|---:|
| [124/QĐ-QLD năm 2025](https://dav.gov.vn/upload_images/files/124_QD_QLD%202025_signed.pdf), đợt 216 cấp | 699 | 680 | 669 | 11 | 19 |
| [285/QĐ-QLD năm 2025](https://dav.gov.vn/upload_images/files/285_QD_QLD%202025_signed.pdf), đợt 217 cấp | 692 | 682 | 672 | 10 | 10 |
| [163/QĐ-QLD năm 2025](https://dav.gov.vn/upload_images/files/163_QD_QLD%202025_signed.pdf), đợt 216 gia hạn | 603 | 603 | 589 | 14 | 0 |
| Tổng cấp/gia hạn | 1.994 | 1.965 | 1.930 | 35 | 29 |
| [92/QĐ-QLD, 24/02/2025](https://dav.gov.vn/upload_images/files/92_QD_QLD%202025_signed.pdf) | 5 thu hồi ĐKLH | 5 | 5 | 0 | 0 |
| [830/QĐ-QLD, 31/12/2025](https://dav.gov.vn/upload_images/files/830_QD_QLD%202025_signed.pdf) | 3 thu hồi ĐKLH | 3 | 3 | 0 | 0 |

Phụ lục I 124: thiếu STT 108–126 (khuyết bảng hàng 108–115, thiếu tiêu đề cơ sở sản xuất ở đoạn 116–126); 285: PL I thiếu STT 60, 274–282. Không phục dựng từ quy luật số ĐK. Nguồn đọc là văn bản/PDF công khai lập chỉ mục, không xác thực chữ ký số hoặc so byte PDF. STT và phụ lục là định vị chính; số dòng là dòng trích xuất của công cụ, không phải số dòng PDF nguyên bản. Dòng 76–77 PL II 163 đối chiếu tiêu đề cơ sở đăng ký thiếu dấu chấm; dòng 588–589 PL I 285 có tên cơ sở sản xuất chuyển giao ở tiêu đề không đánh số, đã kiểm tra. Chưa có kiểm tra độc lập dược sĩ toàn bộ bản ghi.

Giữ nguyên thành phần/hàm lượng nguyên trường, kể cả nhiều hoạt chất, muối, ciprofloxacin/biến thể, dạng giải phóng, chi tiết quy cách; không tự chuẩn hóa thành liều dùng. 35 dòng có bên đăng ký/sản xuất liên quan Armephaco được tách trong `military_related_review.json`, chưa nhập thêm vào PH21 (13 số ĐK có trong V1.6, 22 số chưa có), không cộng trùng vào 43 chứng cứ kế thừa. Không phải toàn bộ 55.158 bản ghi quốc gia.

## Vòng đời và an toàn
- 1.938 quan sát DAV thị trường: 1.341 cấp, 589 gia hạn, 8 thu hồi. Tất cả số DK dạng text; giữ số trước ghi rõ tại nguồn. 140 tên cơ sở sản xuất chuẩn hóa nhẹ (dấu, hoa/thường, dấu nối), không phải 140 pháp nhân đã xác minh.
- Phụ lục I/II ghi kỳ hạn 5/3 năm theo quyết định, PL III 163 ghi đến 31/12/2025. Không tự tính hiệu lực hiện tại từ kỳ hạn; không có snapshot toàn bộ quyết định sau đó.
- Hai quyết định thu hồi là tự nguyện theo đề nghị cơ sở đăng ký. Có điều khoản các thuốc sản xuất trước ngày quyết định có hiệu lực được lưu hành đến hết hạn dùng. **Không suy diễn thu hồi mọi lô hoặc hiện trạng cấp phát**. Truy vấn số ĐK cũ/mới ghi rõ; cảnh báo nếu sự kiện thu hồi có số trùng chính xác với một trong hai số trên dòng, không suy từ tên thương mại/hoạt chất, không tự tác động tủ thuốc. Không có khuyến nghị mua hoặc thay thế.
- Tất cả hiện hành, cung ứng: chưa xác minh. Không đưa dữ liệu này vào kho kê đơn, tồn kho, so sánh trị liệu, AI chẩn đoán, hồ sơ bệnh nhân.

## Nguồn trực tiếp doanh nghiệp (18 quan sát độc lập)
- [Traphaco, danh mục theo dõi sản phẩm](https://traphaco.com.vn/media/investor_relation/files/0Ny4AB/danh_muc_san_pham_traphaco_be-11.pdf): 11 dòng tên/hoạt chất/dạng, không có số ĐK trên dòng. Không kết luận tương đương sinh học từ tên danh mục.
- [DOMESCO](https://domesco.com/pdf/8.%20Glucofine%20XR%20750%20mg%20216%20%28893110104825%29%20101079%20%5B285%20x%20190%20-%5D.05b456f87c553b8fb632f60df73cb6bb.pdf): Glucofine XR 750 mg; số ĐK nằm tên tệp, thành phần/dạng phù hợp.
- [STELLA](https://stellapharm.com/vi/products/erdostella-300/), [Bidiphar viên](https://bidiphar.com/product/aleucin/), [Bidiphar tiêm](https://bidiphar.com/product/aleucin-500mg-5ml-2/), [DHG Klamentin](https://dhgpharma.com.vn/vi/san-pham/khang-sinh/klamentin-500625), [DHG Hapacol](https://dhgpharma.com.vn/vi/san-pham/giam-dau-ha-sot/hapacol-80), [OPC](https://opcpharma.com/san-pham/para-opc-2/): 6 nguồn tra cứu trường sản phẩm; số ĐK ứng viên chỉ dùng đối soát, không tự hợp nhất.
- Ví dụ khác biệt: Hapacol 80 trên hãng (bột, gói 1,5g) so với Hapacol 80 Granule ở QĐ 124 (cốm, gói 1g). Cùng paracetamol 80mg nhưng không được tự ghép. Với Aleucin dạng viên và dạng tiêm, lưu hai dòng riêng.
- Không nhập các trang không phải thuốc như thực phẩm bổ sung. Không sao chép HDSD nguyên văn hoặc liều, chỉ trường danh mục và URL. Chưa thu đủ trang của các hãng.

## Dữ liệu và triển khai
`data/market_v17/dav_*.json`: trường nguồn; `withdrawals.json`: sự kiện riêng; `company_catalog.json`: nguồn hãng độc lập; `coverage.json`: đối soát số thiếu; `military_related_review.json`: chờ rà soát. `market_drugs_v17.py` tạo hai bảng công khai, id chứng cứ bất biến, SHA-256 dòng JSON (không phải hash PDF), tìm không dấu, phân trang, lọc cơ sở sản xuất/tình trạng sự kiện. Company fields không được nhập bảng DAV. Không có API ghi.
Xuất DB độc lập bằng:
```
python3 market_drugs_v17.py --sqlite market_public.sqlite --csv market_dav.csv --company-csv company_catalog.csv
```
Không ghi đè. CSV mở bằng chế độ text cho số ĐK, SQLite/JSON là chuẩn dữ liệu. Các ô bắt đầu ký tự công thức được bảo vệ khi xuất CSV. Nguồn gốc chỉ cần Internet khi mở hồ sơ nguồn mới; tra cứu ngoại tuyến.
