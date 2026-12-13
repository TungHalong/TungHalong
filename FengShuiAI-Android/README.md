# FENG SHUI AI – Android V0.1.0

Nguyên mẫu độc lập chạy cục bộ: camera sau trực tiếp (CameraX), phân tích kênh Y tương đối, cảm biến rotation vector tính hướng trục nhìn camera, nhập hướng thủ công, phân vùng 8 hướng/24 sơn có kiểm tra sai số, phiếu khảo sát kiến trúc và phong thủy tham khảo, xuất TXT do người dùng chọn. Không cấp quyền Internet; không lưu hoặc tải ảnh; không định vị. Không suy ra hướng nhà nếu chưa xác nhận trục nhìn; không suy ra lux, thông gió, kích thước, vận mệnh từ ảnh. Không có mô hình AI nhận diện vật thể hoặc AR đo hình học ở V0.1.

## Build (chưa xác minh trên thiết bị)
Cài JDK 17, Android SDK platform 35, Gradle 8.9 hoặc mở thư mục này bằng Android Studio. Từ thư mục này:
```sh
gradle :app:testDebugUnitTest :app:assembleDebug
```
APK debug dự kiến tại app/build/outputs/apk/debug/app-debug.apk. Không có wrapper trong V0.1. Cần mạng để tải dependency lần build đầu, khi chạy không cần mạng. Không dùng APK debug để phát hành sản phẩm.

## Quy trình đo
1. Bật camera, cấp quyền; đi tới vị trí, hướng camera từ trong ra ngoài, vuông góc cửa/mặt tiền. Chú ý kim loại, hiệu chuẩn cảm biến. Hướng là Bắc từ, không phải Bắc địa lý.
2. Chốt hướng nếu dữ liệu mới và độ chính xác cảm biến đạt; nếu không, nhập hướng Bắc từ và sai số đo ngoài. Không phân loại sơn hướng nếu không biết sai số hoặc gần ranh.
3. Điền tên khu vực, xác nhận ba quan sát (Có/Không/Chưa xác nhận). Giá trị Y chỉ là độ sáng tương đối sau phơi sáng camera, không phải lux.
4. Lập phiếu, đọc hai phần độc lập, xuất TXT tùy chọn. Không có điểm tổng hợp hoặc dự báo cát/hung. Dữ liệu tạm trong phiên, chưa có lưu hồ sơ; đóng app có thể mất khảo sát.

## Roadmap
V0.2: lưu dự án cục bộ, ảnh do người dùng chụp, gắn nhãn bằng tay, sơ đồ 2D; kiểm thử quyền, nhiễu la bàn, vòng đời.
V0.3: ARCore/Depth tùy khả năng thiết bị, điểm đo có xác nhận, sai số kiểm chứng; không có AR thì dùng số đo nhập tay.
V0.4: mô hình nhận diện cửa, cửa sổ, giường, bếp, bàn, gương, cầu thang tùy tập dữ liệu và giấy phép; suy luận offline; xác nhận người dùng, độ tin cậy và vùng phủ.
V0.5: kho quy tắc phong thủy có nguồn, phiên bản, trường phái, dữ liệu bắt buộc (Bát trạch, Phi tinh); phân biệt lý giải truyền thống với tiêu chí kiến trúc. Không đánh giá sức khỏe, tài vận hay quyết định kết cấu.
V0.6: phương án bố trí, so sánh trước/sau, báo cáo PDF, thử nghiệm máy Android thật và kiểm thử riêng tư.

## Nguồn kỹ thuật
- https://developer.android.com/media/camera/camerax/analyze
- https://developer.android.com/develop/sensors-and-location/sensors/sensors_motion
- https://developers.google.com/ar/develop/java/depth/developer-guide
- https://github.com/google-ar/arcore-android-sdk
- https://github.com/android/camera-samples
- https://github.com/google-ai-edge/mediapipe

## Nghiệm thu
Unit tests kiểm tra chuẩn hóa góc, 8/24 hướng, ranh giới, trục camera, trạng thái thiếu dữ liệu, độ sáng, số không hợp lệ. Cần CI build thành công và kiểm thử vật lý trước phát hành. Trạng thái ban đầu: mã nguồn và test đã viết, chưa có kết quả build Android hoặc đo trên máy thật.
