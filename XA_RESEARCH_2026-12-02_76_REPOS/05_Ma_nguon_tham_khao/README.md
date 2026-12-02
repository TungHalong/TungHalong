# Ảnh chụp mã nguồn tham khảo

Đã lưu 9 kho có tệp LICENSE ở gốc và có điều khoản cho phép sao chép. Mỗi tệp `.tar.gz` chứa toàn bộ cây tệp của commit ghi trong `source_manifest.csv`, gồm cả LICENSE và NOTICE nếu có; lịch sử Git không nằm trong ảnh chụp. Tệp lưu trữ không được sửa mã nguồn.

67 kho còn lại chưa được sao chép vì chưa tìm thấy giấy phép áp dụng cho toàn kho ở các tên tệp thông dụng hoặc README. Xem `status_76_repositories.csv` để biết từng kho. Việc một kho công khai trên GitHub không tự động cấp quyền sao chép hoặc phân phối lại mã nguồn.

Trước khi tích hợp hoặc triển khai, kiểm tra điều khoản giấy phép của từng kho, các thành phần bên thứ ba và các nghĩa vụ ghi công, công bố mã nguồn hoặc NOTICE. Dữ liệu này chỉ phục vụ nghiên cứu; chưa kiểm thử phần mềm.

Kho `puleeno/diagioihanhchinh` được chia thành các phần `.partNNN` để lưu trên GitHub. Ghép theo thứ tự tên tệp: `cat <tên-archive>.part* > <tên-archive>`; đối chiếu SHA-256 trong `archive_parts.json` và `source_manifest.csv` trước khi giải nén.
