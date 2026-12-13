# V0.5 — Phuong phap so hoa hoc lieu va tieu chuan nghiem thu

## Pham vi
Tham chieu bo cuc cua giao dien hoc lieu mau: khung quan sat, bang ten va nguon, chon goc nhin, chu thich, che do bai giang. Khong luu anh/video nguoi dung vao kho cong khai. Khong trien khai tai tao chi tiet vu khi, co cau ben trong, thao tac van hanh hoac mo phong khai hoa. Mo hinh 3D chi dung hien vat giao duc phi vu khi. Anh 2D nhan dien va lich su co the duoc trinh bay rieng khi co quyen su dung.

## Lua chon phuong phap cho hien vat phi vu khi
A. Tai san goc da cap phep: uu tien tep da co, giu nguon va giay phep.
B. Hien vat bao tang/doi tuong dan dung da duoc quet: su dung ban so hoa duoc phep, ghi ro gioi han du lieu.
C. Tu lieu hinh anh/video: danh gia xem co du bang chung de the hien be mat hay khong; neu thieu, giu dang 2D, khong tu dien hinh hoc an.
D. Hinh minh hoa tong hop/AI: chi gan nhan minh hoa, khong xac nhan kich thuoc, ty le hay tinh dung voi vat that.
Khong cung cap quy trinh tai tao vu khi hay pipeline tai tao hinh hoc tu tu lieu mau.

## Cac cap do tin cay
D0: chi co tu lieu 2D. D1: minh hoa 3D, khong co can cu do dac. D2: mo hinh goc co nguon va giay phep, qua kiem tra tep. D3: co bang chung doc lap ve do chinh xac cua hien vat phi vu khi. D4: da tham dinh boi nguoi co tham quyen cho muc dich hoc lieu. Cap cao hon can ho so minh chung, khong tu gan theo ve ngoai.
D2 phan biet kiem tra cau truc cuc bo va kiem tra theo chuan Khronos day du. Nam mau hien tai moi co kiem tra cau truc cuc bo, chua nghiem thu D2 day du.

## Kiem soat doc lap
- Nguon/tac gia/giay phep va ma blob: phai co ho so.
- Toan ven cau truc: GLB2 header, kich thuoc, chunk, JSON, bufferView va phu thuoc ngoai.
- Kiem tra tuan thu glTF chinh thuc: chua chay.
- Kiem tra hinh anh: can so sanh cac goc nhin voi tu lieu duoc phep, khong suy dien phan bi che. Chua chay.
- Kiem tra trinh duyet offline, kha nang truy cap, hieu nang, phuc hoi: chua chay.
- Kiem tra an toan noi dung va tham dinh: thuc hien rieng, khong the thay the bang ket qua test tep.

## Nguon GitHub da doc
- [Smithsonian Voyager](https://github.com/Smithsonian/dpo-voyager/blob/master/README.md): Story for annotations and educational presentations, Explorer viewer, Mini lightweight viewer. Repo metadata Apache-2.0, README notes pre-release status.
- [Khronos Sample Viewer](https://github.com/KhronosGroup/glTF-Sample-Viewer/blob/main/README.md): reference display for glTF and physically based materials on WebGL2; repo metadata Apache-2.0.
- [Khronos Validator](https://github.com/KhronosGroup/glTF-Validator/blob/main/README.md): formal format checks and JSON reports; repo metadata Apache-2.0.
- [Khronos Sample Assets](https://github.com/KhronosGroup/glTF-Sample-Assets): neutral fixture source; rights per model.
These are reference projects; no third-party source code integrated or installation tested.

## Gioi han
Chua chay cong nghe chuyen anh/video thanh 3D, chua co trinh xem moi, chua build bo cai. Day la dot thu thap, audit tai san va xay dung tieu chuan; khong phai phan mem tai tao 3D hoan chinh.
