# Studio truyền thông — Heritage Editorial

Mẫu UI độc lập, mã `studio`. Kiểu khung triển khai: `editorial`. Chủ đề mặc định: `tech-titanium`.

- Mở `demo.html` để xem dữ liệu giả lập và thao tác mẫu. Không dùng demo-adapter.js trong phần mềm thật.
- Mở `index.html` để xem khung trống; `host-entry.js` là điểm kết nối service của ứng dụng, không có dữ liệu giả lập.
- Chép nguyên thư mục `ui/` vào mã nguồn phần mềm, tải CSS/JS theo thứ tự trong index.html, rồi gọi `ArmyHalongUI.mount(root, {profile: AH_PROFILE, adapter, media})`.
- Sửa `ui/profile.js` (profile.json là bản tham chiếu đọc được) để thay tên, ID, menu và bố cục. Không có bộ chuyển sang các phần mềm khác.
- 104 theme từ V13; 8 renderer được hỗ trợ: registry, ledger, board, calendar, document, dashboard, portal, editorial. Các tên bố cục V13 là tham chiếu mỹ thuật, không phải renderer gốc được chuyển nguyên vẹn.
- Gọi `appUI.destroy()` khi tháo màn hình; gọi `appUI.refresh()` sau khi service cập nhật.
- Dữ liệu và kiểm tra quyền nằm tại service của ứng dụng. UI không tự ghi dữ liệu, không có xuất văn bản pháp lý, không tự chẩn đoán/kê đơn.

Xem `INTEGRATION.md` trong gói tổng hợp để biết hợp đồng dữ liệu.
