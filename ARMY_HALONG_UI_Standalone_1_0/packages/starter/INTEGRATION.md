# ARMY HALONG Standalone UI 1.0 — Hướng dẫn tích hợp

## Mục tiêu
Đây là các phôi mã nguồn giao diện cho từng phần mềm, không phải một ứng dụng trung tâm cần chạy cùng. Mỗi gói gồm `ui/` và ví dụ host. Một dự án có thể sử dụng một bản `ui/` riêng, thay đổi hoặc khóa menu/bố cục theo nhu cầu mà không phụ thuộc các dự án khác. Không có server, dịch vụ cloud, CDN, AI hoặc cơ sở dữ liệu dùng chung bắt buộc.

## Cách dùng nhanh
1. Giải nén gói theo phân hệ. Mở `demo.html` để xem dữ liệu giả lập, hoặc `index.html` để xem khung trống. Giữ cấu trúc thư mục tương đối; không mở riêng một tệp HTML rồi bỏ thư mục `ui/`.
2. Chép `ui/` vào mã nguồn dự án. Giữ nguyên `assets/`, `themes.css`, `themes.js`, `profile.js`, `ui.css`, `ui.js`. `profile.json` là bản cấu hình đọc được để trao đổi; runtime đọc `profile.js`.
3. Sửa `ui/profile.js` để đặt ID duy nhất cho phần mềm (chữ thường, chữ số, gạch ngang/gạch dưới), tên, các mục menu, pattern và defaultTheme. Xem `create_ui.py` nếu muốn sinh gói mới tự động.
4. Đưa vào HTML hoặc webview của dự án theo thứ tự bên dưới, rồi kết nối adapter của chính phần mềm. Không chép `demo-adapter.js` vào bản nghiệp vụ.

```html
<link rel="stylesheet" href="ui/themes.css">
<link rel="stylesheet" href="ui/ui.css">
<div id="app"></div>
<script src="ui/themes.js"></script>
<script src="ui/profile.js"></script>
<script src="ui/ui.js"></script>
<script src="host-entry.js"></script>
```

Trong `host-entry.js` của phần mềm, thay ví dụ trống bằng adapter của ứng dụng chủ. Mã dưới đây minh họa hợp đồng; `appService` do lập trình viên triển khai, không có sẵn trong SDK:

```js
const appUI = ArmyHalongUI.mount(document.getElementById('app'), {
  profile: AH_PROFILE,
  adapter: {
    async getSnapshot({moduleId}) {
      // Service must enforce authorization and return only the allowed read model.
      return await appService.getAuthorizedUiSnapshot(moduleId);
    },
    async onAction({type, moduleId, itemId}) {
      if (type === 'open') {
        await appService.openAuthorizedDetail(moduleId, itemId);
      }
    }
  },
  media: {
    photos: [{file:'photo.jpg', title:'Vịnh Hạ Long'}],
    banners: [] // chỉ khai báo tệp hoặc nội dung đã được phê duyệt
  }
});
await appUI.ready;
// Khi service đã cập nhật dữ liệu: await appUI.refresh();
// Khi đóng/tháo giao diện: appUI.destroy();
```

## Hợp đồng dữ liệu v1
`getSnapshot({moduleId})` trả một object Promise hoặc đồng bộ:

```json
{
  "source": "Nguồn đã được ứng dụng chủ xác định",
  "period": "Kỳ báo cáo",
  "updated": "YYYY-MM-DD hoặc thời điểm do host cung cấp",
  "items": [
    {"id":"MAU-001", "title":"Mục minh họa", "section":"Danh mục A", "status":"active", "progress":65, "updated":"YYYY-MM-DD", "due":"YYYY-MM-DD", "description":"Nội dung đã được phép hiển thị", "fields":[{"label":"Tên trường", "value":"Giá trị"}]}
  ]
}
```

- `id` là mã không rỗng, duy nhất trong snapshot. `section` trùng chính xác tên mục trong `profile.sections` để lọc đúng. `status`: `new`, `active`, `review`, `done`, `overdue`. `progress`: số từ 0–100; UI chuẩn hóa phạm vi và hiển thị tiến độ. `due` dùng ngày ISO `YYYY-MM-DD` để lịch lọc theo ngày.
- Bộ chỉ số/biểu đồ được tính từ **phạm vi snapshot**, không được hiểu là số liệu toàn cơ quan. Nếu host chỉ gửi một trang dữ liệu, số liệu biểu đồ chỉ mô tả trang đó; muốn tổng hợp toàn kỳ cần bổ sung adapter tổng hợp riêng.
- `fields` và `description` hiển thị văn bản thuần; không chèn HTML từ dữ liệu. UI không yêu cầu thông tin định danh bắt buộc.
- `onAction` tùy chọn: giao sự kiện mở chi tiết cho phần mềm chủ; không được coi sự kiện là phê duyệt. Service tự quản lý biểu mẫu, cập nhật, lưu, xuất file, phiên bản và phân quyền. UI không tự ghi dữ liệu nghiệp vụ.

## Giao diện độc lập
`profile.pattern` có 8 giá trị triển khai: `registry` (danh sách - chi tiết), `ledger` (sổ bảng), `board` (bảng trạng thái), `calendar` (lịch), `document` (thư viện - xem trước - thuộc tính), `dashboard` (chỉ số và biểu đồ), `portal` (khối phân hệ), `editorial` (bản tin/nội dung). Mỗi gói có Tổng quan, workspace riêng, mục menu nội bộ, báo cáo và cài đặt giao diện; không có lựa chọn chuyển sang phần mềm khác. Menu chỉ lọc/tổ chức view model; không phải luồng phân quyền hay nghiệp vụ đã hoàn thiện.

Theme tokens giữ 104 bảng màu gốc V13, chọn trực tiếp; `profile.defaultTheme` xác định mặc định. CSS được giới hạn dưới `.ah-ui`. Logo, trống đồng, nền satin và motif cánh buồm là tài nguyên trang trí UI, không phải chữ ký. Dải tuyên truyền giữ hai bộ đếm độc lập, nhập số phút/giờ trong Cài đặt. `media.photos` và `media.banners` do host cung cấp; tệp đặt trong `ui/assets/`, chỉ dùng tên tệp cục bộ đơn giản. `banners:[]` hiển thị trạng thái chưa có nội dung được duyệt; demo sử dụng các mẫu hình và chữ từ tài nguyên thử nghiệm, không phải lịch ngày lễ tự động.

Cấu hình UI được lưu bằng localStorage (nếu trình duyệt cho phép), namespace `army-halong-ui:1:<profile.id>`; chỉ lưu theme, focus, chu kỳ và trạng thái tạm dừng, không chứa snapshot. Có thể tắt lưu bằng `storage:false`. Giảm chuyển động theo hệ điều hành mặc định dừng tự chuyển. Focus Mode ẩn trang trí/dải truyền thông. Khi `destroy()` được gọi, interval và event listener được dọn. Nếu muốn nhiều instance cùng một tài liệu, phải đặt các ID profile khác nhau.

## An toàn và chất lượng triển khai
- Chỉ coi bộ này là UI starter. Chưa triển khai CRUD thật, chữ ký số, mẫu văn bản pháp lý, ký duyệt, lưu dữ liệu hoặc xác thực/phân quyền. `document` là trình xem trước văn bản thuần, không phải editor Word. Kanban chỉ xem trạng thái, không kéo thả. Lịch chỉ hiển thị dữ liệu đã có, không tạo sự kiện.
- Bộ lọc và sắp xếp làm việc trên snapshot; với dữ liệu hàng nghìn hồ sơ cần bổ sung API phân trang/virtualization và các phép tổng hợp theo phạm vi được cấp quyền. Không đưa dữ liệu mật vào thử nghiệm hay dịch vụ ngoài; quyền và bảo mật phải do host thực thi.
- Theme/branding không thay đổi dữ liệu, không được sử dụng làm cơ chế phân quyền. Khi in hoặc xuất văn bản nghiệp vụ, host phải dùng renderer riêng cho văn bản sạch; CSS print cơ bản của UI ẩn logo trang trí, dải truyền thông, menu và họa tiết nhưng không thay cho engine xuất chuẩn.
- Đích hiện tại là HTML/CSS/JS offline hoặc ứng dụng nhúng WebView có hỗ trợ JavaScript hiện đại. Windows/macOS/Android native, Electron, Tauri, Qt, Compose, SwiftUI, React/Vue chưa có adapter chuyên biệt và chưa được build/kiểm thử. Không tuyên bố tương thích native khi chưa thử. Các gói không phụ thuộc framework cụ thể.
- Kiểm thử Chromium trong môi trường này bằng bản nhúng script/CSS/tài nguyên; đường dẫn file:// và điều hướng HTTP trực tiếp bị chặn. Chưa kiểm tra persistence native, WCAG toàn diện, quyền hay cơ sở dữ liệu thật. Kiểm thử DOM trên 104 theme không đồng nghĩa kiểm toán trực quan mọi chủ đề.

## Sinh gói mới (Python 3, không cần thư viện ngoài)
Từ thư mục bộ tổng hợp, chạy:

```bash
python create_ui.py --id my-app --title "Phần mềm mới" --pattern registry --theme armysteel --sections "Danh sách" "Biểu mẫu" "Tổng hợp" --out ./MyAppUI
```

Tạo thư mục riêng hoàn chỉnh từ starter; không ghi đè thư mục đã tồn tại. `python create_ui.py --list-themes` liệt kê mã chủ đề. Sau đó chỉnh service host. Không yêu cầu Python khi chạy UI đã tạo.

## Phạm vi kế thừa
Tái sử dụng tài nguyên và 104 bảng màu V13. `v13-layout-catalog-reference.json` lưu 140 ID mẫu gốc để đối chiếu; 140 renderer gốc **chưa** được chuyển nguyên vẹn thành 140 phôi độc lập. Bộ này bàn giao 13 gói, 8 renderer mới theo nhóm bố cục. Không thay thế/làm mất bộ V13 gốc.
